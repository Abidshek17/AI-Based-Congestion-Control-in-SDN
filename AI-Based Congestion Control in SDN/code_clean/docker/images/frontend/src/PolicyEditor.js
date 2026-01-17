
import React, { useEffect, useState } from 'react';
import PolicyList from './PolicyList';
const BASE = process.env.REACT_APP_BACKEND || 'http://backend:5000';
export default function PolicyEditor(){
  const [active,setActive]=useState('');
  const [text,setText]=useState('');
  const [msg,setMsg]=useState('');
  const [u,setU]=useState('admin'); const [p,setP]=useState('admin'); const [role,setRole]=useState('');

  async function load(){ try{ const t = await fetch(`${BASE}/policy_active`).then(r=>r.text()); setActive(t);}catch(e){ setActive(''); } }
  useEffect(()=>{ load(); },[]);

  async function login(e){ e.preventDefault(); const r=await fetch(`${BASE}/auth/login`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:u,password:p})}).then(r=>r.json()); if(r.token){ localStorage.setItem('token', r.token); setRole(r.role); setMsg('Logged in as '+r.role);} else { setMsg(r.error || 'Login failed'); } }
  async function propose(){ const token=localStorage.getItem('token')||''; const r=await fetch(`${BASE}/policy_propose`,{method:'POST',headers:{'Authorization':`Bearer ${token}`},body:text}).then(r=>r.json()); setMsg(JSON.stringify(r)); }
  async function approve(){ const name=prompt('Enter pending policy name'); if(!name) return; const token=localStorage.getItem('token')||''; const r=await fetch(`${BASE}/policy_approve`,{method:'POST',headers:{'Authorization':`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify({name})}).then(r=>r.json()); setMsg(JSON.stringify(r)); load(); }

  return (<div>
    <h3>Policy Editor</h3>
    <form onSubmit={login} style={{display:'flex',gap:8,flexWrap:'wrap'}}>
      <input value={u} onChange={e=>setU(e.target.value)} placeholder='username'/>
      <input type='password' value={p} onChange={e=>setP(e.target.value)} placeholder='password'/>
      <button type='submit'>Login</button>
      {role && <span>role: {role}</span>}
    </form>
    <div style={{marginTop:10}}><b>Active Policy</b><pre style={{whiteSpace:'pre-wrap',background:'#f7f7f7',padding:10,borderRadius:8}}>{active}</pre></div>
    <textarea value={text} onChange={e=>setText(e.target.value)} placeholder='Proposed policy YAML' style={{width:'100%',height:200,marginTop:8,fontFamily:'monospace'}}/>
    <div style={{display:'flex',gap:8,marginTop:8}}>
      <button onClick={propose} disabled={!role}>Propose</button>
      <button onClick={approve} disabled={role!=='admin'}>Approve (admin)</button>
    </div>
    {msg && <div style={{marginTop:8}}>{msg}</div>}
<PolicyList/>
  </div>);
}
