import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import toast from 'react-hot-toast'
import { Building2, Mail, Lock, Hash, ShieldCheck, User } from 'lucide-react'

export default function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [company, setCompany] = useState('HRM-001')
  const [busy, setBusy] = useState(false)
  const { login, user } = useAuth()
  const nav = useNavigate()

  // If already logged in, bounce to the right home
  useEffect(() => {
    if (user) nav(user.role === 'admin' ? '/dashboard' : '/me', { replace: true })
  }, [user])

  const doLogin = async (em: string, pw: string, co: string) => {
    if (!em || !pw || !co) { toast.error('All fields are required'); return }
    setBusy(true)
    try {
      const u = await login(em, pw, co)
      toast.success(`Welcome, ${u.employee_name || u.email}`)
      nav(u.role === 'admin' ? '/dashboard' : '/me', { replace: true })
    } catch (err: any) {
      toast.error(err?.response?.data?.error || 'Login failed')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-950 via-indigo-900 to-indigo-800 p-4">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-2xl p-8">
        <div className="text-center mb-6">
          <div className="w-16 h-16 bg-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
            <Building2 className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">HRM Software</h1>
          <p className="text-sm text-gray-500 mt-1">Complete Human Resource Management</p>
        </div>

        <form onSubmit={e => { e.preventDefault(); doLogin(email, password, company) }} className="space-y-4">
          <Field icon={Hash} label="Company Code">
            <input value={company} onChange={e => setCompany(e.target.value)} placeholder="e.g. HRM-001"
              className="w-full pl-9 pr-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none" />
          </Field>
          <Field icon={Mail} label="Email">
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@company.com"
              className="w-full pl-9 pr-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none" />
          </Field>
          <Field icon={Lock} label="Password">
            <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="••••••••"
              className="w-full pl-9 pr-3 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none" />
          </Field>
          <button type="submit" disabled={busy}
            className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-lg text-sm disabled:opacity-50">
            {busy ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-5 pt-4 border-t border-gray-200 space-y-2">
          <p className="text-xs text-center text-gray-400 mb-2">Demo logins</p>
          <button type="button" disabled={busy} onClick={() => doLogin('admin@hrm.com', 'admin123', 'HRM-001')}
            className="w-full py-2 bg-emerald-500 hover:bg-emerald-600 text-white font-medium rounded-lg text-sm flex items-center justify-center gap-2 disabled:opacity-50">
            <ShieldCheck className="w-4 h-4" /> Login as Admin
          </button>
          <button type="button" disabled={busy} onClick={() => doLogin('sunita.sharma@school.edu', 'password123', 'HRM-001')}
            className="w-full py-2 bg-indigo-100 hover:bg-indigo-200 text-indigo-700 font-medium rounded-lg text-sm flex items-center justify-center gap-2 disabled:opacity-50">
            <User className="w-4 h-4" /> Login as Employee
          </button>
        </div>
      </div>
    </div>
  )
}

function Field({ icon: Icon, label, children }: any) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <div className="relative">
        <Icon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
        {children}
      </div>
    </div>
  )
}
