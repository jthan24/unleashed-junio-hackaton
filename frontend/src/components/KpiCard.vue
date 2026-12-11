<script setup>
defineProps({
  title: { type: String, required: true },
  value: { type: [Number, String], required: true },
  subtitle: { type: String, default: null },
  color: { type: String, default: "#3182ce" },
});
</script>

<template>
  <div class="kpi-card" :style="{ borderTopColor: color }">
    <div class="kpi-title">{{ title }}</div>
    <div class="kpi-value" :style="{ color }">{{ value }}</div>
    <div v-if="subtitle" class="kpi-subtitle">{{ subtitle }}</div>
  </div>
</template>

<style scoped>
.kpi-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-top: 4px solid;
  border-radius: 8px;
  padding: 1.25rem 1.5rem;
  min-width: 160px;
}

.kpi-title {
  font-size: 0.8rem;
  font-weight: 600;
  color: #718096;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 0.5rem;
}

.kpi-value {
  font-size: 2rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.25rem;
}

.kpi-subtitle {
  font-size: 0.8rem;
  color: #a0aec0;
}
</style>
