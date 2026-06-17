import { useState, useEffect } from 'react'
import { empApi, leaveApi, downloadPayslip } from '../../services/api'
import { useAuth } from '../../contexts/AuthContext'
import {
  Clock, CalendarCheck, Banknote, Star, Briefcase, Plus, Target,
  Mail, Phone, MapPin, Building2, TrendingUp, Wallet, Download
} from 'lucide-react'
import toast from 'react-hot-toast'

const MONTHS = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
const attColor: any = {
  present: 'bg-emerald-50 text-emerald-700', absent: 'bg-red-50 text-red-700',
  late: 'bg-amber-50 text-amber-700', half_day: 'bg-orange-50 text-orange-700',
  leave: 'bg-blue-50 text-blue-700', holiday: 'bg-purple-50 text-purple-700',
}

export default function MyDashboard() {
  const { user } = useAuth()
  const [p, setP] = useState<any>(null)
  const [l, setL] = useState(true)
  const [types, setTypes] = useState<any[]>([])
  const [show, setShow] = useState(false)
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({ leave_type_id: '', start_date: '', end_date: '', reason: '' })

  const eid = user?.employee_id

  const load = () => {
    if (!eid) { setL(false); return }
    empApi.profile(eid)
      .then(r => setP(r.data.data))
      .catch(() => toast.error('Failed to load your profile'))
      .finally(() => setL(false))
  }

  useEffect(() => {
    load()
    leaveApi.types.list().then(r => setTypes(r.data.data || r.data)).catch(() => { })
  }, [eid])

  const downloadSlip = async (s: any) => {
    const tid = toast.loading('Generating payslip...')
    try { await downloadPayslip(s.id, `payslip_${MONTHS[s.month] || s.month}_${s.year}.pdf`); toast.success('Payslip downloaded', { id: tid }) }
    catch { toast.error('Failed to download payslip', { id: tid }) }
  }

  const applyLeave = async () => {
    if (!form.leave_type_id || !form.start_date || !form.end_date) { toast.error('Fill all required fields'); return }
    setSaving(true)
    try {
      await leaveApi.apps.create({ ...form, employee_id: eid })
      toast.success('Leave application submitted')
      setShow(false); setForm({ leave_type_id: '', start_date: '', end_date: '', reason: '' })
      load()
    } catch (ex: any) { toast.error(ex?.response?.data?.error || 'Failed to apply leave') }
    finally { setSaving(false) }
  }

  if (!eid) return (
    <div className="bg-white rounded-xl border shadow-sm p-10 text-center text-gray-500">
      <Briefcase className="w-12 h-12 mx-auto mb-3 text-gray-300" />
      <p className="font-medium text-gray-700">No employee profile linked to your account</p>
      <p className="text-sm mt-1">Please contact HR to link your login to an employee record.</p>
    </div>
  )
  if (l) return <div className="animate-pulse space-y-4">{Array(5).fill(0).map((_, i) => <div key={i} className="h-24 bg-gray-200 rounded-xl" />)}</div>
  if (!p) return null

  const e = p.employee
  const nextLeaveType = types[0]?.id || ''

  return (
    <div className="space-y-6">
      {/* Greeting + profile */}
      <div className="bg-gradient-to-br from-indigo-600 to-indigo-800 rounded-2xl text-white p-6 shadow-sm">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-white/20 flex items-center justify-center text-2xl font-bold shrink-0">
            {(e.first_name?.[0] || '') + (e.last_name?.[0] || '')}
          </div>
          <div className="flex-1 min-w-0">
            <h2 className="text-xl font-bold">Welcome back, {e.first_name} 👋</h2>
            <p className="text-indigo-200 text-sm mt-0.5">{e.job_title || e.designation_title || 'Employee'}{e.department_name ? ` · ${e.department_name}` : ''} · {e.employee_code}</p>
          </div>
          <button onClick={() => setShow(true)} className="bg-white text-indigo-700 rounded-lg px-4 py-2 text-sm font-semibold hover:bg-indigo-50 flex items-center gap-2 shrink-0">
            <Plus className="w-4 h-4" />Apply Leave
          </button>
        </div>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon={Clock} label="Attendance (this month)" value={`${p.attendance.percentage}%`} sub={`${p.attendance.present} present · ${p.attendance.absent} absent`} color="text-emerald-600 bg-emerald-50" />
        <StatCard icon={CalendarCheck} label="Leave Balance" value={`${p.leave.total_available} days`} sub={`${p.leave.applications.length} application(s)`} color="text-amber-600 bg-amber-50" />
        <StatCard icon={Wallet} label="Latest Net Pay" value={`₹${(p.payroll.latest_net || 0).toLocaleString('en-IN')}`} sub={p.payroll.slips[0] ? `${MONTHS[p.payroll.slips[0].month]} ${p.payroll.slips[0].year}` : 'No slip yet'} color="text-indigo-600 bg-indigo-50" />
        <StatCard icon={Star} label="Avg Rating" value={p.performance.avg_rating != null ? `${p.performance.avg_rating}/5` : '-'} sub={`${p.performance.reviews.length} review(s)`} color="text-purple-600 bg-purple-50" />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Leave balance */}
        <div className="bg-white rounded-xl border shadow-sm p-5 lg:col-span-2">
          <h3 className="font-semibold mb-4 flex items-center gap-2"><CalendarCheck className="w-4 h-4 text-amber-600" />My Leave Balance</h3>
          <div className="grid sm:grid-cols-3 gap-3">
            {p.leave.balance.map((b: any) => (
              <div key={b.leave_type_id} className="border rounded-lg p-4">
                <div className="flex items-center justify-between"><span className="font-medium text-gray-900 text-sm">{b.leave_type}</span>{b.code && <span className="text-xs text-gray-400">{b.code}</span>}</div>
                <div className="mt-3 grid grid-cols-3 gap-1 text-center">
                  <div><div className="text-base font-bold text-gray-900">{b.total}</div><div className="text-[10px] text-gray-500 uppercase">Total</div></div>
                  <div><div className="text-base font-bold text-amber-600">{b.used}</div><div className="text-[10px] text-gray-500 uppercase">Used</div></div>
                  <div><div className="text-base font-bold text-emerald-600">{b.available}</div><div className="text-[10px] text-gray-500 uppercase">Left</div></div>
                </div>
              </div>
            ))}
            {p.leave.balance.length === 0 && <p className="text-gray-400 text-sm col-span-full text-center py-4">No leave types configured</p>}
          </div>
        </div>

        {/* My info */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2"><Briefcase className="w-4 h-4 text-indigo-600" />My Details</h3>
          <ul className="space-y-3 text-sm">
            <li className="flex items-center gap-2 text-gray-600"><Mail className="w-4 h-4 text-gray-400" />{e.email || '-'}</li>
            <li className="flex items-center gap-2 text-gray-600"><Phone className="w-4 h-4 text-gray-400" />{e.phone || '-'}</li>
            <li className="flex items-center gap-2 text-gray-600"><Building2 className="w-4 h-4 text-gray-400" />{e.department_name || '-'}</li>
            <li className="flex items-center gap-2 text-gray-600"><MapPin className="w-4 h-4 text-gray-400" />{[e.city, e.state].filter(Boolean).join(', ') || '-'}</li>
            <li className="flex items-center gap-2 text-gray-600"><TrendingUp className="w-4 h-4 text-gray-400" />{e.service_years != null ? `${e.service_years} yrs of service` : '-'}</li>
          </ul>
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Recent attendance */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2"><Clock className="w-4 h-4 text-emerald-600" />Recent Attendance</h3>
          {p.attendance.recent.length > 0 ? (
            <div className="overflow-x-auto"><table className="w-full text-sm">
              <thead><tr className="border-b text-gray-500"><th className="text-left py-2 font-medium">Date</th><th className="text-left py-2 font-medium">Status</th><th className="text-left py-2 font-medium">In</th><th className="text-left py-2 font-medium">Out</th></tr></thead>
              <tbody>{p.attendance.recent.map((r: any) => (
                <tr key={r.id} className="border-b last:border-0"><td className="py-2">{r.date}</td><td className="py-2"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${attColor[r.status] || 'bg-gray-50 text-gray-700'}`}>{r.status}</span></td><td className="py-2 text-gray-500">{r.check_in || '-'}</td><td className="py-2 text-gray-500">{r.check_out || '-'}</td></tr>
              ))}</tbody>
            </table></div>
          ) : <p className="text-gray-400 text-sm text-center py-6">No attendance records yet</p>}
        </div>

        {/* My goals */}
        <div className="bg-white rounded-xl border shadow-sm p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2"><Target className="w-4 h-4 text-purple-600" />My Goals</h3>
          {p.performance.goals.length > 0 ? <div className="space-y-3">{p.performance.goals.map((g: any) => (
            <div key={g.id} className="border rounded-lg p-3">
              <div className="flex justify-between items-start"><span className="font-medium text-sm">{g.title}</span><span className={`text-xs px-2 py-0.5 rounded-full ${g.status === 'completed' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'}`}>{g.status}</span></div>
              <div className="mt-2"><div className="flex justify-between text-xs text-gray-500 mb-1"><span>Progress</span><span>{g.progress || 0}%</span></div><div className="w-full bg-gray-200 rounded-full h-1.5"><div className="bg-indigo-600 h-1.5 rounded-full" style={{ width: `${g.progress || 0}%` }} /></div></div>
            </div>
          ))}</div> : <p className="text-gray-400 text-sm text-center py-6">No goals assigned</p>}
        </div>
      </div>

      {/* Recent payslips */}
      <div className="bg-white rounded-xl border shadow-sm p-5">
        <h3 className="font-semibold mb-4 flex items-center gap-2"><Banknote className="w-4 h-4 text-indigo-600" />My Salary Slips</h3>
        {p.payroll.slips.length > 0 ? (
          <div className="overflow-x-auto"><table className="w-full text-sm">
            <thead><tr className="border-b text-gray-500"><th className="text-left py-2 font-medium">Month</th><th className="text-left py-2 font-medium">Gross</th><th className="text-left py-2 font-medium">Deductions</th><th className="text-left py-2 font-medium">Net</th><th className="text-left py-2 font-medium">Status</th><th className="text-right py-2 font-medium">Payslip</th></tr></thead>
            <tbody>{p.payroll.slips.map((s: any) => (
              <tr key={s.id} className="border-b last:border-0"><td className="py-2">{MONTHS[s.month] || s.month} {s.year}</td><td className="py-2">₹{s.gross_earnings.toLocaleString('en-IN')}</td><td className="py-2 text-red-600">₹{s.total_deductions.toLocaleString('en-IN')}</td><td className="py-2 font-semibold">₹{s.net_salary.toLocaleString('en-IN')}</td><td className="py-2"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${s.status === 'paid' ? 'bg-blue-50 text-blue-700' : s.status === 'approved' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'}`}>{s.status}</span></td><td className="py-2 text-right"><button onClick={() => downloadSlip(s)} title="Download payslip PDF" className="inline-flex items-center gap-1 text-indigo-600 hover:text-indigo-800 text-xs font-medium"><Download className="w-3.5 h-3.5" />PDF</button></td></tr>
            ))}</tbody>
          </table></div>
        ) : <p className="text-gray-400 text-sm text-center py-6">No salary slips yet</p>}
      </div>

      {/* Apply leave modal */}
      {show && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50" onClick={() => setShow(false)}>
          <div className="bg-white rounded-xl p-6 w-full max-w-lg m-4 shadow-xl" onClick={ev => ev.stopPropagation()}>
            <h3 className="font-semibold text-lg mb-4">Apply for Leave</h3>
            <div className="space-y-3">
              <select className="w-full border rounded-lg px-3 py-2 text-sm" value={form.leave_type_id} onChange={ev => setForm(f => ({ ...f, leave_type_id: ev.target.value }))}>
                <option value="">Select Leave Type</option>
                {types.map((t: any) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
              <div className="grid grid-cols-2 gap-3">
                <div><label className="text-xs text-gray-500">From</label><input type="date" className="w-full border rounded-lg px-3 py-2 text-sm" value={form.start_date} onChange={ev => setForm(f => ({ ...f, start_date: ev.target.value }))} /></div>
                <div><label className="text-xs text-gray-500">To</label><input type="date" className="w-full border rounded-lg px-3 py-2 text-sm" value={form.end_date} onChange={ev => setForm(f => ({ ...f, end_date: ev.target.value }))} /></div>
              </div>
              <textarea className="w-full border rounded-lg px-3 py-2 text-sm" rows={3} placeholder="Reason" value={form.reason} onChange={ev => setForm(f => ({ ...f, reason: ev.target.value }))} />
            </div>
            <div className="flex gap-3 justify-end mt-6">
              <button onClick={() => setShow(false)} className="px-4 py-2 border rounded-lg text-sm">Cancel</button>
              <button onClick={applyLeave} disabled={saving} className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm disabled:opacity-50">{saving ? 'Submitting...' : 'Submit'}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function StatCard({ icon: Icon, label, value, sub, color }: any) {
  return (
    <div className="bg-white rounded-xl border border-gray-100 p-4 shadow-sm">
      <div className={`w-9 h-9 rounded-lg flex items-center justify-center ${color}`}><Icon className="w-4 h-4" /></div>
      <div className="mt-3 text-2xl font-bold text-gray-900">{value}</div>
      <div className="text-xs text-gray-500">{label}</div>
      {sub && <div className="text-[11px] text-gray-400 mt-1">{sub}</div>}
    </div>
  )
}
