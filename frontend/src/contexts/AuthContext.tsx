import { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { authApi } from '../services/api'

export interface User {
  id: string
  email: string
  role: 'admin' | 'employee'
  employee_id?: string | null
  employee_name?: string | null
  employee_code?: string | null
  department?: string | null
  job_title?: string | null
  photo_url?: string | null
  company_id?: string
  company_code?: string
  company_name?: string
}

interface AuthCtx {
  user: User | null
  loading: boolean
  login: (email: string, password: string, companyCode: string) => Promise<User>
  logout: () => void
}

const AuthContext = createContext<AuthCtx>({} as AuthCtx)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const t = localStorage.getItem('token')
    if (t) {
      authApi.me()
        .then(r => setUser(r.data.data))
        .catch(() => { localStorage.removeItem('token') })
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  const login = async (email: string, password: string, companyCode: string) => {
    localStorage.setItem('company_code', companyCode)
    const res = await authApi.login({ email, password, company_code: companyCode })
    localStorage.setItem('token', res.data.access_token)
    if (res.data.user?.company_code) localStorage.setItem('company_code', res.data.user.company_code)
    setUser(res.data.user)
    return res.data.user as User
  }

  const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('company_code')
    setUser(null)
  }

  return <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
