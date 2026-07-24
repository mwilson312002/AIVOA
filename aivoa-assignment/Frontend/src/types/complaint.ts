export type RiskSeverity = 'Minor' | 'Major' | 'Critical'
export type RiskLevel = 'Low' | 'Medium' | 'High'

export interface ComplaintState {
  id?: string
  customer_name: string
  product_name: string
  product_strength: string
  batch_number: string
  manufacturing_date: string
  expiry_date: string
  affected_quantity: string
  complaint_category: string
  complaint_description: string
  status: string
  severity: RiskSeverity
  risk_level: RiskLevel
  next_action: string
  recommendation: string
  root_cause: string
  summary: string
  completeness_score: number
  duplicate_match: string
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
}
