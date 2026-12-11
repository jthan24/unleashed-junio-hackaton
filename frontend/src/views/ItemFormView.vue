<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import AlertBanner from "@/components/AlertBanner.vue";
import { createItem, fetchItem, updateItem } from "@/services/api";

const route = useRoute();
const router = useRouter();

const isEdit = !!route.params.id;
const loading = ref(false);
const error = ref(null);

const LOCATIONS = ["Acopio", "608", "609", "Taller Redes"];
const CATEGORIES = ["equipment", "tool", "consumable", "kit"];
const STATUSES = ["DISPONIBLE", "DAÑADO", "DADO_DE_BAJA"];

const form = reactive({
  code: "",
  name: "",
  category: "",
  location: "",
  quantity: 0,
  status: "DISPONIBLE",
});

const errors = reactive({
  code: null,
  name: null,
  category: null,
  location: null,
  quantity: null,
  _server: null,
});

function validate() {
  errors.code = form.code.trim() ? null : "Code is required";
  errors.name = form.name.trim() ? null : "Name is required";
  errors.category = form.category ? null : "Category is required";
  errors.location = form.location ? null : "Location is required";
  errors.quantity = form.quantity >= 0 ? null : "Quantity must be 0 or more";
  return !Object.values(errors).some(Boolean);
}

async function submit() {
  errors._server = null;
  if (!validate()) return;

  loading.value = true;
  try {
    if (isEdit) {
      await updateItem(route.params.id, form);
    } else {
      await createItem(form);
    }
    router.push({ name: "items" });
  } catch (e) {
    errors._server = e.response?.data?.detail ?? "Failed to save item";
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  if (!isEdit) return;
  loading.value = true;
  try {
    const res = await fetchItem(route.params.id);
    Object.assign(form, res.data);
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load item";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="form-page">
    <div class="page-header">
      <h2>{{ isEdit ? "Edit Item" : "Register New Item" }}</h2>
      <RouterLink :to="{ name: 'items' }" class="btn-secondary"
        >← Back</RouterLink
      >
    </div>

    <AlertBanner
      v-if="error"
      :message="error"
      type="error"
      @close="error = null"
    />
    <AlertBanner
      v-if="errors._server"
      :message="errors._server"
      type="error"
      @close="errors._server = null"
    />

    <div v-if="loading && isEdit" class="loading">Loading…</div>

    <form v-else @submit.prevent="submit" class="form-card">
      <div class="field">
        <label for="code">Code *</label>
        <input
          id="code"
          v-model="form.code"
          :disabled="isEdit"
          :class="{ invalid: errors.code }"
        />
        <span v-if="errors.code" class="field-error">{{ errors.code }}</span>
      </div>

      <div class="field">
        <label for="name">Name *</label>
        <input
          id="name"
          v-model="form.name"
          :class="{ invalid: errors.name }"
        />
        <span v-if="errors.name" class="field-error">{{ errors.name }}</span>
      </div>

      <div class="field">
        <label for="category">Category *</label>
        <select
          id="category"
          v-model="form.category"
          :class="{ invalid: errors.category }"
        >
          <option value="">Select category…</option>
          <option v-for="cat in CATEGORIES" :key="cat" :value="cat">
            {{ cat }}
          </option>
        </select>
        <span v-if="errors.category" class="field-error">{{
          errors.category
        }}</span>
      </div>

      <div class="field">
        <label for="location">Location *</label>
        <select
          id="location"
          v-model="form.location"
          :class="{ invalid: errors.location }"
        >
          <option value="">Select location…</option>
          <option v-for="loc in LOCATIONS" :key="loc" :value="loc">
            {{ loc }}
          </option>
        </select>
        <span v-if="errors.location" class="field-error">{{
          errors.location
        }}</span>
      </div>

      <div class="field">
        <label for="quantity">Quantity *</label>
        <input
          id="quantity"
          v-model.number="form.quantity"
          type="number"
          min="0"
          :class="{ invalid: errors.quantity }"
        />
        <span v-if="errors.quantity" class="field-error">{{
          errors.quantity
        }}</span>
      </div>

      <div class="field">
        <label for="status">Status</label>
        <select id="status" v-model="form.status">
          <option v-for="s in STATUSES" :key="s" :value="s">{{ s }}</option>
        </select>
      </div>

      <div class="form-actions">
        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? "Saving…" : isEdit ? "Save Changes" : "Register Item" }}
        </button>
      </div>
    </form>
  </div>
</template>

<style scoped>
.form-page {
  max-width: 560px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.page-header h2 {
  font-size: 1.4rem;
  color: #1a202c;
}

.btn-secondary {
  color: #4a5568;
  font-size: 0.875rem;
  text-decoration: none;
}

.btn-secondary:hover {
  color: #2d3748;
}

.form-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1.75rem;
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

input,
select {
  padding: 0.55rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
  font-size: 0.95rem;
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
input:disabled {
  background: #f7fafc;
  color: #718096;
}

.field-error {
  color: #e53e3e;
  font-size: 0.8rem;
  margin-top: 0.3rem;
}

.form-actions {
  margin-top: 1.5rem;
}

.btn-primary {
  background: #3182ce;
  color: #fff;
  border: none;
  padding: 0.65rem 1.5rem;
  border-radius: 4px;
  font-size: 0.95rem;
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

.loading {
  color: #718096;
  padding: 2rem;
  text-align: center;
}
</style>
