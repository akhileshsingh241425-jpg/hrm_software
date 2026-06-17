import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { empApi, aiApi } from '../../services/api'
import {
  ArrowLeft, Edit2, FileText, GraduationCap, Briefcase, Heart, Award, Plus, Brain,
  Shield, TrendingUp, BookOpen, Clock, CalendarCheck, Banknote, Star, Target,
  CheckCircle, Mail, Phone, MapPin
} from 'lucide-react'
import toast from 'react-hot-toast'

const statusBadge = (s: string) =>
  s === 'active' ? 'bg-emerald-50 text-emerald-700'
    : s === 'resigned' || s === 'inactive' ? 'bg-amber-50 text-amber-700'
    : 'bg-red-50 text-red-700'

export default function EmployeeDetail() {
  const { id } = useParams()
  const nav = useNavigate()
  const [p, setP] = useState<any>(null)
  const [l, setL] = useState(true)
  const [t, setT] = useState('overview')

  useEffect(() => {
    if (!id) return
    empApi.profile(id).then(r => setP(r.data.data)).catch(() => { toast.error('Failed to load employee'); nav('/employees') }).finally(() => setL(false))
  }, [id])

  if (l) return <div className="animate-pulse space-y-4">{Array(6).fill(0).map((_, i) => <div key={i} className="h-20 bg-gray-200 rounded-xl" />)}</div>
  if (!p) return null
  const e = p.employee

  const tabs = [
    { k: 'overview', l: 'Overview', icon: FileText },
    { k: 'attendance', l: 'Attendance', icon: Clock },
    { k: 'leave', l: 'Leave', icon: CalendarCheck },
    { k: 'payroll', l: 'Payroll', icon: Banknote },
    { k: 'performance', l: 'Performance', icon: Star },
    { k: 'education', l: 'Education', icon: GraduationCap },
    { k: 'documents', l: 'Documents', icon: FileText },
    { k: 'work', l: 'Work History', icon: Briefcase },
    { k: 'dependents', l: 'Dependents', icon: Heart },
    { k: 'skills', l: 'Skills', icon: Award },
    { k: 'ai', l: 'AI Insights', icon: Brain },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-xl border shadow-sm p-5">
        <div className="flex items-start gap-4">
          <button onClick={() => nav('/employees')} className="p-2 rounded-lg hover:bg-gray-100 shrink-0"><ArrowLeft className="w-5 h-5 text-gray-600" /></button>
          <div className="w-16 h-16 rounded-2xl bg-indigo-100 flex items-center justify-center text-indigo-700 text-xl font-bold shrink-0">
            {(e.first_name?.[0] || '') + (e.last_name?.[0] || '')}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-3 flex-wrap">
              <h2 className="text-xl font-bold text-gray-900">{e.full_name}</h2>
              <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${statusBadge(e.status)}`}>{e.status}</span>
              <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full font-medium">{e.employee_code}</span>
            </div>
            <p className="text-sm text-gray-500 mt-1">{e.job_title || e.designation_title || 'No designation'}{e.department_name ? ` · ${e.department_name}` : ''}</p>
            <div className="flex flex-wrap gap-4 mt-2 text-xs text-gray-500">
              {e.email && <span className="flex items-center gap-1"><Mail className="w-3 h-3" />{e.email}</span>}
              {e.phone && <span className="flex items-center gap-1"><Phone className="w-3 h-3" />{e.phone}</span>}
              {(e.city || e.state) && <span className="flex items-center gap-1"><MapPin className="w-3 h-3" />{[e.city, e.state].filter(Boolean).join(', ')}</span>}
            </div>
          </div>
          <Link to={`/employees/${id}/edit`} className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm font-medium hover:bg-indigo-700 flex items-center gap-2 shrink-0"><Edit2 className="w-4 h-4" />Edit</Link>
        </div>
        {/* Quick stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-5">
          <QuickStat icon={Briefcase} label="Service" value={e.service_years != null ? `${e.service_years} yr` : '-'} color="text-indigo-600 bg-indigo-50" />
          <QuickStat icon={Clock} label="Attendance (mo)" value={`${p.attendance.percentage}%`} color="text-emerald-600 bg-emerald-50" />
          <QuickStat icon={CalendarCheck} label="Leave Left" value={`${p.leave.total_available} d`} color="text-amber-600 bg-amber-50" />
          <QuickStat icon={Star} label="Avg Rating" value={p.performance.avg_rating != null ? `${p.performance.avg_rating}/5` : '-'} color="text-purple-600 bg-purple-50" />
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-xl border shadow-sm">
        <div className="flex gap-1 p-2 border-b overflow-x-auto">
          {tabs.map(tab => (
            <button key={tab.k} onClick={() => setT(tab.k)}
              className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium whitespace-nowrap ${t === tab.k ? 'bg-indigo-50 text-indigo-700' : 'text-gray-500 hover:bg-gray-50'}`}>
              <tab.icon className="w-4 h-4" />{tab.l}
            </button>
          ))}
        </div>
        <div className="p-6">
          {t === 'overview' && <Overview e={e} />}
          {t === 'attendance' && <AttendanceTab att={p.attendance} />}
          {t === 'leave' && <LeaveTab leave={p.leave} />}
          {t === 'payroll' && <PayrollTab payroll={p.payroll} />}
          {t === 'performance' && <PerformanceTab perf={p.performance} />}
          {t === 'education' && <EduSection empId={id!} items={e.education || []} />}
          {t === 'documents' && <DocSection empId={id!} items={e.documents || []} />}
          {t === 'work' && <WorkSection items={e.work_history || []} />}
          {t === 'dependents' && <DependentSection items={e.dependents || []} />}
          {t === 'skills' && <SkillSection empId={id!} items={e.skills || []} />}
          {t === 'ai' && <AISection employeeId={id!} />}
        </div>
      </div>
    </div>
  )
}

function QuickStat({ icon: Icon, label, value, color }: any) {
  return (
    <div className="border rounded-lg p-3 flex items-center gap-3">
      <div className={`w-9 h-9 rounded-lg flex items-center justify-center ${color}`}><Icon className="w-4 h-4" /></div>
      <div><div className="text-lg font-bold text-gray-900 leading-tight">{value}</div><div className="text-xs text-gray-500">{label}</div></div>
    </div>
  )
}

const Field = ({ label, value }: any) => (
  <div className="bg-gray-50 rounded-lg p-3"><div className="text-xs text-gray-500">{label}</div><div className="font-medium text-gray-900 break-words">{value || '-'}</div></div>
)

function Overview({ e }: { e: any }) {
  return (
    <div className="space-y-6">
      <section>
        <h4 className="font-semibold mb-3 text-gray-900">Personal</h4>
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-3">
          <Field label="Date of Birth" value={e.date_of_birth} />
          <Field label="Age" value={e.age} />
          <Field label="Gender" value={e.gender} />
          <Field label="Marital Status" value={e.marital_status} />
          <Field label="Blood Group" value={e.blood_group} />
          <Field label="Nationality" value={e.nationality} />
        </div>
      </section>
      <section>
        <h4 className="font-semibold mb-3 text-gray-900">Employment</h4>
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-3">
          <Field label="Department" value={e.department_name} />
          <Field label="Designation" value={e.job_title || e.designation_title} />
          <Field label="Employment Type" value={e.employment_type} />
          <Field label="Date of Joining" value={e.date_of_joining} />
          <Field label="Work Location" value={e.work_location} />
          <Field label="Grade" value={e.grade} />
        </div>
      </section>
      <section>
        <h4 className="font-semibold mb-3 text-gray-900">Contact & Address</h4>
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-3">
          <Field label="Official Email" value={e.email} />
          <Field label="Personal Email" value={e.email_personal} />
          <Field label="Phone" value={e.phone} />
          <Field label="Address" value={e.address} />
          <Field label="City" value={e.city} />
          <Field label="State" value={e.state} />
          <Field label="Pincode" value={e.postal_code} />
        </div>
      </section>
      <section>
        <h4 className="font-semibold mb-3 text-gray-900">Emergency Contact</h4>
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-3">
          <Field label="Name" value={e.emergency_contact_name} />
          <Field label="Phone" value={e.emergency_contact_phone} />
        </div>
      </section>
      <section>
        <h4 className="font-semibold mb-3 text-gray-900">Bank & Statutory</h4>
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-3">
          <Field label="Bank Name" value={e.bank_name} />
          <Field label="Account No" value={e.bank_account} />
          <Field label="IFSC" value={e.ifsc_code} />
          <Field label="PAN" value={e.pan_number} />
          <Field label="UAN" value={e.uan_number} />
          <Field label="ESI" value={e.esi_number} />
          <Field label="Aadhaar" value={e.aadhaar_no} />
        </div>
      </section>
    </div>
  )
}

const attColor: any = {
  present: 'bg-emerald-50 text-emerald-700', absent: 'bg-red-50 text-red-700',
  late: 'bg-amber-50 text-amber-700', half_day: 'bg-orange-50 text-orange-700',
  leave: 'bg-blue-50 text-blue-700', holiday: 'bg-purple-50 text-purple-700',
}

function AttendanceTab({ att }: { att: any }) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <SummaryCard label="Attendance %" value={`${att.percentage}%`} tone="indigo" />
        <SummaryCard label="Present" value={att.present} tone="emerald" />
        <SummaryCard label="Absent" value={att.absent} tone="red" />
        <SummaryCard label="Late" value={att.late} tone="amber" />
        <SummaryCard label="On Leave" value={att.on_leave} tone="blue" />
      </div>
      <div>
        <h4 className="font-semibold mb-3 text-gray-900">Recent Records</h4>
        {att.recent.length > 0 ? (
          <div className="overflow-x-auto border rounded-lg">
            <table className="w-full text-sm">
              <thead><tr className="bg-gray-50 border-b"><th className="text-left px-4 py-2 font-medium text-gray-600">Date</th><th className="text-left px-4 py-2 font-medium text-gray-600">Status</th><th className="text-left px-4 py-2 font-medium text-gray-600">Check In</th><th className="text-left px-4 py-2 font-medium text-gray-600">Check Out</th></tr></thead>
              <tbody>{att.recent.map((r: any) => (
                <tr key={r.id} className="border-b last:border-0 hover:bg-gray-50"><td className="px-4 py-2">{r.date}</td><td className="px-4 py-2"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${attColor[r.status] || 'bg-gray-50 text-gray-700'}`}>{r.status}</span></td><td className="px-4 py-2 text-gray-500">{r.check_in || '-'}</td><td className="px-4 py-2 text-gray-500">{r.check_out || '-'}</td></tr>
              ))}</tbody>
            </table>
          </div>
        ) : <p className="text-gray-400 text-center py-6">No attendance records this period</p>}
      </div>
    </div>
  )
}

function LeaveTab({ leave }: { leave: any }) {
  return (
    <div className="space-y-5">
      <div>
        <h4 className="font-semibold mb-3 text-gray-900">Leave Balance</h4>
        <div className="grid sm:grid-cols-2 md:grid-cols-3 gap-3">
          {leave.balance.map((b: any) => (
            <div key={b.leave_type_id} className="border rounded-lg p-4">
              <div className="flex items-center justify-between"><span className="font-medium text-gray-900">{b.leave_type}</span>{b.code && <span className="text-xs text-gray-400">{b.code}</span>}</div>
              <div className="mt-3 grid grid-cols-3 gap-2 text-center">
                <div><div className="text-lg font-bold text-gray-900">{b.total}</div><div className="text-[10px] text-gray-500 uppercase">Total</div></div>
                <div><div className="text-lg font-bold text-amber-600">{b.used}</div><div className="text-[10px] text-gray-500 uppercase">Used</div></div>
                <div><div className="text-lg font-bold text-emerald-600">{b.available}</div><div className="text-[10px] text-gray-500 uppercase">Left</div></div>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div>
        <h4 className="font-semibold mb-3 text-gray-900">Applications</h4>
        {leave.applications.length > 0 ? (
          <div className="overflow-x-auto border rounded-lg">
            <table className="w-full text-sm">
              <thead><tr className="bg-gray-50 border-b"><th className="text-left px-4 py-2 font-medium text-gray-600">Type</th><th className="text-left px-4 py-2 font-medium text-gray-600">Dates</th><th className="text-left px-4 py-2 font-medium text-gray-600">Days</th><th className="text-left px-4 py-2 font-medium text-gray-600">Status</th></tr></thead>
              <tbody>{leave.applications.map((a: any) => (
                <tr key={a.id} className="border-b last:border-0 hover:bg-gray-50"><td className="px-4 py-2">{a.leave_type_name}</td><td className="px-4 py-2 text-gray-500">{a.from_date} → {a.to_date}</td><td className="px-4 py-2">{a.total_days}</td><td className="px-4 py-2"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${a.status === 'approved' ? 'bg-emerald-50 text-emerald-700' : a.status === 'rejected' ? 'bg-red-50 text-red-700' : 'bg-amber-50 text-amber-700'}`}>{a.status}</span></td></tr>
              ))}</tbody>
            </table>
          </div>
        ) : <p className="text-gray-400 text-center py-6">No leave applications</p>}
      </div>
    </div>
  )
}

const MONTHS = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
function PayrollTab({ payroll }: { payroll: any }) {
  return (
    <div className="space-y-5">
      <div>
        <h4 className="font-semibold mb-3 text-gray-900">Recent Salary Slips</h4>
        {payroll.slips.length > 0 ? (
          <div className="overflow-x-auto border rounded-lg">
            <table className="w-full text-sm">
              <thead><tr className="bg-gray-50 border-b"><th className="text-left px-4 py-2 font-medium text-gray-600">Month</th><th className="text-left px-4 py-2 font-medium text-gray-600">Gross</th><th className="text-left px-4 py-2 font-medium text-gray-600">Deductions</th><th className="text-left px-4 py-2 font-medium text-gray-600">Net</th><th className="text-left px-4 py-2 font-medium text-gray-600">Status</th></tr></thead>
              <tbody>{payroll.slips.map((s: any) => (
                <tr key={s.id} className="border-b last:border-0 hover:bg-gray-50"><td className="px-4 py-2">{MONTHS[s.month] || s.month} {s.year}</td><td className="px-4 py-2">₹{s.gross_earnings.toLocaleString('en-IN')}</td><td className="px-4 py-2 text-red-600">₹{s.total_deductions.toLocaleString('en-IN')}</td><td className="px-4 py-2 font-semibold">₹{s.net_salary.toLocaleString('en-IN')}</td><td className="px-4 py-2"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${s.status === 'paid' ? 'bg-blue-50 text-blue-700' : s.status === 'approved' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'}`}>{s.status}</span></td></tr>
              ))}</tbody>
            </table>
          </div>
        ) : <p className="text-gray-400 text-center py-6">No salary slips generated yet</p>}
      </div>
      <div className="grid md:grid-cols-2 gap-5">
        <div>
          <h4 className="font-semibold mb-3 text-gray-900">Active Loans</h4>
          {payroll.loans.length > 0 ? payroll.loans.map((ln: any) => (
            <div key={ln.id} className="border rounded-lg p-4 mb-2">
              <div className="flex justify-between"><span className="font-medium capitalize">{ln.loan_type} loan</span><span className={`text-xs px-2 py-0.5 rounded-full ${ln.status === 'active' ? 'bg-amber-50 text-amber-700' : 'bg-gray-100 text-gray-600'}`}>{ln.status}</span></div>
              <div className="mt-2 text-sm text-gray-500">Amount ₹{ln.amount.toLocaleString('en-IN')} · EMI ₹{ln.emi_amount.toLocaleString('en-IN')} · {ln.paid_emis}/{ln.total_emis} paid</div>
              <div className="mt-1 text-sm font-medium">Outstanding: ₹{ln.remaining.toLocaleString('en-IN')}</div>
            </div>
          )) : <p className="text-gray-400 text-sm py-4">No active loans</p>}
        </div>
        <div>
          <h4 className="font-semibold mb-3 text-gray-900">Bonuses</h4>
          {payroll.bonuses.length > 0 ? payroll.bonuses.map((b: any) => (
            <div key={b.id} className="border rounded-lg p-4 mb-2 flex justify-between items-center">
              <div><div className="font-medium capitalize">{b.bonus_type}</div><div className="text-xs text-gray-500">{MONTHS[b.month] || b.month} {b.year}</div></div>
              <div className="text-right"><div className="font-semibold">₹{b.amount.toLocaleString('en-IN')}</div><div className={`text-xs ${b.paid ? 'text-emerald-600' : 'text-amber-600'}`}>{b.paid ? 'Paid' : 'Pending'}</div></div>
            </div>
          )) : <p className="text-gray-400 text-sm py-4">No bonuses</p>}
        </div>
      </div>
    </div>
  )
}

function PerformanceTab({ perf }: { perf: any }) {
  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        <SummaryCard label="Avg Rating" value={perf.avg_rating != null ? `${perf.avg_rating}/5` : '-'} tone="purple" />
        <SummaryCard label="Reviews" value={perf.reviews.length} tone="indigo" />
        <SummaryCard label="Active Goals" value={perf.goals.filter((g: any) => g.status !== 'completed').length} tone="emerald" />
      </div>
      <div>
        <h4 className="font-semibold mb-3 text-gray-900">Goals / OKRs</h4>
        {perf.goals.length > 0 ? <div className="space-y-3">{perf.goals.map((g: any) => (
          <div key={g.id} className="border rounded-lg p-4">
            <div className="flex justify-between items-start"><div><div className="font-medium">{g.title}</div><div className="text-xs text-gray-500 capitalize">{g.goal_type} · {g.category}{g.end_date ? ` · due ${g.end_date}` : ''}</div></div><span className={`text-xs px-2 py-0.5 rounded-full ${g.status === 'completed' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'}`}>{g.status}</span></div>
            <div className="mt-2"><div className="flex justify-between text-xs text-gray-500 mb-1"><span>Progress</span><span>{g.progress || 0}%</span></div><div className="w-full bg-gray-200 rounded-full h-2"><div className="bg-indigo-600 h-2 rounded-full" style={{ width: `${g.progress || 0}%` }} /></div></div>
          </div>
        ))}</div> : <p className="text-gray-400 text-sm py-4">No goals set</p>}
      </div>
      <div>
        <h4 className="font-semibold mb-3 text-gray-900">Reviews</h4>
        {perf.reviews.length > 0 ? <div className="space-y-3">{perf.reviews.map((r: any) => (
          <div key={r.id} className="border rounded-lg p-4">
            <div className="flex justify-between items-center"><div className="font-medium capitalize">{r.review_type} review</div><div className="flex items-center gap-1 text-amber-500">{Array(5).fill(0).map((_, i) => <Star key={i} className={`w-4 h-4 ${i < Math.round(r.overall_rating || 0) ? 'fill-amber-500' : 'fill-gray-200 text-gray-200'}`} />)}</div></div>
            <div className="text-xs text-gray-500 mt-1">{r.period_start || ''}{r.period_end ? ` → ${r.period_end}` : ''} · {r.status}</div>
            {r.reviewer_comment && <p className="text-sm text-gray-600 mt-2">{r.reviewer_comment}</p>}
          </div>
        ))}</div> : <p className="text-gray-400 text-sm py-4">No reviews</p>}
      </div>
      {perf.feedback.length > 0 && (
        <div>
          <h4 className="font-semibold mb-3 text-gray-900">360° Feedback</h4>
          <div className="grid sm:grid-cols-2 gap-3">{perf.feedback.map((f: any) => (
            <div key={f.id} className="border rounded-lg p-4">
              <div className="flex justify-between"><span className="font-medium capitalize">{f.review_type}</span><span className="text-sm font-bold text-indigo-600">{f.overall || '-'}/5</span></div>
              {f.strengths && <p className="text-sm text-gray-600 mt-2">{f.strengths}</p>}
            </div>
          ))}</div>
        </div>
      )}
    </div>
  )
}

function SummaryCard({ label, value, tone }: any) {
  const tones: any = {
    indigo: 'bg-indigo-50 text-indigo-700', emerald: 'bg-emerald-50 text-emerald-700',
    red: 'bg-red-50 text-red-700', amber: 'bg-amber-50 text-amber-700',
    blue: 'bg-blue-50 text-blue-700', purple: 'bg-purple-50 text-purple-700',
  }
  return <div className={`rounded-lg p-4 text-center ${tones[tone] || 'bg-gray-50 text-gray-700'}`}><div className="text-2xl font-bold">{value}</div><div className="text-xs mt-1 opacity-80">{label}</div></div>
}

function WorkSection({ items }: { items: any[] }) {
  return (
    <div><h4 className="font-semibold mb-4">Work History</h4>{items.length > 0 ? <div className="space-y-3">{items.map((w: any, i: number) => (
      <div key={i} className="flex gap-4 p-4 bg-gray-50 rounded-lg"><Briefcase className="w-5 h-5 text-gray-400 shrink-0" /><div><div className="font-medium">{w.company_name}</div><div className="text-sm text-gray-500">{w.job_title || w.designation} | {w.from_date} - {w.to_date || 'Present'}</div></div></div>
    ))}</div> : <p className="text-gray-400 text-center py-6">No work history recorded</p>}</div>
  )
}

function DependentSection({ items }: { items: any[] }) {
  return (
    <div><h4 className="font-semibold mb-4">Dependents</h4>{items.length > 0 ? <div className="space-y-3">{items.map((d: any, i: number) => (
      <div key={i} className="flex gap-4 p-4 bg-gray-50 rounded-lg"><Heart className="w-5 h-5 text-gray-400 shrink-0" /><div><div className="font-medium">{d.name}</div><div className="text-sm text-gray-500">{d.relationship || d.relation}{d.date_of_birth ? ` | ${d.date_of_birth}` : ''}</div></div></div>
    ))}</div> : <p className="text-gray-400 text-center py-6">No dependents recorded</p>}</div>
  )
}

function SkillSection({ empId, items }: { empId: string; items: any[] }) {
  const [list, setList] = useState(items)
  const [show, setShow] = useState(false)
  const [f, setF] = useState({ skill_name: '', proficiency: 3 })
  const add = async () => {
    if (!f.skill_name) { toast.error('Skill name required'); return }
    try { const r = await empApi.addSkill(empId, f); setList([...list, r.data.data || { ...f }]); setF({ skill_name: '', proficiency: 3 }); setShow(false); toast.success('Skill added') }
    catch (ex: any) { toast.error(ex?.response?.data?.error || 'Error') }
  }
  return (
    <div>
      <div className="flex items-center justify-between mb-4"><h4 className="font-semibold">Skills</h4><button onClick={() => setShow(!show)} className="text-sm text-indigo-600 flex items-center gap-1"><Plus className="w-4 h-4" />Add</button></div>
      {show && <div className="flex gap-3 mb-4 p-4 bg-gray-50 rounded-lg"><input className="border rounded-lg px-3 py-2 text-sm flex-1" placeholder="Skill name" value={f.skill_name} onChange={e => setF(p => ({ ...p, skill_name: e.target.value }))} /><select className="border rounded-lg px-3 py-2 text-sm" value={f.proficiency} onChange={e => setF(p => ({ ...p, proficiency: parseInt(e.target.value) }))}>{[1, 2, 3, 4, 5].map(n => <option key={n} value={n}>Level {n}</option>)}</select><button onClick={add} className="bg-indigo-600 text-white rounded-lg px-3 py-2 text-sm">Save</button></div>}
      {list.length > 0 ? <div className="flex flex-wrap gap-2">{list.map((s: any, i: number) => <span key={i} className="bg-indigo-50 text-indigo-700 px-3 py-1 rounded-full text-sm">{s.skill_name || s.name}{s.proficiency ? ` · L${s.proficiency}` : ''}</span>)}</div> : <p className="text-gray-400 text-center py-6">No skills recorded</p>}
    </div>
  )
}

function EduSection({ empId, items }: { empId: string; items: any[] }) {
  const [list, setList] = useState(items)
  const [showForm, setShow] = useState(false)
  const [f, setF] = useState({ degree: '', institution: '', year: '', percentage: '' })
  const add = async () => {
    if (!f.degree) { toast.error('Degree required'); return }
    try { const r = await empApi.addEdu(empId, f); setList([...list, r.data.data || r.data]); setF({ degree: '', institution: '', year: '', percentage: '' }); setShow(false); toast.success('Education added') }
    catch (ex: any) { toast.error(ex?.response?.data?.error || 'Error') }
  }
  return (
    <div>
      <div className="flex items-center justify-between mb-4"><h4 className="font-semibold">Education</h4><button onClick={() => setShow(!showForm)} className="text-sm text-indigo-600 flex items-center gap-1"><Plus className="w-4 h-4" />Add</button></div>
      {showForm && <div className="grid md:grid-cols-4 gap-3 mb-4 p-4 bg-gray-50 rounded-lg"><input className="border rounded-lg px-3 py-2 text-sm" placeholder="Degree" value={f.degree} onChange={e => setF(p => ({ ...p, degree: e.target.value }))} /><input className="border rounded-lg px-3 py-2 text-sm" placeholder="Institution" value={f.institution} onChange={e => setF(p => ({ ...p, institution: e.target.value }))} /><input className="border rounded-lg px-3 py-2 text-sm" placeholder="Year" value={f.year} onChange={e => setF(p => ({ ...p, year: e.target.value }))} /><button onClick={add} className="bg-indigo-600 text-white rounded-lg px-3 py-2 text-sm">Save</button></div>}
      {list.length > 0 ? <div className="space-y-3">{list.map((ed, i) => (<div key={i} className="flex gap-4 p-4 bg-gray-50 rounded-lg"><GraduationCap className="w-5 h-5 text-gray-400 shrink-0" /><div><div className="font-medium">{ed.degree}</div><div className="text-sm text-gray-500">{ed.institution} | {ed.year}{ed.percentage ? ` | ${ed.percentage}%` : ''}</div></div></div>))}</div> : <p className="text-gray-400 text-center py-6">No education recorded</p>}
    </div>
  )
}

function DocSection({ empId, items }: { empId: string; items: any[] }) {
  const [list, setList] = useState(items)
  const [showForm, setShow] = useState(false)
  const [f, setF] = useState({ document_type: '', document_name: '' })
  const add = async () => {
    if (!f.document_type) { toast.error('Document type required'); return }
    try { const r = await empApi.addDoc(empId, f); setList([...list, r.data.data || r.data]); setF({ document_type: '', document_name: '' }); setShow(false); toast.success('Document added') }
    catch (ex: any) { toast.error(ex?.response?.data?.error || 'Error') }
  }
  const verify = async (did: string) => { try { await empApi.verifyDoc(empId, String(did)); setList(list.map(d => d.id === did ? { ...d, verified: true } : d)); toast.success('Verified') } catch { toast.error('Error') } }
  return (
    <div>
      <div className="flex items-center justify-between mb-4"><h4 className="font-semibold">Documents</h4><button onClick={() => setShow(!showForm)} className="text-sm text-indigo-600 flex items-center gap-1"><Plus className="w-4 h-4" />Add</button></div>
      {showForm && <div className="flex gap-3 mb-4 p-4 bg-gray-50 rounded-lg"><input className="border rounded-lg px-3 py-2 text-sm flex-1" placeholder="Document Type" value={f.document_type} onChange={e => setF(p => ({ ...p, document_type: e.target.value }))} /><input className="border rounded-lg px-3 py-2 text-sm flex-1" placeholder="Document Name" value={f.document_name} onChange={e => setF(p => ({ ...p, document_name: e.target.value }))} /><button onClick={add} className="bg-indigo-600 text-white rounded-lg px-3 py-2 text-sm">Save</button></div>}
      {list.length > 0 ? <div className="space-y-3">{list.map((d, i) => (<div key={i} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"><div className="flex items-center gap-3"><FileText className="w-5 h-5 text-gray-400" /><div><div className="font-medium">{d.document_name || d.doc_name || d.document_type || d.doc_type}</div><div className="text-xs text-gray-500">{d.document_type || d.doc_type}</div></div></div><div className="flex items-center gap-2">{d.verified ? <span className="text-emerald-600 text-xs font-medium flex items-center gap-1"><CheckCircle className="w-3.5 h-3.5" />Verified</span> : <button onClick={() => verify(d.id)} className="text-xs text-indigo-600 hover:underline">Verify</button>}</div></div>))}</div> : <p className="text-gray-400 text-center py-6">No documents uploaded</p>}
    </div>
  )
}

function AISection({ employeeId }: { employeeId: string }) {
  const [data, setData] = useState<any>({})
  const [loading, setLoading] = useState(true)
  const [chat, setChat] = useState('')
  const [resp, setResp] = useState('')
  useEffect(() => {
    Promise.all([aiApi.attrition(employeeId), aiApi.engagement.score(employeeId), aiApi.performance(employeeId), aiApi.skillsGap(employeeId)])
      .then(([a, e, p, s]) => setData({ attrition: a.data.data, engagement: e.data.data, performance: p.data.data, skills: s.data.data }))
      .catch(() => { }).finally(() => setLoading(false))
  }, [employeeId])
  if (loading) return <div className="animate-pulse space-y-3">{Array(3).fill(0).map((_, i) => <div key={i} className="h-16 bg-gray-100 rounded-lg" />)}</div>
  const ask = async () => { if (!chat.trim()) return; setResp('Thinking...'); try { const r = await aiApi.chatbot(chat); setResp(r.data.data.answer) } catch { setResp('Error') } }
  return (
    <div className="space-y-6">
      <div className="grid md:grid-cols-3 gap-4">
        <div className="bg-gradient-to-br from-rose-50 to-white rounded-xl border border-rose-100 p-4"><div className="flex items-center gap-2 mb-2"><Shield className="w-4 h-4 text-rose-600" /><span className="text-sm font-semibold">Attrition Risk</span></div><div className={`text-2xl font-bold ${data.attrition?.risk_level === 'high' ? 'text-red-600' : data.attrition?.risk_level === 'medium' ? 'text-amber-600' : 'text-green-600'}`}>{data.attrition?.risk_score ?? '?'}%</div><div className="text-xs text-gray-500 capitalize">{data.attrition?.risk_level || 'Unknown'} risk</div></div>
        <div className="bg-gradient-to-br from-emerald-50 to-white rounded-xl border border-emerald-100 p-4"><div className="flex items-center gap-2 mb-2"><TrendingUp className="w-4 h-4 text-emerald-600" /><span className="text-sm font-semibold">Engagement</span></div><div className="text-2xl font-bold text-emerald-600">{data.engagement?.engagement_score ?? '?'}</div><div className="text-xs text-gray-500 capitalize">{data.engagement?.engagement_level || 'Unknown'}</div></div>
        <div className="bg-gradient-to-br from-blue-50 to-white rounded-xl border border-blue-100 p-4"><div className="flex items-center gap-2 mb-2"><BookOpen className="w-4 h-4 text-blue-600" /><span className="text-sm font-semibold">Predicted Rating</span></div><div className="text-2xl font-bold text-blue-600">{data.performance?.predicted_rating ?? '?'}</div><div className="text-xs text-gray-500 capitalize">{data.performance?.predicted_category || 'Unknown'}</div></div>
      </div>
      {data.attrition?.factors?.length > 0 && <div className="bg-amber-50 rounded-lg p-4"><h5 className="text-sm font-semibold mb-2">Risk Factors</h5><div className="flex flex-wrap gap-2">{data.attrition.factors.map((f: string, i: number) => <span key={i} className="bg-white px-2 py-1 rounded text-xs text-amber-700 border border-amber-200">{f.replace(/_/g, ' ')}</span>)}</div></div>}
      {data.attrition?.recommendations?.length > 0 && <div className="bg-indigo-50 rounded-lg p-4"><h5 className="text-sm font-semibold mb-2">Recommendations</h5><ul className="list-disc list-inside text-sm text-gray-700 space-y-1">{data.attrition.recommendations.map((r: string, i: number) => <li key={i}>{r}</li>)}</ul></div>}
      <div className="border-t pt-4"><h5 className="text-sm font-semibold mb-2">AI HR Assistant</h5><div className="flex gap-2"><input value={chat} onChange={e => setChat(e.target.value)} onKeyDown={e => e.key === 'Enter' && ask()} placeholder="Ask about HR policies..." className="flex-1 border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" /><button onClick={ask} className="bg-indigo-600 text-white px-3 py-2 rounded-lg text-sm">Ask</button></div>{resp && <div className="mt-2 p-2 bg-indigo-50 rounded text-sm">{resp}</div>}</div>
    </div>
  )
}
