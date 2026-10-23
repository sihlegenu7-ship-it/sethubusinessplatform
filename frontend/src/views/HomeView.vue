<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { fetchHealthStatus } from '../services/api'

const router = useRouter()
const error = ref<string | null>(null)
const WELCOME_MESSAGE = 'Welcome to Sethu’s Studio — your beauty, your style.'

const featuredLooks = [
  {
    title: 'Basic installation',
    image: '/images/looks/basic-installation.jpeg',
  },
  {
    title: 'Cluster lashes',
    image: '/images/looks/cluster-lashes.jpeg',
  },
]

onMounted(async () => {
  // The call also wakes a sleeping backend early, before the visitor starts booking.
  try {
    await fetchHealthStatus()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'The backend could not be reached.'
  }
})
</script>

<template>
  <v-container class="py-8 py-md-12">
    <v-row justify="center">
      <v-col cols="12" md="10" lg="8">
        <v-card class="mx-auto rounded-xl pa-5 pa-md-8 border-card" elevation="4">
          <div class="text-center mb-6">
            <v-chip color="primary" variant="flat" class="mb-4">Beauty • styling • confidence</v-chip>
            <h1 class="text-h3 text-md-h2 font-weight-bold text-primary mb-3">Sethu's Studio</h1>
            <p class="text-body-1 mb-0 text-medium-emphasis">
              Premium wig styling, makeup, and beauty finishing designed to help clients feel polished, refreshed, and ready for every moment.
            </p>
          </div>

          <div class="d-flex flex-column flex-sm-row justify-center ga-3 mb-6">
            <v-btn color="primary" size="large" @click="router.push('/looks')">View Looks</v-btn>
            <v-btn variant="outlined" color="primary" size="large" @click="router.push('/book')">Book an Appointment</v-btn>
            <v-btn variant="tonal" color="primary" size="large" @click="router.push('/services')">Explore Services</v-btn>
          </div>

          <v-row class="mb-6" dense>
            <v-col v-for="look in featuredLooks" :key="look.title" cols="12" sm="6">
              <v-card class="rounded-xl overflow-hidden home-feature-card" elevation="1">
                <div class="home-feature-image bg-grey-lighten-3" style="height: 260px; overflow: hidden;">
                  <img
                    :src="look.image"
                    :alt="`${look.title} preview`"
                    width="1170"
                    height="1443"
                    loading="lazy"
                    decoding="async"
                    style="width: 100%; height: 100%; object-fit: cover; object-position: center 18%;"
                  />
                </div>
              </v-card>
            </v-col>
          </v-row>

          <v-divider class="mb-6"></v-divider>

          <v-alert
            :type="error ? 'error' : 'success'"
            variant="tonal"
            :text="error ?? WELCOME_MESSAGE
            "
            rounded="lg"
          ></v-alert>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.border-card {
  border: 1px solid rgba(124, 58, 237, 0.12);
}

.home-feature-card {
  overflow: hidden;
}

.home-feature-image {
  object-position: center 18%;
  transform: scale(1.06);
}
</style>
