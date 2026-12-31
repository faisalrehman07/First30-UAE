import { useEffect, useMemo, useState } from "react";

const API = "";
const deviceId = localStorage.getItem("f30-device") || (() => { const id = Math.random().toString(36).slice(2); localStorage.setItem("f30-device", id); return id; })();
type Task = { day:number; date:string; title:string; detail:string; id:string };

export default function App() {
  const [tab, setTab] = useState("plan");
  const [form, setForm] = useState({ arrival: new Date().toISOString().slice(0,10), city:"Abu Dhabi", purpose:"job search", budget:"budget", nationality:"", visa_expiry:"" });
  const [tasks, setTasks] = useState<Task[]>([]); const [done, setDone] = useState<string[]>([]);
  const [docs, setDocs] = useState<string[]>([]); const [visaDays, setVisaDays] = useState<number|null>(null);
  const [costs, setCosts] = useState<any>(null); const [areas, setAreas] = useState<any[]>([]);
  const [level, setLevel] = useState("budget"); const [housing, setHousing] = useState("rent_shared");
  const [q, setQ] = useState(""); const [answer, setAnswer] = useState<any>(null); const [msg, setMsg] = useState("");

  const save = (d=done, dc=docs, f=form) => fetch(`${API}/api/state`, {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({device_id:deviceId,data:{done:d,docs:dc,form:f}})})
    .then(r=>{ if(!r.ok) setMsg("Save failed — check connection."); }).catch(()=>setMsg("Save failed — check connection."));

  useEffect(()=>{ fetch(`${API}/api/state/${deviceId}`).then(r=>r.json()).then(s=>{ if(s.data){ setDone(s.data.done||[]); setDocs(s.data.docs||[]); if(s.data.form) setForm(s.data.form);} }).catch(()=>{});
    fetch(`${API}/api/areas`).then(r=>r.json()).then(a=>setAreas(a.areas)).catch(()=>{}); },[]);
  useEffect(()=>{ fetch(`${API}/api/costs/${form.city}?level=${level}&housing=${housing}`).then(r=>r.json()).then(setCosts).catch(()=>{}); },[form.city,level,housing]);

  async function generate(){ const r = await fetch(`${API}/api/plan`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(form)});
    const d = await r.json(); setTasks(d.tasks); setVisaDays(d.visa_days_left); save(done,docs,form); setMsg("Your 30-day plan is ready."); }
  const today = new Date().toISOString().slice(0,10);
  const todays3 = useMemo(()=>tasks.filter(t=>t.date>=today && !done.includes(t.id)).slice(0,3),[tasks,done]);
  const progress = tasks.length ? Math.round(done.filter(id=>tasks.some(t=>t.id===id)).length/tasks.length*100) : 0;
  const toggle = (id:string)=>{ const d = done.includes(id)?done.filter(x=>x!==id):[...done,id]; setDone(d); save(d); };
  const toggleDoc = (d:string)=>{ const dc = docs.includes(d)?docs.filter(x=>x!==d):[...docs,d]; setDocs(dc); save(done,dc); };
  async function ask(question:string){ setAnswer({answer:"Thinking…"}); const r=await fetch(`${API}/api/ask`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question})}); setAnswer(await r.json()); }

  return (<div className="wrap">
    <header><h1>First30 UAE</h1><p>Your first 30 days in the Emirates, sorted.</p>
    {visaDays!==null && <div className="badge">Visa: {visaDays} days left</div>}</header>
    <nav>{["plan","costs","documents","areas","ask"].map(t=><button key={t} className={tab===t?"on":""} onClick={()=>setTab(t)}>{t==="ask"?"Ask First30":t[0].toUpperCase()+t.slice(1)}</button>)}</nav>
    {msg && <p className="msg">{msg}</p>}

    {tab==="plan" && <section>
      <div className="card"><h2>Start here — build my plan</h2>
        <label>Arrival date<input type="date" value={form.arrival} onChange={e=>setForm({...form,arrival:e.target.value})}/></label>
        <label>City<select value={form.city} onChange={e=>setForm({...form,city:e.target.value})}><option>Abu Dhabi</option><option>Dubai</option></select></label>
        <label>Purpose<select value={form.purpose} onChange={e=>setForm({...form,purpose:e.target.value})}><option>job search</option><option>tourism</option><option>relocation</option><option>study</option></select></label>
        <label>Budget<select value={form.budget} onChange={e=>setForm({...form,budget:e.target.value})}><option>budget</option><option>comfortable</option></select></label>
        <label>Nationality (optional)<input value={form.nationality} onChange={e=>setForm({...form,nationality:e.target.value})}/></label>
        <label>Visa expiry<input type="date" value={form.visa_expiry} onChange={e=>setForm({...form,visa_expiry:e.target.value})}/></label>
        <button className="cta" onClick={generate}>Generate my plan</button></div>
      {tasks.length>0 && <><div className="card"><h2>Today's 3 things</h2>{todays3.map(t=><p key={t.id}>• {t.title}</p>)}
        <div className="ring">{progress}% done</div></div>
      <div className="card"><h2>30-day checklist</h2>{tasks.map(t=><label key={t.id} className="task">
        <input type="checkbox" checked={done.includes(t.id)} onChange={()=>toggle(t.id)}/>
        <span><b>Day {t.day} · {t.date}</b> — {t.title}<br/><small>{t.detail}</small></span></label>)}</div></>}
    </section>}

    {tab==="costs" && <section className="card"><h2>Cost estimator — {form.city}</h2>
      <div className="seg">{["budget","comfortable"].map(l=><button key={l} className={level===l?"on":""} onClick={()=>setLevel(l)}>{l}</button>)}
      {["rent_shared","rent_studio"].map(h=><button key={h} className={housing===h?"on":""} onClick={()=>setHousing(h)}>{h.replace("_"," ")}</button>)}</div>
      {costs && <>{Object.entries(costs.breakdown_aed).map(([k,v]:any)=><p key={k}>{k.replaceAll("_"," ")}: <b>AED {v}</b>/month</p>)}
      <h3>Total estimate: AED {costs.total_aed}/month</h3><small>{costs.note}</small></>}</section>}

    {tab==="documents" && <section className="card"><h2>Document tracker</h2>
      {visaDays!==null ? <p className={visaDays<=7?"warn":""}>Visa expires in <b>{visaDays} days</b>{visaDays<=7?" — act now, overstay fines apply.":""}</p> : <p>Generate a plan with your visa expiry to start the countdown.</p>}
      {["Passport","Visa copy","Passport photos","Emirates ID application","Tenancy/Ejari","Bank documents","CV copies"].map(d=>
        <label key={d} className="task"><input type="checkbox" checked={docs.includes(d)} onChange={()=>toggleDoc(d)}/><span>{d}</span></label>)}</section>}

    {tab==="areas" && <section>{areas.map(a=><div className="card" key={a.name}><h3>{a.name} · {a.city}</h3>
      <p>{a.vibe}</p><p>Rent estimate: AED {a.rent[0]}–{a.rent[1]}/month · {a.transport} · Suits: {a.suits}</p></div>)}
      <small>Rent figures are monthly AED estimate ranges.</small></section>}

    {tab==="ask" && <section className="card"><h2>Ask First30</h2>
      {["How do I travel Yas Island to Dubai?","How do I get Emirates ID?","Which SIM should I buy?","How do I open a bank account?"].map(s=>
        <button key={s} className="chip" onClick={()=>ask(s)}>{s}</button>)}
      <div className="row"><input value={q} onChange={e=>setQ(e.target.value)} placeholder="Ask about SIM, visa, housing, jobs…"/>
      <button className="cta" onClick={()=>ask(q)}>Ask</button></div>
      {answer && <div className="answer"><p>{answer.answer}</p>
        {answer.official_link && <a href={answer.official_link} target="_blank" rel="noreferrer">Official link</a>}
        <br/><small>{answer.disclaimer}</small></div>}</section>}

    <footer>Estimates and summaries only — not legal advice. Confirm on official UAE portals (u.ae, ICP, RTA).</footer>
  </div>);
}
