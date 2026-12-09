import React,{useEffect,useState}from'react';import{Routes,Route,Link,Navigate,useNavigate,useParams}from'react-router-dom';import{ShieldCheck,Search,LayoutDashboard,History,Lightbulb,User,LogOut,ArrowRight,AlertTriangle,Briefcase,Trash2,Menu}from'lucide-react';import api from'./api';
const good={job_title:'Junior Data Analyst',company_name:'Northstar Analytics',job_description:'We are hiring a junior data analyst. Applicants should have basic SQL and Excel knowledge. Shortlisted candidates will complete two interview rounds. Apply through the careers page on our company website.',salary_details:'Salary discussed during interview',job_location:'Hyderabad',application_requirements:'Resume and interview'};
const bad={job_title:'Work From Home — Immediate Selection',company_name:'Global Career Desk',job_description:'Guaranteed job selection with no interview. Pay a refundable registration fee today to reserve your position. Send your bank account details and OTP for salary processing.',salary_details:'Very high income',job_location:'Remote',application_requirements:'Send bank details and OTP'};
function useSession(){const[user,setUser]=useState(null),[ready,setReady]=useState(false);useEffect(()=>{if(localStorage.getItem('jobshield_token'))api.get('/auth/me').then(r=>setUser(r.data)).catch(()=>localStorage.removeItem('jobshield_token')).finally(()=>setReady(true));else setReady(true)},[]);return{user,setUser,ready}}
function Header(){return <header><Link className="logo" to="/"><ShieldCheck/> JobShield <b>AI</b></Link><nav><a href="/#how">How it works</a><a href="/#tips">Safety tips</a><Link to="/login">Log in</Link><Link className="button" to="/register">Get started</Link></nav></header>}
function Landing(){return <><Header/><section className="hero"><div><small>SMARTER JOB SEARCH · SAFER CAREER</small><h1>Don't fall for fake jobs. <em>Verify before you apply.</em></h1><p>AI-powered job screening that helps students, fresh graduates and job seekers identify suspicious recruitment advertisements and make safer career decisions.</p><Link className="button" to="/register">Analyze a job <ArrowRight size={17}/></Link> <a className="button light" href="#how">How it works</a></div><div className="hero-card"><ShieldCheck size={65}/><h2>JobShield AI</h2><p>Screen suspicious job posts before you apply.</p><b>✓ Safer decisions start here</b></div></section><section className="section" id="how"><small>THREE SIMPLE STEPS</small><h2>How JobShield works</h2><div className="cards"><article><b>01</b><h3>Paste a job advertisement</h3><p>Add the job title, company and description.</p></article><article><b>02</b><h3>AI analyzes the description</h3><p>NLP model reviews text and warning signals.</p></article><article><b>03</b><h3>Review the result</h3><p>See a screening result and safety advice.</p></article></div></section><section className="section" id="tips"><small>BUILT FOR JOB SEEKERS</small><h2>More confidence. Fewer surprises.</h2><div className="cards"><article><ShieldCheck/><h3>AI-powered detection</h3><p>Machine-learning text classification.</p></article><article><Search/><h3>Suspicious indicators</h3><p>Highlights common recruitment scam tactics.</p></article><article><Briefcase/><h3>Safer decisions</h3><p>Practical advice to verify employers.</p></article></div></section><footer>JobShield AI · Screening results are not guarantees of legitimacy.</footer></>}
function Auth({mode,onLogin}){const nav=useNavigate(),[f,S]=useState({full_name:'',email:'',password:'',confirm:''}),[err,E]=useState(''),[busy,B]=useState(false);const change=e=>S({...f,[e.target.name]:e.target.value});async function submit(e){e.preventDefault();E('');if(mode==='register'&&f.password!==f.confirm)return E('Passwords do not match.');B(true);try{if(mode==='register'){await api.post('/auth/register',{full_name:f.full_name,email:f.email,password:f.password});nav('/login')}else{const r=await api.post('/auth/login',{email:f.email,password:f.password});localStorage.setItem('jobshield_token',r.data.access_token);onLogin(r.data.user);nav('/app')}}catch(x){E(x.response?.data?.detail||'Request failed. Is the backend running?')}finally{B(false)}}return <div className="auth"><Link className="logo" to="/">🛡 JobShield <b>AI</b></Link><form className="authbox" onSubmit={submit}><h1>{mode==='register'?'Create your account':'Welcome back'}</h1><p>{mode==='register'?'Start checking job posts more carefully.':'Log in to your workspace.'}</p>{mode==='register'&&<label>Full name<input name="full_name" value={f.full_name} onChange={change} required minLength="2"/></label>}<label>Email address<input type="email" name="email" value={f.email} onChange={change} required/></label><label>Password<input type="password" name="password" value={f.password} onChange={change} required minLength="8"/></label>{mode==='register'&&<label>Confirm password<input type="password" name="confirm" value={f.confirm} onChange={change} required/></label>}{err&&<p className="error">{err}</p>}<button className="button" disabled={busy}>{busy?'Please wait…':mode==='register'?'Create account':'Log in'}</button><p className="switch">{mode==='register'?'Already registered?':'New here?'} <Link to={mode==='register'?'/login':'/register'}>{mode==='register'?'Log in':'Create account'}</Link></p><small>Passwords are hashed by the backend.</small></form></div>}
function Guard({user,ready,children}){return !ready?<p className="loading">Loading…</p>:user?children:<Navigate to="/login"/>}
function Layout({user,setUser,children}){const nav=useNavigate(),[open,O]=useState(false);async function logout(){try{await api.post('/auth/logout')}catch{}localStorage.removeItem('jobshield_token');setUser(null);nav('/')}const links=[['Overview','/app',LayoutDashboard],['Analyze Job','/app/analyze',Search],['Analysis History','/app/history',History],['Safety Tips','/app/tips',Lightbulb],['My Profile','/app/profile',User]];return <div className="layout"><aside className={open?'sidebar show':'sidebar'}><Link className="logo inverse" to="/">🛡 JobShield <b>AI</b></Link>{links.map(([n,p,I])=><Link className="side" to={p} key={p} onClick={()=>O(false)}><I size={17}/>{n}</Link>)}<button className="side" onClick={logout}><LogOut size={17}/>Log out</button></aside><main className="main"><div className="bar"><button className="hamb" onClick={()=>O(!open)}><Menu/></button><span>Workspace / Job safety center</span><b>{user.full_name}</b></div><div className="inside">{children}</div></main></div>}
function Head({tag,title,sub}){return <div className="head"><small>{tag}</small><h1>{title}</h1><p>{sub}</p></div>}
function Dashboard(){const[d,D]=useState(null);useEffect(()=>{api.get('/dashboard').then(r=>D(r.data))},[]);return <><Head tag="YOUR OVERVIEW" title="Dashboard" sub="A snapshot of your recent job screening activity."/><Link className="button" to="/app/analyze">Analyze a job <ArrowRight size={16}/></Link>{d&&<><div className="stats"><article><span>Total analyzed</span><strong>{d.total}</strong></article><article><span>Potentially fraudulent</span><strong className="red">{d.fraudulent}</strong></article><article><span>Likely genuine</span><strong className="green">{d.genuine}</strong></article></div><div className="panel"><h2>Recent activity</h2>{d.recent.length?d.recent.map(x=><HistoryItem key={x.id} x={x}/>):<p>No analyses yet. Try the Analyze Job page.</p>}</div></>}</>}
function HistoryItem({x,del}){return <div className="historyitem"><div><b>{x.job_title||'Untitled job'} · {x.company_name||'Company not provided'}</b><small>{new Date(x.created_at).toLocaleString()}</small></div><span className={x.prediction==='Likely Genuine'?'green':'red'}>{x.prediction}</span><span>{Math.round((x.risk_score||x.fraud_probability)*100)}% risk</span><Link to={`/app/history/${x.id}`}>View</Link>{del&&<button onClick={()=>del(x.id)}><Trash2 size={15}/></button>}</div>}

function Analyze() {
  const [f, F] = useState({
    job_title: '',
    company_name: '',
    job_description: '',
    salary_details: '',
    job_location: '',
    application_requirements: '',
    company_website: ''
  });

  const [r, R] = useState(null);
  const [err, E] = useState('');
  const [busy, B] = useState(false);

  const change = e =>
    F({ ...f, [e.target.name]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    B(true);
    E('');
    R(null);

    try {
      R((await api.post('/analyze', f)).data);
    } catch (x) {
      E(
        x.response?.data?.detail ||
        x.response?.data?.message ||
        'Analysis failed. Please try again.'
      );
    } finally {
      B(false);
    }
  }

  return (
    <>
      <Head
        tag="AI SCREENING"
        title="Analyze a job"
        sub="Paste recruitment details and review AI screening results."
      />

      <div className="panel">
        <div className="actions">
          <button
            className="light button"
            type="button"
            onClick={() => {
              F(good);
              R(null);
              E('');
            }}
          >
            Load genuine example
          </button>

          <button
            className="light button"
            type="button"
            onClick={() => {
              F(bad);
              R(null);
              E('');
            }}
          >
            Load suspicious example
          </button>

          <button
            type="button"
            onClick={() => {
              F({
                job_title: '',
                company_name: '',
                job_description: '',
                salary_details: '',
                job_location: '',
                application_requirements: '',
                company_website: ''
              });
              R(null);
              E('');
            }}
          >
            Clear
          </button>
        </div>

        <form onSubmit={submit} className="jobform">
          {[
            ['Job title', 'job_title'],
            ['Company name', 'company_name'],
            ['Salary details', 'salary_details'],
            ['Job location', 'job_location'],
            ['Company website (optional)', 'company_website']
          ].map(([label, n]) => (
            <label key={n}>
              {label}
              <input
                name={n}
                value={f[n]}
                onChange={change}
              />
            </label>
          ))}

          <label className="wide">
            Job description *
            <textarea
              name="job_description"
              rows="7"
              minLength="20"
              maxLength="10000"
              required
              value={f.job_description}
              onChange={change}
              placeholder="Paste the full job advertisement..."
            />
          </label>

          <label className="wide">
            Application requirements
            <input
              name="application_requirements"
              value={f.application_requirements}
              onChange={change}
            />
          </label>

          <button className="button wide" disabled={busy}>
            {busy ? 'Analyzing...' : 'Analyze advertisement'}
          </button>
        </form>

        {err && <p className="error">{err}</p>}
      </div>

      {r && (
        <div className="panel result">
          <small>AI SCREENING RESULT</small>

          <h2>{r.prediction}</h2>

          <div className="stats">
            <article>
              <span>Risk score</span>
              <strong className="red">
                {Math.round(r.risk_score * 100)}%
              </strong>
            </article>

            <article>
              <span>Risk level</span>
              <strong>{r.risk_level}</strong>
            </article>

            <article>
              <span>Model confidence</span>
              <strong>{r.confidence}%</strong>
            </article>
          </div>

          <h3>Risk score indicator</h3>
          <div className="meter">
            <span
              style={{
                width: `${r.risk_score * 100}%`
              }}
            />
          </div>

          <h3>Prediction probabilities</h3>
          <p>
            Fraud probability: {(r.fraud_probability * 100).toFixed(1)}%
          </p>
          <p>
            Genuine probability: {(r.genuine_probability * 100).toFixed(1)}%
          </p>

          <h3>AI Explanation</h3>
          <p>{r.explanation}</p>

          <h3>Suspicious indicators</h3>

          {r.indicators?.length ? (
            r.indicators.map(t => (
              <p key={t} className="red">
                ⚠ {t}
              </p>
            ))
          ) : (
            <p>No common suspicious patterns detected.</p>
          )}

          <h3>Safety recommendations</h3>

          <ul>
            {r.recommendations?.map(t => (
              <li key={t}>{t}</li>
            ))}
          </ul>

          <p>
            <small>Model source: {r.model_source}</small>
          </p>

          <div className="notice">
            {r.disclaimer}
          </div>
        </div>
      )}
    </>
  );
}
function HistoryPage(){const[a,A]=useState([]),[q,Q]=useState(''),[filter,T]=useState('');const load=()=>api.get('/history',{params:{search:q,filter}}).then(r=>A(r.data));useEffect(()=>{load()},[q,filter]);async function del(id){if(confirm('Delete this analysis?')){await api.delete(`/history/${id}`);load()}}return <><Head tag="YOUR ACTIVITY" title="Analysis history" sub="Search and manage previous screenings."/><div className="panel"><div className="actions"><input placeholder="Search job or company" value={q} onChange={e=>Q(e.target.value)}/><select value={filter} onChange={e=>T(e.target.value)}><option value="">All results</option><option>Likely Genuine</option><option>Potentially Fraudulent</option></select></div>{a.length?a.map(x=><HistoryItem key={x.id} x={x} del={del}/>):<p>No matching analyses.</p>}</div></>}
function Detail(){const{id}=useParams(),[a,A]=useState(null);useEffect(()=>{api.get(`/history/${id}`).then(r=>A(r.data)).catch(()=>A(false))},[id]);if(a===null)return <p>Loading…</p>;if(!a)return <p>Analysis not found.</p>;return <div className="panel"><Head tag="SAVED RESULT" title={a.job_title||'Job analysis'} sub={a.company_name}/><h2>{a.prediction}</h2><p>Fraud probability: {(a.fraud_probability*100).toFixed(1)}%</p><h3>Indicators</h3>{a.indicators.map(x=><p key={x}>{x}</p>)}<h3>Original description</h3><p>{a.description}</p><Link to="/app/history">Back to history</Link></div>}
function Tips(){return <><Head tag="STAY INFORMED" title="Recruitment safety tips" sub="Simple habits can help you avoid recruitment scams."/><div className="panel">{['Never pay money to secure a job.','Verify the company using its official website.','Check that recruiter email domains match the employer.','Research the company before applying.','Be cautious of unrealistic salary offers.','Never share bank details, passwords or OTPs.','Verify offer letters independently.'].map((t,i)=><p key={t}>🛡 <b>{i+1}.</b> {t}</p>)}</div></>}
function Profile({user,setUser}){const[n,N]=useState(user.full_name),[old,O]=useState(''),[pass,P]=useState(''),[msg,M]=useState('');async function name(e){e.preventDefault();const r=await api.put('/profile',{full_name:n});setUser(r.data);M('Name updated.')}async function password(e){e.preventDefault();try{await api.put('/profile/password',{current_password:old,new_password:pass});M('Password updated.');O('');P('')}catch(x){M(x.response?.data?.detail||'Could not update password.')}}return <><Head tag="ACCOUNT" title="My profile" sub="Manage your account information."/><div className="panel"><p>Email: {user.email}</p><form onSubmit={name}><label>Full name<input value={n} onChange={e=>N(e.target.value)} required minLength="2"/></label><button className="button">Save name</button></form><hr/><form onSubmit={password}><label>Current password<input type="password" value={old} onChange={e=>O(e.target.value)} required/></label><label>New password<input type="password" value={pass} onChange={e=>P(e.target.value)} required minLength="8"/></label><button className="button">Change password</button></form>{msg&&<p>{msg}</p>}</div></>}
export default function App(){const{user,setUser,ready}=useSession();return <Routes><Route path="/" element={<Landing/>}/><Route path="/login" element={<Auth mode="login" onLogin={setUser}/>}/><Route path="/register" element={<Auth mode="register" onLogin={setUser}/>}/><Route path="/app/*" element={<Guard user={user} ready={ready}><Layout user={user} setUser={setUser}><Routes><Route index element={<Dashboard/>}/><Route path="analyze" element={<Analyze/>}/><Route path="history" element={<HistoryPage/>}/><Route path="history/:id" element={<Detail/>}/><Route path="tips" element={<Tips/>}/><Route path="profile" element={<Profile user={user} setUser={setUser}/>}/></Routes></Layout></Guard>}/><Route path="*" element={<Navigate to="/"/>}/></Routes>}
