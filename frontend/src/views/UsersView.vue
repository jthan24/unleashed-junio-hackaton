<script setup>
import { onMounted, reactive, ref } from "vue";
import AlertBanner from "@/components/AlertBanner.vue";
import DataTable from "@/components/DataTable.vue";
import { createUser, fetchUsers } from "@/services/api";

const users = ref([]);
const loading = ref(false);
const error = ref(null);
const success = ref(null);
const showForm = ref(false);

const form = reactive({ name: "", email: "", password: "", role: "" });
const errors = reactive({
  name: null,
  email: null,
  password: null,
  role: null,
  _server: null,
});

const ROLES = ["ADMINISTRADOR", "ALMACEN", "INSTRUCTOR"];

const columns = [
  { key: "name", label: "Name" },
  { key: "email", label: "Email" },
  { key: "role", label: "Role" },
  { key: "created_at", label: "Created" },
];

function validate() {
  errors.name = form.name.trim() ? null : "Name is required";
  errors.email = form.email.trim() ? null : "Email is required";
  errors.password = form.password ? null : "Password is required";
  errors.role = form.role ? null : "Role is required";
  return !errors.name && !errors.email && !errors.password && !errors.role;
}

function resetForm() {
  form.name = "";
  form.email = "";
  form.password = "";
  form.role = "";
  Object.keys(errors).forEach((k) => (errors[k] = null));
}

async function load() {
  error.value = null;
  loading.value = true;
  try {
    const res = await fetchUsers();
    users.value = res.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load users";
  } finally {
    loading.value = false;
  }
}

async function submit() {
  errors._server = null;
  success.value = null;
  if (!validate()) return;
  loading.value = true;
  try {
    await createUser(form);
    success.value = `User '${form.name}' created successfully.`;
    resetForm();
    showForm.value = false;
    await load();
  } catch (e) {
    errors._server = e.response?.data?.detail ?? "Failed to create user";
  } finally {
    loading.value = false;
  }
}

function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString();
}

onMounted(load);
</script>

<template>
  <div>
    <div class="page-header">
      <h2>Users</h2>
      <button class="btn-primary" @click="showForm = !showForm">
        {{ showForm ? "Cancel" : "+ New User" }}
      </button>
    </div>

    <AlertBanner
      v-if="error"
      :message="error"
      type="error"
      @close="error = null"
    />
    <AlertBanner
      v-if="success"
      :message="success"
      type="success"
      @close="success = null"
    />

    <div v-if="showForm" class="form-card">
      <h3>Register New User</h3>
      <AlertBanner
        v-if="errors._server"
        :message="errors._server"
        type="error"
        @close="errors._server = null"
      />

      <form @submit.prevent="submit">
        <div class="field">
          <label>Name *</label>
          <input v-model="form.name" :class="{ invalid: errors.name }" />
          <span v-if="errors.name" class="field-error">{{ errors.name }}</span>
        </div>

        <div class="field">
          <label>Email *</label>
          <input
            v-model="form.email"
            type="email"
            :class="{ invalid: errors.email }"
          />
          <span v-if="errors.email" class="field-error">{{
            errors.email
          }}</span>
        </div>

        <div class="field">
          <label>Password *</label>
          <input
            v-model="form.password"
            type="password"
            :class="{ invalid: errors.password }"
          />
          <span v-if="errors.password" class="field-error">{{
            errors.password
          }}</span>
        </div>

        <div class="field">
          <label>Role *</label>
          <select v-model="form.role" :class="{ invalid: errors.role }">
            <option value="">Select role…</option>
            <option v-for="r in ROLES" :key="r" :value="r">{{ r }}</option>
          </select>
          <span v-if="errors.role" class="field-error">{{ errors.role }}</span>
        </div>

        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? "Saving…" : "Create User" }}
        </button>
      </form>
    </div>

    <div v-if="loading && !showForm" class="loading">Loading…</div>

    <DataTable v-else :columns="columns" :rows="users">
      <template #role="{ row }">
        <span :class="['badge', `badge--${row.role.toLowerCase()}`]">{{
          row.role
        }}</span>
      </template>
      <template #created_at="{ row }">
        {{ formatDate(row.created_at) }}
      </template>
    </DataTable>
  </div>
</template>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.25rem;
}

.page-header h2 {
  font-size: 1.4rem;
  color: #1a202c;
}

.btn-primary {
  background: #3182ce;
  color: #fff;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary:hover:not(:disabled) {
  background: #2b6cb0;
}
.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.form-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  max-width: 480px;
}

.form-card h3 {
  font-size: 1rem;
  margin-bottom: 1.25rem;
  color: #2d3748;
}

.field {
  display: flex;
  flex-direction: column;
  margin-bottom: 1rem;
}

label {
  font-size: 0.875rem;
  font-weight: 600;
  margin-bottom: 0.4rem;
  color: #2d3748;
}

input,
select {
  padding: 0.55rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
  font-size: 0.9rem;
}

input:focus,
select:focus {
  outline: none;
  border-color: #4299e1;
}
input.invalid,
select.invalid {
  border-color: #e53e3e;
}

.field-error {
  color: #e53e3e;
  font-size: 0.8rem;
  margin-top: 0.3rem;
}

.badge {
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}

.badge--administrador {
  background: #fed7d7;
  color: #742a2a;
}
.badge--almacen {
  background: #bee3f8;
  color: #2a4365;
}
.badge--instructor {
  background: #c6f6d5;
  color: #22543d;
}

.loading {
  color: #718096;
  padding: 2rem;
  text-align: center;
}
</style>
