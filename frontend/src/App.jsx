import { useEffect, useMemo, useState } from "react";
import {
  Activity, AlertTriangle, ArrowUpRight, Bell, Check, CheckCircle2,
  ChevronDown, ClipboardCheck, FileCheck2, FileText, Filter,
  LayoutDashboard, LogOut, Menu, RefreshCw, Search, ShieldCheck,
  ShieldAlert, UploadCloud, Users, X, Clock3, Building2, Eye
} from "lucide-react";
import {
  clearToken, getApplications, getApplication, getAuditLog, hasToken,
  login, reviewApplication, uploadDocument, applicantLogin, applicantRegister, submitApplicantApplication, getMyApplications, uploadMyDocument, getAdminDocumentUrl, getApplicantDocumentUrl
} from "./api";

const fmtDate = (value) => value ? new Date(value).toLocaleString() : "—";
const titleCase = (value = "") => String(value).replaceAll("_", " ").replace(/\b\w/g, c => c.toUpperCase());
const riskClass = (level = "") => String(level).toLowerCase() === "high" ? "risk-high" : String(level).toLowerCase() === "medium" ? "risk-medium" : "risk-low";
const statusClass = (status = "") => {
  const s = String(status).toLowerCase();
  if (s === "approved") return "status-approved";
  if (s === "rejected") return "status-rejected";
  if (s === "needs_information") return "status-info";
  return "status-pending";
};
const getError = (error) => {
  const detail = error?.response?.data?.detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => {
      if (typeof item === "string") return item;

      const field = Array.isArray(item?.loc)
        ? item.loc.slice(1).join(".")
        : "";

      return field
        ? `${field}: ${item?.msg || "Invalid value"}`
        : item?.msg || JSON.stringify(item);
    }).join("; ");
  }

  if (typeof detail === "string") return detail;

  if (detail && typeof detail === "object") {
    return detail.msg || JSON.stringify(detail);
  }

  return error?.message || "Something went wrong";
};

function Login({ onLogin }) {
  const [mode,setMode]=useState("admin"); const [register,setRegister]=useState(false);
  const [name,setName]=useState(""); const [email,setEmail]=useState(""); const [password,setPassword]=useState("");
  const [busy,setBusy]=useState(false); const [error,setError]=useState("");
  async function submit(e){e.preventDefault();setBusy(true);setError("");try{let user;if(mode==="admin")user=await login(email,password);else if(register)user=await applicantRegister(name,email,password);else user=await applicantLogin(email,password);onLogin(user);}catch(err){setError(getError(err));}finally{setBusy(false);}}
  return <div className="login-screen"><div className="login-art"><div className="brand brand-light"><span className="brand-mark"><ShieldCheck size={22}/></span> VERITY</div><div className="login-copy"><span className="eyebrow">TRUST, VERIFIED</span><h1>Confident decisions<br/>start with clarity.</h1><p>A secure workspace for applicants and compliance teams to submit, verify and review KYC/KYB applications.</p><div className="login-proof"><span><CheckCircle2 size={16}/> Document verification</span><span><CheckCircle2 size={16}/> Risk intelligence</span><span><CheckCircle2 size={16}/> Application tracking</span></div></div><div className="art-orbit orbit-one"></div><div className="art-orbit orbit-two"></div></div><div className="login-panel"><form className="login-form" onSubmit={submit}><div className="brand brand-dark"><span className="brand-mark"><ShieldCheck size={22}/></span> VERITY</div><span className="eyebrow muted">SECURE PORTAL</span><h2>{mode==="admin"?"Administrator sign in":register?"Create applicant account":"Applicant sign in"}</h2><p className="muted">Choose your portal to continue.</p><div style={{display:"flex",gap:8,marginBottom:18}}><button type="button" className={`btn ${mode==="admin"?"btn-primary":"btn-secondary"}`} onClick={()=>{setMode("admin");setRegister(false);setError("")}}>Admin</button><button type="button" className={`btn ${mode==="applicant"?"btn-primary":"btn-secondary"}`} onClick={()=>{setMode("applicant");setError("")}}>Applicant</button></div>{mode==="applicant"&&<div className="alert">Applicants can create an account and track only their own applications.</div>}{mode==="applicant"&&register&&<label>Full name<input value={name} onChange={e=>setName(e.target.value)} required minLength="2"/></label>}<label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com" required/></label><label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Minimum 12 characters for registration" required/></label>{error&&<div className="alert alert-error">{error}</div>}<button className="btn btn-primary full" disabled={busy}>{busy?"Please wait…":register?"Create account":"Sign in securely"}</button>{mode==="applicant"&&<p className="login-foot"><button type="button" className="btn btn-secondary" onClick={()=>setRegister(!register)}>{register?"Already registered? Sign in":"New applicant? Create an account"}</button></p>}<p className="login-foot"><ShieldCheck size={14}/> Protected with role-based authentication</p></form></div></div>;
}

function ApplicantPortal({user,onLogout}) {
 const [apps,setApps]=useState([]),[busy,setBusy]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState(""),[type,setType]=useState("business"),[name,setName]=useState(user?.full_name||""),[country,setCountry]=useState("India"),[reg,setReg]=useState(""),[description,setDescription]=useState(""),[files,setFiles]=useState({}),[newDocument,setNewDocument]=useState(null),[verification,setVerification]=useState(null);
 async function refresh(){setBusy(true);setError("");try{setApps(await getMyApplications());}catch(e){setError(getError(e));}finally{setBusy(false);}}
 useEffect(()=>{refresh();},[]);
 async function submit(e){
  e.preventDefault();
  setBusy(true);setError("");setNotice("");setVerification(null);
  const allowedExtensions=[".pdf",".png",".jpg",".jpeg"];
  if(newDocument){
   const extension="."+newDocument.name.split(".").pop().toLowerCase();
   if(!allowedExtensions.includes(extension)){setError("Please select a PDF, PNG or JPG document.");setBusy(false);return;}
   if(newDocument.size>5*1024*1024){setError("The document must be 5 MB or smaller.");setBusy(false);return;}
  }
  try{
   const a=await submitApplicantApplication({application_type:type,applicant_name:name,email:user.email,country,registration_number:type==="business"?reg:null,description});
   setApps(old=>[a,...old]);
   setDescription("");setReg("");
   if(newDocument){
    try{
     const uploadResponse=await uploadMyDocument(a.id,newDocument);
     setVerification(uploadResponse?.verification||null);
     setNotice("Application submitted and document uploaded successfully.");
     setNewDocument(null);
     const latest=await getMyApplications();
     setApps(latest);
    }catch(uploadError){
     setNotice(`Application #${a.id} was created, but the document upload failed: ${getError(uploadError)}. You can upload it from My applications.`);
    }
   }else{
    setNotice(`Application #${a.id} submitted. You can upload documents from My applications.`);
   }
  }catch(e){setError(getError(e));}
  finally{setBusy(false);}
 }
 async function upload(id){const f=files[id];if(!f)return;setBusy(true);setError("");setNotice("");try{const response=await uploadMyDocument(id,f);setVerification(response?.verification||null);setFiles(old=>({...old,[id]:null}));setApps(await getMyApplications());setNotice("Document uploaded and processed successfully.");}catch(e){setError(getError(e));}finally{setBusy(false);}}
 return <div className="app-shell" style={{display:"block"}}><main className="main-area" style={{marginLeft:0}}><header className="topbar"><div className="breadcrumb">VERITY <span>/</span> <b>Applicant portal</b></div><div className="top-actions"><div className="admin-chip"><span className="admin-avatar">{(user?.full_name||"U")[0]}</span><div><b>{user?.full_name||user?.email}</b><small>Applicant</small></div></div><button className="btn btn-secondary" onClick={onLogout}>Sign out</button></div></header><div className="page-content"><div className="page-heading"><div><span className="eyebrow muted">APPLICANT WORKSPACE</span><h1>Your applications</h1><p>Submit a KYC/KYB application and securely track its progress.</p></div><div className="date-chip">{apps.length} application(s)</div></div>{error&&<div className="alert alert-error">{error}</div>}{notice&&<div className="alert">{notice}</div>}<div className="content-grid" style={{gridTemplateColumns:"minmax(0,1fr) minmax(300px,.8fr)"}}><section className="panel" style={{padding:22}}><h3>Start a new application</h3><form onSubmit={submit} className="upload-form"><label className="field-label">Application type<select value={type} onChange={e=>setType(e.target.value)}><option value="business">Business KYB</option><option value="individual">Individual KYC</option></select></label><label className="field-label">Applicant / business name<input value={name} onChange={e=>setName(e.target.value)} required minLength="2"/></label><label className="field-label">Email<input value={user.email} readOnly/></label><label className="field-label">Country<input value={country} onChange={e=>setCountry(e.target.value)} required/></label>{type==="business"&&<label className="field-label">Business registration number<input value={reg} onChange={e=>setReg(e.target.value)} /></label>}<label className="field-label">Additional details<textarea rows="3" value={description} onChange={e=>setDescription(e.target.value)} /></label><label className="upload-drop"><UploadCloud size={20}/><b>{newDocument?newDocument.name:"Upload verification document (optional)"}</b><span>PDF, PNG or JPG · maximum 5 MB</span><input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e=>setNewDocument(e.target.files?.[0]||null)}/></label>{newDocument&&<button type="button" className="btn btn-secondary" onClick={()=>setNewDocument(null)}>Remove selected document</button>}<button className="btn btn-primary" disabled={busy}>{busy?"Submitting…":"Submit application"}</button></form>{verification&&<div style={{marginTop:18}}><VerificationResults result={verification}/></div>}</section><section className="panel" style={{padding:22}}><h3>My applications</h3>{busy&&!apps.length?<p>Loading applications…</p>:apps.length?apps.map(a=><div key={a.id} style={{padding:"14px 0",borderBottom:"1px solid #edf0f4"}}><div style={{display:"flex",justifyContent:"space-between",gap:10}}><b>#{a.id} · {a.applicant_name}</b><span className={`status-pill ${statusClass(a.status)}`}>{titleCase(a.status)}</span></div><p className="muted small">{titleCase(a.application_type)} · Risk: {a.risk_level} ({a.risk_score}/100)</p><label className="upload-drop"><UploadCloud size={18}/><b>{files[a.id]?.name||"Choose document"}</b><span>PDF, PNG or JPG · max 5 MB</span><input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e=>setFiles(old=>({...old,[a.id]:e.target.files?.[0]||null}))}/></label><button className="btn btn-secondary full" disabled={!files[a.id]||busy} onClick={()=>upload(a.id)}>Upload and verify</button>{a.documents?.map(d=><div className="document-row" key={d.id}><FileText size={17}/><span style={{flex:1}}>{d.original_filename}</span><button className="btn btn-secondary" type="button" onClick={async()=>{try{const url=await getApplicantDocumentUrl(a.id,d.id);window.open(url,"_blank","noopener,noreferrer");setTimeout(()=>URL.revokeObjectURL(url),60000);}catch(e){setError(getError(e));}}}>View</button></div>)}{a.reviewer_note&&<p className="small">Reviewer note: {a.reviewer_note}</p>}</div>):<p className="muted">You have not submitted any applications yet.</p>}</section></div><p className="muted small" style={{marginTop:20}}>Document matching is an automated assistance feature; final decisions are made by an authorized reviewer.</p></div></main></div>;
}
function Sidebar({ page, setPage, onLogout, mobileOpen, closeMobile }) {
  const nav = [["Overview", LayoutDashboard], ["Applications", Users], ["Audit log", ClipboardCheck]];
  return <>
    {mobileOpen && <div className="mobile-scrim" onClick={closeMobile}/>}
    <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
      <div className="brand brand-light"><span className="brand-mark"><ShieldCheck size={22}/></span> VERITY</div>
      <div className="workspace-label">WORKSPACE</div>
      <nav>{nav.map(([name, Icon]) => <button key={name} onClick={()=>{setPage(name);closeMobile();}} className={`nav-link ${page===name?"nav-active":""}`}><Icon size={18}/>{name}{name==="Applications"&&<span className="nav-dot"/>}</button>)}</nav>
      <div className="sidebar-bottom"><div className="secure-card"><ShieldCheck size={18}/><b>Secure workspace</b><span>Administrator access enabled</span></div><button className="nav-link logout" onClick={onLogout}><LogOut size={18}/> Sign out</button><div className="version">VERITY PLATFORM <span>v1.0.0</span></div></div>
    </aside>
  </>;
}

function StatCard({ label, value, note, icon: Icon, tone }) {
  return <div className="stat-card"><div className="stat-top"><span>{label}</span><span className={`stat-icon ${tone}`}><Icon size={19}/></span></div><div className="stat-value">{value}</div><div className="stat-note">{note}</div></div>;
}

function Dashboard({ applications, onOpen }) {
  const total = applications.length;
  const pending = applications.filter(a=>!["approved","rejected"].includes((a.status||"").toLowerCase())).length;
  const approved = applications.filter(a=>(a.status||"").toLowerCase()==="approved").length;
  const high = applications.filter(a=>(a.risk_level||"").toLowerCase()==="high").length;
  const recent = [...applications].sort((a,b)=>new Date(b.created_at)-new Date(a.created_at)).slice(0,6);
  return <div className="page-content">
    <div className="page-heading"><div><span className="eyebrow muted">WORKSPACE OVERVIEW</span><h1>Good day, Administrator</h1><p>Here’s what’s happening across your verification pipeline.</p></div><div className="date-chip"><Clock3 size={15}/>{new Date().toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric",year:"numeric"})}</div></div>
    <div className="stats-grid">
      <StatCard label="Total applications" value={total} note="All submitted applications" icon={Users} tone="blue"/>
      <StatCard label="Pending review" value={pending} note="Require administrator attention" icon={Clock3} tone="amber"/>
      <StatCard label="Approved" value={approved} note="Successfully reviewed" icon={CheckCircle2} tone="green"/>
      <StatCard label="High-risk cases" value={high} note="Flagged for careful review" icon={ShieldAlert} tone="red"/>
    </div>
    <div className="content-grid">
      <section className="panel recent-panel"><div className="panel-heading"><div><h3>Recent applications</h3><p>Latest submissions to your workspace</p></div><button className="text-btn" onClick={()=>onOpen("Applications")}>View all <ArrowUpRight size={15}/></button></div><ApplicationTable applications={recent} onSelect={()=>onOpen("Applications")}/></section>
      <section className="panel snapshot-panel"><div className="panel-heading"><div><h3>Review snapshot</h3><p>Current application distribution</p></div><Activity size={18} className="muted-icon"/></div><div className="snapshot-total"><b>{total}</b><span>Total cases</span></div>
        {[["Pending",pending,"#e9a23b"],["Approved",approved,"#1da879"],["Rejected",applications.filter(a=>a.status==="rejected").length,"#e16a6a"]].map(([label,val,color])=><div className="bar-row" key={label}><div><span>{label}</span><b>{val}</b></div><div className="bar-track"><i style={{width:`${total?val/total*100:0}%`,background:color}}/></div></div>)}
        <div className="snapshot-foot"><ShieldCheck size={16}/> Live figures from your application database</div>
      </section>
    </div>
    <div className="info-strip"><div className="info-icon"><FileCheck2 size={20}/></div><div><b>Verification engine active</b><p>Uploaded documents are processed through OCR and field matching. Mismatches should be reviewed before a decision.</p></div></div>
  </div>;
}

function ApplicationTable({ applications, onSelect }) {
  if (!applications.length) return <div className="empty-state"><FileText size={30}/><b>No applications found</b><span>Applications submitted through your API will appear here.</span></div>;
  return <div className="table-wrap"><table><thead><tr><th>APPLICANT</th><th>TYPE</th><th>RISK</th><th>STATUS</th><th>SUBMITTED</th><th></th></tr></thead><tbody>
    {applications.map(a=><tr key={a.id} onClick={()=>onSelect?.(a.id)} className="click-row"><td><div className="applicant-cell"><span className="avatar">{(a.applicant_name||"A").slice(0,1).toUpperCase()}</span><div><b>{a.applicant_name}</b><small>{a.email}</small></div></div></td><td>{titleCase(a.application_type||"—")}</td><td><span className={`risk-pill ${riskClass(a.risk_level)}`}>{titleCase(a.risk_level||"unknown")}</span></td><td><span className={`status-pill ${statusClass(a.status)}`}>{titleCase(a.status||"pending")}</span></td><td>{fmtDate(a.created_at)}</td><td><button className="icon-btn" title="View details" onClick={e=>{e.stopPropagation();onSelect?.(a.id);}}><Eye size={16}/></button></td></tr>)}
  </tbody></table></div>;
}

function Applications({ applications, onSelect }) {
  const [query,setQuery]=useState(""); const [status,setStatus]=useState("all");
  const filtered=useMemo(()=>applications.filter(a=>{
    const q=query.toLowerCase();
    const matches=[a.applicant_name,a.email,a.registration_number,String(a.id)].some(v=>String(v||"").toLowerCase().includes(q));
    return matches && (status==="all" || (a.status||"pending").toLowerCase()===status);
  }),[applications,query,status]);
  return <div className="page-content"><div className="page-heading"><div><span className="eyebrow muted">CASE MANAGEMENT</span><h1>Applications</h1><p>Search, inspect and review submitted KYC/KYB cases.</p></div><div className="count-chip">{applications.length} total cases</div></div>
    <section className="panel"><div className="toolbar"><div className="search-box"><Search size={17}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search name, email, registration no. or ID"/></div><div className="select-wrap"><Filter size={15}/><select value={status} onChange={e=>setStatus(e.target.value)}><option value="all">All statuses</option><option value="submitted">Submitted</option><option value="approved">Approved</option><option value="rejected">Rejected</option><option value="needs_information">Needs information</option></select><ChevronDown size={14}/></div></div>
      <ApplicationTable applications={filtered} onSelect={onSelect}/><div className="table-footer">Showing <b>{filtered.length}</b> of <b>{applications.length}</b> applications</div>
    </section>
  </div>;
}

function VerificationResults({ result }) {
  if (!result) return null;
  const entries = Object.entries(result).filter(([key])=>!["raw_text","extracted_text","document_text"].includes(key.toLowerCase()));
  const statusText = result.verification_status || result.status || result.overall_status || "Verification response received";
  const isMismatch = /mismatch|review|required|fail/i.test(String(statusText));
  const renderValue = (value) => {
    if (value === null || value === undefined || value === "") return "—";
    if (typeof value === "boolean") return value ? "Yes" : "No";
    if (typeof value === "object") return JSON.stringify(value, null, 2);
    return String(value);
  };
  return <section className="detail-section">
    <h4><ShieldCheck size={16}/> OCR document verification</h4>
    <div className={`verification-banner ${isMismatch ? "verification-warning" : "verification-success"}`}>
      {isMismatch ? <AlertTriangle size={18}/> : <CheckCircle2 size={18}/>}
      <div><b>{titleCase(String(statusText))}</b><p>Result returned by the backend document verification service.</p></div>
    </div>
    <div className="verification-fields">{entries.map(([key,value])=>{
      const bad = /mismatch|missing|review_required/i.test(key) || (typeof value==="string" && /mismatch|missing|review_required/i.test(value));
      const good = /match/i.test(key) && !bad;
      return <div className="verification-field" key={key}><div><span>{titleCase(key)}</span>{good&&<span className="verification-tag verification-good">Match</span>}{bad&&<span className="verification-tag verification-bad">Review</span>}</div><pre>{renderValue(value)}</pre></div>;
    })}</div>
  </section>;
}

function AuditDetails({ details }) {
  if (!details) return <p>—</p>;
  try {
    const parsed = JSON.parse(details);
    if (parsed && typeof parsed === "object") return <div className="audit-json">{Object.entries(parsed).map(([key,value])=><div key={key}><b>{titleCase(key)}:</b> {typeof value==="object" ? JSON.stringify(value) : String(value ?? "—")}</div>)}</div>;
  } catch { /* Plain-text audit details */ }
  return <p>{details}</p>;
}

function DetailDrawer({ id, onClose, onRefresh }) {
  const [app,setApp]=useState(null); const [audit,setAudit]=useState([]); const [loading,setLoading]=useState(true);
  const [note,setNote]=useState(""); const [busy,setBusy]=useState(false); const [message,setMessage]=useState(""); const [file,setFile]=useState(null);
  const [verification,setVerification]=useState(null);

  async function load() {
    setLoading(true); setMessage("");
    try { const data=await getApplication(id);setApp(data);setNote(data.reviewer_note||""); }
    catch(e) { setMessage(getError(e)); }
    try { const logs=await getAuditLog(id);setAudit(Array.isArray(logs)?logs:(logs.items||[])); }
    catch(e) { setAudit([]); console.error("Could not load audit history:",getError(e)); }
    setLoading(false);
  }
  useEffect(()=>{load();},[id]);

  async function decide(decision) {
    const cleanNote = note.trim();

    if (cleanNote.length < 3) {
      setMessage("Please enter a reviewer note with at least 3 characters.");
      return;
    }

    if (cleanNote.length > 1000) {
      setMessage("Reviewer note cannot exceed 1000 characters.");
      return;
    }

    setBusy(true);
    setMessage("");

    try {
      await reviewApplication(id, decision, cleanNote);
      setMessage(`Application ${titleCase(decision).toLowerCase()} successfully.`);
      await load();
      onRefresh();
    } catch (e) {
      setMessage(getError(e));
    } finally {
      setBusy(false);
    }
  }

  async function openDocument(documentId, download = false, filename = "document") {
    try {
      const url = await getAdminDocumentUrl(id, documentId);
      if (download) {
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        link.click();
      } else {
        window.open(url, "_blank", "noopener,noreferrer");
      }
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (e) {
      setMessage(getError(e));
    }
  }

  async function upload(e) {
    e.preventDefault(); if(!file)return;
    setBusy(true);setMessage("");setVerification(null);
    try {
      const response=await uploadDocument(id,file);
      setVerification(response.verification || null);
      setMessage("Document uploaded and processed.");
      setFile(null); await load(); onRefresh();
    } catch(e) { setMessage(getError(e)); }
    finally { setBusy(false); }
  }

  return <div className="drawer-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)onClose();}}><aside className="detail-drawer">
    <div className="drawer-head"><div><span className="eyebrow muted">APPLICATION #{id}</span><h2>Case details</h2></div><button className="icon-btn" onClick={onClose}><X size={19}/></button></div>
    {loading?<div className="loading-state"><RefreshCw className="spin"/> Loading case…</div>:!app?<div className="alert alert-error">{message||"Application not found"}</div>:<>
      {message&&<div className="alert">{message}</div>}
      <div className="detail-title"><span className="avatar avatar-large">{(app.applicant_name||"A").slice(0,1)}</span><div><h3>{app.applicant_name}</h3><span>{app.email}</span></div><span className={`status-pill ${statusClass(app.status)}`}>{titleCase(app.status)}</span></div>
      <div className="detail-metrics"><div><span>Risk score</span><b>{app.risk_score ?? "—"}/100</b></div><div><span>Risk level</span><b className={riskClass(app.risk_level)}>{titleCase(app.risk_level||"Unknown")}</b></div></div>
      <section className="detail-section"><h4><Building2 size={16}/> Applicant information</h4><div className="detail-fields">{[["Application type",titleCase(app.application_type)],["Country",app.country],["Registration number",app.registration_number||"Not provided"],["Description",app.description||"—"],["Submitted",fmtDate(app.created_at)]].map(([k,v])=><div className="detail-field" key={k}><span>{k}</span><b>{v}</b></div>)}</div></section>
      <section className="detail-section"><h4><FileCheck2 size={16}/> Documents ({app.documents?.length||0})</h4>
        {app.documents?.length ? app.documents.map(d=><div className="document-row" key={d.id}><span className="doc-icon"><FileText size={18}/></span><div style={{flex:1}}><b>{d.original_filename}</b><small>{d.content_type||"Document"} · {Math.round((d.file_size||0)/1024)} KB</small></div><button className="btn btn-secondary" type="button" onClick={()=>openDocument(d.id)}><Eye size={15}/> View</button><button className="btn btn-secondary" type="button" onClick={()=>openDocument(d.id,true,d.original_filename)}>Download</button><CheckCircle2 size={17} className="green-icon"/></div>) : <p className="muted small">No documents uploaded yet.</p>}
        <form className="upload-form" onSubmit={upload}><label className="upload-drop"><UploadCloud size={20}/><b>{file?file.name:"Upload a verification document"}</b><span>PDF, PNG or JPG · maximum 5 MB</span><input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={e=>setFile(e.target.files?.[0]||null)}/></label><button className="btn btn-secondary full" disabled={!file||busy}>{busy?"Processing…":"Upload document"}</button></form>
      </section>
      {verification&&<VerificationResults result={verification}/>}
      {app.documents?.filter(d=>d.verification_result).map(d=>{
        let saved=null; try { saved=JSON.parse(d.verification_result); } catch {}
        return saved ? <VerificationResults key={`verification-${d.id}`} result={saved}/> : null;
      })}
      {app.risk_reasons&&<section className="detail-section"><h4><AlertTriangle size={16}/> Risk assessment</h4><div className="risk-reason">{app.risk_reasons}</div></section>}
      <section className="detail-section"><h4><ClipboardCheck size={16}/> Administrator review</h4><label className="field-label">Reviewer note<textarea value={note} onChange={e=>setNote(e.target.value)} placeholder="Add your review notes…" rows="3"/></label><div className="decision-actions"><button className="btn btn-success" disabled={busy} onClick={()=>decide("approved")}><Check size={16}/> Approve</button><button className="btn btn-danger" disabled={busy} onClick={()=>decide("rejected")}><X size={16}/> Reject</button></div><button className="btn btn-secondary full needs-btn" disabled={busy} onClick={()=>decide("needs_information")}>Request more information</button></section>
      <section className="detail-section"><h4><Activity size={16}/> Audit trail</h4>{audit.length?audit.map((log,i)=><div className="audit-row" key={log.id||i}><span className="audit-dot"/><div><b>{titleCase(log.action||"Activity")}</b><AuditDetails details={log.details}/><small>{fmtDate(log.created_at)}</small></div></div>):<p className="muted small">No audit entries found for this application.</p>}</section>
    </>}
  </aside></div>;
}

function App() {
  const [authenticated,setAuthenticated]=useState(hasToken());
  const [admin,setAdmin]=useState(()=>{try{return JSON.parse(localStorage.getItem("kyc_user")||"null")}catch{return null}});
  const [page,setPage]=useState("Overview");
  const [applications,setApplications]=useState([]);
  const [selected,setSelected]=useState(null);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [mobileOpen,setMobileOpen]=useState(false);

  async function refresh() {
    setLoading(true);setError("");
    try { setApplications(await getApplications()); }
    catch(e) { setError(getError(e));if(e.response?.status===401){clearToken();setAuthenticated(false);} }
    finally { setLoading(false); }
  }
  
useEffect(() => {
  if (authenticated && admin?.role !== "applicant") {
    refresh();
  }
}, [authenticated, admin?.role]);
  function logout(){clearToken();setAuthenticated(false);setAdmin(null);setApplications([]);setSelected(null);}
  if(!authenticated)return <Login onLogin={a=>{setAdmin(a);setAuthenticated(true);}}/>;
  if(admin?.role === "applicant") return <ApplicantPortal user={admin} onLogout={logout}/>;

  return <div className="app-shell">
    <Sidebar page={page} setPage={setPage} onLogout={logout} mobileOpen={mobileOpen} closeMobile={()=>setMobileOpen(false)}/>
    <main className="main-area">
      <header className="topbar"><button className="mobile-menu icon-btn" onClick={()=>setMobileOpen(true)}><Menu/></button><div className="breadcrumb">Workspace <span>/</span> <b>{page}</b></div><div className="top-actions"><button className="icon-btn notification"><Bell size={18}/><i/></button><div className="admin-chip"><span className="admin-avatar">A</span><div><b>{admin?.email||"Administrator"}</b><small>Administrator</small></div><ChevronDown size={15}/></div></div></header>
      {error&&<div className="global-error"><AlertTriangle size={17}/>{error}<button onClick={refresh}>Retry</button></div>}
      {loading&&<div className="loading-line"/>}
      {page==="Overview"?<Dashboard applications={applications} onOpen={setPage}/>:page==="Applications"?<Applications applications={applications} onSelect={setSelected}/>:<div className="page-content"><div className="page-heading"><div><span className="eyebrow muted">SYSTEM ACTIVITY</span><h1>Audit log</h1><p>Review actions are recorded against individual applications.</p></div></div><div className="panel audit-placeholder"><ClipboardCheck size={30}/><h3>Audit history is application-specific</h3><p>Open an application from the Applications page to inspect its recorded audit events.</p><button className="btn btn-primary" onClick={()=>setPage("Applications")}>View applications</button></div></div>}
    </main>
    {selected&&<DetailDrawer id={selected} onClose={()=>setSelected(null)} onRefresh={refresh}/>}
  </div>;
}

export default App;
