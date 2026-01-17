import React, { useState } from 'react';
import Dashboard from './Dashboard';
import PolicyEditor from './PolicyEditor';
import AIInsights from './AIInsights';
import PolicyList from './PolicyList'; // optional: useful if you have a policy viewer

export default function App() {
  const [tab, setTab] = useState('dash');

  const renderContent = () => {
    switch (tab) {
      case 'dash':
        return <Dashboard />;
      case 'policy':
        return <PolicyEditor />;
      case 'ai':
        return <AIInsights />;
      case 'policies':
        return <PolicyList />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h2 style={styles.title}>AI-Based Congestion Control in SDN</h2>
        <div style={styles.subtitle}>Docker One-Click Stack (v13)</div>
      </header>

      <nav style={styles.nav}>
        <button style={getButtonStyle(tab === 'dash')} onClick={() => setTab('dash')}>
          Dashboard
        </button>
        <button style={getButtonStyle(tab === 'policy')} onClick={() => setTab('policy')}>
          Policy Editor
        </button>
        <button style={getButtonStyle(tab === 'ai')} onClick={() => setTab('ai')}>
          AI Insights
        </button>
        <button style={getButtonStyle(tab === 'policies')} onClick={() => setTab('policies')}>
          Policy List
        </button>
      </nav>

      <main style={styles.main}>{renderContent()}</main>
    </div>
  );
}

// 💅 Inline styling (light theme, minimal, modern)
const styles = {
  container: {
    fontFamily: 'Inter, system-ui, Segoe UI, sans-serif',
    backgroundColor: '#fafafa',
    color: '#222',
    minHeight: '100vh',
  },
  header: {
    position: 'sticky',
    top: 0,
    background: '#fff',
    boxShadow: '0 2px 6px rgba(0,0,0,0.08)',
    padding: '16px 24px',
    zIndex: 10,
  },
  title: {
    margin: 0,
    fontSize: 22,
    fontWeight: 600,
  },
  subtitle: {
    fontSize: 14,
    color: '#555',
  },
  nav: {
    padding: '12px 20px',
    borderBottom: '1px solid #ddd',
    display: 'flex',
    gap: '10px',
  },
  main: {
    padding: 20,
  },
};

// 🧠 Reusable dynamic button style
const getButtonStyle = (active) => ({
  padding: '8px 16px',
  border: 'none',
  borderRadius: 6,
  background: active ? '#0078d7' : '#e0e0e0',
  color: active ? '#fff' : '#333',
  cursor: 'pointer',
  fontWeight: 500,
  transition: 'all 0.2s ease',
  boxShadow: active ? '0 2px 4px rgba(0,0,0,0.1)' : 'none',
});
