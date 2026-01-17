import React, { useEffect, useState } from 'react';

const BASE = process.env.REACT_APP_BACKEND || 'http://backend:5000';

export default function Dashboard() {
  const [links, setLinks] = useState([]);
  const [status, setStatus] = useState('--');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Fetch metrics and prediction
  async function load() {
    try {
      setLoading(true);
      const res = await fetch(`${BASE}/metrics`);
      if (!res.ok) throw new Error('Backend not reachable');
      const data = await res.json();
      const ls = data.links || [];
      setLinks(ls);

      if (ls.length > 0) {
        const U = +ls[0].util,
          Q = +ls[0].queue,
          B = Math.round(0.6 * U + 0.4 * Q);

        const pRes = await fetch(`${BASE}/predict`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ features: [U, Q, B] }),
        });

        if (!pRes.ok) throw new Error('Prediction API error');
        const p = await pRes.json();
        setStatus(p.prediction === 1 ? 'Congested' : 'Normal');
      }
      setError('');
    } catch (err) {
      console.error('Error fetching dashboard data:', err);
      setError('⚠️ Unable to reach backend');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    const id = setInterval(load, 5000);
    return () => clearInterval(id);
  }, []);

  // Render
  return (
    <div style={styles.container}>
      <h3 style={styles.heading}>Network Metrics Dashboard</h3>

      {loading && <div style={styles.loading}>Loading data...</div>}

      {error && (
        <div style={styles.errorBox}>
          <b>{error}</b>
        </div>
      )}

      {!loading && !error && (
        <>
          <div style={styles.grid}>
            {links.map((l, i) => (
              <div key={i} style={styles.card}>
                <div style={styles.linkId}>{l.id}</div>
                <div>Utilization: <b>{l.util}%</b></div>
                <div>Queue: <b>{l.queue}</b></div>
              </div>
            ))}
          </div>

          <div style={styles.statusBox}>
            <b>Status:</b>{' '}
            <span
              style={{
                ...styles.statusText,
                color: status === 'Congested' ? '#c62828' : '#2e7d32',
              }}
            >
              {status}
            </span>
          </div>
        </>
      )}
    </div>
  );
}

// 🎨 Inline styles
const styles = {
  container: {
    padding: 20,
    fontFamily: 'Inter, system-ui, Segoe UI, sans-serif',
  },
  heading: {
    fontSize: 20,
    fontWeight: 600,
    marginBottom: 16,
  },
  grid: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: 16,
  },
  card: {
    border: '1px solid #ddd',
    borderRadius: 10,
    padding: 14,
    minWidth: 180,
    background: '#fff',
    boxShadow: '0 2px 4px rgba(0,0,0,0.05)',
    transition: 'transform 0.2s ease',
  },
  linkId: {
    fontSize: 13,
    color: '#666',
    marginBottom: 6,
  },
  statusBox: {
    marginTop: 20,
    padding: 16,
    borderRadius: 10,
    border: '2px dashed #ccc',
    textAlign: 'center',
    background: '#fafafa',
  },
  statusText: {
    fontWeight: 600,
    fontSize: 16,
  },
  loading: {
    color: '#555',
    padding: 12,
  },
  errorBox: {
    background: '#ffebee',
    border: '1px solid #f44336',
    color: '#c62828',
    padding: 10,
    borderRadius: 8,
    marginBottom: 10,
  },
};
