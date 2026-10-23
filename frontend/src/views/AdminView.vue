<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ApiError, getAppointments, updateAppointment, type Appointment } from '../services/api'
import { useAdminStore } from '../stores/adminStore'

const router = useRouter()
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

function handleLogout() {
  logout()
  router.push('/admin/login')
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="10" lg="9">
        <div class="d-flex justify-space-between align-center mb-6">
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

              <v-list-item-title>
                {{ appointment.customer?.first_name }} {{ appointment.customer?.last_name }}
              </v-list-item-title>
              <v-list-item-subtitle>
                {{ appointment.service?.name }} • {{ formatDate(appointment.appointment_date) }} at {{ appointment.start_time }}
              </v-list-item-subtitle>
              <v-list-item-subtitle v-if="appointment.look" class="mt-1">
                Look: {{ appointment.look.title }}
              </v-list-item-subtitle>
              <v-list-item-subtitle v-if="appointment.notes" class="mt-1">
                Notes: {{ appointment.notes }}
              </v-list-item-subtitle>

              <template #append>
                <v-select
                  :model-value="appointment.status"
                  :items="statusOptions"
                  density="compact"
                  hide-details
                  style="max-width: 180px"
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
