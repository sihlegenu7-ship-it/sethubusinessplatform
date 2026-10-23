<script setup lang="ts">
import { ref } from 'vue'
import { useDisplay } from 'vuetify'

const { mdAndUp } = useDisplay()
const menuOpen = ref(false)

const navLinks = [
  { title: 'Home', to: '/', icon: 'mdi-home-outline' },
  { title: 'Services', to: '/services', icon: 'mdi-content-cut' },
  { title: 'Lookbook', to: '/looks', icon: 'mdi-image-multiple-outline' },
  { title: 'My Bookings', to: '/bookings', icon: 'mdi-calendar-check-outline' },
  { title: 'Admin', to: '/admin/login', icon: 'mdi-lock-outline' },
]
</script>

<template>
  <v-app>
    <v-app-bar color="primary" elevation="2">
      <v-app-bar-title>
        <router-link to="/" class="app-title">Sethu's Studio</router-link>
      </v-app-bar-title>

      <nav v-if="mdAndUp" aria-label="Main">
        <v-btn v-for="link in navLinks" :key="link.to" variant="text" :to="link.to">{{ link.title }}</v-btn>
      </nav>
      <!-- On phones the menu button sits on the right, within easy reach of the thumb. -->
      <v-app-bar-nav-icon
        v-else
        aria-label="Open menu"
        aria-controls="mobile-menu"
        :aria-expanded="menuOpen"
        @click="menuOpen = !menuOpen"
      />
    </v-app-bar>

    <v-navigation-drawer
      v-if="!mdAndUp"
      id="mobile-menu"
      v-model="menuOpen"
      location="bottom"
      temporary
      class="mobile-menu"
    >
      <nav aria-label="Main">
        <v-list nav density="comfortable">
          <v-list-item
            v-for="link in navLinks"
            :key="link.to"
            :to="link.to"
            :prepend-icon="link.icon"
            :title="link.title"
            class="mobile-menu__item"
            @click="menuOpen = false"
          />
        </v-list>
      </nav>
    </v-navigation-drawer>

    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<style scoped>
.app-title {
  color: inherit;
  text-decoration: none;
  /* 44px tap area without changing the bar's appearance. */
  display: inline-flex;
  align-items: center;
  min-height: 44px;
}

.mobile-menu {
  /* Keep the last link clear of the iPhone home indicator. */
  padding-bottom: env(safe-area-inset-bottom);
}

.mobile-menu__item {
  min-height: 48px;
}
</style>
