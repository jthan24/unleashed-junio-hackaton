<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";
import AlertBanner from "@/components/AlertBanner.vue";
import { createLoan, fetchItems, fetchUsers } from "@/services/api";

const router = useRouter();

const items = ref([]);
const users = ref([]);
const loading = ref(false);
const error = ref(null);

const today = new Date().toISOString().slice(0, 10);

const form = reactive({
  item_id: "",
  receiver_id: "",
  deliverer_id: "",
  authorizer_id: "",
  planned_return_date: "",
});

const errors = reactive({
  item_id: null,
  receiver_id: null,
  deliverer_id: null,
  authorizer_id: null,
  planned_return_date: null,
  _server: null,
});

function validate() {
  errors.item_id = form.item_id ? null : "Item is required";
  errors.receiver_id = form.receiver_id ? null : "Receiver is required";
  errors.deliverer_id = form.deliverer_id ? null : "Deliverer is required";
  errors.authorizer_id = form.authorizer_id ? null : "Authorizer is required";
  errors.planned_return_date = form.planned_return_date
    ? form.planned_return_date >= today
      ? null
      : "Return date must be today or later"
    : "Return date is required";
  return !Object.values(errors).some(Boolean);
}

async function submit() {
  errors._server = null;
  if (!validate()) return;
  loading.value = true;
  try {
    await createLoan(form);
    router.push({ name: "loans" });
  } catch (e) {
    errors._server = e.response?.data?.detail ?? "Failed to register loan";
  } finally {
    loading.value = false;
  }
}

const availableItems = ref([]);

onMounted(async () => {
  error.value = null;
  try {
    const [itemsRes, usersRes] = await Promise.all([
      fetchItems(),
      fetchUsers(),
    ]);
    items.value = itemsRes.data;
    availableItems.value = itemsRes.data.filter(
      (i) => i.status === "DISPONIBLE",
    );
    users.value = usersRes.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load data";
  }
});
</script>

<template>
  <div class="form-page">
    <div class="page-header">
      <h2>Register Loan</h2>
      <RouterLink :to="{ name: 'loans' }" class="btn-secondary"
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

    <form @submit.prevent="submit" class="form-card">
      <div class="field">
        <label
          >Item * <span class="hint">(only available items shown)</span></label
        >
        <select v-model="form.item_id" :class="{ invalid: errors.item_id }">
          <option value="">Select item…</option>
          <option
            v-for="item in availableItems"
            :key="item.id"
            :value="item.id"
          >
            {{ item.code }} — {{ item.name }} ({{ item.location }})
          </option>
        </select>
        <span v-if="errors.item_id" class="field-error">{{
          errors.item_id
        }}</span>
      </div>

      <div class="field">
        <label>Receiver *</label>
        <select
          v-model="form.receiver_id"
          :class="{ invalid: errors.receiver_id }"
        >
          <option value="">Select receiver…</option>
          <option v-for="user in users" :key="user.id" :value="user.id">
            {{ user.name }}
          </option>
        </select>
        <span v-if="errors.receiver_id" class="field-error">{{
          errors.receiver_id
        }}</span>
      </div>

      <div class="field">
        <label>Deliverer *</label>
        <select
          v-model="form.deliverer_id"
          :class="{ invalid: errors.deliverer_id }"
        >
          <option value="">Select deliverer…</option>
          <option v-for="user in users" :key="user.id" :value="user.id">
            {{ user.name }}
          </option>
        </select>
        <span v-if="errors.deliverer_id" class="field-error">{{
          errors.deliverer_id
        }}</span>
      </div>

      <div class="field">
        <label>Authorizer *</label>
        <select
          v-model="form.authorizer_id"
          :class="{ invalid: errors.authorizer_id }"
        >
          <option value="">Select authorizer…</option>
          <option v-for="user in users" :key="user.id" :value="user.id">
            {{ user.name }}
          </option>
        </select>
        <span v-if="errors.authorizer_id" class="field-error">{{
          errors.authorizer_id
        }}</span>
      </div>

      <div class="field">
        <label>Planned Return Date *</label>
        <input
          v-model="form.planned_return_date"
          type="date"
          :min="today"
          :class="{ invalid: errors.planned_return_date }"
        />
        <span v-if="errors.planned_return_date" class="field-error">{{
          errors.planned_return_date
        }}</span>
      </div>

      <div class="form-actions">
        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? "Saving…" : "Register Loan" }}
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

.hint {
  font-weight: 400;
  color: #718096;
  font-size: 0.8rem;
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
</style>
