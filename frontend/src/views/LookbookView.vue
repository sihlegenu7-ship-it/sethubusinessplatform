<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getLooks, type Look } from '../services/api'

const router = useRouter()
const looks = ref<Look[]>([])
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    looks.value = await getLooks()
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Unable to load the lookbook.'
  } finally {
    loading.value = false
  }
})

function formatPrice(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === '') return 'Please enquire'

  return new Intl.NumberFormat('en-ZA', {
    style: 'currency',
    currency: 'ZAR',
  }).format(Number(value))
}

function bookLook(look: Look) {
  const bookingTarget = {
    name: 'book' as const,
    query: { look: String(look.id) },
  }

  if (look.service_id) {
    router.push({
      ...bookingTarget,
      params: { serviceId: String(look.service_id) },
    })
    return
  }

  router.push(bookingTarget)
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="10" lg="9">
        <div class="mb-6">
          <p class="text-overline mb-1 text-primary">Sethu's Studio</p>
          <h1 class="text-h4 font-weight-bold mb-2">Signature looks</h1>
          <p class="text-body-1 text-medium-emphasis mb-0">
            A curated gallery of beauty looks and styling inspiration, ready to be replaced with Sethu's real portfolio photos.
          </p>
        </div>

        <v-alert v-if="error" type="error" variant="tonal" class="mb-4" :text="error" />
        <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-4" />

        <v-row v-else-if="looks.length" dense>
          <v-col v-for="look in looks" :key="look.id" cols="12" sm="6" lg="4">
            <v-card class="rounded-xl overflow-hidden look-card" elevation="3">
              <div class="look-visual">
                <v-img :src="look.image_url" :alt="look.title" cover height="320" class="look-image bg-grey-lighten-3" />
              </div>

              <v-card-title class="text-h6 font-weight-bold pb-1">{{ look.title }}</v-card-title>

              <v-card-text class="pt-0">
                <v-chip color="primary" variant="tonal" size="small" class="mb-3">
                  {{ look.service?.name ?? 'Custom styling' }}
                </v-chip>

                <p class="text-body-2 text-medium-emphasis mb-3">{{ look.description }}</p>

                <div class="d-flex align-center justify-space-between look-price-row">
                  <span class="text-caption text-uppercase text-primary">Starting from</span>
                  <span class="look-price">{{ formatPrice(look.starting_price ?? look.service?.price) }}</span>
                </div>
              </v-card-text>

              <v-card-actions class="px-4 pb-4 pt-0">
                <v-btn color="primary" block @click="bookLook(look)">Book This Look</v-btn>
              </v-card-actions>
            </v-card>
          </v-col>
        </v-row>

        <v-card v-else variant="tonal" class="pa-6 text-center">
          <p class="text-body-1 mb-0">No looks are live yet. Add Sethu's real photos and look entries here to populate the gallery.</p>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.look-card {
  border: 1px solid rgba(124, 58, 237, 0.08);
}

.look-visual {
  height: 230px;
  overflow: hidden;
}

.look-image {
  object-position: center 18%;
  transform: scale(1.08);
}

.look-price-row {
  padding-top: 0.4rem;
  border-top: 1px solid rgba(124, 58, 237, 0.08);
}

.look-price {
  color: rgb(var(--v-theme-primary));
  font-size: 1.05rem;
  font-weight: 700;
  letter-spacing: 0.01em;
}
</style>
