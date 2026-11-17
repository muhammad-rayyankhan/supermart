/** Created at: Nov 13, 2026
 *  Last edited at: Nov 17, 2026
 *  Purpose: Displays the Supermart dashboard using live backend data
 */

import { useEffect, useState } from 'react'
import './Dashboard.css'

// Represents the authenticated staff member
type User = {
    id: number
    full_name: string
    email: string
    role: string
    is_active: boolean
}

// Represents a replenishment request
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

// Represents a stock balance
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
    const [error, setError] = useState(``)

    // Retrieve dashboard information from the FastAPI backend
    useEffect(() => {
        async function loadDashboard() {
            const token = sessionStorage.getItem('access_token')

            if(!token){
                setError('Your session is expired. Log in again')
                setLoading(false)
                return
            }

            try {
                const headers = {
                    Authorization: `Bearer ${token}`
                }

                const [requestResponse, balanceResponse] = await Promise.all([
                    fetch('/api/v1/replenishment-requests/', { headers }),
                    fetch('/api/v1/stock-balances/', { headers }),
                ])

                if(!requestResponse.ok || !balanceResponse.ok) {
                    throw new Error('Unable to load dashboard information')
                }

                const requestData = await requestResponse.json()
                const balanceData = await balanceResponse.json()

                setRequests(requestData)
                setBalances(balanceData)
            } catch (err) {
                setError(
                    err instanceof Error
                        ? err.message
                        : 'Something went wrong while loading the dashboard',
                )
            } finally {
                setLoading(false)
            }   
        }

        loadDashboard()
    }, [])

    // Calculates request totals for the dashboard cards
    const pendingCount = requests.filter(
        (request) => request.status === 'pending',
    ).length

    const approvedCount = requests.filter(
        (request) => request.status === 'approved',
    ).length

    const fulfilledCount = requests.filter(
        (request) => request.status === 'fulfilled',
    ).length

    const roleNames = user.role.split('_').map((word) => word.charAt(0).toUpperCase() + word.slice(1)).join(' ')

    return(
        <main className='dashboard-page'>
            {/* Sidebar */}
            <aside className='dashboard-sidebar'>
                <div className='dashboard-brand'>
                    <div className='dashboard-logo'>S</div>
                    <span>SUPERMART</span>
                </div>

                <div className='sidebar-section'>
                    <p className='sidebar-level'>WORKSPACE</p>

                    <div className='sidebar-link active'>
                        Dashboard
                    </div>

                    <div className='sidebar-link'>
                        Replenishment Requests
                    </div>

                    <div className='sidebar-link'>
                        Stock Overview
                    </div>
                </div>

                <div className='sidebar-bottom'>
                    <div className='sidebar-user'>
                        <div className='user-avatar'>
                            {user.full_name.charAt(0).toUpperCase()}
                        </div>

                        <div>
                            <strong>{user.full_name}</strong>
                            <span>{roleNames}</span>
                        </div>
                    </div>

                    <button className='logout-button' onClick={onLogout}>Sign out</button>
                </div>
            </aside>

            {/* Main content */}
            <section className='dashboard-content'>
                <header className='dashboard-header'>
                    <div>
                        <p className='dashboard_date'>SUPERMART WORKSPACE</p>
                        <h1>Dashboard</h1>
                        <p className='dashboard-subtitle'>
                            Welcome back, {user.full_name}.
                        </p>
                    </div>

                    <div className='header-role'>
                        {roleNames}
                    </div>
                </header>

                {loading ? (
                    <div className='dashboard-message'>
                        Loading dashboard information..
                    </div>
                )}
            </section>
        </main>
    )
}