
import React, { useEffect, useState } from 'react';
const BASE = process.env.REACT_APP_BACKEND || 'http://backend:5000';

export default function PolicyList(){
  const [pending,setPending]=useState([]);
  const [msg,setMsg]=useState('');
  async function load(){
    try{
      const r = await fetch(`${BASE}/policy_list?status=pending`).then(r=>r.json());
      setPending(r.policies || []);
    }catch(e){ setMsg('Failed to load pending'); }
  }
  useEffect(()=>{ load(); const id=setInterval(load,15000); return ()=>clearInterval(id); },[]);
  async function approve(name){
    const token=localStorage.getItem('token')||'';
    const res = await fetch(`${BASE}/policy_approve`, {method:'POST', headers:{'Authorization':`Bearer ${token}`,'Content-Type':'application/json'}, body: JSON.stringify({name})}).then(r=>r.json());
    setMsg(res.approved? `Approved ${name}` : (res.error||'Approve failed'));
    load();
  }
  return (<div style={{marginTop:10}}>
    <b>Pending Policies</b>
    {pending.length===0 && <div style={{color:'#888',marginTop:6}}>No pending items.</div>}
    <table style={{width:'100%',marginTop:8,borderCollapse:'collapse'}}>
      <thead><tr style={{textAlign:'left',borderBottom:'1px solid #eee'}}><th>Name</th><th>Created By</th><th>Created At</th><th>Action</th></tr></thead>
      <tbody>
        {pending.map((p,i)=>(
          <tr key={i} style={{borderBottom:'1px solid #f0f0f0'}}>
            <td>{p.name}</td>
            <td>{p.created_by||'-'}</td>
            <td>{p.created_at? new Date(p.created_at).toLocaleString(): '-'}</td>
            <td><button onClick={()=>approve(p.name)}>Approve</button></td>
          </tr>
        ))}
      </tbody>
    </table>
    {msg && <div style={{marginTop:8}}>{msg}</div>}
  </div>);
}
