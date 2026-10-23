<script setup lang="ts">
import { ref } from 'vue'
import { lookupAppointment, type AppointmentLookup } from '../services/api'

const reference = ref('')
const email = ref('')
const phone = ref('')
const loading = ref(false)
const error = ref('')
const appointment = ref<AppointmentLookup | null>(null)
const searched = ref(false)

async function searchBooking() {
  error.value = ''
  appointment.value = null
  searched.value = false

  if (!reference.value.trim()) {
    error.value = 'Please enter your booking reference.'
    return
  }

  if (!email.value.trim() && !phone.value.trim()) {
    error.value = 'Please enter either your email or phone number for verification.'
    return
  }

  loading.value = true
  searched.value = true

  try {
    const result = await lookupAppointment(reference.value.trim(), {
      email: email.value.trim() || undefined,
      phone: phone.value.trim() || undefined,
    })
    appointment.value = result
  } catch (err) {
    if (err instanceof Error) {
      if (err.message.includes('not found')) {
        error.value = 'Booking not found. Please check your reference number.'
      } else if (err.message.includes('Invalid')) {
        error.value = 'Email or phone does not match this booking. Please try again.'
      } else {
        error.value = err.message
      }
    } else {
      error.value = 'Unable to retrieve booking. Please try again.'
    }
  } finally {
    loading.value = false
  }
}

function formatDate(dateStr: string): string {
  const date = new Date(dateStr + 'T00:00:00')
  return date.toLocaleDateString('en-ZA', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

function formatTime(timeStr: string): string {
  const [hours, minutes] = timeStr.split(':')
  return `${hours}:${minutes}`
}

function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    pending: 'warning',
    confirmed: 'info',
    completed: 'success',
    cancelled: 'error',
  }
  return colors[status] || 'default'
}

function getStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    pending: 'Pending Review',
    confirmed: 'Confirmed',
    completed: 'Completed',
    cancelled: 'Cancelled',
  }
  return labels[status] || status
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="8" lg="6">
        <v-card class="pa-5 rounded-xl" elevation="2">
          <div class="mb-6">
            <p class="text-overline text-primary mb-1">Sethu's Studio</p>
            <h1 class="text-h4 font-weight-bold mb-0">My Bookings</h1>
            <p class="text-body-2 text-medium-emphasis mt-2 mb-0">
              Check the status of your appointment using your booking reference.
            </p>
          </div>

          <v-alert v-if="error" type="error" variant="tonal" class="mb-4" :text="error" />

          <v-form @submit.prevent="searchBooking">
            <v-row dense>
              <v-col cols="12">
                <v-text-field
                  v-model="reference"
                  label="Booking Reference"
                  placeholder="e.g., APPT-20261011-A7K2"
                  hint="You received this reference when you made your booking"
                  autocapitalize="characters"
                  autocorrect="off"
                  spellcheck="false"
                  required
                  :disabled="loading"
                />
              </v-col>

              <v-col cols="12">
                <p class="text-caption text-medium-emphasis mb-3">Verify your booking with:</p>
              </v-col>

              <v-col cols="12" md="6">
                <v-text-field
                  v-model="email"
                  label="Email (optional)"
                  type="email"
                  autocomplete="email"
                  :disabled="loading"
                />
              </v-col>

              <v-col cols="12" md="6">
                <v-text-field
                  v-model="phone"
                  label="Phone (optional)"
                  type="tel"
                  autocomplete="tel"
                  placeholder="+27 123 456 7890"
                  :disabled="loading"
                />
              </v-col>

              <v-col cols="12">
                <p class="text-caption text-medium-emphasis mb-3">
                  At least one of email or phone is required for verification.
                </p>
              </v-col>

              <v-col cols="12">
                <v-btn
                  type="submit"
                  color="primary"
                  class="w-100"
                  :loading="loading"
                  :disabled="loading"
                >
                  Check Booking Status
                </v-btn>
              </v-col>
            </v-row>
          </v-form>

          <v-divider v-if="appointment" class="my-6" />

          <div v-if="appointment" class="booking-details">
            <div class="mb-6">
              <p class="text-overline text-primary mb-2">Booking Details</p>
              <v-card variant="outlined" class="pa-4 rounded-lg">
                <v-row dense>
                  <v-col cols="12">
                    <p class="text-caption text-medium-emphasis mb-1">Reference</p>
                    <p class="text-body-1 font-weight-bold">{{ appointment.reference }}</p>
                  </v-col>

                  <v-col cols="12">
                    <p class="text-caption text-medium-emphasis mb-1">Customer Name</p>
                    <p class="text-body-1">
                      {{ appointment.customer_first_name }} {{ appointment.customer_last_name }}
                    </p>
                  </v-col>

                  <v-col cols="12">
                    <p class="text-caption text-medium-emphasis mb-1">Service</p>
                    <p class="text-body-1">{{ appointment.service_name }}</p>
                  </v-col>

                  <v-col cols="12" sm="6">
                    <p class="text-caption text-medium-emphasis mb-1">Date</p>
                    <p class="text-body-1">{{ formatDate(appointment.appointment_date) }}</p>
                  </v-col>

                  <v-col cols="12" sm="6">
                    <p class="text-caption text-medium-emphasis mb-1">Time</p>
                    <p class="text-body-1">{{ formatTime(appointment.start_time) }}</p>
                  </v-col>

                  <v-col cols="12">
                    <p class="text-caption text-medium-emphasis mb-2">Status</p>
                    <v-chip
                      :color="getStatusColor(appointment.status)"
                      text-color="white"
                      :text="getStatusLabel(appointment.status)"
                    />
                  </v-col>
                </v-row>
              </v-card>
            </div>

            <v-alert type="info" variant="tonal" class="mb-0">
              <p class="text-body-2 mb-0">
                Your booking status has been updated. If you have any questions, please contact Sethu's Studio.
              </p>
            </v-alert>
          </div>

          <div v-if="searched && !appointment && !error" class="text-center py-6">
            <p class="text-body-2 text-medium-emphasis">
              No booking found. Please check your reference and verification details.
            </p>
          </div>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.booking-details {
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
