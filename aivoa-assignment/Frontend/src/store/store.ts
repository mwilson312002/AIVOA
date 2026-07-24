import { configureStore, createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { ComplaintRecord } from '../api/client'
import type { ChatMessage, ComplaintState } from '../types/complaint'

interface AppState {
  complaint: ComplaintState
  messages: ChatMessage[]
  loading: boolean
  complaints: ComplaintRecord[]
}

const initialComplaint: ComplaintState = {
  customer_name: '',
  product_name: '',
  product_strength: '',
  batch_number: '',
  manufacturing_date: '',
  expiry_date: '',
  affected_quantity: '',
  complaint_category: '',
  complaint_description: '',
  status: 'Draft',
  severity: 'Minor',
  risk_level: 'Low',
  next_action: '',
  recommendation: '',
  root_cause: '',
  summary: '',
  completeness_score: 0,
  duplicate_match: '',
}

const initialState: AppState = {
  complaint: initialComplaint,
  messages: [
    {
      id: 'welcome',
      role: 'assistant',
      content:
        'Describe a complaint or upload a document. I will populate the complaint form and assess the quality risk automatically.',
    },
  ],
  loading: false,
  complaints: [],
}

const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    setComplaint(state, action: PayloadAction<Partial<ComplaintState>>) {
      state.complaint = { ...state.complaint, ...action.payload }
    },
    setMessages(state, action: PayloadAction<ChatMessage[]>) {
      state.messages = action.payload
    },
    addMessage(state, action: PayloadAction<ChatMessage>) {
      state.messages.push(action.payload)
    },
    setLoading(state, action: PayloadAction<boolean>) {
      state.loading = action.payload
    },
    setComplaints(state, action: PayloadAction<ComplaintRecord[]>) {
      state.complaints = action.payload
    },
  },
})

export const { setComplaint, setMessages, addMessage, setLoading, setComplaints } = appSlice.actions
export const store = configureStore({ reducer: appSlice.reducer })
export type RootState = ReturnType<typeof store.getState>