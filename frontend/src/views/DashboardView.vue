<script setup>
import { onMounted, ref } from "vue";
import AlertBanner from "@/components/AlertBanner.vue";
import DataTable from "@/components/DataTable.vue";
import KpiCard from "@/components/KpiCard.vue";
import { fetchDashboard } from "@/services/api";

const kpis = ref(null);
const loading = ref(false);
const error = ref(null);

const lowStockColumns = [
  { key: "code", label: "Code" },
  { key: "name", label: "Name" },
  { key: "quantity", label: "Qty" },
  { key: "location", label: "Location" },
];

onMounted(async () => {
  error.value = null;
  loading.value = true;
  try {
    const res = await fetchDashboard();
    kpis.value = res.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load dashboard";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div>
    <h2 class="page-title">Dashboard</h2>

    <AlertBanner
      v-if="error"
      :message="error"
      type="error"
      @close="error = null"
    />
    <div v-if="loading" class="loading">Loading…</div>

    <template v-else-if="kpis">
      <!-- KPI Cards -->
      <div class="kpi-grid">
        <KpiCard
          title="Total Items"
          :value="kpis.total_items"
          color="#3182ce"
        />
        <KpiCard
          title="Pending Loans"
          :value="kpis.pending_loans"
          color="#d69e2e"
          subtitle="Awaiting return"
        />
        <KpiCard
          title="Overdue Loans"
          :value="kpis.overdue_loans"
          color="#e53e3e"
          subtitle="Past return date"
        />
        <KpiCard
          title="Low Stock Items"
          :value="kpis.low_stock_items.length"
          color="#805ad5"
          subtitle="Qty ≤ 2"
        />
      </div>

      <!-- Items by location -->
      <div class="section">
        <h3 class="section-title">Items by Location</h3>
        <div class="location-grid">
          <div
            v-for="(count, location) in kpis.items_by_location"
            :key="location"
            class="location-card"
          >
            <div class="location-name">{{ location }}</div>
            <div class="location-count">{{ count }}</div>
          </div>
        </div>
      </div>

      <!-- Low stock table -->
      <div class="section" v-if="kpis.low_stock_items.length > 0">
        <h3 class="section-title">⚠️ Low Stock Alert</h3>
        <DataTable :columns="lowStockColumns" :rows="kpis.low_stock_items" />
      </div>

      <!-- Quick links -->
      <div class="section quick-links">
        <RouterLink :to="{ name: 'loans' }" class="quick-link"
          >View Loans →</RouterLink
        >
        <RouterLink :to="{ name: 'items' }" class="quick-link"
          >View Inventory →</RouterLink
        >
        <RouterLink :to="{ name: 'reports' }" class="quick-link"
          >Reports →</RouterLink
        >
      </div>
    </template>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 1.4rem;
  color: #1a202c;
  margin-bottom: 1.5rem;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.section {
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.1rem;
  color: #2d3748;
  margin-bottom: 0.75rem;
}

.location-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.location-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 0.75rem 1.25rem;
  min-width: 120px;
  text-align: center;
}

.location-name {
  font-size: 0.8rem;
  color: #718096;
  font-weight: 600;
  margin-bottom: 0.25rem;
}
.location-count {
  font-size: 1.75rem;
  font-weight: 700;
  color: #2d3748;
}

.quick-links {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.quick-link {
  color: #3182ce;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.9rem;
  padding: 0.5rem 1rem;
  border: 1px solid #bee3f8;
  border-radius: 4px;
  background: #ebf8ff;
}

.quick-link:hover {
  background: #bee3f8;
}

.loading {
  color: #718096;
  padding: 2rem;
  text-align: center;
}
</style>
