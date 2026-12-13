import { useState } from 'react'
import { CATEGORIES } from '../lib/rules'

const BLANK = {
  event_code: '', name: '', venue: '', category: 'concert', date_time: '', ticket_price: '', seats_available: '',
}

// datetime-local inputs want "YYYY-MM-DDTHH:mm"
const toInputDate = (value) => (value ? value.slice(0, 16) : '')

export default function EventForm({ initial, onSubmit, onCancel }) {
  const [form, setForm] = useState(
    initial ? { ...initial, date_time: toInputDate(initial.date_time) } : BLANK,
  )
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  async function handleSubmit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      await onSubmit({
        event_code: form.event_code,
        name: form.name,
        venue: form.venue,
        category: form.category,
        date_time: form.date_time,
        ticket_price: Number(form.ticket_price),
        seats_available: Number(form.seats_available),
      })
      if (!initial) setForm(BLANK)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const input = (key, label, props = {}) => (
    <div>
      <label className="label" htmlFor={`ev-${key}`}>{label}</label>
      <input id={`ev-${key}`} required className="input" value={form[key]} onChange={set(key)} {...props} />
    </div>
  )

  return (
    <form onSubmit={handleSubmit} className="grid gap-3 sm:grid-cols-2">
      {input('event_code', 'Event code', { placeholder: 'e.g. CON-ARJ-01' })}
      {input('name', 'Name')}
      {input('venue', 'Venue')}
      <div>
        <label className="label" htmlFor="ev-category">Category</label>
        <select id="ev-category" className="input capitalize" value={form.category} onChange={set('category')}>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>
      {input('date_time', 'Date and time', { type: 'datetime-local' })}
      <div className="grid grid-cols-2 gap-3">
        {input('ticket_price', 'Price ₹', { type: 'number', min: 0, step: '0.01' })}
        {input('seats_available', 'Seats', { type: 'number', min: 0, step: 1 })}
      </div>
      {error && <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700 sm:col-span-2">{error}</p>}
      <div className="flex justify-end gap-2 sm:col-span-2">
        {onCancel && <button type="button" className="btn-ghost" onClick={onCancel}>Cancel</button>}
        <button type="submit" className="btn-primary" disabled={busy}>
          {busy ? 'Saving…' : initial ? 'Save changes' : 'Add event'}
        </button>
      </div>
    </form>
  )
}
