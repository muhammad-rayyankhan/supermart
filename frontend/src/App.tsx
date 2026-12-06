/*
Last edited at: Dec 6, 2026
Purpose: Provides the Supermart staff login interface and authentication.
*/

import { useState } from 'react'
import Dashboard from './Dashboard'
import './App.css'

type User = {
  id : number
  full_name : string
  email : string
  role : string
  is_active : boolean
} 

// Restores the authenticated user when the page is refreshed
function getStoredUser(): User | null {
  const token = sessionStorage.getItem('access_token')
  const storedUser = sessionStorage.getItem('user')

  if (!token || !storedUser) {
    return null
  }

  try {
    const parsedUser = JSON.parse(storedUser) as User

    if (
      typeof parsedUser.id !== 'number' ||
      typeof parsedUser.full_name !== 'string' ||
      typeof parsedUser.email !== 'string' ||
      typeof parsedUser.role !== 'string' ||
      parsedUser.is_active !== true
    ) {
      return null
    }

    return parsedUser
  } catch {
    return null
  }
}

function App() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [user, setUser] = useState<User | null>(getStoredUser)

  // Authenticates the staff member through the FastAPI backend
  async function handleLogin(
    event : Parameters<
      NonNullable<React.ComponentProps<'form'>['onSubmit']>
    >[0],
  ) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const response = await fetch('/api/v1/auth/login', {
        method: 'POST',
        headers : {
          'Content-Type': 'application/json',
        },
        body : JSON.stringify({ email, password }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Invalid email or password')
      }

      if (!data.access_token || !data.user) {
        throw new Error('Invalid authentication response from server')
      }

      sessionStorage.setItem('access_token', data.access_token)
      sessionStorage.setItem('user_role', data.user_role)
      sessionStorage.setItem('user', JSON.stringify(data.user))

      setUser(data.user)
      setPassword('')
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong.',
      )
    } finally {
      setLoading(false)
    }
  }

  // Clears the authenticated session
  function handleLogout() {
    sessionStorage.removeItem('access_token')
    sessionStorage.removeItem('user_role')
    sessionStorage.removeItem('user')

    setUser(null)
    setPassword('')
    setError('')
  }

  // Display the dashboard after successful authentication
  if (user) {
    return <Dashboard user={user} onLogout={handleLogout} />
  }

  return (
    <main className="login-page">
      <div className="login-layout">

        {/* Left-side branding panel */}
        <section className="welcome-panel">
          <div className="brand">
            <div className="brand-logo">S</div>
            <span>SUPERMART</span>
          </div>

          <div className="welcome-content">
            <span className="eyebrow">
              INVENTORY MANAGEMENT SYSTEM
            </span>

            <h1>
              Smarter stock
              <br />
              <span>Smoother operation.</span>
            </h1>

            <p>
              Manage inventory replenishment, coordinate your staff, and keep every shelf ready for business
            </p>

            <div className="feature-list">
              <div className="feature-item">
                - Real-time stock management
              </div>

              <div className="feature-item">
                - Streamlined approval workflow
              </div>

              <div className="feature-item">
                - Centralized staff operations
              </div>
            </div>
          </div>

          <div className="panel-footer">
            <span>SUPERMART STOCK REPLENISHMENT SYSTEM</span>
            <span>VERSION 1.0</span>
          </div>  
        </section>

        {/* Right-side login form */}
        <section className="form-panel">
          <div className="login-card">

            <div className="mobile-brand">
              <div className="brand-logo">S</div>
              <span>SUPERMART</span>
            </div>

            <div className="login-heading">
              <span className="eyebrow">STAFF PORTAL</span>
              <h2>Welcome back</h2>
              <p>
                Enter your credentials to access your account.
              </p>
            </div>

            <form onSubmit={handleLogin}>
              <div className="form-group">
                <label htmlFor="email">Email address</label>

                <input
                  id="email"
                  type="email"
                  placeholder="name@email.com"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  autoComplete="username"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="password">Password</label>

                <input
                  id="password"
                  type="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  autoComplete="current-password"
                  required
                />
              </div>

              {error && (
                <div className="error-message">
                  {error}
                </div>
              )}

              <button type="submit" disabled={loading}>
                {loading ? 'Signing in ...' : 'Sign in to your account'}
                <span>→</span>
              </button>
            </form>

            <div className="security-note">
              <p>
                Secure access for authorized Supermart staff only.
              </p>
            </div>

          </div>

          <p className="copyright">
            © 2026 Supermart. All rights reserved
          </p>
        </section>

      </div>
    </main>
  )
}

export default App