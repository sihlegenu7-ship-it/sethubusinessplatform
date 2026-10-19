<template>
  <v-app>
    <v-app-bar color="primary" elevation="2">
      <v-app-bar-title>Sethu's Studio</v-app-bar-title>
      <v-spacer />
      <v-btn variant="text" to="/">Home</v-btn>
      <v-btn variant="text" to="/services">Services</v-btn>
      <v-btn variant="text" to="/looks">Lookbook</v-btn>
      <v-btn variant="text" to="/bookings">My Bookings</v-btn>
      <v-btn variant="text" to="/admin/login">Admin</v-btn>
    </v-app-bar>

    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>
