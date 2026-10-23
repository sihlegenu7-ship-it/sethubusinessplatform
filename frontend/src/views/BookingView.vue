<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ApiError, createBooking, getLook, getServices, type BookingConfirmation, type Look, type Service } from '../services/api'
import {
  buildConfirmationMessage,
  buildWhatsAppShareUrl,
  formatBookingDate,
  formatBookingStatus,
  formatBookingTime,
} from '../utils/bookingConfirmation'

const props = defineProps<{ serviceId?: string }>()
const route = useRoute()
const router = useRouter()

const services = ref<Service[]>([])
const loading = ref(true)
const submitting = ref(false)
const error = ref('')

// Set after a successful booking; the confirmation panel replaces the form while it is shown.
const confirmation = ref<BookingConfirmation | null>(null)
const confirmationPanel = ref<HTMLElement | null>(null)
const referenceCopied = ref(false)
const whatsAppUrl = computed(() =>
  confirmation.value
    ? buildWhatsAppShareUrl(buildConfirmationMessage(confirmation.value), import.meta.env.VITE_STUDIO_WHATSAPP_NUMBER)
    : '',
)

const selectedLook = ref<Look | null>(null)
const lookNotice = ref('')

// The lookbook passes the look's ID as ?look=<id>; anything else is treated as no selection.
const requestedLookId = computed(() => {
  const value = route.query.look
  const id = typeof value === 'string' ? Number(value) : NaN
  return Number.isInteger(id) && id > 0 ? id : null
})

// Contact rule matches the backend: phone, email or both; formats are checked only when entered.
const CONTACT_REQUIRED_MESSAGE = 'Please enter either an email address or a phone number.'
const contactAttempted = ref(false)
const hasContact = computed(() => !!form.value.phone.trim() || !!form.value.email.trim())
const showContactError = computed(() => contactAttempted.value && !hasContact.value)

function emailFormatRule(value: string): true | string {
  const email = value.trim()
  return !email || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || 'Enter a valid email address.'
}

function phoneFormatRule(value: string): true | string {
  const phone = value.trim()
  if (!phone) return true
  const digits = phone.replace(/\D/g, '').length
  return (/^\+?[\d\s()-]+$/.test(phone) && digits >= 7 && digits <= 15)
    || 'Enter a valid phone number using 7 to 15 digits (spaces, +, - and brackets allowed).'
}

// A look tied to a service fixes the service, matching the backend rule.
const serviceLockedByLook = computed(() => selectedLook.value?.service_id != null)

const form = ref({
  first_name: '',
  last_name: '',
  phone: '',
  email: '',
  service_id: props.serviceId ? Number(props.serviceId) : null as number | null,
  preferred_date: new Date().toISOString().slice(0, 10),
  preferred_time: '09:00',
  notes: '',
})

watch(
  () => props.serviceId,
  (value) => {
    if (value) {
      form.value.service_id = Number(value)
    }
  },
  { immediate: true },
)

onMounted(async () => {
  try {
    services.value = await getServices()

    const requestedServiceId = props.serviceId ? Number(props.serviceId) : null
    if (requestedServiceId && services.value.some((service) => service.id === requestedServiceId)) {
      form.value.service_id = requestedServiceId
    } else if (!form.value.service_id && services.value[0]) {
      form.value.service_id = services.value[0].id
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Unable to load services.'
  } finally {
    loading.value = false
  }

  await loadSelectedLook()
})

async function loadSelectedLook() {
  if (route.query.look === undefined) return

  if (requestedLookId.value === null) {
    lookNotice.value = 'The selected look could not be found. You can still book a service below.'
    return
  }

  try {
    selectedLook.value = await getLook(requestedLookId.value)
    if (selectedLook.value.service_id != null) {
      form.value.service_id = selectedLook.value.service_id
    }
  } catch {
    lookNotice.value = 'The selected look is no longer available. You can still book a service below.'
  }
}

function removeLook() {
  selectedLook.value = null
  lookNotice.value = ''
  const { look: _look, ...query } = route.query
  router.replace({ query })
}

function formatPrice(value: string): string {
  return new Intl.NumberFormat('en-ZA', {
    style: 'currency',
    currency: 'ZAR',
  }).format(Number(value))
}

async function copyReference() {
  if (!confirmation.value) return
  try {
    await navigator.clipboard.writeText(confirmation.value.reference)
    referenceCopied.value = true
  } catch {
    // Clipboard can be blocked; the reference stays visible on screen either way.
    referenceCopied.value = false
  }
}

function startNewBooking() {
  confirmation.value = null
  referenceCopied.value = false
  contactAttempted.value = false
  form.value = { ...form.value, first_name: '', last_name: '', phone: '', email: '', notes: '' }
}

async function submitBooking() {
  error.value = ''

  contactAttempted.value = true

  if (!form.value.first_name.trim() || !form.value.last_name.trim() || !form.value.service_id) {
    error.value = 'Please complete the required booking details.'
    return
  }

  const contactProblem = !hasContact.value ? CONTACT_REQUIRED_MESSAGE : (emailFormatRule(form.value.email) !== true
    ? emailFormatRule(form.value.email)
    : phoneFormatRule(form.value.phone))
  if (contactProblem !== true) {
    error.value = String(contactProblem)
    return
  }

  submitting.value = true

  try {
    const booking = await createBooking({
      first_name: form.value.first_name.trim(),
      last_name: form.value.last_name.trim(),
      phone: form.value.phone.trim() || undefined,
      email: form.value.email.trim() || undefined,
      service_id: Number(form.value.service_id),
      look_id: selectedLook.value?.id,
      appointment_date: form.value.preferred_date,
      start_time: form.value.preferred_time,
      notes: form.value.notes.trim() || undefined,
    })

    confirmation.value = booking
    error.value = ''
    await nextTick()
    confirmationPanel.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  } catch (err) {
    error.value = describeBookingError(err)
    await nextTick()
    errorAlert.value?.$el?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  } finally {
    submitting.value = false
  }
}

const errorAlert = ref<{ $el?: HTMLElement } | null>(null)

const fieldLabels: Record<string, string> = {
  first_name: 'First name',
  last_name: 'Last name',
  phone: 'Phone',
  email: 'Email',
  service_id: 'Service',
  look_id: 'Look',
  appointment_date: 'Preferred date',
  start_time: 'Preferred time',
  notes: 'Notes',
}

// Turns API failures into messages a customer can act on instead of raw response text.
function describeBookingError(err: unknown): string {
  if (!(err instanceof ApiError)) {
    return "We couldn't reach Sethu's Studio. Please check your connection and try again."
  }
  if (err.status >= 500) {
    return 'Sorry, something went wrong on our side and your booking was not saved. Please try again later or contact the studio.'
  }

  try {
    const { detail } = JSON.parse(err.message)
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail) && detail.length) {
      return detail
        .map((item: { loc?: unknown[]; msg?: string }) => {
          const field = String(item.loc?.[item.loc.length - 1] ?? '')
          const message = (item.msg ?? 'is invalid').replace(/^Value error, /, '').replace(/\.$/, '')
          // Whole-request rules (e.g. the contact rule) have no field to name.
          return fieldLabels[field] ? `${fieldLabels[field]}: ${message}.` : `${message}.`
        })
        .join(' ')
    }
  } catch {
    // Non-JSON error body; fall through to the generic message.
  }
  return 'Your booking could not be submitted. Please check your details and try again.'
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="8" lg="6">
        <v-card class="pa-5 rounded-xl" elevation="2">
          <div class="mb-6">
            <p class="text-overline text-primary mb-1">Sethu's Studio</p>
            <h1 class="text-h4 font-weight-bold mb-0">{{ confirmation ? 'Booking request received' : 'Book an appointment' }}</h1>
          </div>

          <div v-if="confirmation" ref="confirmationPanel" class="booking-confirmation" data-testid="booking-confirmation">
            <v-alert type="success" variant="tonal" class="mb-4" role="status">
              Thank you! Sethu's Studio will review your request and confirm it shortly.
            </v-alert>

            <v-card variant="outlined" class="pa-4 rounded-lg mb-4">
              <p class="text-caption text-medium-emphasis mb-1">Your booking reference</p>
              <div class="d-flex align-center flex-wrap ga-2 mb-4">
                <span class="text-h5 font-weight-bold booking-reference" data-testid="booking-reference">{{ confirmation.reference }}</span>
                <v-btn size="small" variant="tonal" prepend-icon="mdi-content-copy" @click="copyReference">
                  {{ referenceCopied ? 'Copied' : 'Copy' }}
                </v-btn>
              </div>

              <dl class="confirmation-details">
                <dt>Service</dt>
                <dd>{{ confirmation.service_name }}</dd>
                <template v-if="confirmation.look_title">
                  <dt>Look</dt>
                  <dd>{{ confirmation.look_title }}</dd>
                </template>
                <dt>Date</dt>
                <dd>{{ formatBookingDate(confirmation.appointment_date) }}</dd>
                <dt>Time</dt>
                <dd>{{ formatBookingTime(confirmation.start_time) }}</dd>
                <dt>Status</dt>
                <dd>{{ formatBookingStatus(confirmation.status) }}</dd>
              </dl>
            </v-card>

            <v-btn
              :href="whatsAppUrl"
              target="_blank"
              rel="noopener"
              color="success"
              size="large"
              block
              prepend-icon="mdi-whatsapp"
              class="mb-2"
              data-testid="whatsapp-share"
            >
              Share Booking on WhatsApp
            </v-btn>
            <p class="text-caption text-medium-emphasis mb-4">
              WhatsApp opens with your booking details filled in so you can review and send them yourself.
              If WhatsApp doesn't open, keep your reference above and use it under My Bookings to check your status.
            </p>

            <div class="d-flex flex-column flex-sm-row ga-2">
              <v-btn variant="outlined" color="primary" to="/bookings">Check booking status</v-btn>
              <v-btn variant="text" color="primary" @click="startNewBooking">Make another booking</v-btn>
            </div>
          </div>

          <template v-else>
          <v-card v-if="selectedLook" variant="outlined" class="mb-4 rounded-lg overflow-hidden selected-look">
            <div class="d-flex align-center">
              <v-img
                :src="selectedLook.image_url"
                :alt="selectedLook.title"
                cover
                width="96"
                height="96"
                max-width="96"
                class="flex-shrink-0 bg-grey-lighten-3"
              />
              <div class="pa-3 flex-grow-1">
                <p class="text-caption text-primary text-uppercase mb-1">Selected look</p>
                <p class="text-subtitle-1 font-weight-bold mb-0">{{ selectedLook.title }}</p>
              </div>
              <v-btn variant="text" size="small" class="mr-2" @click="removeLook">Remove</v-btn>
            </div>
          </v-card>
          <v-alert v-if="lookNotice" type="warning" variant="tonal" class="mb-4" :text="lookNotice" />
          <v-alert v-if="error" ref="errorAlert" type="error" variant="tonal" class="mb-4" :text="error" role="alert" />

          <v-form @submit.prevent="submitBooking">
            <v-row dense>
              <v-col cols="12" md="6">
                <v-text-field v-model="form.first_name" label="First name" autocomplete="given-name" required />
              </v-col>
              <v-col cols="12" md="6">
                <v-text-field v-model="form.last_name" label="Last name" autocomplete="family-name" required />
              </v-col>

              <v-col cols="12" md="6">
                <v-text-field
                  v-model="form.phone"
                  label="Phone"
                  type="tel"
                  autocomplete="tel"
                  :rules="[phoneFormatRule]"
                  :error-messages="showContactError ? [CONTACT_REQUIRED_MESSAGE] : []"
                />
              </v-col>
              <v-col cols="12" md="6">
                <v-text-field
                  v-model="form.email"
                  label="Email"
                  type="email"
                  autocomplete="email"
                  :rules="[emailFormatRule]"
                  :error-messages="showContactError ? [CONTACT_REQUIRED_MESSAGE] : []"
                />
              </v-col>
              <v-col cols="12" class="pt-0">
                <p class="text-caption text-medium-emphasis mb-2">
                  Give us a phone number, an email address, or both so we can confirm your booking.
                </p>
              </v-col>

              <v-col cols="12">
                <v-select
                  v-model="form.service_id"
                  :items="services.map((service) => ({ title: `${service.name} - ${formatPrice(service.price)}`, value: service.id }))"
                  item-title="title"
                  item-value="value"
                  label="Selected service"
                  :loading="loading"
                  :disabled="serviceLockedByLook"
                  :hint="serviceLockedByLook ? 'Set by the selected look. Remove the look to choose another service.' : undefined"
                  :persistent-hint="serviceLockedByLook"
                  :clearable="!serviceLockedByLook"
                  required
                />
              </v-col>

              <v-col cols="12" md="6">
                <v-text-field v-model="form.preferred_date" label="Preferred date" type="date" required />
              </v-col>
              <v-col cols="12" md="6">
                <v-text-field v-model="form.preferred_time" label="Preferred time" type="time" required />
              </v-col>

              <v-col cols="12">
                <v-textarea v-model="form.notes" label="Optional notes" rows="3" auto-grow />
              </v-col>
            </v-row>

            <div class="d-flex justify-end mt-4">
              <v-btn type="submit" color="primary" :loading="submitting" size="large">Submit booking</v-btn>
            </div>
          </v-form>
          </template>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.selected-look {
  border-color: rgba(124, 58, 237, 0.24);
}

.booking-reference {
  letter-spacing: 0.04em;
  word-break: break-all;
}

.confirmation-details {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 0.35rem 1rem;
  margin: 0;
}

.confirmation-details dt {
  color: rgba(0, 0, 0, 0.6);
}

.confirmation-details dd {
  margin: 0;
  font-weight: 500;
}
</style>
