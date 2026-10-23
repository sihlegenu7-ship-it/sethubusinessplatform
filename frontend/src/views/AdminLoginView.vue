<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAdminStore } from '../stores/adminStore'

const router = useRouter()
const { login } = useAdminStore()

const password = ref('')
const loading = ref(false)
const error = ref('')

async function handleLogin() {
  error.value = ''
  loading.value = true
  
  try {
    await login(password.value)
    router.push('/admin')
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Login failed'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="py-8">
    <v-row justify="center">
      <v-col cols="12" md="6" lg="4">
        <v-card class="pa-8 rounded-xl" elevation="4">
          <div class="text-center mb-6">
            <p class="text-overline text-primary mb-1">Sethu's Studio</p>
            <h1 class="text-h4 font-weight-bold">Admin Access</h1>
          </div>

          <v-alert v-if="error" type="error" variant="tonal" class="mb-4" :text="error" />

          <v-form @submit.prevent="handleLogin">
            <v-text-field
              v-model="password"
              label="Password"
              type="password"
              autocomplete="current-password"
              required
              class="mb-6"
            />

            <v-btn
              type="submit"
              color="primary"
              size="large"
              block
              :loading="loading"
            >
              Login
            </v-btn>
          </v-form>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
