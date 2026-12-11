<script setup>
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();

function logout() {
  auth.logout();
  router.push({ name: "login" });
}
</script>

<template>
  <nav class="navbar">
    <div class="navbar-brand">📦 Inventarios SENA</div>

    <ul class="navbar-links">
      <li>
        <RouterLink :to="{ name: 'dashboard' }">Dashboard</RouterLink>
      </li>
      <li>
        <RouterLink :to="{ name: 'items' }">Inventario</RouterLink>
      </li>
      <li>
        <RouterLink :to="{ name: 'loans' }">Préstamos</RouterLink>
      </li>
      <li>
        <RouterLink :to="{ name: 'movements' }">Movimientos</RouterLink>
      </li>
      <li>
        <RouterLink :to="{ name: 'reports' }">Reportes</RouterLink>
      </li>
      <li v-if="auth.role === 'ADMINISTRADOR'">
        <RouterLink :to="{ name: 'users' }">Usuarios</RouterLink>
      </li>
    </ul>

    <div class="navbar-user">
      <span class="user-role">{{ auth.role }}</span>
      <button class="logout-btn" @click="logout">Salir</button>
    </div>
  </nav>
</template>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #2b6cb0;
  color: #fff;
  padding: 0.75rem 1.5rem;
  gap: 1rem;
}

.navbar-brand {
  font-weight: 700;
  font-size: 1.1rem;
  white-space: nowrap;
}

.navbar-links {
  display: flex;
  list-style: none;
  margin: 0;
  padding: 0;
  gap: 1.25rem;
  flex-wrap: wrap;
}

.navbar-links a {
  color: #bee3f8;
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
  transition: color 0.2s;
}

.navbar-links a:hover,
.navbar-links a.router-link-active {
  color: #fff;
}

.navbar-user {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  white-space: nowrap;
}

.user-role {
  font-size: 0.8rem;
  background: #2c5282;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
}

.logout-btn {
  background: transparent;
  border: 1px solid #bee3f8;
  color: #bee3f8;
  padding: 0.3rem 0.75rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.875rem;
  transition:
    background 0.2s,
    color 0.2s;
}

.logout-btn:hover {
  background: #fff;
  color: #2b6cb0;
}
</style>
