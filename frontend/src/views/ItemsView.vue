<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AlertBanner from "@/components/AlertBanner.vue";
import DataTable from "@/components/DataTable.vue";
import { fetchItems } from "@/services/api";

const router = useRouter();

const items = ref([]);
const loading = ref(false);
const error = ref(null);

const filters = ref({ name: "", location: "", category: "" });

const LOCATIONS = ["Acopio", "608", "609", "Taller Redes"];
const CATEGORIES = ["equipment", "tool", "consumable", "kit"];

const columns = [
  { key: "code", label: "Code" },
  { key: "name", label: "Name" },
  { key: "category", label: "Category" },
  { key: "location", label: "Location" },
  { key: "quantity", label: "Qty" },
  { key: "status", label: "Status" },
];

async function load() {
  error.value = null;
  loading.value = true;
  try {
    const params = {};
    if (filters.value.name) params.name = filters.value.name;
    if (filters.value.location) params.location = filters.value.location;
    if (filters.value.category) params.category = filters.value.category;
    const res = await fetchItems(params);
    items.value = res.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load inventory";
  } finally {
    loading.value = false;
  }
}

function goToDetail(row) {
  router.push({ name: "item-detail", params: { id: row.id } });
}

onMounted(load);
</script>

<template>
  <div>
    <div class="page-header">
      <h2>Inventory</h2>
      <RouterLink :to="{ name: 'item-create' }" class="btn-primary"
        >+ New Item</RouterLink
      >
    </div>

    <div class="filters">
      <input
        v-model="filters.name"
        placeholder="Search by name…"
        @input="load"
      />
      <select v-model="filters.location" @change="load">
        <option value="">All locations</option>
        <option v-for="loc in LOCATIONS" :key="loc" :value="loc">
          {{ loc }}
        </option>
      </select>
      <select v-model="filters.category" @change="load">
        <option value="">All categories</option>
        <option v-for="cat in CATEGORIES" :key="cat" :value="cat">
          {{ cat }}
        </option>
      </select>
    </div>

    <AlertBanner
      v-if="error"
      :message="error"
      type="error"
      @close="error = null"
    />

    <div v-if="loading" class="loading">Loading…</div>

    <DataTable v-else :columns="columns" :rows="items" @row-click="goToDetail">
      <template #status="{ row }">
        <span :class="['badge', `badge--${row.status.toLowerCase()}`]">
          {{ row.status }}
        </span>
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
  display: flex;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
  flex-wrap: wrap;
}

.filters input,
.filters select {
  padding: 0.5rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 4px;
  font-size: 0.875rem;
  min-width: 160px;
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
</style>
