import type { ComplaintRecord } from '../api/client'

export function ComplaintList({
  complaints,
  onSelectComplaint,
}: {
  complaints: ComplaintRecord[]
  onSelectComplaint: (complaintId: number) => void | Promise<void>
}) {
  return (
    <article className="panel summary-card">
      <p className="section-tag">Complaint List</p>
      <h2>Recent complaints</h2>
      <p className="muted">Showing the latest {complaints.length} records only.</p>
      <ul>
        {complaints.length === 0 ? <li>No complaints saved yet.</li> : null}
        {complaints.map((complaint, index) => (
          <li key={`${complaint.id}-${index}`}>
            <button
              type="button"
              className="list-button"
              onClick={() => void onSelectComplaint(complaint.id)}
            >
              <strong>{complaint.customer_name || 'Unnamed complaint'}</strong>
              <span>{complaint.product_name || 'Unknown product'} · Batch {complaint.batch_number || 'N/A'}</span>
              <em>{complaint.ai_result?.severity ?? complaint.status}</em>
            </button>
          </li>
        ))}
      </ul>
    </article>
  )
}
