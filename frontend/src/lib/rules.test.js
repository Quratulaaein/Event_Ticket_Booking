import { describe, expect, it } from 'vitest'
import { bookingBlockReason, canCancel, formatPrice, maxTickets } from './rules'

const NOW = new Date('2026-12-13T18:00:00')
const event = (overrides = {}) => ({
  date_time: '2026-12-20T19:00:00',
  seats_available: 10,
  ticket_price: 499.5,
  ...overrides,
})

describe('bookingBlockReason', () => {
  it('allows booking an upcoming event with seats left', () => {
    expect(bookingBlockReason(event(), NOW)).toBeNull()
  })

  it('blocks a sold out event', () => {
    expect(bookingBlockReason(event({ seats_available: 0 }), NOW)).toBe('Sold out')
  })

  it('blocks an event that has already started', () => {
    expect(bookingBlockReason(event({ date_time: '2026-12-13T17:59:00' }), NOW)).toBe('Already started')
  })
})

describe('maxTickets', () => {
  it('caps tickets per booking at 10 or the seats left, whichever is smaller', () => {
    expect(maxTickets(event({ seats_available: 3 }))).toBe(3)
    expect(maxTickets(event({ seats_available: 300 }))).toBe(10)
  })
})

describe('canCancel', () => {
  it('allows cancelling a confirmed booking before the event', () => {
    expect(canCancel({ status: 'confirmed', event: event() }, NOW)).toBe(true)
  })

  it('does not allow cancelling twice or after the event started', () => {
    expect(canCancel({ status: 'cancelled', event: event() }, NOW)).toBe(false)
    expect(canCancel({ status: 'confirmed', event: event({ date_time: '2026-12-01T10:00:00' }) }, NOW)).toBe(false)
  })
})

describe('formatPrice', () => {
  it('formats rupees and shows free events as Free', () => {
    expect(formatPrice(1999)).toBe('₹1,999')
    expect(formatPrice(499.5)).toBe('₹499.50')
    expect(formatPrice(0)).toBe('Free')
  })
})
