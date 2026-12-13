import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import CategoryBadge from '../components/CategoryBadge'
import { useToast } from '../components/Toast'
import { canCancel, formatDateTime, formatPrice } from '../lib/rules'

export default function MyBookingsPage() {
  const notify = useToast()
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [cancelling, setCancelling] = useState(null)

  useEffect(() => {
    api.myBookings()
      .then(setBookings)
      .catch((err) => notify(err.message, 'error'))
      .finally(() => setLoading(false))
  }, [notify])

  async function cancel(booking) {
    if (!window.confirm(`Cancel ${booking.tickets} ticket(s) for ${booking.event.name}?`)) return
    setCancelling(booking.id)
    try {
      const updated = await api.cancelBooking(booking.id)
      setBookings((current) => current.map((b) => (b.id === updated.id ? updated : b)))
      notify('Booking cancelled. Your seats were released.')
    } catch (err) {
      notify(err.message, 'error')
    } finally {
      setCancelling(null)
    }
  }

  if (loading) return <div className="h-40 animate-pulse rounded-2xl bg-slate-200" />

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold">My bookings</h1>
      {bookings.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center text-slate-500">
          You haven&apos;t booked anything yet. <Link to="/" className="font-semibold text-indigo-600">Browse events</Link>
        </div>
      ) : (
        <ul className="space-y-3">
          {bookings.map((b) => (
            <li key={b.id} className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <CategoryBadge category={b.event.category} />
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
                    b.status === 'confirmed' ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-200 text-slate-600'
                  }`}>{b.status}</span>
                </div>
                <h2 className="mt-2 font-semibold">{b.event.name}</h2>
                <p className="text-sm text-slate-500">{formatDateTime(b.event.date_time)} · {b.event.venue}</p>
                <p className="mt-1 text-xs text-slate-400">Booked on {formatDateTime(b.booked_at)}</p>
              </div>
              <div className="flex items-center gap-4 sm:text-right">
                <div>
                  <p className="text-lg font-bold">{formatPrice(b.total_price)}</p>
                  <p className="text-xs text-slate-500">{b.tickets} ticket{b.tickets > 1 ? 's' : ''}</p>
                </div>
                {canCancel(b) && (
                  <button className="btn-ghost text-rose-600" disabled={cancelling === b.id} onClick={() => cancel(b)}>
                    {cancelling === b.id ? 'Cancelling…' : 'Cancel'}
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
