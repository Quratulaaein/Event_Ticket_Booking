import { CATEGORIES } from '../lib/rules'

export const EMPTY_FILTERS = {
  name: '', venue: '', category: '', date_from: '', date_to: '', min_price: '', max_price: '',
}

export default function SearchFilters({ filters, onChange, onSearch, onReset }) {
  const set = (key) => (e) => onChange({ ...filters, [key]: e.target.value })

  return (
    <form
      onSubmit={(e) => { e.preventDefault(); onSearch() }}
      className="grid grid-cols-2 gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm md:grid-cols-4 lg:grid-cols-8"
    >
      <div className="col-span-2">
        <label className="label" htmlFor="f-name">Event</label>
        <input id="f-name" className="input" placeholder="Search by name" value={filters.name} onChange={set('name')} />
      </div>
      <div className="col-span-2">
        <label className="label" htmlFor="f-venue">Venue or city</label>
        <input id="f-venue" className="input" placeholder="e.g. Mumbai" value={filters.venue} onChange={set('venue')} />
      </div>
      <div>
        <label className="label" htmlFor="f-cat">Category</label>
        <select id="f-cat" className="input capitalize" value={filters.category} onChange={set('category')}>
          <option value="">All</option>
          {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>
      <div>
        <label className="label" htmlFor="f-from">From</label>
        <input id="f-from" type="date" className="input" value={filters.date_from} onChange={set('date_from')} />
      </div>
      <div>
        <label className="label" htmlFor="f-to">To</label>
        <input id="f-to" type="date" className="input" value={filters.date_to} onChange={set('date_to')} />
      </div>
      <div className="grid grid-cols-2 gap-2">
        <div>
          <label className="label" htmlFor="f-min">Min ₹</label>
          <input id="f-min" type="number" min="0" className="input" value={filters.min_price} onChange={set('min_price')} />
        </div>
        <div>
          <label className="label" htmlFor="f-max">Max ₹</label>
          <input id="f-max" type="number" min="0" className="input" value={filters.max_price} onChange={set('max_price')} />
        </div>
      </div>
      <div className="col-span-2 flex justify-end gap-2 md:col-span-4 lg:col-span-8">
        <button type="button" className="btn-ghost" onClick={onReset}>Reset</button>
        <button type="submit" className="btn-primary">Search</button>
      </div>
    </form>
  )
}
