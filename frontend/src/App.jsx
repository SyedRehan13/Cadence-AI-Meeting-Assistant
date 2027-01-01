import React, { lazy, Suspense } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext.jsx'
import Login from './pages/Login.jsx'
import Signup from './pages/Signup.jsx'
import WorkspaceLayout from './components/WorkspaceLayout.jsx'
import PageSkeleton from './components/PageSkeleton.jsx'

const NewMeeting = lazy(() => import('./pages/NewMeeting.jsx'))
const PastMeetings = lazy(() => import('./pages/PastMeetings.jsx'))
const Dashboard = lazy(() => import('./pages/Dashboard.jsx'))
const Projects = lazy(() => import('./pages/Projects.jsx'))
const Account = lazy(() => import('./pages/Account.jsx'))
const EmployeeFollowups = lazy(() => import('./pages/EmployeeFollowups.jsx'))
const FollowUps = lazy(() => import('./pages/FollowUps.jsx'))

function PrivateRoute({ children, pmOnly = false, employeeOnly = false }) {
  const { user, loading } = useAuth()
  if (loading) return <PageSkeleton label="Checking your session" />
  if (!user) return <Navigate to="/login" replace />
  if (pmOnly && user.role !== 'pm') return <Navigate to="/dashboard" replace />
  if (employeeOnly && user.role !== 'employee') return <Navigate to="/dashboard" replace />
  return children
}

function AppRoutes() {
  const { user } = useAuth()
  return (
    <WorkspaceLayout>
      <Suspense fallback={<PageSkeleton label="Loading page" />}><Routes>
        <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <Login />} />
        <Route path="/signup" element={user ? <Navigate to="/dashboard" /> : <Signup />} />
        <Route path="/dashboard" element={<PrivateRoute><Dashboard /></PrivateRoute>} />
        <Route path="/past-meetings" element={<PrivateRoute><PastMeetings /></PrivateRoute>} />
        <Route path="/account" element={<PrivateRoute><Account /></PrivateRoute>} />
        <Route path="/follow-ups" element={<PrivateRoute pmOnly><FollowUps /></PrivateRoute>} />
        <Route path="/my-follow-ups" element={<PrivateRoute employeeOnly><EmployeeFollowups /></PrivateRoute>} />
        <Route path="/new-meeting" element={<PrivateRoute pmOnly><NewMeeting /></PrivateRoute>} />
        <Route path="/projects" element={<PrivateRoute pmOnly><Projects /></PrivateRoute>} />
        <Route path="*" element={<Navigate to={user ? '/dashboard' : '/login'} />} />
      </Routes></Suspense>
    </WorkspaceLayout>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  )
}
