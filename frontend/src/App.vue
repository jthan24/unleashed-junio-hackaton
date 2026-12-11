<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import NavBar from "@/components/NavBar.vue";

const route = useRoute();
const showNav = computed(() => route.name !== "login");
</script>

<template>
  <div id="app">
    <NavBar v-if="showNav" />
    <main>
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

main {
  flex: 1;
  padding: 1.5rem;
}
</style>
