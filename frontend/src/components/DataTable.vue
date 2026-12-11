<script setup>
defineProps({
  columns: {
    type: Array,
    required: true,
  },
  rows: {
    type: Array,
    required: true,
  },
});

defineEmits(["row-click"]);
</script>

<template>
  <div class="table-wrapper">
    <table>
      <thead>
        <tr>
          <th v-for="col in columns" :key="col.key">{{ col.label }}</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="(row, i) in rows"
          :key="row.id ?? i"
          @click="$emit('row-click', row)"
          class="table-row"
        >
          <td v-for="col in columns" :key="col.key">
            <slot :name="col.key" :row="row">
              {{ row[col.key] ?? "—" }}
            </slot>
          </td>
        </tr>
        <tr v-if="rows.length === 0">
          <td :colspan="columns.length" class="empty">No records found.</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

thead tr {
  background: #edf2f7;
}

th {
  text-align: left;
  padding: 0.65rem 0.9rem;
  font-weight: 600;
  color: #4a5568;
  border-bottom: 2px solid #cbd5e0;
  white-space: nowrap;
}

td {
  padding: 0.6rem 0.9rem;
  border-bottom: 1px solid #e2e8f0;
  color: #2d3748;
}

.table-row {
  cursor: pointer;
  transition: background 0.15s;
}

.table-row:hover {
  background: #f7fafc;
}

.empty {
  text-align: center;
  color: #a0aec0;
  padding: 2rem;
}
</style>
