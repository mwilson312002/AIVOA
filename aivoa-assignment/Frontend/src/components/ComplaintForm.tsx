import type { ComplaintState } from '../types/complaint'

const fieldLabels: Array<{ key: keyof ComplaintState; label: string }> = [
  { key: 'customer_name', label: 'Customer Name' },
  { key: 'product_name', label: 'Product Name' },
  { key: 'product_strength', label: 'Product Strength' },
  { key: 'batch_number', label: 'Batch Number' },
  { key: 'manufacturing_date', label: 'Manufacturing Date' },
  { key: 'expiry_date', label: 'Expiry Date' },
  { key: 'affected_quantity', label: 'Affected Quantity' },
  { key: 'complaint_category', label: 'Complaint Category' },
  { key: 'complaint_description', label: 'Complaint Description' },
]

export function ComplaintForm({ complaint }: { complaint: ComplaintState }) {
  const hasComplaintData = [
    complaint.customer_name,
    complaint.product_name,
    complaint.batch_number,
    complaint.complaint_description,
  ].some((value) => value.trim() !== '')

  return (
    <article className="panel form-panel">
      <div className="panel-header">
        <div>
          <p className="section-tag">Log Customer Complaint</p>
          <h2>Read-only complaint form</h2>
        </div>
        <span className="pill">Auto-filled by AI</span>
      </div>

      <div className="form-grid">
        {fieldLabels.map(({ key, label }) => (
          <label key={key}>
            <span>{label}</span>
            <input value={String(complaint[key] ?? '')} readOnly disabled />
          </label>
        ))}
        <label>
          <span>Severity</span>
          <input value={hasComplaintData ? complaint.severity : ''} readOnly disabled />
        </label>
        <label>
          <span>Risk Level</span>
          <input value={hasComplaintData ? complaint.risk_level : ''} readOnly disabled />
        </label>
        <label>
          <span>Next Action</span>
          <input value={complaint.next_action} readOnly disabled />
        </label>
        <label>
          <span>Recommendation</span>
          <textarea value={complaint.recommendation} readOnly disabled rows={4} />
        </label>
      </div>
    </article>
  )
}
