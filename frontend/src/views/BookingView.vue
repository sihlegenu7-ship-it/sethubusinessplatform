<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { createAppointment, createCustomer, getServices, type Service } from '../services/api'

const props = defineProps<{ serviceId?: string }>()
const route = useRoute()

const services = ref<Service[]>([])
const loading = ref(true)
const submitting = ref(false)
const error = ref('')
const success = ref('')

const selectedLook = computed(() => {
  const value = route.query.look
  return typeof value === 'string' && value.trim() ? value.trim() : ''
})

const selectedService = computed(() =>
  services.value.find((service) => service.id === form.value.service_id) ?? null,
)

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
})

function formatPrice(value: string): string {
  return new Intl.NumberFormat('en-ZA', {
    style: 'currency',
    currency: 'ZAR',
  }).format(Number(value))
}

async function submitBooking() {
  error.value = ''
  success.value = ''

  if (!form.value.first_name || !form.value.last_name || !form.value.phone || !form.value.service_id) {
    error.value = 'Please complete the required booking details.'
    return
  }

  submitting.value = true

  try {
    const customer = await createCustomer({
      first_name: form.value.first_name.trim(),
      last_name: form.value.last_name.trim(),
      phone: form.value.phone.trim(),
      email: form.value.email.trim() || undefined,
    })

    const appointment = await createAppointment({
      customer_id: customer.id,
      service_id: Number(form.value.service_id),
      appointment_date: form.value.preferred_date,
      start_time: form.value.preferred_time,
      notes: form.value.notes.trim() || undefined,
      status: 'pending',
    })

    const serviceName = selectedService.value?.name ?? 'your selected service'
    const reference = appointment.reference || 'N/A'
    success.value = `Thanks! Your booking request for ${selectedLook.value ? `"${selectedLook.value}"` : serviceName} has been received. Your reference: ${reference}. Sethu's Studio will review it shortly. Use your reference to check your booking status.`
    error.value = ''
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'There was a problem creating the booking.'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="8" lg="6">
        <v-card class="pa-5 rounded-xl" elevation="2">
          <div class="mb-6">
            <p class="text-overline text-primary mb-1">Sethu's Studio</p>
            <h1 class="text-h4 font-weight-bold mb-0">Book an appointment</h1>
          </div>

          <v-alert v-if="selectedLook" type="info" variant="tonal" class="mb-4" :text="`Selected look: ${selectedLook}`" />
          <v-alert v-if="error" type="error" variant="tonal" class="mb-4" :text="error" />
          <v-alert v-if="success" type="success" variant="tonal" class="mb-4" :text="success" />

          <v-form @submit.prevent="submitBooking">
            <v-row dense>
              <v-col cols="12" md="6">
                <v-text-field v-model="form.first_name" label="First name" required />
              </v-col>
              <v-col cols="12" md="6">
                <v-text-field v-model="form.last_name" label="Last name" required />
              </v-col>

              <v-col cols="12" md="6">
                <v-text-field v-model="form.phone" label="Phone" required />
              </v-col>
              <v-col cols="12" md="6">
                <v-text-field v-model="form.email" label="Email" type="email" />
              </v-col>

              <v-col cols="12">
                <v-select
                  v-model="form.service_id"
                  :items="services.map((service) => ({ title: `${service.name} - ${formatPrice(service.price)}`, value: service.id }))"
                  item-title="title"
                  item-value="value"
                  label="Selected service"
                  :loading="loading"
                  clearable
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
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
