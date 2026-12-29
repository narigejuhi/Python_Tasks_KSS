const {useState,useEffect} = React;
const {motion,AnimatePresence,MotionConfig} = window.Motion || {};
const PAGES = [
  {name:"Dashboard",icon:"▦",group:"OVERVIEW"},
  {name:"All books",icon:"▤",group:"COLLECTION"},
  {name:"Available",icon:"✓",group:"COLLECTION"},
  {name:"Issued",icon:"⇢",group:"COLLECTION"},
  {name:"History",icon:"◷",group:"MANAGE"},
  {name:"Deleted",icon:"⌫",group:"MANAGE"}
];
async function api(path,method="GET",data){
  const res=await fetch(path,{method,credentials:"same-origin",headers:{"Content-Type":"application/json"},body:data?JSON.stringify(data):undefined});
  const json=await res.json().catch(()=>({}));
  if(!res.ok) throw new Error(json.error||"Something went wrong. Please check the server terminal.");
  return json;
}
const dateFmt=d=>d?new Date(d).toLocaleDateString("en-IN",{day:"2-digit",month:"short",year:"numeric"}):"—";
const MotionDiv=motion?.div||"div";
function Brand(){return <div className="brand"><div className="brand-mark">G</div><div><div className="brand-name">Granthalaya</div><div className="brand-sub">The library desk</div></div></div>;}
function Landing({start}){
 const titles=["Ramayanam","Python","Panchatantra","Physics","Gitanjali","Algorithms","History","Poetry"];
 return <div className="landing">
  <nav className="landing-nav"><Brand/><button className="btn btn-light" onClick={start}>Librarian login&nbsp; ↗</button></nav>
  <section className="landing-content">
   <div className="landing-copy">
    <div className="eyebrow">A world of stories, beautifully organised</div>
    <h1>Where every book finds <span>its place.</span></h1>
    <p>A thoughtful home for your library. Discover your collection, care for every borrower, and keep the whole reading room in harmony.</p>
    <div className="landing-actions"><button className="btn btn-primary" onClick={start}>Enter the library&nbsp; →</button><span className="muted">Your collection, one beautiful desk.</span></div>
    <div className="landing-note">✦ &nbsp; CATALOGUE &nbsp; · &nbsp; CIRCULATION &nbsp; · &nbsp; HISTORY</div>
   </div>
   <div className="library-visual"><div className="arch"></div><div className="shelf-scene">{titles.map((t,i)=><div key={t} className={`book-spine spine-${["a","b","c","d","e"][i%5]}`} style={{height:150+(i%4)*25}}>{t}</div>)}</div><div className="floating-note note-one"><strong>Every story matters</strong><span className="muted">A little order. A lot of wonder.</span></div><div className="floating-note note-two"><strong>✦ &nbsp;Your library</strong><span className="muted">Ready for its next chapter</span></div></div>
  </section>
 </div>;
}
function Login({done,back}){
 const [error,setError]=useState(""),[busy,setBusy]=useState(false);
 async function submit(e){e.preventDefault();setBusy(true);setError("");try{await api("/auth/login","POST",Object.fromEntries(new FormData(e.target)));done();}catch(err){setError(err.message);}finally{setBusy(false);}}
 return <div className="login-wrap"><section className="login-art"><Brand/><div><div className="eyebrow">Welcome back, librarian</div><h1>Every great library has a great keeper.</h1><p>Step into your library desk and keep your collection flourishing. Your books, borrowers and records are waiting.</p></div><small>GRANTHALAYA · LIBRARY MANAGEMENT</small></section><section className="login-panel"><form className="login-card" onSubmit={submit}><button type="button" className="icon-btn" onClick={back}>←</button><h2>Welcome back</h2><p className="muted">Sign in to manage your library.</p><div className="field"><label>USERNAME</label><input name="username" placeholder="Enter username" autoComplete="username" required autoFocus/></div><div className="field"><label>PASSWORD</label><input name="password" type="password" placeholder="Enter password" autoComplete="current-password" required/></div>{error&&<p className="error-text">{error}</p>}<button className="btn btn-primary" disabled={busy}>{busy?"Signing in…":"Sign in to your desk →"}</button><p className="muted" style={{fontSize:11,marginTop:22}}>Secure librarian access · Granthalaya</p></form></section></div>;
}
function Modal({dialog,close,save}){
 const {type,book={}}=dialog;const issue=type==="issue";
 return <div className="overlay" onMouseDown={e=>{if(e.target===e.currentTarget)close();}}><motion.div className="modal" initial={{opacity:0,y:22,scale:.97}} animate={{opacity:1,y:0,scale:1}} exit={{opacity:0,y:15,scale:.98}} transition={{duration:.2}}>
  <div className="modal-head"><div><div className="eyebrow">{issue?"CIRCULATION":"COLLECTION"}</div><h2>{issue?"Issue this book":type==="edit"?"Edit book details":"Add a new book"}</h2></div><button type="button" className="icon-btn" onClick={close}>×</button></div>
  <form onSubmit={e=>{e.preventDefault();save(Object.fromEntries(new FormData(e.target)));}}>
   {issue?<div className="field"><label>BOOK</label><input value={book.title||""} disabled/></div>:<><div className="field"><label>BOOK TITLE</label><input name="title" defaultValue={book.title||""} placeholder="e.g. The Alchemist" required maxLength="150" autoFocus/></div><div className="field"><label>AUTHOR</label><input name="author" defaultValue={book.author||""} placeholder="Author's full name" required maxLength="150"/></div><div className="field"><label>CATEGORY</label><input name="category" defaultValue={book.category||""} placeholder="e.g. Fiction, Science, History" maxLength="150"/></div></>}
   {issue&&<div className="field"><label>BORROWER NAME</label><input name="borrower" placeholder="Enter borrower's full name" required autoFocus/></div>}
   <div className="modal-actions"><button type="button" className="btn btn-light" onClick={close}>Cancel</button><button className="btn btn-primary">{issue?"Confirm issue":"Save details"}</button></div>
  </form>
 </motion.div></div>;
}
function BookTable({books,page,open,act}){
 const visible=books.filter(b=>page==="Available"?!b.is_issued:page==="Issued"?b.is_issued:true);
 return <div className="table-panel"><div className="table-scroll"><table><thead><tr><th>BOOK DETAILS</th><th>BOOK ID</th><th>CATEGORY</th><th>STATUS</th><th>OPERATIONS</th></tr></thead><tbody>
 {visible.map(b=><tr key={b.id}><td><div className="book-cell"><div className="book-cover">{(b.title||"B").slice(0,1).toUpperCase()}</div><div><div className="book-title">{b.title}</div><div className="book-author">by {b.author}</div></div></div></td><td>#{String(b.id).padStart(4,"0")}</td><td>{b.category||"General"}</td><td>{b.is_deleted?<span className="badge deleted">Deleted</span>:b.is_issued?<span className={`badge ${b.days_overdue?"overdue":"issued"}`}>{b.days_overdue?`Overdue · ₹${b.penalty}`:`Issued · ${b.borrower}`}</span>:<span className="badge">Available</span>}{b.is_issued&&<div className="book-author" style={{marginTop:5}}>Due {dateFmt(b.due_date)}</div>}</td><td><div className="actions">{b.is_deleted?<button className="icon-btn" title="Restore book" onClick={()=>act(`/restore-book/${b.id}`,"POST",null)}>↶</button>:<>{b.is_issued?<button className="icon-btn" title="Return book" onClick={()=>act(`/return-book/${b.id}`,"POST",null)}>↩</button>:<button className="icon-btn" title="Issue book" onClick={()=>open({type:"issue",book:b})}>⇢</button>}<button className="icon-btn" title="Edit book" onClick={()=>open({type:"edit",book:b})}>✎</button><button className="icon-btn danger" title="Delete book" disabled={b.is_issued} onClick={()=>{if(window.confirm(`Move "${b.title}" to Deleted?`))act(`/books/${b.id}`,"DELETE",null);}}>⌫</button></>}</div></td></tr>)}
 </tbody></table>{!visible.length&&<div className="empty"><div className="empty-icon">▤</div><strong>No books found</strong><div>Try another search or add a new book to your collection.</div></div>}</div><div className="table-foot">Showing {visible.length} {visible.length===1?"book":"books"} · Changes are saved to your library database</div></div>;
}
function HistoryTable({rows}){return <div className="table-panel"><div className="table-scroll"><table><thead><tr><th>DATE</th><th>BOOK</th><th>BORROWER</th><th>ACTIVITY</th><th>FINE COLLECTED</th></tr></thead><tbody>{rows.map((h,i)=><tr key={i}><td>{dateFmt(h.date)}</td><td><b className="book-title">{h.title}</b></td><td>{h.borrower||"—"}</td><td><span className={`badge ${h.action==="Issued"?"issued":""}`}>{h.action}</span></td><td>₹{h.penalty||0}</td></tr>)}</tbody></table>{!rows.length&&<div className="empty"><div className="empty-icon">◷</div><strong>No activity yet</strong><div>Issue and return activity will appear here.</div></div>}</div><div className="table-foot">Latest 200 circulation activities</div></div>;}
function Dashboard({stats,go}){
 return <><section className="welcome"><div><div className="eyebrow" style={{color:"#d7bd8b",marginBottom:8}}>YOUR LIBRARY AT A GLANCE</div><h2>A good day to turn a page.</h2><p>Here’s what’s happening in your library today.</p></div><button className="btn" onClick={()=>go("All books")}>Explore collection&nbsp; →</button></section>
 <section className="stats-grid">{[["Total books",stats.total,"▤","Across your collection",""],["Available",stats.available,"✓","Ready to be borrowed",""],["Currently issued",stats.issued,"⇢","With your readers","gold"],["Overdue",stats.overdue,"◷","Needs your attention","red"]].map(([label,value,icon,foot,style])=><div className={`stat-card ${style}`} key={label}><div className="stat-head">{label}<span className="stat-icon">{icon}</span></div><div className="stat-value">{value??"—"}</div><div className="stat-foot">{foot}</div></div>)}</section>
 <section className="content-grid"><div className="panel"><div className="panel-head"><h3>Recent library activity</h3><button className="btn btn-light" onClick={()=>go("History")}>View history →</button></div><div className="panel-body">{(stats.recent||[]).length?stats.recent.map((h,i)=><div className="activity-row" key={i}><div className="activity-icon">{h.action==="Issued"?"⇢":"↩"}</div><div className="activity-info"><strong>{h.title}</strong><small>{h.borrower} · {dateFmt(h.date)}</small></div><span className="activity-action">{h.action}</span></div>):<div className="empty">Your library activity will appear here.</div>}</div></div>
 <div className="panel"><div className="panel-head"><h3>Quick actions</h3><span className="muted">Shortcuts</span></div><div className="panel-body"><div className="quick-card"><h3>Add to your shelves</h3><p>Grow your catalogue with a new title.</p><button className="btn btn-primary" onClick={()=>go("All books")}>Browse books →</button></div><div className="quick-card"><h3>Fine balance</h3><p>Outstanding overdue fines across issued books.</p><strong className="serif" style={{fontSize:27}}>₹{stats.fines||0}</strong></div></div></div></section></>;
}
function Desk({logout}){
 const [page,setPage]=useState("Dashboard"),[books,setBooks]=useState([]),[rows,setRows]=useState([]),[stats,setStats]=useState({}),[q,setQ]=useState(""),[dialog,setDialog]=useState(null),[toast,setToast]=useState(null),[busy,setBusy]=useState(false),[menu,setMenu]=useState(false);
 const notify=(message,error=false)=>{setToast({message,error});setTimeout(()=>setToast(null),4200);};
 async function load(){
  try{if(page==="Dashboard"){const s=await api("/stats");setStats(s);}
   else if(page==="History"){setRows(await api("/history"));}
   else{const list=await api(`/books?deleted=${page==="Deleted"?1:0}&q=${encodeURIComponent(q)}`);setBooks(list);}
  }catch(e){notify(e.message,true);}
 }
 useEffect(()=>{load();},[page,q]);
 async function act(path,method="POST",data=null){try{const r=await api(path,method,data);notify(r.penalty!==undefined?`${r.message} Fine due: ₹${r.penalty}`:r.message||"Saved successfully.");setDialog(null);await load();}catch(e){notify(e.message,true);}}
 function save(data){if(dialog.type==="issue")act(`/issue-book/${dialog.book.id}`,"POST",data);else if(dialog.type==="edit")act(`/books/${dialog.book.id}`,"PUT",data);else act("/books","POST",data);}
 function go(p){setPage(p);setQ("");setBooks([]);setMenu(false);}
 const headerTitle=page==="Dashboard"?"Your library overview":page==="History"?"Circulation history":page==="Deleted"?"Recently deleted":page==="Available"?"Ready to borrow":page==="Issued"?"Books with readers":"Your book collection";
 const isTable=!["Dashboard","History"].includes(page);
 return <div className="workspace">
  <aside className={`sidebar ${menu?"open":""}`}><Brand/><div className="nav-caption">OVERVIEW</div><div className="nav-list">{PAGES.filter(p=>p.group==="OVERVIEW").map(p=><button key={p.name} className={`nav-item ${page===p.name?"active":""}`} onClick={()=>go(p.name)}><span className="nav-icon">{p.icon}</span>{p.name}</button>)}</div><div className="nav-caption">COLLECTION</div><div className="nav-list">{PAGES.filter(p=>p.group==="COLLECTION").map(p=><button key={p.name} className={`nav-item ${page===p.name?"active":""}`} onClick={()=>go(p.name)}><span className="nav-icon">{p.icon}</span>{p.name}</button>)}</div><div className="nav-caption">MANAGE</div><div className="nav-list">{PAGES.filter(p=>p.group==="MANAGE").map(p=><button key={p.name} className={`nav-item ${page===p.name?"active":""}`} onClick={()=>go(p.name)}><span className="nav-icon">{p.icon}</span>{p.name}</button>)}</div><div className="sidebar-bottom"><div className="profile"><div className="avatar">L</div><div><b>Librarian</b><small>Administrator</small></div></div><button className="logout" onClick={logout}>↪ &nbsp;Sign out</button></div></aside>
  <main className="main"><header className="topbar"><div style={{display:"flex",alignItems:"center",gap:12}}><button className="mobile-menu" onClick={()=>setMenu(!menu)}>☰</button><div><div className="page-kicker">GRANTHALAYA / {page.toUpperCase()}</div><h2>{headerTitle}</h2></div></div><div className="top-actions"><span className="date-pill">{new Date().toLocaleDateString("en-IN",{weekday:"short",day:"numeric",month:"short",year:"numeric"})}</span>{isTable&&page!=="Deleted"&&<button className="btn btn-primary" onClick={()=>setDialog({type:"add"})}>＋ Add book</button>}</div></header>
   {page==="Dashboard"?<Dashboard stats={stats} go={p=>{go(p);}}/>:page==="History"?<HistoryTable rows={rows}/>:<><div className="toolbar"><div className="toolbar-left"><div className="searchbox"><span className="search-symbol">⌕</span><input placeholder="Search by title, author or category…" value={q} onChange={e=>setQ(e.target.value)}/></div></div>{page==="Deleted"&&<span className="muted">Restore a book to return it to the catalogue.</span>}</div><BookTable books={books} page={page} open={setDialog} act={act}/></>}
  </main>
  <AnimatePresence>{dialog&&<Modal dialog={dialog} close={()=>setDialog(null)} save={save}/>}</AnimatePresence>
  <AnimatePresence>{toast&&<motion.div className={`toast ${toast.error?"error":""}`} initial={{opacity:0,y:20}} animate={{opacity:1,y:0}} exit={{opacity:0,y:10}}>{toast.message}</motion.div>}</AnimatePresence>
 </div>;
}
function App(){
 const [view,setView]=useState("landing"),[checking,setChecking]=useState(true);
 useEffect(()=>{api("/auth/me").then(()=>setView("desk")).catch(()=>{}).finally(()=>setChecking(false));},[]);
 async function signout(){try{await api("/auth/logout","POST");}finally{setView("landing");}}
 if(checking)return <div className="boot"><span className="loader"></span><p>Opening the library doors…</p></div>;
 return <MotionConfig reducedMotion="user">{view==="landing"?<Landing start={()=>setView("login")}/>:view==="login"?<Login done={()=>setView("desk")} back={()=>setView("landing")}/>:<Desk logout={signout}/>}</MotionConfig>;
}
ReactDOM.createRoot(document.getElementById("root")).render(<App/>);
