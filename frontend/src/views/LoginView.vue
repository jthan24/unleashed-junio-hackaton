<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();

const form = reactive({ email: "", password: "" });
const errors = reactive({ email: null, password: null, _server: null });
const loading = ref(false);

function validate() {
  errors.email = form.email ? null : "Email is required";
  errors.password = form.password ? null : "Password is required";
  return !errors.email && !errors.password;
}

async function submit() {
  errors._server = null;
  if (!validate()) return;

  loading.value = true;
  try {
    await auth.login(form.email, form.password);
    router.push({ name: "dashboard" });
  } catch (e) {
    errors._server =
      e.response?.data?.detail ?? "Login failed. Please try again.";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="login-wrapper">
    <div class="login-card">
      <h1>Gestión de Inventarios</h1>
      <p class="subtitle">Centro de Acopio — SENA</p>

      <form @submit.prevent="submit">
        <div class="field">
          <label for="email">Email</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            autocomplete="email"
            :class="{ invalid: errors.email }"
            placeholder="usuario@sena.edu.co"
          />
          <span v-if="errors.email" class="field-error">{{
            errors.email
          }}</span>
        </div>

        <div class="field">
          <label for="password">Password</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            autocomplete="current-password"
            :class="{ invalid: errors.password }"
            placeholder="••••••••"
          />
          <span v-if="errors.password" class="field-error">{{
            errors.password
          }}</span>
        </div>

        <div v-if="errors._server" class="server-error">
          {{ errors._server }}
        </div>

        <button type="submit" :disabled="loading">
          {{ loading ? "Ingresando..." : "Ingresar" }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f4f8;
}

.login-card {
  background: #fff;
  padding: 2.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 16px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
}

h1 {
  font-size: 1.5rem;
  margin-bottom: 0.25rem;
  color: #1a202c;
}

.subtitle {
  color: #718096;
  margin-bottom: 2rem;
  font-size: 0.9rem;
}

.field {
  display: flex;
  flex-direction: column;
  margin-bottom: 1.25rem;
}

label {
  font-size: 0.875rem;
  font-weight: 600;
  margin-bottom: 0.4rem;
  color: #2d3748;
}

input {
  padding: 0.6rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.2s;
}

input:focus {
  border-color: #4299e1;
}

input.invalid {
  border-color: #e53e3e;
}

.field-error {
  color: #e53e3e;
  font-size: 0.8rem;
  margin-top: 0.3rem;
}

.server-error {
  background: #fff5f5;
  border: 1px solid #feb2b2;
  color: #c53030;
  border-radius: 4px;
  padding: 0.6rem 0.75rem;
  font-size: 0.875rem;
  margin-bottom: 1rem;
}

button {
  width: 100%;
  padding: 0.7rem;
  background: #3182ce;
  color: #fff;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

button:hover:not(:disabled) {
  background: #2b6cb0;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
