<script setup>
import { onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import AlertBanner from "@/components/AlertBanner.vue";
import DataTable from "@/components/DataTable.vue";
import { fetchItem, fetchItemMovements, fetchPrediction } from "@/services/api";

const route = useRoute();
const router = useRouter();

const item = ref(null);
const movements = ref([]);
const prediction = ref(null);
const loading = ref(false);
const error = ref(null);

const movementColumns = [
  { key: "type", label: "Type" },
  { key: "quantity", label: "Qty" },
  { key: "origin", label: "From" },
  { key: "destination", label: "To" },
  { key: "notes", label: "Notes" },
  { key: "occurred_at", label: "Date" },
];

const TYPE_COLORS = {
  INGRESO: { bg: "#c6f6d5", color: "#22543d" },
  SALIDA: { bg: "#fed7d7", color: "#742a2a" },
  TRASLADO: { bg: "#bee3f8", color: "#2a4365" },
  PRESTAMO: { bg: "#fefcbf", color: "#744210" },
  DEVOLUCION: { bg: "#e9d8fd", color: "#44337a" },
  INCIDENCIA: { bg: "#fed7d7", color: "#742a2a" },
};

function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString();
}

onMounted(async () => {
  error.value = null;
  loading.value = true;
  try {
    const [itemRes, movRes] = await Promise.all([
      fetchItem(route.params.id),
      fetchItemMovements(route.params.id),
    ]);
    item.value = itemRes.data;
    movements.value = movRes.data;

    // Load AI prediction independently — don't block on failure
    try {
      const predRes = await fetchPrediction(route.params.id);
      prediction.value = predRes.data;
    } catch {
      prediction.value = null;
    }
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load item";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div>
    <div class="page-header">
      <h2>Item Detail</h2>
      <div class="header-actions">
        <RouterLink
          v-if="item"
          :to="{ name: 'item-edit', params: { id: item.id } }"
          class="btn-secondary"
        >
          Edit
        </RouterLink>
        <RouterLink :to="{ name: 'items' }" class="btn-secondary"
          >← Back</RouterLink
        >
      </div>
    </div>

    <AlertBanner
      v-if="error"
      :message="error"
      type="error"
      @close="error = null"
    />
    <div v-if="loading" class="loading">Loading…</div>

    <template v-else-if="item">
      <!-- Item metadata -->
      <div class="item-card">
        <div class="item-grid">
          <div class="meta-row">
            <span class="label">Code</span><span>{{ item.code }}</span>
          </div>
          <div class="meta-row">
            <span class="label">Name</span><span>{{ item.name }}</span>
          </div>
          <div class="meta-row">
            <span class="label">Category</span><span>{{ item.category }}</span>
          </div>
          <div class="meta-row">
            <span class="label">Location</span><span>{{ item.location }}</span>
          </div>
          <div class="meta-row">
            <span class="label">Quantity</span><span>{{ item.quantity }}</span>
          </div>
          <div class="meta-row">
            <span class="label">Status</span>
            <span :class="['badge', `badge--${item.status.toLowerCase()}`]">{{
              item.status
            }}</span>
          </div>
        </div>
      </div>

      <!-- AI Prediction card -->
      <div v-if="prediction" class="prediction-card">
        <div class="prediction-header">
          🤖 AI Demand Prediction (next 30 days)
        </div>
        <div class="prediction-body">
          <span class="prediction-value"
            >{{ prediction.predicted_units_next_30d }} units</span
          >
          <span :class="['confidence', `confidence--${prediction.confidence}`]">
            {{ prediction.confidence }} confidence
          </span>
        </div>
      </div>

      <!-- Movement history -->
      <h3 class="section-title">Movement History</h3>
      <DataTable :columns="movementColumns" :rows="movements">
        <template #type="{ row }">
          <span
            class="badge"
            :style="{
              background: TYPE_COLORS[row.type]?.bg,
              color: TYPE_COLORS[row.type]?.color,
            }"
          >
            {{ row.type }}
          </span>
        </template>
        <template #occurred_at="{ row }">
          {{ formatDate(row.occurred_at) }}
        </template>
      </DataTable>
    </template>
  </div>
</template>

<style scoped>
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

.header-actions {
  display: flex;
  gap: 0.75rem;
}

.btn-secondary {
  color: #4a5568;
  font-size: 0.875rem;
  text-decoration: none;
  padding: 0.4rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
}

.btn-secondary:hover {
  background: #f7fafc;
}

.item-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}

.item-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.5rem 1rem;
}

.meta-row {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  padding: 0.4rem 0;
  border-bottom: 1px solid #f0f4f8;
  font-size: 0.9rem;
}

.label {
  font-weight: 600;
  color: #4a5568;
  min-width: 80px;
}

.badge {
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}

.badge--disponible {
  background: #c6f6d5;
  color: #22543d;
}
.badge--prestado {
  background: #bee3f8;
  color: #2a4365;
}
.badge--dañado {
  background: #fed7d7;
  color: #742a2a;
}
.badge--dado_de_baja {
  background: #e2e8f0;
  color: #4a5568;
}

.prediction-card {
  background: #ebf8ff;
  border: 1px solid #90cdf4;
  border-radius: 8px;
  padding: 1rem 1.25rem;
  margin-bottom: 1.5rem;
}

.prediction-header {
  font-weight: 600;
  color: #2a69ac;
  margin-bottom: 0.5rem;
}

.prediction-body {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.prediction-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #1a202c;
}

.confidence {
  font-size: 0.8rem;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  font-weight: 600;
}

.confidence--high {
  background: #c6f6d5;
  color: #22543d;
}
.confidence--medium {
  background: #fefcbf;
  color: #744210;
}
.confidence--low {
  background: #fed7d7;
  color: #742a2a;
}

.section-title {
  font-size: 1.1rem;
  color: #2d3748;
  margin-bottom: 0.75rem;
}

.loading {
  color: #718096;
  padding: 2rem;
  text-align: center;
}
</style>
