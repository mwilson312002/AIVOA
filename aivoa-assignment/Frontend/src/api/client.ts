import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface ChatApiResponse {
  state: Record<string, unknown>
  assistant_message: string
}

export interface AIResultRecord {
  complaint_id: number
  summary: string
  severity: string
  risk_level: string
  next_action: string
  recommendation: string
  root_cause: string
}

export interface ComplaintRecord {
  id: number
  customer_name: string
  product_name: string
  strength: string
  batch_number: string
  manufacturing_date: string
  expiry_date: string
  quantity: string
  description: string
  status: string
  created_at?: string
  ai_result?: AIResultRecord | null
}
