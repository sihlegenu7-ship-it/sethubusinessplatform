export interface Service {
  id: number
  name: string
  description: string
  price: string
  duration_minutes: number
  is_active: boolean
  created_at?: string
  updated_at?: string
}

export interface Customer {
  id: number
  first_name: string
  last_name: string
  phone?: string | null
  email?: string | null
  created_at?: string
  updated_at?: string
}

export interface Appointment {
  id: number
  reference?: string | null
  customer_id: number
  service_id: number
  appointment_date: string
  start_time: string
  status: 'pending' | 'confirmed' | 'completed' | 'cancelled'
  notes?: string | null
  created_at?: string
  updated_at?: string
  customer?: Customer
  service?: Service
  look_id?: number | null
  look?: { id: number; title: string; image_url: string } | null
}

export interface AppointmentLookup {
  reference: string
  service_name: string
  appointment_date: string
  start_time: string
  status: 'pending' | 'confirmed' | 'completed' | 'cancelled'
  customer_first_name: string
  customer_last_name: string
}

export interface Look {
  id: number
  title: string
  description: string
  image_url: string
  service_id?: number | null
  starting_price?: string | number | null
  created_at?: string
  updated_at?: string
  service?: Service | null
}

export interface CustomerPayload {
  first_name: string
  last_name: string
  phone?: string
  email?: string
}

export interface AppointmentPayload {
  customer_id: number
  service_id: number
  appointment_date: string
  start_time: string
  status?: Appointment['status']
  notes?: string
}

export interface BookingPayload {
  first_name: string
  last_name: string
  phone?: string
  email?: string
  service_id: number
  look_id?: number
  appointment_date: string
  start_time: string
  notes?: string
}

export interface BookingConfirmation {
  reference: string
  service_name: string
  look_title?: string | null
  appointment_date: string
  start_time: string
  status: Appointment['status']
}

// The localhost fallback is for local development only; production builds must set VITE_API_BASE_URL
// (vite.config.ts stops a Netlify build that leaves it unset or pointing at localhost).
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? (import.meta.env.DEV ? 'http://localhost:8000/api' : '/api')
const ADMIN_TOKEN_KEY = 'admin_token'

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem(ADMIN_TOKEN_KEY)

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers ?? {}),
    },
  })

  if (!response.ok) {
    const errorBody = await response.text()
    throw new ApiError(errorBody || 'The request could not be completed.', response.status)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}

export async function fetchHealthStatus() {
  return request<{ status: string; message: string }>('/health')
}

export async function getServices(): Promise<Service[]> {
  return request<Service[]>('/services')
}

export async function getService(serviceId: number): Promise<Service> {
  return request<Service>(`/services/${serviceId}`)
}

export async function getLooks(): Promise<Look[]> {
  return request<Look[]>('/looks')
}

export async function getLook(lookId: number): Promise<Look> {
  return request<Look>(`/looks/${lookId}`)
}

export async function createService(payload: Partial<Service>): Promise<Service> {
  return request<Service>('/services', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function getCustomers(): Promise<Customer[]> {
  return request<Customer[]>('/customers')
}

export async function createCustomer(payload: CustomerPayload): Promise<Customer> {
  return request<Customer>('/customers', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function getAppointments(): Promise<Appointment[]> {
  return request<Appointment[]>('/appointments')
}

export async function createAppointment(payload: AppointmentPayload): Promise<Appointment> {
  return request<Appointment>('/appointments', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function updateAppointment(
  appointmentId: number,
  payload: Partial<AppointmentPayload>,
): Promise<Appointment> {
  return request<Appointment>(`/appointments/${appointmentId}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  })
}

export async function createBooking(payload: BookingPayload): Promise<BookingConfirmation> {
  return request<BookingConfirmation>('/bookings', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function adminLogin(password: string): Promise<{ access_token: string; token_type: string }> {
  return request<{ access_token: string; token_type: string }>('/admin/login', {
    method: 'POST',
    body: JSON.stringify({ password }),
  })
}

export async function lookupAppointment(
  reference: string,
  verification: { email?: string; phone?: string },
): Promise<AppointmentLookup> {
  return request<AppointmentLookup>('/appointments/lookup', {
    method: 'POST',
    body: JSON.stringify({ reference, ...verification }),
  })
}

export { API_BASE_URL, ADMIN_TOKEN_KEY }
