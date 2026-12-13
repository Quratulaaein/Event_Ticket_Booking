import { useState } from 'react'
import { formatPrice, maxTickets } from '../lib/rules'

export default function BookingModal({ event, onClose, onConfirm }) {
  const [tickets, setTickets] = useState(1)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const limit = maxTickets(event)

  async function confirm() {
    setBusy(true)
    setError('')
    try {
      await onConfirm(event, tickets)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-slate-900/50 p-4" role="dialog" aria-modal="true">
      <div className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-2xl">
        <h2 className="text-lg font-semibold">Book tickets</h2>
        <p className="mt-1 text-sm text-slate-500">{event.name}</p>

        <div className="mt-5 flex items-center justify-center gap-4">
          <button className="btn-ghost h-10 w-10 !p-0 text-lg" aria-label="One less ticket"
            disabled={tickets <= 1} onClick={() => setTickets(tickets - 1)}>−</button>
          <span className="w-12 text-center text-3xl font-bold" data-testid="ticket-count">{tickets}</span>
          <button className="btn-ghost h-10 w-10 !p-0 text-lg" aria-label="One more ticket"
            disabled={tickets >= limit} onClick={() => setTickets(tickets + 1)}>+</button>
        </div>
        <p className="mt-2 text-center text-xs text-slate-500">Up to {limit} tickets in one booking</p>

        <div className="mt-5 flex items-center justify-between rounded-lg bg-slate-50 px-4 py-3 text-sm">
          <span className="text-slate-500">Total</span>
          <span className="text-lg font-bold">{formatPrice(Math.round(event.ticket_price * tickets * 100) / 100)}</span>
        </div>

        {error && <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}

        <div className="mt-6 flex justify-end gap-2">
          <button className="btn-ghost" onClick={onClose} disabled={busy}>Close</button>
          <button className="btn-primary" onClick={confirm} disabled={busy}>
            {busy ? 'Booking…' : `Confirm ${tickets} ticket${tickets > 1 ? 's' : ''}`}
          </button>
        </div>
      </div>
    </div>
  )
}
