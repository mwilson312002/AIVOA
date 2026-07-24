import { useEffect, useRef, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { addMessage, setComplaint, setComplaints, setLoading, type RootState } from '../store/store'
import { api, type ChatApiResponse } from '../api/client'
import type { ComplaintState } from '../types/complaint'

export function CopilotChat() {
  const dispatch = useDispatch()
  const { complaint, messages, loading } = useSelector((state: RootState) => state)
  const [input, setInput] = useState('')
  const [localError, setLocalError] = useState('')
  const fileRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const openUpload = () => fileRef.current?.click()
    window.addEventListener('aivoa-open-upload', openUpload)
    return () => window.removeEventListener('aivoa-open-upload', openUpload)
  }, [])

  const syncComplaintState = (state: Record<string, unknown>) => {
    dispatch(
      setComplaint({
        customer_name: String(state.customer_name ?? ''),
        product_name: String(state.product_name ?? ''),
        product_strength: String(state.product_strength ?? ''),
        batch_number: String(state.batch_number ?? ''),
        manufacturing_date: String(state.manufacturing_date ?? ''),
        expiry_date: String(state.expiry_date ?? ''),
        affected_quantity: String(state.affected_quantity ?? ''),
        complaint_category: String(state.complaint_category ?? ''),
        complaint_description: String(state.complaint_description ?? ''),
        status: String(state.status ?? 'Draft'),
        severity: (state.severity as ComplaintState['severity']) ?? 'Minor',
        risk_level: (state.risk_level as ComplaintState['risk_level']) ?? 'Low',
        next_action: String(state.next_action ?? ''),
        recommendation: String(state.recommendation ?? ''),
        root_cause: String(state.root_cause ?? ''),
        summary: String(state.summary ?? ''),
        completeness_score: Number(state.completeness_score ?? 0),
        duplicate_match: String(state.duplicate_match ?? ''),
      }),
    )
  }

  const persistComplaint = async (state: Record<string, unknown>) => {
    await api.post('/complaints', {
      state: {
        customer_name: String(state.customer_name ?? ''),
        product_name: String(state.product_name ?? ''),
        product_strength: String(state.product_strength ?? ''),
        batch_number: String(state.batch_number ?? ''),
        manufacturing_date: String(state.manufacturing_date ?? ''),
        expiry_date: String(state.expiry_date ?? ''),
        affected_quantity: String(state.affected_quantity ?? ''),
        complaint_category: String(state.complaint_category ?? ''),
        complaint_description: String(state.complaint_description ?? ''),
        status: String(state.status ?? 'Draft'),
        severity: String(state.severity ?? 'Minor'),
        risk_level: String(state.risk_level ?? 'Low'),
        next_action: String(state.next_action ?? ''),
        recommendation: String(state.recommendation ?? ''),
        root_cause: String(state.root_cause ?? ''),
        summary: String(state.summary ?? ''),
        completeness_score: Number(state.completeness_score ?? 0),
        duplicate_match: String(state.duplicate_match ?? ''),
      },
    })
    const complaintsResponse = await api.get('/complaints')
    dispatch(setComplaints(complaintsResponse.data))
  }

  const handleSend = async (prompt: string) => {
    const trimmedPrompt = prompt.trim()
    if (!trimmedPrompt) {
      return
    }

    setLocalError('')
    dispatch(addMessage({ id: crypto.randomUUID(), role: 'user', content: trimmedPrompt }))
    dispatch(setLoading(true))

    try {
      const response = await api.post<ChatApiResponse>('/chat', {
        message: trimmedPrompt,
      })
      syncComplaintState(response.data.state)
      dispatch(addMessage({ id: crypto.randomUUID(), role: 'assistant', content: response.data.assistant_message }))
      await persistComplaint(response.data.state)
      setInput('')
    } catch (err) {
      console.error(err)
      setLocalError('Unable to send the complaint to the backend. Check that FastAPI is running.')
    } finally {
      dispatch(setLoading(false))
    }
  }

  const handleUpload = async (file: File) => {
    setLocalError('')
    dispatch(addMessage({ id: crypto.randomUUID(), role: 'user', content: `Uploaded ${file.name}` }))
    dispatch(setLoading(true))

    try {
      const formData = new FormData()
      formData.append('file', file)
      const response = await api.post<ChatApiResponse>('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      syncComplaintState(response.data.state)
      dispatch(addMessage({ id: crypto.randomUUID(), role: 'assistant', content: response.data.assistant_message }))
      await persistComplaint(response.data.state)
    } catch (err) {
      console.error(err)
      setLocalError('Upload failed. Please try again or confirm the backend is available.')
    } finally {
      dispatch(setLoading(false))
    }
  }

  return (
    <aside className="panel copilot-panel">
      <div className="panel-header">
        <div>
          <p className="section-tag">AIVOA Co-Pilot</p>
          <h2>Conversational AI assistant</h2>
        </div>
        <span className={`pill ${loading ? 'pill-warn' : 'pill-ok'}`}>{loading ? 'Processing' : 'Ready'}</span>
      </div>

      <div className="chat-history">
        {messages.map((message) => (
          <div key={message.id} className={`chat-bubble ${message.role}`}>
            {message.content}
          </div>
        ))}
      </div>

      {localError && <p className="inline-error">{localError}</p>}

      <div className="composer">
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          rows={4}
          placeholder="Example: ACME Pharmacy reported broken tablets in Batch B-102 of Metformin 500 mg with 120 packs affected."
        />
        <div className="composer-actions">
          <button type="button" onClick={() => void handleSend(input)} disabled={loading || !input.trim()}>
            Send to AI
          </button>
          <button type="button" className="secondary" onClick={() => fileRef.current?.click()} disabled={loading}>
            Upload Prescription or Email
          </button>
          <input
            ref={fileRef}
            type="file"
            hidden
            accept=".pdf,.eml,.msg,.txt"
            onChange={(event) => {
              const selectedFile = event.target.files?.[0]
              if (selectedFile) {
                void handleUpload(selectedFile)
              }
            }}
          />
        </div>
      </div>
    </aside>
  )
}