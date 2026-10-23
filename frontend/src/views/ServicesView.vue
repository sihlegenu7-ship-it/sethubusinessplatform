<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getServices, type Service } from '../services/api'

const router = useRouter()
const services = ref<Service[]>([])
const loading = ref(true)
const error = ref('')

const serviceImages: Record<string, string> = {
  'Wig Installation': '/images/looks/signature-wig.svg',
  Makeup: '/images/looks/soft-glam.svg',
}

onMounted(async () => {
  try {
    services.value = await getServices()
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
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="10" lg="8">
        <div class="d-flex flex-column flex-sm-row justify-space-between align-sm-center ga-3 mb-6">
          <div>
            <p class="text-overline mb-1 text-primary">Sethu's Studio</p>
            <h1 class="text-h4 font-weight-bold mb-0">Beauty services</h1>
          </div>
          <v-btn color="primary" class="align-self-stretch align-self-sm-center" @click="router.push('/book')">Book an Appointment</v-btn>
        </div>

        <v-alert v-if="error" type="error" variant="tonal" class="mb-4" :text="error" />

        <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />

        <v-row v-else-if="services.length" dense>
          <v-col v-for="service in services" :key="service.id" cols="12">
            <v-card class="pa-4 rounded-xl" elevation="2">
              <div class="d-flex flex-column flex-md-row ga-4">
                <v-img
                  v-if="serviceImages[service.name]"
                  :src="serviceImages[service.name]"
                  :alt="`${service.name} service preview`"
                  cover
                  width="160"
                  height="160"
                  class="rounded-lg flex-shrink-0"
                />

                <div class="d-flex flex-column justify-space-between flex-grow-1">
                  <div>
                    <h2 class="text-h5 mb-2">{{ service.name }}</h2>
                    <p class="text-body-1 text-medium-emphasis mb-2">{{ service.description }}</p>
                    <div class="d-flex flex-wrap ga-3 text-body-2">
                      <span>From {{ formatPrice(service.price) }}</span>
                      <span>•</span>
                      <span>{{ service.duration_minutes }} minutes</span>
                    </div>
                  </div>

                  <v-btn
                    color="primary"
                    class="mt-3 align-self-start"
                    @click="router.push({ name: 'book', params: { serviceId: String(service.id) } })"
                  >
                    Book this service
                  </v-btn>
                </div>
              </div>
            </v-card>
          </v-col>
        </v-row>

        <v-card v-else variant="tonal" class="pa-6 text-center">
          <p class="text-body-1 mb-0">No services are live yet. Add Sethu's studio services here to begin taking bookings.</p>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
