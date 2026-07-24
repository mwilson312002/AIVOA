import type { ComplaintState } from '../types/complaint'

export function Dashboard({ complaint }: { complaint: ComplaintState }) {
  return (
    <article className="panel summary-card">
      <p className="section-tag">Dashboard</p>
      <h2>Operational summary</h2>
      <div className="hero-stats">
        <div className="stat-card">
          <span>Completeness</span>
          <strong>{complaint.completeness_score}%</strong>
        </div>
        <div className="stat-card">
          <span>Duplicate detection</span>
          <strong>{complaint.duplicate_match || 'None'}</strong>
        </div>
      </div>
      <div className="details-item">
        <span>Root cause recommendation</span>
        <strong>{complaint.root_cause || 'Pending analysis'}</strong>
      </div>
      <div className="details-item">
        <span>Next action</span>
        <strong>{complaint.next_action || 'Awaiting AI assessment'}</strong>
      </div>
    </article>
  )
}
