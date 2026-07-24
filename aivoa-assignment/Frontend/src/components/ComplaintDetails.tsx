import type { ComplaintState } from '../types/complaint'

export function ComplaintDetails({ complaint }: { complaint: ComplaintState }) {
  return (
    <article className="panel summary-card">
      <p className="section-tag">Complaint Details</p>
      <h2>Current state</h2>
      <div className="details-grid">
        <div className="details-item">
          <span>Customer</span>
          <strong>{complaint.customer_name || 'Pending intake'}</strong>
        </div>
        <div className="details-item">
          <span>Product</span>
          <strong>{complaint.product_name || 'Pending intake'}</strong>
        </div>
        <div className="details-item">
          <span>Batch</span>
          <strong>{complaint.batch_number || 'Pending intake'}</strong>
        </div>
        <div className="details-item">
          <span>Status</span>
          <strong>{complaint.status}</strong>
        </div>
        <div className="details-item">
          <span>Severity</span>
          <strong>{complaint.severity}</strong>
        </div>
        <div className="details-item">
          <span>Risk level</span>
          <strong>{complaint.risk_level}</strong>
        </div>
      </div>
      <div className="details-item">
        <span>AI summary</span>
        <strong>{complaint.summary || 'No AI summary generated yet.'}</strong>
      </div>
    </article>
  )
}
