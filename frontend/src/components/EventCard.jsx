import { bookingBlockReason, formatDateTime, formatPrice } from '../lib/rules'
import CategoryBadge from './CategoryBadge'

export default function EventCard({ event, onBook }) {
  const blocked = bookingBlockReason(event)
  const fewLeft = !blocked && event.seats_available <= 10

  return (
    <article className="group flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-lg">
      <div className="flex items-start justify-between gap-2">
        <CategoryBadge category={event.category} />
        <span className="font-mono text-xs text-slate-400">{event.event_code}</span>
      </div>
      <h3 className="mt-3 text-lg font-semibold leading-snug text-slate-900">{event.name}</h3>
      <p className="mt-1 text-sm text-slate-500">📍 {event.venue}</p>
      <p className="text-sm text-slate-500">🗓️ {formatDateTime(event.date_time)}</p>

      <div className="mt-auto flex items-end justify-between pt-5">
        <div>
          <p className="text-xl font-bold text-slate-900">{formatPrice(event.ticket_price)}</p>
          <p className={`text-xs ${fewLeft ? 'font-semibold text-rose-600' : 'text-slate-500'}`}>
            {event.seats_available === 0 ? 'No seats left' : `${event.seats_available} seats left`}
          </p>
        </div>
        <button className="btn-primary" disabled={Boolean(blocked)} onClick={() => onBook(event)}>
          {blocked ?? 'Book'}
        </button>
      </div>
    </article>
  )
}
