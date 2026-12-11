<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AlertBanner from "@/components/AlertBanner.vue";
import DataTable from "@/components/DataTable.vue";
import { fetchLoans } from "@/services/api";

const router = useRouter();

const loans = ref([]);
const loading = ref(false);
const error = ref(null);
const statusFilter = ref("");

const columns = [
  { key: "item_id", label: "Item ID" },
  { key: "receiver_id", label: "Receiver" },
  { key: "planned_return_date", label: "Due Date" },
  { key: "status", label: "Status" },
  { key: "actions", label: "" },
];

function isOverdue(loan) {
  return (
    loan.status === "PENDIENTE" &&
    loan.planned_return_date < new Date().toISOString().slice(0, 10)
  );
}

async function load() {
  error.value = null;
  loading.value = true;
  try {
    const params = {};
    if (statusFilter.value) params.status = statusFilter.value;
    const res = await fetchLoans(params);
    loans.value = res.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load loans";
  } finally {
    loading.value = false;
  }
}

function goToReturn(loan) {
  router.push({ name: "loan-return", params: { id: loan.id } });
}

onMounted(load);
</script>

<template>
  <div>
    <div class="page-header">
      <h2>Loans</h2>
      <RouterLink :to="{ name: 'loan-create' }" class="btn-primary"
        >+ New Loan</RouterLink
      >
    </div>

    <div class="filters">
      <select v-model="statusFilter" @change="load">
        <option value="">All statuses</option>
        <option value="PENDIENTE">Pending</option>
        <option value="DEVUELTO">Returned</option>
        <option value="INCIDENCIA">Incident</option>
      </select>
    </div>

    <AlertBanner
      v-if="error"
      :message="error"
      type="error"
      @close="error = null"
    />
    <div v-if="loading" class="loading">Loading…</div>

    <DataTable v-else :columns="columns" :rows="loans">
      <template #status="{ row }">
        <span
          :class="[
            'badge',
            `badge--${row.status.toLowerCase()}`,
            { overdue: isOverdue(row) },
          ]"
        >
          {{ isOverdue(row) ? "OVERDUE" : row.status }}
        </span>
      </template>
      <template #actions="{ row }">
        <button
          v-if="row.status === 'PENDIENTE'"
          class="btn-return"
          @click.stop="goToReturn(row)"
        >
          Return
        </button>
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
  padding: 0.5rem 1rem;
  border-radius: 4px;
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 600;
}

.btn-primary:hover {
  background: #2b6cb0;
}

.filters {
  margin-bottom: 1.25rem;
}

.filters select {
  padding: 0.5rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
  font-size: 0.875rem;
}

.loading {
  color: #718096;
  padding: 2rem;
  text-align: center;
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
.badge--devuelto {
  background: #c6f6d5;
  color: #22543d;
}
.badge--incidencia {
  background: #fed7d7;
  color: #742a2a;
}
.badge.overdue {
  background: #fed7d7;
  color: #742a2a;
}

.btn-return {
  background: #38a169;
  color: #fff;
  border: none;
  padding: 0.3rem 0.75rem;
  border-radius: 4px;
  font-size: 0.8rem;
  cursor: pointer;
}

.btn-return:hover {
  background: #2f855a;
}
</style>
