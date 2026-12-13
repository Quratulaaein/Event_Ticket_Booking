import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import CategoryBadge from '../components/CategoryBadge'
import EventForm from '../components/EventForm'
import { useToast } from '../components/Toast'
import { formatDateTime, formatPrice } from '../lib/rules'

function AddSeats({ event, onAdded }) {
  const [seats, setSeats] = useState('')
  const notify = useToast()

  async function submit(e) {
    e.preventDefault()
    try {
      const updated = await api.addSeats(event.id, Number(seats))
      setSeats('')
      onAdded(updated)
      notify(`Added ${seats} seats to ${event.name}`)
    } catch (err) {
      notify(err.message, 'error')
    }
  }

  return (
    <form onSubmit={submit} className="flex gap-1">
      <input aria-label={`Seats to add to ${event.name}`} type="number" min="1" step="1" required
        className="input !w-20 !py-1" placeholder="+50" value={seats} onChange={(e) => setSeats(e.target.value)} />
      <button className="btn-ghost !px-2 !py-1">Add</button>
    </form>
  )
}

export default function AdminPage() {
  const notify = useToast()
  const [events, setEvents] = useState([])
  const [editing, setEditing] = useState(null)

  const load = useCallback(() => api.listEvents().then(setEvents).catch((err) => notify(err.message, 'error')), [notify])
  useEffect(() => { load() }, [load])

  const replace = (updated) => setEvents((current) => current.map((e) => (e.id === updated.id ? updated : e)))

  async function create(data) {
    await api.createEvent(data)
    notify('Event added')
    load()
  }

  async function update(data) {
    replace(await api.updateEvent(editing.id, data))
    setEditing(null)
    notify('Event updated')
  }

  async function remove(event) {
    if (!window.confirm(`Delete "${event.name}"? This also removes its bookings.`)) return
    try {
      await api.deleteEvent(event.id)
      setEvents((current) => current.filter((e) => e.id !== event.id))
      notify('Event deleted')
    } catch (err) {
      notify(err.message, 'error')
    }
  }

  return (
    <div className="space-y-8">
      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-xl font-bold">{editing ? `Edit ${editing.name}` : 'Add a new event'}</h1>
        <div className="mt-4">
          {editing ? (
            <EventForm key={editing.id} initial={editing} onSubmit={update} onCancel={() => setEditing(null)} />
          ) : (
            <EventForm onSubmit={create} />
          )}
        </div>
      </section>

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <h2 className="border-b border-slate-200 px-6 py-4 text-lg font-semibold">Upcoming events ({events.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-6 py-3">Event</th>
                <th className="px-3 py-3">When</th>
                <th className="px-3 py-3">Price</th>
                <th className="px-3 py-3">Seats</th>
                <th className="px-3 py-3">Add seats</th>
                <th className="px-6 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.map((e) => (
                <tr key={e.id} className="align-middle">
                  <td className="px-6 py-3">
                    <div className="font-medium">{e.name}</div>
                    <div className="mt-1 flex items-center gap-2 text-xs text-slate-500">
                      <CategoryBadge category={e.category} /> <span className="font-mono">{e.event_code}</span>
                    </div>
                  </td>
                  <td className="px-3 py-3 text-slate-600">{formatDateTime(e.date_time)}</td>
                  <td className="px-3 py-3">{formatPrice(e.ticket_price)}</td>
                  <td className="px-3 py-3">{e.seats_available}</td>
                  <td className="px-3 py-3"><AddSeats event={e} onAdded={replace} /></td>
                  <td className="space-x-2 whitespace-nowrap px-6 py-3 text-right">
                    <button className="btn-ghost !px-3 !py-1" onClick={() => setEditing(e)}>Edit</button>
                    <button className="btn-danger !px-3 !py-1" onClick={() => remove(e)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
