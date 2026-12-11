<script setup>
import { ref } from "vue";
import AlertBanner from "@/components/AlertBanner.vue";
import { downloadConsumptions } from "@/services/api";

const downloading = ref(false);
const error = ref(null);
const success = ref(null);

async function downloadCsv() {
  error.value = null;
  success.value = null;
  downloading.value = true;
  try {
    const res = await downloadConsumptions();
    const url = window.URL.createObjectURL(
      new Blob([res.data], { type: "text/csv" }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "consumptions.csv");
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    success.value = "Report downloaded successfully.";
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to download report";
  } finally {
    downloading.value = false;
  }
}
</script>

<template>
  <div>
    <h2 class="page-title">Reports</h2>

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

    <div class="report-card">
      <div class="report-icon">📊</div>
      <div class="report-info">
        <div class="report-title">Consumptions Report</div>
        <div class="report-desc">
          Full history of consumable withdrawals (SALIDA movements) with item,
          quantity, cohort, date, and responsible user.
        </div>
      </div>
      <button class="btn-download" :disabled="downloading" @click="downloadCsv">
        {{ downloading ? "Generating…" : "⬇ Download CSV" }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 1.4rem;
  color: #1a202c;
  margin-bottom: 1.5rem;
}

.report-card {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1.5rem;
  max-width: 640px;
}

.report-icon {
  font-size: 2.5rem;
}

.report-info {
  flex: 1;
}

.report-title {
  font-size: 1rem;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 0.25rem;
}

.report-desc {
  font-size: 0.875rem;
  color: #718096;
}

.btn-download {
  background: #38a169;
  color: #fff;
  border: none;
  padding: 0.65rem 1.25rem;
  border-radius: 4px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}

.btn-download:hover:not(:disabled) {
  background: #2f855a;
}
.btn-download:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
