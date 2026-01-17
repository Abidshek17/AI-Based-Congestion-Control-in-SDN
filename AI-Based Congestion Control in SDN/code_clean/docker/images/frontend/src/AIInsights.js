
import React, { useEffect, useState } from 'react';
const BASE = process.env.REACT_APP_BACKEND || 'http://backend:5000';

export default function AIInsights(){
  const [summary,setSummary]=useState(null);
  async function load(){
    try{
      const r = await fetch(`${BASE}/static/ai_summary`).then(r=>r.json()).catch(()=>null);
      setSummary(r);
    }catch(e){ setSummary(null); }
  }
  useEffect(()=>{ load(); const id=setInterval(load,10000); return ()=>clearInterval(id); },[]);
  return (<div>
    <h3>AI Insights</h3>
    {!summary && <div>Train the model to see metrics (run: python3 ai/train_model.py)</div>}
    {summary && <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(180px,1fr))',gap:12}}>
      {Object.entries(summary).map(([k,v])=> (<div key={k} style={{border:'1px solid #eee',borderRadius:8,padding:10}}><div style={{color:'#666',fontSize:12}}>{k}</div><div style={{fontSize:20,fontWeight:600}}>{String(v)}</div></div>))}
    </div>}
    <div style={{marginTop:16}}>
      <div>Figures (after running scripts/generate_plots.py):</div>
      <ul>
        <li>overleaf/figures/util_vs_queue.png</li>
        <li>overleaf/figures/loss_vs_throughput.png</li>
        <li>overleaf/figures/delay_hist.png</li>
      </ul>
    </div>
  </div>);
}
