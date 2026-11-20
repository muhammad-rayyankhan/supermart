/** Created at: Nov 13, 2026
 *  Last edited at: Nov 20, 2026
 *  Purpose: Displays the Supermart dashboard using live backend data
 */

import { useEffect, useState } from 'react'
import './Dashboard.css'

// Represents the authenticated staff member.
type User = {
  id: number
  full_name: string
  email: string
  role: string
  is_active: boolean
}

// Represents a replenishment request.
type ReplenishmentRequest = {
  id: number
  product_id: number
  source_location_id: number
  destination_location_id: number
  quantity: number
  requested_by: number
  reviewed_by: number | null
  status: string
  notes: string | null
}

// Represents a stock balance.
type StockBalance = {
  id: number
  product_id: number
  location_id: number
  quantity: number
}

type DashboardProps = {
  user: User
  onLogout: () => void
}

function Dashboard({ user, onLogout }: DashboardProps) {
  const [requests, setRequests] = useState<ReplenishmentRequest[]>([])
  const [balances, setBalances] = useState<StockBalance[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Retrieves dashboard information from the FastAPI backend.
  useEffect(() => {
    async function loadDashboard() {
      const token = sessionStorage.getItem('access_token')

      if (!token) {
        setError('Your session has expired. Please log in again.')
        setLoading(false)
        return
      }

      try {
        const headers = {
          Authorization: `Bearer ${token}`,
        }

        const [requestResponse, balanceResponse] = await Promise.all([
          fetch('/api/v1/replenishment-requests/', { headers }),
          fetch('/api/v1/stock-balances/', { headers }),
        ])

        if (!requestResponse.ok || !balanceResponse.ok) {
          throw new Error('Unable to load dashboard information.')
        }

        const requestData = await requestResponse.json()
        const balanceData = await balanceResponse.json()

        setRequests(requestData)
        setBalances(balanceData)
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : 'Something went wrong while loading the dashboard.',
        )
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [])

  // Calculates request totals for the dashboard cards.
  const pendingCount = requests.filter(
    (request) => request.status === 'pending',
  ).length

  const approvedCount = requests.filter(
    (request) => request.status === 'approved',
  ).length

  const fulfilledCount = requests.filter(
    (request) => request.status === 'fulfilled',
  ).length

  const roleNames: Record<string, string> = {
    shelf_staff: 'Shelf Staff',
    supervisor: 'Supervisor',
    store_staff: 'Store Staff',
  }

  return (
    <main className="dashboard-page">
      {/* Sidebar */}
      <aside className="dashboard-sidebar">
        <div className="dashboard-brand">
          <div className="dashboard-logo">S</div>
          <span>SUPERMART</span>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-label">WORKSPACE</p>

          <div className="sidebar-link active">
            <span>▦</span>
            Dashboard
          </div>

          <div className="sidebar-link">
            <span>▤</span>
            Replenishment Requests
          </div>

          <div className="sidebar-link">
            <span>▣</span>
            Stock Overview
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="sidebar-user">
            <div className="user-avatar">
              {user.full_name.charAt(0).toUpperCase()}
            </div>

            <div>
              <strong>{user.full_name}</strong>
              <span>{roleNames[user.role] ?? user.role}</span>
            </div>
          </div>

          <button className="logout-button" onClick={onLogout}>
            ↪ Sign out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <section className="dashboard-content">
        <header className="dashboard-header">
          <div>
            <p className="dashboard-date">SUPERMART WORKSPACE</p>
            <h1>Dashboard</h1>
            <p className="dashboard-subtitle">
              Welcome back, {user.full_name}.
            </p>
          </div>

          <div className="header-role">
            {roleNames[user.role] ?? user.role}
          </div>
        </header>

        {loading ? (
          <div className="dashboard-message">
            Loading dashboard information...
          </div>
        ) : error ? (
          <div className="dashboard-error">{error}</div>
        ) : (
          <>
            {/* Statistics */}
            <div className="dashboard-stats">
              <div className="stat-card">
                <div className="stat-icon green">▣</div>
                <p>Stock Records</p>
                <h2>{balances.length}</h2>
                <span>Product-location balances</span>
              </div>

              <div className="stat-card">
                <div className="stat-icon blue">▤</div>
                <p>Total Requests</p>
                <h2>{requests.length}</h2>
                <span>Replenishment requests</span>
              </div>

              <div className="stat-card">
                <div className="stat-icon orange">◷</div>
                <p>Pending Requests</p>
                <h2>{pendingCount}</h2>
                <span>Awaiting review</span>
              </div>

              <div className="stat-card">
                <div className="stat-icon purple">✓</div>
                <p>Approved Requests</p>
                <h2>{approvedCount}</h2>
                <span>Awaiting fulfillment</span>
              </div>
            </div>

            {/* Request table */}
            <section className="request-section">
              <div className="section-heading">
                <div>
                  <h2>Replenishment Requests</h2>
                  <p>Recent activity in your system</p>
                </div>

                <span className="request-count">
                  {requests.length} requests
                </span>
              </div>

              {requests.length === 0 ? (
                <div className="empty-state">
                  No replenishment requests found.
                </div>
              ) : (
                <div className="table-wrapper">
                  <table className="request-table">
                    <thead>
                      <tr>
                        <th>Request ID</th>
                        <th>Product ID</th>
                        <th>Quantity</th>
                        <th>Source</th>
                        <th>Destination</th>
                        <th>Status</th>
                      </tr>
                    </thead>

                    <tbody>
                      {requests.map((request) => (
                        <tr key={request.id}>
                          <td>#{request.id}</td>
                          <td>{request.product_id}</td>
                          <td>{request.quantity}</td>
                          <td>{request.source_location_id}</td>
                          <td>{request.destination_location_id}</td>
                          <td>
                            <span
                              className={`status-badge ${request.status}`}
                            >
                              {request.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            {/* Fulfilled request summary */}
            <div className="completion-card">
              <div>
                <h3>Fulfillment Overview</h3>
                <p>Requests successfully completed.</p>
              </div>

              <strong>{fulfilledCount}</strong>
            </div>
          </>
        )}
      </section>
    </main>
  )
}

export default Dashboard