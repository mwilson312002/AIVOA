import { useEffect, useState, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';

import { ComplaintDetails } from './components/ComplaintDetails';
import { ComplaintForm } from './components/ComplaintForm';
import { ComplaintList } from './components/ComplaintList';
import { CopilotChat } from './components/CopilotChat';

import { api, type ComplaintRecord } from './api/client';
import { setComplaint, setComplaints } from './store/store';
import type { RootState } from './store/store';
import type { ComplaintState } from './types/complaint';

const mapComplaintRecordToState = (record: ComplaintRecord): Partial<ComplaintState> => ({
  customer_name: record.customer_name,
  product_name: record.product_name,
  product_strength: record.strength,
  batch_number: record.batch_number,
  manufacturing_date: record.manufacturing_date,
  expiry_date: record.expiry_date,
  affected_quantity: record.quantity,
  complaint_category: '',
  complaint_description: record.description,
  status: record.status,
  severity: (record.ai_result?.severity ?? 'Minor') as ComplaintState['severity'],
  risk_level: (record.ai_result?.risk_level ?? 'Low') as ComplaintState['risk_level'],
  next_action: record.ai_result?.next_action ?? '',
  recommendation: record.ai_result?.recommendation ?? '',
  root_cause: record.ai_result?.root_cause ?? '',
  summary: record.ai_result?.summary ?? '',
  completeness_score: 100,
  duplicate_match: '',
});

export function App() {
  const dispatch = useDispatch();
  const { complaint, complaints } = useSelector(
    (state: RootState) => state
  );

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadComplaints = useCallback(async () => {
    try {
      setLoading(true);
      setError('');

      const response = await api.get('/complaints');

      dispatch(setComplaints(response.data));
    } catch (err) {
      console.error(err);
      setError('Unable to load saved complaints right now. The workspace stays available.');
    } finally {
      setLoading(false);
    }
  }, [dispatch]);

  const loadComplaint = useCallback(async (complaintId: number) => {
    try {
      const response = await api.get(`/complaints/${complaintId}`);
      dispatch(setComplaint(mapComplaintRecordToState(response.data)));
    } catch (err) {
      console.error(err);
      setError('Unable to open that saved complaint right now.');
    }
  }, [dispatch]);

  useEffect(() => {
    void loadComplaints();
  }, [loadComplaints]);

  return (
    <main className="shell">
      <header className="hero-bar hero-panel">
        <div>
          <p className="eyebrow">AIVOA</p>

          <h1>Complaint intake workspace</h1>

          <p className="lede">
            Describe a complaint in the Copilot panel or upload a prescription or email. The complaint form is filled only from the current input.
          </p>

          <div className="hero-points">
            <span>Step 1: Send complaint details</span>
            <span>Step 2: Fill from current input</span>
            <span>Step 3: Review recent records</span>
          </div>
        </div>

        <div className="status-card">
          <span>Current mode</span>
          <strong>Active intake only</strong>
          <p>No demo complaint data is pre-filled. Form values appear only after you send a prompt or upload a file.</p>

          <button
            className="refresh-btn"
            onClick={loadComplaints}
          >
            Refresh
          </button>
        </div>
      </header>

      {loading && (
        <div className="loading">
          <h3>Loading complaints...</h3>
        </div>
      )}

      {error && (
        <div className="error-box" role="status">
          <p>{error}</p>

          <button onClick={loadComplaints}>
            Retry
          </button>
        </div>
      )}

      <section className="workspace">
        <ComplaintForm complaint={complaint} />
        <CopilotChat />
      </section>

      <section className="dashboard-grid">
        <article className="span-8">
          <ComplaintList complaints={complaints.slice(0, 5)} onSelectComplaint={loadComplaint} />
        </article>
        <article className="span-4">
          <ComplaintDetails complaint={complaint} />
        </article>
      </section>
    </main>
  );
}