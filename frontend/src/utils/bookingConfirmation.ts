// Formatting and WhatsApp click-to-chat helpers for the booking confirmation.
// Kept free of Vue imports so the logic can be checked on its own.

export interface ConfirmationDetails {
  reference: string
  service_name: string
  look_title?: string | null
  appointment_date: string
  start_time: string
  status: string
}

const STATUS_LABELS: Record<string, string> = {
  pending: 'Pending review',
  confirmed: 'Confirmed',
  completed: 'Completed',
  cancelled: 'Cancelled',
}

export function formatBookingDate(value: string): string {
  // Parse as a local date so the day never shifts with the time zone.
  const [year, month, day] = value.split('-').map(Number)
  return new Date(year, month - 1, day).toLocaleDateString('en-ZA', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

export function formatBookingTime(value: string): string {
  return value.slice(0, 5)
}

export function formatBookingStatus(value: string): string {
  return STATUS_LABELS[value] ?? value
}

export function buildConfirmationMessage(details: ConfirmationDetails): string {
  const lines = [
    "Hi Sethu's Studio, I have just requested a booking.",
    '',
    `Reference: ${details.reference}`,
    `Service: ${details.service_name}`,
  ]
  if (details.look_title) {
    lines.push(`Look: ${details.look_title}`)
  }
  lines.push(
    `Date: ${formatBookingDate(details.appointment_date)}`,
    `Time: ${formatBookingTime(details.start_time)}`,
    `Status: ${formatBookingStatus(details.status)}`,
    '',
    'Please confirm my appointment. Thank you!',
  )
  return lines.join('\n')
}

// Studio number in international format (e.g. 27 followed by the number without its leading 0).
// Without a number, WhatsApp asks the customer which chat to send the message to.
export function buildWhatsAppShareUrl(message: string, studioNumber?: string | null): string {
  const digits = (studioNumber ?? '').replace(/\D/g, '')
  return `https://wa.me/${digits}?text=${encodeURIComponent(message)}`
}
