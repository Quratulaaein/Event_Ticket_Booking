import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import BookingModal from '../components/BookingModal'
import EventCard from '../components/EventCard'
import SearchFilters, { EMPTY_FILTERS } from '../components/SearchFilters'
import { useToast } from '../components/Toast'

// Date inputs give whole days, so widen them to cover the full day.
function toSearchParams(filters) {
  return {
    ...filters,
    date_from: filters.date_from ? `${filters.date_from}T00:00:00` : '',
    date_to: filters.date_to ? `${filters.date_to}T23:59:59` : '',
  }
}

export default function EventsPage() {
  const notify = useToast()
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [booking, setBooking] = useState(null)

  const load = useCallback(async (activeFilters) => {
    setLoading(true)
    setError('')
    try {
      setEvents(await api.searchEvents(toSearchParams(activeFilters)))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load(EMPTY_FILTERS) }, [load])

  async function confirmBooking(event, tickets) {
    const result = await api.book(event.id, tickets)
    setEvents((current) => current.map((e) => (e.id === event.id ? result.event : e)))
    setBooking(null)
    notify(`Booked ${tickets} ticket${tickets > 1 ? 's' : ''} for ${event.name}`)
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl bg-gradient-to-br from-indigo-600 to-fuchsia-600 px-6 py-10 text-white shadow-lg sm:px-10">
        <h1 className="text-3xl font-extrabold sm:text-4xl">Find your next live moment</h1>
        <p className="mt-2 max-w-xl text-indigo-100">
          Concerts, conferences, matches and plays. Pick your seats in a couple of taps.
        </p>
      </section>

      <SearchFilters
        filters={filters}
        onChange={setFilters}
        onSearch={() => load(filters)}
        onReset={() => { setFilters(EMPTY_FILTERS); load(EMPTY_FILTERS) }}
      />

      {error && <p className="rounded-lg bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}

      {loading ? (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => <div key={i} className="h-52 animate-pulse rounded-2xl bg-slate-200" />)}
        </div>
      ) : events.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center text-slate-500">
          No upcoming events match your search.
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => <EventCard key={event.id} event={event} onBook={setBooking} />)}
        </div>
      )}

      {booking && <BookingModal event={booking} onClose={() => setBooking(null)} onConfirm={confirmBooking} />}
    </div>
  )
}
