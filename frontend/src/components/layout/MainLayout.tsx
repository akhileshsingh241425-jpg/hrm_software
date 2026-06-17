import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom'; import { useAuth } from '../../contexts/AuthContext'
import { LayoutDashboard,Users,Briefcase,Building2,CalendarCheck,Clock,Banknote,UserPlus,Star,Receipt,LogOut,Menu,Bell,ArrowLeftRight,Brain,MessageCircle, X, UserCircle } from 'lucide-react'; import { useState } from 'react'; import { aiApi } from '../../services/api'
const adminNav=[{to:'/dashboard',label:'Dashboard',icon:LayoutDashboard},{to:'/ai',label:'AI Insights',icon:Brain},{to:'/employees',label:'Employees',icon:Users},{to:'/departments',label:'Departments',icon:Building2},{to:'/leave',label:'Leave',icon:CalendarCheck},{to:'/attendance',label:'Attendance',icon:Clock},{to:'/payroll',label:'Payroll',icon:Banknote},{to:'/recruitment',label:'Recruitment',icon:UserPlus},{to:'/performance',label:'Performance',icon:Star},{to:'/expenses',label:'Expenses',icon:Receipt},{to:'/exit',label:'Exit Mgmt',icon:ArrowLeftRight},{to:'/reports',label:'Reports',icon:Bell}]
const employeeNav=[{to:'/me',label:'My Dashboard',icon:UserCircle}]
export default function MainLayout(){const{user,logout}=useAuth();const loc=useLocation();const nav2=useNavigate();const[open,setOpen]=useState(false)
const nav=user?.role==='employee'?employeeNav:adminNav
return(<div className="flex h-screen overflow-hidden bg-gray-50">
  <aside className={`${open?'translate-x-0':'-translate-x-full'} lg:translate-x-0 fixed lg:static inset-y-0 left-0 z-50 w-60 bg-indigo-950 text-white transition-transform duration-200`}>
    <div className="flex items-center gap-3 px-4 py-4 border-b border-white/10"><div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center font-bold text-sm">HR</div><div><div className="font-bold text-sm">HRM Software</div><div className="text-[10px] text-indigo-300">{user?.role==='employee'?'Employee Self-Service':'Complete HR Solution'}</div></div></div>
    <nav className="p-2 space-y-0.5">{nav.map(n=>{const a=loc.pathname===n.to||(n.to!=='/dashboard'&&loc.pathname.startsWith(n.to));return(<Link key={n.to} to={n.to} onClick={()=>setOpen(false)} className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${a?'bg-indigo-600 text-white shadow-md':'text-indigo-200 hover:bg-white/10 hover:text-white'}`}><n.icon className="w-4 h-4"/>{n.label}</Link>)})}</nav>
    <div className="absolute bottom-0 left-0 right-0 p-2 border-t border-white/10"><button onClick={()=>{logout();nav2('/login')}} className="flex items-center gap-3 px-3 py-2 w-full rounded-lg text-sm text-indigo-200 hover:bg-white/10 hover:text-white"><LogOut className="w-4 h-4"/>Logout</button></div>
  </aside>
  {open&&<div className="fixed inset-0 bg-black/40 z-40 lg:hidden" onClick={()=>setOpen(false)}/>}
  <div className="flex-1 flex flex-col overflow-hidden">
    <header className="bg-white border-b px-4 lg:px-6 py-3 flex items-center justify-between shrink-0">
      <button className="lg:hidden" onClick={()=>setOpen(true)}><Menu className="w-5 h-5 text-gray-600"/></button>
      <h1 className="text-lg font-bold text-gray-900">{nav.find(n=>loc.pathname.startsWith(n.to))?.label||(user?.role==='employee'?'My Dashboard':'HRM')}</h1>
      <div className="flex items-center gap-3"><div className="hidden sm:block text-right"><div className="text-sm font-medium text-gray-700 leading-tight">{user?.employee_name||user?.email}</div><div className="text-[11px] text-gray-400 capitalize">{user?.role}</div></div><div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center text-white font-semibold text-xs">{(user?.employee_name||user?.email||'U').charAt(0).toUpperCase()}</div></div>
    </header>
    <main className="flex-1 overflow-y-auto p-4 lg:p-6"><Outlet/></main>
  </div>
  <FloatingChat />
</div>)}

function FloatingChat(){const[open,setOpen]=useState(false);const[q,setQ]=useState('');const[msgs,setMsgs]=useState<{role:string;text:string}[]>([])
const ask=async()=>{if(!q.trim())return;const userQ=q;setQ('');setMsgs(p=>[...p,{role:'user',text:userQ},{role:'ai',text:'...'}])
try{const r=await aiApi.chatbot(userQ);setMsgs(p=>p.map((m,i)=>m.text==='...'?{...m,text:r.data.data.answer}:m))}catch{setMsgs(p=>p.map((m,i)=>m.text==='...'?{...m,text:'Sorry, try again.'}:m))}}
return(<><button onClick={()=>setOpen(!open)} className="fixed bottom-5 right-5 z-50 w-12 h-12 bg-indigo-600 text-white rounded-full shadow-lg hover:bg-indigo-700 flex items-center justify-center transition-all">{open?<X className="w-5 h-5"/>:<MessageCircle className="w-5 h-5"/>}</button>
{open&&<div className="fixed bottom-20 right-5 z-50 w-80 bg-white rounded-xl shadow-xl border overflow-hidden">
  <div className="bg-indigo-600 text-white px-4 py-3 flex items-center gap-2"><Brain className="w-4 h-4"/><span className="font-medium text-sm">AI Assistant</span></div>
  <div className="h-64 overflow-y-auto p-3 space-y-2">{msgs.length===0&&<p className="text-gray-400 text-xs text-center pt-20">Ask me anything about HR policies</p>}
  {msgs.map((m,i)=><div key={i} className={`text-sm p-2 rounded-lg max-w-[85%] ${m.role==='user'?'bg-indigo-50 ml-auto text-gray-800':'bg-gray-50 text-gray-700'}`}>{m.text}</div>)}</div>
  <div className="p-3 border-t flex gap-2"><input value={q} onChange={e=>setQ(e.target.value)} onKeyDown={e=>e.key==='Enter'&&ask()} placeholder="Type your question..." className="flex-1 border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"/><button onClick={ask} className="bg-indigo-600 text-white px-3 py-2 rounded-lg text-sm">Send</button></div>
</div>}</>)}
