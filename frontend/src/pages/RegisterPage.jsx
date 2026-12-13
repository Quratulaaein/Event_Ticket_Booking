import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { api } from '../api/client'
import { useAuth } from '../auth/AuthContext'
import AuthCard from '../components/AuthCard'
import { useToast } from '../components/Toast'

export default function RegisterPage() {
  const { user, login } = useAuth()
  const navigate = useNavigate()
  const notify = useToast()
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to="/" replace />

  async function handleSubmit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      await api.register(form)
      await login(form.email, form.password)
      notify('Account created. Welcome aboard!')
      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const field = (key, label, type = 'text', extra = {}) => (
    <div>
      <label className="label" htmlFor={key}>{label}</label>
      <input id={key} type={type} required className="input" value={form[key]}
        onChange={(e) => setForm({ ...form, [key]: e.target.value })} {...extra} />
    </div>
  )

  return (
    <AuthCard title="Create your account" subtitle="It takes less than a minute.">
      <form onSubmit={handleSubmit} className="space-y-4">
        {field('name', 'Full name')}
        {field('email', 'Email', 'email')}
        {field('password', 'Password', 'password', { minLength: 6 })}
        {error && <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        <button type="submit" disabled={busy} className="btn-primary w-full">{busy ? 'Creating…' : 'Sign up'}</button>
      </form>
      <p className="mt-6 text-center text-sm text-slate-500">
        Already have an account? <Link to="/login" className="font-semibold text-indigo-600 hover:underline">Log in</Link>
      </p>
    </AuthCard>
  )
}
