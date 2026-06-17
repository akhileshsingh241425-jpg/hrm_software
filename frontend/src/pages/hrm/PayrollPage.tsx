import { useState, useEffect } from 'react'
import { payrollApi, empApi, downloadPayslip } from '../../services/api'
import {
  Banknote, Plus, FileText, CheckCircle, ArrowUpDown, Percent,
  BadgeDollarSign, Handshake, Download, Eye, X, Building2,
  User, Hash, Calendar, Wallet, TrendingUp, TrendingDown,
  IndianRupee, Printer
} from 'lucide-react'
import toast from 'react-hot-toast'

const MONTHS = ['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

export default function PayrollPage() {
  const [tab, setTab] = useState<'salary'|'heads'|'loans'|'bonuses'>('salary')
  const [list, setList] = useState<any[]>([])
  const [heads, setHeads] = useState<any[]>([])
  const [loans, setLoans] = useState<any[]>([])
  const [bonuses, setBonuses] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [emps, setEmps] = useState<any[]>([])

  const [showProcess, setShowProcess] = useState(false)
  const [processing, setProcessing] = useState(false)
  const [showLoanForm, setShowLoanForm] = useState(false)
  const [showBonusForm, setShowBonusForm] = useState(false)

  // Salary slip detail modal
  const [selectedSlip, setSelectedSlip] = useState<any>(null)
  const [slipDetail, setSlipDetail] = useState<any>(null)
  const [loadingDetail, setLoadingDetail] = useState(false)

  const [loanForm, setLoanForm] = useState({ employee_id: '', amount: 0, emi: 0, interest_rate: 0, total_months: 12, reason: '' })
  const [bonusForm, setBonusForm] = useState({ employee_id: '', bonus_type: '', amount: 0, month: '' })

  useEffect(() => {
    Promise.all([
      payrollApi.salary.list().then(r => setList(r.data.data || r.data)),
      payrollApi.heads.list().then(r => setHeads(r.data.data || r.data)),
      payrollApi.loans.list().then(r => setLoans(r.data.data || r.data)),
      payrollApi.bonuses.list().then(r => setBonuses(r.data.data || r.data)),
      empApi.list().then(r => setEmps(r.data.data || r.data)),
    ]).finally(() => setLoading(false))
  }, [])

  const processSalary = async () => {
    setProcessing(true)
    try {
      const r = await payrollApi.salary.process({})
      const processed = r.data.data || []
      const errs = r.data.errors || []
      if (processed.length) {
        const ref = await payrollApi.salary.list()
        setList(ref.data.data || ref.data)
        toast.success(`Processed ${processed.length} salary slip(s)`)
      }
      if (errs.length && !processed.length) {
        toast.error(errs[0].error || 'Nothing to process')
      } else if (!processed.length) {
        toast('No active employees to process', { icon: 'ℹ️' })
      }
      setShowProcess(false)
    } catch (ex: any) {
      toast.error(ex?.response?.data?.error || 'Failed to process payroll')
    } finally {
      setProcessing(false)
    }
  }

  const approveSlip = async (id: string) => {
    try {
      await payrollApi.approve(id)
      setList(list.map(s => s.id === id ? { ...s, status: 'approved' } : s))
      if (slipDetail?.id === id) setSlipDetail({ ...slipDetail, status: 'approved' })
      toast.success('Salary approved')
    } catch (ex: any) {
      toast.error(ex?.response?.data?.error || 'Approval failed')
    }
  }

  const viewSlip = async (s: any) => {
    setSelectedSlip(s)
    setLoadingDetail(true)
    setSlipDetail(null)
    try {
      const r = await payrollApi.salary.detail(s.id)
      setSlipDetail(r.data.data || r.data)
    } catch {
      toast.error('Failed to load slip details')
    } finally {
      setLoadingDetail(false)
    }
  }

  const downloadSlip = async (s: any) => {
    const tid = toast.loading('Generating payslip...')
    try {
      await downloadPayslip(s.id, `payslip_${s.employee_code || 'emp'}_${s.month}_${s.year}.pdf`)
      toast.success('Payslip downloaded', { id: tid })
    } catch {
      toast.error('Failed to download payslip', { id: tid })
    }
  }

  const addLoan = async () => {
    if (!loanForm.employee_id || !loanForm.amount) { toast.error('Employee and amount are required'); return }
    try {
      const r = await payrollApi.loans.create(loanForm)
      setLoans([r.data.data || r.data, ...loans])
      setShowLoanForm(false)
      setLoanForm({ employee_id: '', amount: 0, emi: 0, interest_rate: 0, total_months: 12, reason: '' })
      toast.success('Loan recorded')
    } catch (ex: any) {
      toast.error(ex?.response?.data?.error || 'Failed to add loan')
    }
  }

  const addBonus = async () => {
    if (!bonusForm.employee_id || !bonusForm.amount) { toast.error('Employee and amount are required'); return }
    try {
      const r = await payrollApi.bonuses.create(bonusForm)
      setBonuses([r.data.data || r.data, ...bonuses])
      setShowBonusForm(false)
      setBonusForm({ employee_id: '', bonus_type: '', amount: 0, month: '' })
      toast.success('Bonus added')
    } catch (ex: any) {
      toast.error(ex?.response?.data?.error || 'Failed to add bonus')
    }
  }

  const statusBadge = (status: string) => {
    const map: Record<string, string> = {
      draft: 'bg-gray-50 text-gray-600',
      pending: 'bg-amber-50 text-amber-700',
      approved: 'bg-emerald-50 text-emerald-700',
      paid: 'bg-blue-50 text-blue-700',
    }
    return map[status] || 'bg-gray-50 text-gray-600'
  }

  const formatCurrency = (n: any) => {
    const v = parseFloat(n || 0)
    return v.toLocaleString('en-IN', { style: 'currency', currency: 'INR', minimumFractionDigits: 0 })
  }

  if (loading) {
    return (
      <div className="animate-pulse space-y-3">
        {Array(6).fill(0).map((_, i) => <div key={i} className="h-10 bg-gray-200 rounded-lg" />)}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-900">Payroll</h2>
          <p className="text-sm text-gray-500">{list.length} salary records</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => setShowLoanForm(true)}
            className="border rounded-lg px-4 py-2 text-sm font-medium hover:bg-gray-50 flex items-center gap-2">
            <Handshake className="w-4 h-4" /> Loan
          </button>
          <button onClick={() => setShowBonusForm(true)}
            className="border rounded-lg px-4 py-2 text-sm font-medium hover:bg-gray-50 flex items-center gap-2">
            <Percent className="w-4 h-4" /> Bonus
          </button>
          <button onClick={() => setShowProcess(true)}
            className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm font-medium hover:bg-indigo-700 flex items-center gap-2">
            <BadgeDollarSign className="w-4 h-4" /> Process Salary
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 flex-wrap">
        {(['salary', 'heads', 'loans', 'bonuses'] as const).map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2 rounded-lg text-sm font-medium capitalize ${
              tab === t ? 'bg-indigo-50 text-indigo-700' : 'text-gray-500 hover:bg-gray-50'
            }`}>
            {t === 'salary' ? 'Salary Slips' : t}
          </button>
        ))}
      </div>

      {/* Salary Slips Tab */}
      {tab === 'salary' && (
        <div className="bg-white rounded-xl border shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50 border-b">
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Employee</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Period</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-600 hidden md:table-cell">Gross</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-600 hidden md:table-cell">Deductions</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-600">Net Pay</th>
                  <th className="text-center px-4 py-3 font-medium text-gray-600">Status</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-600">Actions</th>
                </tr>
              </thead>
              <tbody>
                {list.map((s: any) => (
                  <tr key={s.id} className="border-b hover:bg-gray-50">
                    <td className="px-4 py-3">
                      <div className="font-medium text-gray-900">{s.employee_name || s.employee_id}</div>
                      <div className="text-xs text-gray-400">{s.employee_code}</div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="font-medium">{MONTHS[s.month] || s.month} {s.year}</div>
                    </td>
                    <td className="px-4 py-3 text-right hidden md:table-cell font-medium text-gray-900">
                      {formatCurrency(s.gross_earnings)}
                    </td>
                    <td className="px-4 py-3 text-right hidden md:table-cell text-red-600">
                      -{formatCurrency(s.total_deductions)}
                    </td>
                    <td className="px-4 py-3 text-right font-bold text-gray-900">
                      {formatCurrency(s.net_salary)}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <span className={`inline-block px-2.5 py-1 rounded-full text-xs font-medium capitalize ${statusBadge(s.status)}`}>
                        {s.status || 'pending'}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="flex items-center justify-end gap-1">
                        <button onClick={() => viewSlip(s)} title="View Details"
                          className="p-1.5 rounded-lg hover:bg-indigo-50 text-indigo-600">
                          <Eye className="w-4 h-4" />
                        </button>
                        {s.status === 'pending' && (
                          <button onClick={() => approveSlip(s.id)} title="Approve"
                            className="p-1.5 rounded-lg hover:bg-emerald-50 text-emerald-600">
                            <CheckCircle className="w-4 h-4" />
                          </button>
                        )}
                        <button onClick={() => downloadSlip(s)} title="Download PDF"
                          className="p-1.5 rounded-lg hover:bg-blue-50 text-blue-600">
                          <Download className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {list.length === 0 && (
            <div className="text-center py-12 text-gray-400">
              <Banknote className="w-12 h-12 mx-auto mb-2 opacity-50" />
              <p className="font-medium">No salary slips yet</p>
              <p className="text-sm">Click "Process Salary" to generate slips</p>
            </div>
          )}
        </div>
      )}

      {/* Payroll Heads Tab */}
      {tab === 'heads' && (
        <div className="grid md:grid-cols-3 gap-4">
          {heads.map((h: any) => (
            <div key={h.id} className="bg-white rounded-xl border p-5 shadow-sm">
              <div className="flex items-center gap-3">
                <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                  h.head_type === 'earning' ? 'bg-emerald-50' : 'bg-red-50'
                }`}>
                  {h.head_type === 'earning'
                    ? <TrendingUp className="w-5 h-5 text-emerald-600" />
                    : <TrendingDown className="w-5 h-5 text-red-600" />
                  }
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">{h.name}</h3>
                  <p className="text-xs text-gray-500 capitalize">{h.head_type}</p>
                </div>
              </div>
              <div className="mt-3 text-sm text-gray-500">{h.description || '-'}</div>
            </div>
          ))}
        </div>
      )}

      {/* Loans Tab */}
      {tab === 'loans' && (
        <div className="bg-white rounded-xl border shadow-sm overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50 border-b">
                <th className="text-left px-4 py-3 font-medium text-gray-600">Employee</th>
                <th className="text-right px-4 py-3 font-medium text-gray-600">Amount</th>
                <th className="text-right px-4 py-3 font-medium text-gray-600 hidden md:table-cell">EMI</th>
                <th className="text-center px-4 py-3 font-medium text-gray-600 hidden md:table-cell">Paid</th>
                <th className="text-center px-4 py-3 font-medium text-gray-600">Status</th>
              </tr>
            </thead>
            <tbody>
              {loans.map((ln: any) => (
                <tr key={ln.id} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{ln.employee_name || ln.employee_id}</td>
                  <td className="px-4 py-3 text-right font-medium">{formatCurrency(ln.amount)}</td>
                  <td className="px-4 py-3 text-right hidden md:table-cell">{formatCurrency(ln.emi)}</td>
                  <td className="px-4 py-3 text-center hidden md:table-cell text-sm text-gray-500">
                    {ln.paid_emis || 0}/{ln.total_emis || 0}
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium capitalize ${
                      ln.status === 'active' ? 'bg-amber-50 text-amber-700'
                      : ln.status === 'closed' ? 'bg-emerald-50 text-emerald-700'
                      : 'bg-gray-50 text-gray-600'
                    }`}>{ln.status || 'active'}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Bonuses Tab */}
      {tab === 'bonuses' && (
        <div className="bg-white rounded-xl border shadow-sm overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50 border-b">
                <th className="text-left px-4 py-3 font-medium text-gray-600">Employee</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600">Type</th>
                <th className="text-left px-4 py-3 font-medium text-gray-600 hidden md:table-cell">Period</th>
                <th className="text-right px-4 py-3 font-medium text-gray-600">Amount</th>
              </tr>
            </thead>
            <tbody>
              {bonuses.map((b: any) => (
                <tr key={b.id} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{b.employee_name || b.employee_id}</td>
                  <td className="px-4 py-3 capitalize">{b.bonus_type}</td>
                  <td className="px-4 py-3 hidden md:table-cell text-gray-500">
                    {MONTHS[b.month] || b.month} {b.year || ''}
                  </td>
                  <td className="px-4 py-3 text-right font-medium">{formatCurrency(b.amount)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Salary Slip Detail Modal */}
      {selectedSlip && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
          onClick={() => { setSelectedSlip(null); setSlipDetail(null) }}>
          <div className="bg-white rounded-2xl w-full max-w-3xl max-h-[90vh] overflow-y-auto shadow-2xl"
            onClick={e => e.stopPropagation()}>

            {loadingDetail ? (
              <div className="p-8 text-center">
                <div className="animate-spin w-8 h-8 border-2 border-indigo-600 border-t-transparent rounded-full mx-auto mb-3" />
                <p className="text-gray-500 text-sm">Loading payslip details...</p>
              </div>
            ) : slipDetail && (
              <>
                {/* Modal Header */}
                <div className="sticky top-0 bg-white border-b z-10 px-6 py-4 flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-indigo-100 rounded-xl flex items-center justify-center">
                      <FileText className="w-5 h-5 text-indigo-600" />
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900">Salary Slip</h3>
                      <p className="text-xs text-gray-500">{slipDetail.month_name} {slipDetail.year}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button onClick={() => downloadSlip(selectedSlip)}
                      className="p-2 rounded-lg hover:bg-blue-50 text-blue-600" title="Download PDF">
                      <Printer className="w-4 h-4" />
                    </button>
                    <button onClick={() => { setSelectedSlip(null); setSlipDetail(null) }}
                      className="p-2 rounded-lg hover:bg-gray-100 text-gray-400">
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                <div className="p-6 space-y-5">
                  {/* Company & Employee Info */}
                  <div className="bg-gradient-to-r from-indigo-50 to-blue-50 rounded-xl p-5 border border-indigo-100">
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <Building2 className="w-4 h-4 text-indigo-600" />
                          <h4 className="font-bold text-gray-900">{slipDetail.company?.name || 'Company'}</h4>
                        </div>
                        <p className="text-xs text-gray-500">{slipDetail.company?.address || ''}</p>
                      </div>
                      <span className={`text-xs font-semibold px-3 py-1.5 rounded-full capitalize ${statusBadge(slipDetail.status)}`}>
                        {slipDetail.status}
                      </span>
                    </div>
                    <div className="h-px bg-indigo-200 my-3" />
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                      <div>
                        <p className="text-xs text-gray-500 mb-0.5">Employee</p>
                        <p className="text-sm font-semibold text-gray-900">{slipDetail.employee?.name}</p>
                        <p className="text-xs text-gray-400">{slipDetail.employee?.code}</p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500 mb-0.5">Department</p>
                        <p className="text-sm font-medium text-gray-900">{slipDetail.employee?.department || '-'}</p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500 mb-0.5">Designation</p>
                        <p className="text-sm font-medium text-gray-900">{slipDetail.employee?.designation || '-'}</p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-500 mb-0.5">Period</p>
                        <p className="text-sm font-medium text-gray-900">{slipDetail.month_name} {slipDetail.year}</p>
                      </div>
                    </div>
                    {(slipDetail.employee?.pan || slipDetail.employee?.uan) && (
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-2 pt-2 border-t border-indigo-100">
                        {slipDetail.employee?.pan && (
                          <div>
                            <p className="text-xs text-gray-500 mb-0.5">PAN</p>
                            <p className="text-sm font-medium text-gray-900">{slipDetail.employee.pan}</p>
                          </div>
                        )}
                        {slipDetail.employee?.uan && (
                          <div>
                            <p className="text-xs text-gray-500 mb-0.5">UAN</p>
                            <p className="text-sm font-medium text-gray-900">{slipDetail.employee.uan}</p>
                          </div>
                        )}
                        {slipDetail.employee?.bank_account && (
                          <div>
                            <p className="text-xs text-gray-500 mb-0.5">Bank A/C</p>
                            <p className="text-sm font-medium text-gray-900">{slipDetail.employee.bank_account}</p>
                          </div>
                        )}
                        {slipDetail.employee?.ifsc && (
                          <div>
                            <p className="text-xs text-gray-500 mb-0.5">IFSC</p>
                            <p className="text-sm font-medium text-gray-900">{slipDetail.employee.ifsc}</p>
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {/* Attendance Summary */}
                  <div className="flex gap-3 flex-wrap">
                    {[
                      { label: 'Working Days', value: slipDetail.working_days, color: 'bg-blue-50 text-blue-700' },
                      { label: 'Present', value: slipDetail.days_present, color: 'bg-emerald-50 text-emerald-700' },
                      { label: 'Absent', value: slipDetail.days_absent, color: 'bg-red-50 text-red-700' },
                      { label: 'Leave', value: slipDetail.days_leave, color: 'bg-amber-50 text-amber-700' },
                    ].map(item => (
                      <div key={item.label} className={`flex-1 min-w-[80px] text-center rounded-lg py-2.5 ${item.color}`}>
                        <div className="text-lg font-bold">{item.value ?? '-'}</div>
                        <div className="text-xs">{item.label}</div>
                      </div>
                    ))}
                  </div>

                  {/* Earnings & Deductions */}
                  <div className="grid md:grid-cols-2 gap-4">
                    {/* Earnings */}
                    <div className="border rounded-xl overflow-hidden">
                      <div className="bg-emerald-600 text-white px-4 py-2.5 font-semibold text-sm flex items-center gap-2">
                        <TrendingUp className="w-4 h-4" /> Earnings
                      </div>
                      <div className="divide-y">
                        {(slipDetail.earnings || []).map((e: any, i: number) => (
                          <div key={i} className="flex justify-between px-4 py-2 text-sm">
                            <span className="text-gray-700">{e.name}</span>
                            <span className="font-medium text-gray-900">{formatCurrency(e.amount)}</span>
                          </div>
                        ))}
                        <div className="flex justify-between px-4 py-2.5 bg-emerald-50 text-sm font-bold">
                          <span className="text-emerald-800">Gross Earnings</span>
                          <span className="text-emerald-800">{formatCurrency(slipDetail.total_earnings)}</span>
                        </div>
                      </div>
                    </div>

                    {/* Deductions */}
                    <div className="border rounded-xl overflow-hidden">
                      <div className="bg-red-600 text-white px-4 py-2.5 font-semibold text-sm flex items-center gap-2">
                        <TrendingDown className="w-4 h-4" /> Deductions
                      </div>
                      <div className="divide-y">
                        {(slipDetail.deductions || []).map((d: any, i: number) => (
                          <div key={i} className="flex justify-between px-4 py-2 text-sm">
                            <span className="text-gray-700">{d.name}</span>
                            <span className="font-medium text-red-600">-{formatCurrency(d.amount)}</span>
                          </div>
                        ))}
                        <div className="flex justify-between px-4 py-2.5 bg-red-50 text-sm font-bold">
                          <span className="text-red-800">Total Deductions</span>
                          <span className="text-red-800">-{formatCurrency(slipDetail.total_deductions)}</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* Net Payable Banner */}
                  <div className="bg-gradient-to-r from-indigo-600 to-indigo-700 rounded-xl p-5 text-white">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <Wallet className="w-6 h-6 opacity-80" />
                        <div>
                          <p className="text-sm font-medium opacity-80">Net Payable</p>
                          <p className="text-2xl font-bold">{formatCurrency(slipDetail.net_salary)}</p>
                        </div>
                      </div>
                      <div className="text-right text-xs opacity-80">
                        {slipDetail.payment_mode && <p>Mode: {slipDetail.payment_mode.replace('_', ' ')}</p>}
                        {slipDetail.transaction_id && <p>Txn: {slipDetail.transaction_id}</p>}
                      </div>
                    </div>
                  </div>

                  {/* Additional Details */}
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                    {slipDetail.basic_pay > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">Basic Pay</p>
                        <p className="font-semibold text-gray-900">{formatCurrency(slipDetail.basic_pay)}</p>
                      </div>
                    )}
                    {slipDetail.pf_employee > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">PF (Employee)</p>
                        <p className="font-semibold text-gray-900">{formatCurrency(slipDetail.pf_employee)}</p>
                      </div>
                    )}
                    {slipDetail.pf_employer > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">PF (Employer)</p>
                        <p className="font-semibold text-gray-900">{formatCurrency(slipDetail.pf_employer)}</p>
                      </div>
                    )}
                    {slipDetail.professional_tax > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">Professional Tax</p>
                        <p className="font-semibold text-gray-900">{formatCurrency(slipDetail.professional_tax)}</p>
                      </div>
                    )}
                    {slipDetail.tds > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">TDS</p>
                        <p className="font-semibold text-gray-900">{formatCurrency(slipDetail.tds)}</p>
                      </div>
                    )}
                    {slipDetail.bonus > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">Bonus</p>
                        <p className="font-semibold text-green-600">{formatCurrency(slipDetail.bonus)}</p>
                      </div>
                    )}
                    {slipDetail.loan_deduction > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">Loan Deduction</p>
                        <p className="font-semibold text-red-600">{formatCurrency(slipDetail.loan_deduction)}</p>
                      </div>
                    )}
                    {slipDetail.leave_deductions > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">Leave Deductions</p>
                        <p className="font-semibold text-red-600">{formatCurrency(slipDetail.leave_deductions)}</p>
                      </div>
                    )}
                    {slipDetail.overtime_pay > 0 && (
                      <div className="bg-gray-50 rounded-lg p-3">
                        <p className="text-xs text-gray-500">Overtime Pay</p>
                        <p className="font-semibold text-green-600">{formatCurrency(slipDetail.overtime_pay)}</p>
                      </div>
                    )}
                  </div>

                  {/* Action Buttons */}
                  <div className="flex gap-3 justify-end pt-3 border-t">
                    {slipDetail.status === 'pending' && (
                      <button onClick={() => approveSlip(slipDetail.id)}
                        className="px-5 py-2 bg-emerald-600 text-white rounded-lg text-sm font-medium hover:bg-emerald-700 flex items-center gap-2">
                        <CheckCircle className="w-4 h-4" /> Approve Slip
                      </button>
                    )}
                    <button onClick={() => downloadSlip(selectedSlip)}
                      className="px-5 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 flex items-center gap-2">
                      <Download className="w-4 h-4" /> Download PDF
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {/* Process Payroll Modal */}
      {showProcess && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50"
          onClick={() => setShowProcess(false)}>
          <div className="bg-white rounded-xl p-6 w-full max-w-sm m-4 shadow-xl" onClick={e => e.stopPropagation()}>
            <h3 className="font-semibold text-lg mb-4">Process Payroll</h3>
            <p className="text-sm text-gray-500 mb-4">Generate salary slips for all active employees?</p>
            <div className="flex gap-3 justify-end">
              <button onClick={() => setShowProcess(false)} className="px-4 py-2 border rounded-lg text-sm">Cancel</button>
              <button onClick={processSalary} disabled={processing}
                className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm disabled:opacity-50">
                {processing ? 'Processing...' : 'Process'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Loan Form Modal */}
      {showLoanForm && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50"
          onClick={() => setShowLoanForm(false)}>
          <div className="bg-white rounded-xl p-6 w-full max-w-md m-4 shadow-xl" onClick={e => e.stopPropagation()}>
            <h3 className="font-semibold text-lg mb-4">Apply Loan</h3>
            <div className="space-y-3">
              <select className="w-full border rounded-lg px-3 py-2 text-sm" value={loanForm.employee_id}
                onChange={e => setLoanForm(p => ({ ...p, employee_id: e.target.value }))}>
                <option value="">Select Employee</option>
                {emps.map((e: any) => <option key={e.id} value={e.id}>{e.first_name} {e.last_name}</option>)}
              </select>
              <input type="number" className="w-full border rounded-lg px-3 py-2 text-sm" placeholder="Loan Amount"
                value={loanForm.amount || ''} onChange={e => setLoanForm(p => ({ ...p, amount: parseFloat(e.target.value) }))} />
              <input type="number" className="w-full border rounded-lg px-3 py-2 text-sm" placeholder="EMI Amount"
                value={loanForm.emi || ''} onChange={e => setLoanForm(p => ({ ...p, emi: parseFloat(e.target.value) }))} />
              <input type="number" className="w-full border rounded-lg px-3 py-2 text-sm" placeholder="Interest Rate %"
                value={loanForm.interest_rate || ''} onChange={e => setLoanForm(p => ({ ...p, interest_rate: parseFloat(e.target.value) }))} />
              <input type="number" className="w-full border rounded-lg px-3 py-2 text-sm" placeholder="Total Months"
                value={loanForm.total_months} onChange={e => setLoanForm(p => ({ ...p, total_months: parseInt(e.target.value) }))} />
              <textarea className="w-full border rounded-lg px-3 py-2 text-sm" rows={2} placeholder="Reason"
                value={loanForm.reason} onChange={e => setLoanForm(p => ({ ...p, reason: e.target.value }))} />
            </div>
            <div className="flex gap-3 justify-end mt-6">
              <button onClick={() => setShowLoanForm(false)} className="px-4 py-2 border rounded-lg text-sm">Cancel</button>
              <button onClick={addLoan} className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm">Submit</button>
            </div>
          </div>
        </div>
      )}

      {/* Bonus Form Modal */}
      {showBonusForm && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50"
          onClick={() => setShowBonusForm(false)}>
          <div className="bg-white rounded-xl p-6 w-full max-w-md m-4 shadow-xl" onClick={e => e.stopPropagation()}>
            <h3 className="font-semibold text-lg mb-4">Add Bonus</h3>
            <div className="space-y-3">
              <select className="w-full border rounded-lg px-3 py-2 text-sm" value={bonusForm.employee_id}
                onChange={e => setBonusForm(p => ({ ...p, employee_id: e.target.value }))}>
                <option value="">Select Employee</option>
                {emps.map((e: any) => <option key={e.id} value={e.id}>{e.first_name} {e.last_name}</option>)}
              </select>
              <select className="w-full border rounded-lg px-3 py-2 text-sm" value={bonusForm.bonus_type}
                onChange={e => setBonusForm(p => ({ ...p, bonus_type: e.target.value }))}>
                <option value="">Select Type</option>
                <option value="performance">Performance</option>
                <option value="festival">Festival</option>
                <option value="annual">Annual</option>
                <option value="other">Other</option>
              </select>
              <input type="number" className="w-full border rounded-lg px-3 py-2 text-sm" placeholder="Amount"
                value={bonusForm.amount || ''} onChange={e => setBonusForm(p => ({ ...p, amount: parseFloat(e.target.value) }))} />
              <input type="month" className="w-full border rounded-lg px-3 py-2 text-sm"
                value={bonusForm.month} onChange={e => setBonusForm(p => ({ ...p, month: e.target.value }))} />
            </div>
            <div className="flex gap-3 justify-end mt-6">
              <button onClick={() => setShowBonusForm(false)} className="px-4 py-2 border rounded-lg text-sm">Cancel</button>
              <button onClick={addBonus} className="bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm">Submit</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
