const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

export type Profile = { user_id: number; phone_number: string; shop_name: string; owner_name: string; address: string; phone2?: string | null; shop_category?: string | null }
export type Item = { id: string; names: string[]; price: number; unit: string; category: string; gst_rate: number }
export type AuthResult = Profile & { access_token: string; token_type: string; is_new_user: boolean }
export type Customer = { id: number; name: string; phone_number: string | null; total_bills: number; total_spent: number; ledger_balance: number; last_purchase_date: string | null }
export type Bill = { id: number; total_amount: number; total_items: number; customer_name?: string | null; customer_phone?: string | null; payment_method: string; bill_type: string; billing_source: string; bill_date: string; items: Array<{ name: string; quantity: number; price: number; total: number }> }

export class ApiError extends Error { status: number; constructor(message: string, status: number) { super(message); this.status = status } }

async function request<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...init.headers } })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new ApiError(typeof body?.detail === 'string' ? body.detail : 'Something went wrong. Please try again.', response.status)
  }
  return response.status === 204 ? undefined as T : response.json() as Promise<T>
}

export const api = {
  sendOtp: (phone_number: string, is_login: boolean) => request<{ message: string }>('/auth/send-otp', { method: 'POST', body: JSON.stringify({ phone_number, is_login }) }),
  verifyOtp: (payload: Record<string, string | boolean>) => request<AuthResult>('/auth/verify-otp', { method: 'POST', body: JSON.stringify(payload) }),
  profile: (token: string) => request<Profile>('/auth/profile', {}, token),
  updateProfile: (token: string, payload: Partial<Profile>) => request<Profile>('/auth/profile', { method: 'PUT', body: JSON.stringify(payload) }, token),
  dashboard: (token: string) => request<Record<string, unknown>>('/analytics/dashboard', {}, token),
  items: (token: string) => request<Item[]>('/items/', {}, token),
  createItem: (token: string, item: Item) => request<Item>('/items/', { method: 'POST', body: JSON.stringify(item) }, token),
  updateItem: (token: string, item: Item) => request<Item>(`/items/${encodeURIComponent(item.id)}/`, { method: 'PUT', body: JSON.stringify(item) }, token),
  deleteItem: (token: string, id: string) => request<void>(`/items/${encodeURIComponent(id)}/`, { method: 'DELETE' }, token),
  bills: (token: string) => request<{ bills?: unknown[] }>('/analytics/bills', {}, token),
  createBill: (token: string, payload: unknown) => request<Record<string, unknown>>('/analytics/bills', { method: 'POST', headers: { 'Idempotency-Key': crypto.randomUUID() }, body: JSON.stringify(payload) }, token),
  voiceToken: (token: string) => request<{ server_url: string; participant_token: string; room_name: string }>('/voice/token', { method: 'POST', body: JSON.stringify({}) }, token),
  customers: (token: string) => request<{ customers: Customer[]; total: number; total_outstanding_ledger: number }>('/customers/', {}, token),
  customerBills: (token: string, id: number) => request<{ bills: Bill[] }>(`/customers/${id}/bills`, {}, token),
}
