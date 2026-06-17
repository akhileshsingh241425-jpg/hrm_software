import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import MainLayout from './components/layout/MainLayout'
import LoginPage from './pages/LoginPage'
import HRMDashboard from './pages/hrm/HRMDashboard'
import AIDashboard from './pages/hrm/AIDashboard'
import EmployeeList from './pages/hrm/EmployeeList'
import EmployeeForm from './pages/hrm/EmployeeForm'
import EmployeeDetail from './pages/hrm/EmployeeDetail'
import LeaveManagement from './pages/hrm/LeaveManagement'
import AttendancePage from './pages/hrm/AttendancePage'
import PayrollPage from './pages/hrm/PayrollPage'
import DepartmentPage from './pages/hrm/DepartmentPage'
import RecruitmentPage from './pages/hrm/RecruitmentPage'
import PerformancePage from './pages/hrm/PerformancePage'
import ExpensePage from './pages/hrm/ExpensePage'
import ExitPage from './pages/hrm/ExitPage'
import ReportsPage from './pages/hrm/ReportsPage'
import MyDashboard from './pages/hrm/MyDashboard'

function Protected({ children, adminOnly = false }: { children: JSX.Element; adminOnly?: boolean }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="min-h-screen flex items-center justify-center text-gray-400">Loading...</div>
  if (!user) return <Navigate to="/login" replace />
  if (adminOnly && user.role !== 'admin') return <Navigate to="/me" replace />
  return children
}

function HomeRedirect() {
  const { user, loading } = useAuth()
  if (loading) return <div className="min-h-screen flex items-center justify-center text-gray-400">Loading...</div>
  if (!user) return <Navigate to="/login" replace />
  return <Navigate to={user.role === 'admin' ? '/dashboard' : '/me'} replace />
}

const Admin = ({ children }: { children: JSX.Element }) => <Protected adminOnly>{children}</Protected>

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<Protected><MainLayout /></Protected>}>
          <Route index element={<HomeRedirect />} />
          <Route path="me" element={<MyDashboard />} />
          <Route path="dashboard" element={<Admin><HRMDashboard /></Admin>} />
          <Route path="employees" element={<Admin><EmployeeList /></Admin>} />
          <Route path="employees/new" element={<Admin><EmployeeForm /></Admin>} />
          <Route path="employees/:id" element={<Admin><EmployeeDetail /></Admin>} />
          <Route path="employees/:id/edit" element={<Admin><EmployeeForm /></Admin>} />
          <Route path="departments" element={<Admin><DepartmentPage /></Admin>} />
          <Route path="leave" element={<Admin><LeaveManagement /></Admin>} />
          <Route path="attendance" element={<Admin><AttendancePage /></Admin>} />
          <Route path="payroll" element={<Admin><PayrollPage /></Admin>} />
          <Route path="recruitment" element={<Admin><RecruitmentPage /></Admin>} />
          <Route path="performance" element={<Admin><PerformancePage /></Admin>} />
          <Route path="expenses" element={<Admin><ExpensePage /></Admin>} />
          <Route path="exit" element={<Admin><ExitPage /></Admin>} />
          <Route path="reports" element={<Admin><ReportsPage /></Admin>} />
          <Route path="ai" element={<Admin><AIDashboard /></Admin>} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  )
}
