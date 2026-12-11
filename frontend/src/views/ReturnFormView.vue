<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import AlertBanner from "@/components/AlertBanner.vue";
import { fetchLoan, registerReturn } from "@/services/api";

const route = useRoute();
const router = useRouter();

const loan = ref(null);
const loading = ref(false);
const error = ref(null);

const today = new Date().toISOString().slice(0, 10);

const form = reactive({
  actual_return_date: today,
  return_condition: "",
  notes: "",
});

const errors = reactive({
  actual_return_date: null,
  return_condition: null,
  _server: null,
});

function validate() {
  errors.actual_return_date = form.actual_return_date
    ? null
    : "Return date is required";
  errors.return_condition = form.return_condition.trim()
    ? null
    : "Condition is required";
  return !errors.actual_return_date && !errors.return_condition;
}

async function submit() {
  errors._server = null;
  if (!validate()) return;
  loading.value = true;
  try {
    await registerReturn(route.params.id, {
      actual_return_date: form.actual_return_date,
      return_condition: form.return_condition,
      notes: form.notes || null,
    });
    router.push({ name: "loans" });
  } catch (e) {
    errors._server = e.response?.data?.detail ?? "Failed to register return";
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  error.value = null;
  loading.value = true;
  try {
    const res = await fetchLoan(route.params.id);
    loan.value = res.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load loan";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="form-page">
    <div class="page-header">
      <h2>Register Return</h2>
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

    <div v-if="loading" class="loading">Loading…</div>

    <template v-else-if="loan">
      <div class="loan-summary">
        <div class="summary-row">
          <span class="label">Item ID</span>
          <span>{{ loan.item_id }}</span>
        </div>
        <div class="summary-row">
          <span class="label">Planned Return</span>
          <span>{{ loan.planned_return_date }}</span>
        </div>
        <div class="summary-row">
          <span class="label">Status</span>
          <span class="badge badge--pendiente">{{ loan.status }}</span>
        </div>
      </div>

      <form @submit.prevent="submit" class="form-card">
        <div class="field">
          <label>Actual Return Date *</label>
          <input
            v-model="form.actual_return_date"
            type="date"
            :class="{ invalid: errors.actual_return_date }"
          />
          <span v-if="errors.actual_return_date" class="field-error">{{
            errors.actual_return_date
          }}</span>
        </div>

        <div class="field">
          <label>Physical Condition *</label>
          <input
            v-model="form.return_condition"
            placeholder="e.g. Good, Scratched, Dañado, Roto…"
            :class="{ invalid: errors.return_condition }"
          />
          <span v-if="errors.return_condition" class="field-error">{{
            errors.return_condition
          }}</span>
          <span class="hint"
            >Words like "dañado", "roto", "damaged", or "lost" will mark the
            item as damaged.</span
          >
        </div>

        <div class="field">
          <label>Observations (optional)</label>
          <input v-model="form.notes" placeholder="Additional notes…" />
        </div>

        <div class="form-actions">
          <button type="submit" :disabled="loading" class="btn-primary">
            {{ loading ? "Saving…" : "Register Return" }}
          </button>
        </div>
      </form>
    </template>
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

.loan-summary {
  background: #f7fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1rem 1.25rem;
  margin-bottom: 1.5rem;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  padding: 0.4rem 0;
  font-size: 0.9rem;
  border-bottom: 1px solid #e2e8f0;
}

.summary-row:last-child {
  border-bottom: none;
}

.label {
  font-weight: 600;
  color: #4a5568;
}

.badge {
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}

.badge--pendiente {
  background: #fefcbf;
  color: #744210;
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
  font-size: 0.78rem;
  color: #718096;
  margin-top: 0.3rem;
}

input,
select {
  padding: 0.55rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
  font-size: 0.95rem;
}

input:focus {
  outline: none;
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
