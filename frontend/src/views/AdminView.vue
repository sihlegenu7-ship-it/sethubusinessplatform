<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useDisplay } from 'vuetify'
import { ApiError, getAppointments, updateAppointment, type Appointment } from '../services/api'
import { useAdminStore } from '../stores/adminStore'

const router = useRouter()
const { xs } = useDisplay()
const { logout } = useAdminStore()

const appointments = ref<Appointment[]>([])
const loading = ref(true)
const error = ref('')

const statusOptions: Appointment['status'][] = ['pending', 'confirmed', 'completed', 'cancelled']

// Returns true when the session has expired or been rejected and the user was sent to log in again.
function handleAuthError(err: unknown): boolean {
  if (err instanceof ApiError && err.status === 401) {
    handleLogout()
    return true
  }
  return false
}

async function loadAppointments() {
  try {
    appointments.value = await getAppointments()
  } catch (err) {
    if (handleAuthError(err)) return
    error.value = err instanceof Error ? err.message : 'Unable to load appointments.'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadAppointments()
})

async function changeStatus(appointmentId: number, status: Appointment['status']) {
  try {
    await updateAppointment(appointmentId, { status })
    await loadAppointments()
  } catch (err) {
    if (handleAuthError(err)) return
    error.value = err instanceof Error ? err.message : 'Unable to update status.'
  }
}

function formatDate(value: string): string {
  return new Date(value).toLocaleDateString('en-ZA', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

function formatTime(value: string): string {
  return value.slice(0, 5)
}

function handleLogout() {
  logout()
  router.push('/admin/login')
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="10" lg="9">
        <div class="d-flex flex-wrap justify-space-between align-center ga-3 mb-6">
          <div>
            <p class="text-overline mb-1 text-primary">Sethu's Studio</p>
            <h1 class="text-h4 font-weight-bold mb-0">Incoming bookings</h1>
          </div>
          <v-btn color="primary" variant="outlined" @click="handleLogout">
            Logout
          </v-btn>
        </div>

        <v-alert v-if="error" type="error" variant="tonal" class="mb-4" :text="error" />
        <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />

        <v-card v-else-if="appointments.length" variant="outlined" class="rounded-xl">
          <v-list lines="two">
            <v-list-item v-for="appointment in appointments" :key="appointment.id" class="py-3">
              <template #prepend>
                <v-avatar color="primary" variant="tonal">{{ appointment.id }}</v-avatar>
              </template>

              <v-list-item-title class="text-wrap">
                {{ appointment.customer?.first_name }} {{ appointment.customer?.last_name }}
              </v-list-item-title>
              <!-- Plain text rather than list subtitles, so details wrap instead of being cut off on phones. -->
              <div class="text-body-2 text-medium-emphasis">
                {{ appointment.service?.name }} • {{ formatDate(appointment.appointment_date) }} at {{ formatTime(appointment.start_time) }}
              </div>
              <div v-if="appointment.look" class="text-body-2 text-medium-emphasis mt-1">
                Look: {{ appointment.look.title }}
              </div>
              <div v-if="appointment.notes" class="text-body-2 text-medium-emphasis mt-1">
                Notes: {{ appointment.notes }}
              </div>

              <!-- Phones: status control below the details, at a comfortable width. -->
              <v-select
                v-if="xs"
                :model-value="appointment.status"
                :items="statusOptions"
                :aria-label="`Status for ${appointment.reference ?? 'booking ' + appointment.id}`"
                density="comfortable"
                hide-details
                class="mt-3 status-select"
                @update:model-value="(newValue) => changeStatus(appointment.id, newValue as Appointment['status'])"
              />

              <template v-if="!xs" #append>
                <v-select
                  :model-value="appointment.status"
                  :items="statusOptions"
                  :aria-label="`Status for ${appointment.reference ?? 'booking ' + appointment.id}`"
                  density="comfortable"
                  hide-details
                  class="status-select"
                  @update:model-value="(newValue) => changeStatus(appointment.id, newValue as Appointment['status'])"
                />
              </template>
            </v-list-item>
          </v-list>
        </v-card>

        <v-card v-else variant="tonal" class="pa-6 text-center">
          <p class="text-body-1 mb-0">No bookings yet. Once a customer books an appointment, it will appear here for review.</p>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.status-select {
  width: 180px;
  max-width: 100%;
}
</style>
