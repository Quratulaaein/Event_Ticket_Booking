// Pure UI rules, mirrored from the backend so the interface can disable
// actions before the user even tries them. The backend stays the source of truth.

export const MAX_TICKETS_PER_BOOKING = 10

const hasStarted = (event, now) => new Date(event.date_time) <= now

/** Why an event cannot be booked right now, or null if it can. */
export function bookingBlockReason(event, now = new Date()) {
  if (hasStarted(event, now)) return 'Already started'
  if (event.seats_available <= 0) return 'Sold out'
  return null
}

export function maxTickets(event) {
  return Math.min(MAX_TICKETS_PER_BOOKING, event.seats_available)
}

export function canCancel(booking, now = new Date()) {
  return booking.status === 'confirmed' && !hasStarted(booking.event, now)
}

export function formatPrice(amount) {
  if (amount === 0) return 'Free'
  const hasPaise = !Number.isInteger(amount)
  return '₹' + amount.toLocaleString('en-IN', {
    minimumFractionDigits: hasPaise ? 2 : 0,
    maximumFractionDigits: 2,
  })
}

export function formatDateTime(value) {
  return new Date(value).toLocaleString('en-IN', {
    weekday: 'short', day: 'numeric', month: 'short', year: 'numeric',
    hour: 'numeric', minute: '2-digit',
  })
}

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre', 'comedy', 'workshop']
