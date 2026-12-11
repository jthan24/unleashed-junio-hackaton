<script setup>
import { onMounted, reactive, ref } from "vue";
import AlertBanner from "@/components/AlertBanner.vue";
import {
  fetchItems,
  fetchUsers,
  registerEntry,
  registerTransfer,
  registerWithdrawal,
} from "@/services/api";

const activeTab = ref("entry");

const items = ref([]);
const users = ref([]);
const loading = ref(false);
const error = ref(null);
const success = ref(null);

// --- Entry form ---
const entryForm = reactive({ item_id: "", quantity: 1, origin: "", notes: "" });
const entryErrors = reactive({ item_id: null, quantity: null, _server: null });

// --- Withdrawal form ---
const withdrawalForm = reactive({
  item_id: "",
  quantity: 1,
  authorizer_id: "",
  notes: "",
});
const withdrawalErrors = reactive({
  item_id: null,
  quantity: null,
  authorizer_id: null,
  _server: null,
});

// --- Transfer form ---
const transferForm = reactive({
  item_id: "",
  quantity: 1,
  destination: "",
  authorizer_id: "",
  notes: "",
});
const transferErrors = reactive({
  item_id: null,
  quantity: null,
  destination: null,
  _server: null,
});

const LOCATIONS = ["Acopio", "608", "609", "Taller Redes"];

function resetErrors(errObj) {
  Object.keys(errObj).forEach((k) => (errObj[k] = null));
}

function resetForm(formObj, defaults) {
  Object.assign(formObj, defaults);
}

// --- Validation ---
function validateEntry() {
  entryErrors.item_id = entryForm.item_id ? null : "Item is required";
  entryErrors.quantity =
    entryForm.quantity > 0 ? null : "Quantity must be greater than 0";
  return !entryErrors.item_id && !entryErrors.quantity;
}

function validateWithdrawal() {
  withdrawalErrors.item_id = withdrawalForm.item_id ? null : "Item is required";
  withdrawalErrors.quantity =
    withdrawalForm.quantity > 0 ? null : "Quantity must be greater than 0";
  withdrawalErrors.authorizer_id = withdrawalForm.authorizer_id
    ? null
    : "Authorizer is required";
  return (
    !withdrawalErrors.item_id &&
    !withdrawalErrors.quantity &&
    !withdrawalErrors.authorizer_id
  );
}

function validateTransfer() {
  transferErrors.item_id = transferForm.item_id ? null : "Item is required";
  transferErrors.quantity =
    transferForm.quantity > 0 ? null : "Quantity must be greater than 0";
  transferErrors.destination = transferForm.destination
    ? null
    : "Destination is required";
  return (
    !transferErrors.item_id &&
    !transferErrors.quantity &&
    !transferErrors.destination
  );
}

// --- Submit handlers ---
async function submitEntry() {
  resetErrors(entryErrors);
  success.value = null;
  if (!validateEntry()) return;
  loading.value = true;
  try {
    await registerEntry({
      item_id: entryForm.item_id,
      quantity: entryForm.quantity,
      origin: entryForm.origin || null,
      notes: entryForm.notes || null,
    });
    success.value = "Stock entry registered successfully.";
    resetForm(entryForm, { item_id: "", quantity: 1, origin: "", notes: "" });
  } catch (e) {
    entryErrors._server =
      e.response?.data?.detail ?? "Failed to register entry";
  } finally {
    loading.value = false;
  }
}

async function submitWithdrawal() {
  resetErrors(withdrawalErrors);
  success.value = null;
  if (!validateWithdrawal()) return;
  loading.value = true;
  try {
    await registerWithdrawal({
      item_id: withdrawalForm.item_id,
      quantity: withdrawalForm.quantity,
      authorizer_id: withdrawalForm.authorizer_id,
      notes: withdrawalForm.notes || null,
    });
    success.value = "Withdrawal registered successfully.";
    resetForm(withdrawalForm, {
      item_id: "",
      quantity: 1,
      authorizer_id: "",
      notes: "",
    });
  } catch (e) {
    withdrawalErrors._server =
      e.response?.data?.detail ?? "Failed to register withdrawal";
  } finally {
    loading.value = false;
  }
}

async function submitTransfer() {
  resetErrors(transferErrors);
  success.value = null;
  if (!validateTransfer()) return;
  loading.value = true;
  try {
    await registerTransfer({
      item_id: transferForm.item_id,
      quantity: transferForm.quantity,
      destination: transferForm.destination,
      authorizer_id: transferForm.authorizer_id || null,
      notes: transferForm.notes || null,
    });
    success.value = "Transfer registered successfully.";
    resetForm(transferForm, {
      item_id: "",
      quantity: 1,
      destination: "",
      authorizer_id: "",
      notes: "",
    });
  } catch (e) {
    transferErrors._server =
      e.response?.data?.detail ?? "Failed to register transfer";
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  error.value = null;
  try {
    const [itemsRes, usersRes] = await Promise.all([
      fetchItems(),
      fetchUsers(),
    ]);
    items.value = itemsRes.data;
    users.value = usersRes.data;
  } catch (e) {
    error.value = e.response?.data?.detail ?? "Failed to load data";
  }
});
</script>

<template>
  <div>
    <h2 class="page-title">Stock Movements</h2>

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

    <div class="tabs">
      <button
        v-for="tab in ['entry', 'withdrawal', 'transfer']"
        :key="tab"
        :class="['tab-btn', { active: activeTab === tab }]"
        @click="
          activeTab = tab;
          success = null;
        "
      >
        {{ tab.charAt(0).toUpperCase() + tab.slice(1) }}
      </button>
    </div>

    <div class="form-card">
      <!-- ENTRY TAB -->
      <form v-if="activeTab === 'entry'" @submit.prevent="submitEntry">
        <h3>Register Stock Entry</h3>
        <AlertBanner
          v-if="entryErrors._server"
          :message="entryErrors._server"
          type="error"
          @close="entryErrors._server = null"
        />

        <div class="field">
          <label>Item *</label>
          <select
            v-model="entryForm.item_id"
            :class="{ invalid: entryErrors.item_id }"
          >
            <option value="">Select item…</option>
            <option v-for="item in items" :key="item.id" :value="item.id">
              {{ item.code }} — {{ item.name }}
            </option>
          </select>
          <span v-if="entryErrors.item_id" class="field-error">{{
            entryErrors.item_id
          }}</span>
        </div>

        <div class="field">
          <label>Quantity *</label>
          <input
            v-model.number="entryForm.quantity"
            type="number"
            min="1"
            :class="{ invalid: entryErrors.quantity }"
          />
          <span v-if="entryErrors.quantity" class="field-error">{{
            entryErrors.quantity
          }}</span>
        </div>

        <div class="field">
          <label>Origin (optional)</label>
          <input v-model="entryForm.origin" placeholder="Supplier / source…" />
        </div>

        <div class="field">
          <label>Notes (optional)</label>
          <input v-model="entryForm.notes" placeholder="Additional notes…" />
        </div>

        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? "Saving…" : "Register Entry" }}
        </button>
      </form>

      <!-- WITHDRAWAL TAB -->
      <form
        v-else-if="activeTab === 'withdrawal'"
        @submit.prevent="submitWithdrawal"
      >
        <h3>Register Consumable Withdrawal</h3>
        <AlertBanner
          v-if="withdrawalErrors._server"
          :message="withdrawalErrors._server"
          type="error"
          @close="withdrawalErrors._server = null"
        />

        <div class="field">
          <label>Item *</label>
          <select
            v-model="withdrawalForm.item_id"
            :class="{ invalid: withdrawalErrors.item_id }"
          >
            <option value="">Select item…</option>
            <option v-for="item in items" :key="item.id" :value="item.id">
              {{ item.code }} — {{ item.name }} ({{ item.quantity }} available)
            </option>
          </select>
          <span v-if="withdrawalErrors.item_id" class="field-error">{{
            withdrawalErrors.item_id
          }}</span>
        </div>

        <div class="field">
          <label>Quantity *</label>
          <input
            v-model.number="withdrawalForm.quantity"
            type="number"
            min="1"
            :class="{ invalid: withdrawalErrors.quantity }"
          />
          <span v-if="withdrawalErrors.quantity" class="field-error">{{
            withdrawalErrors.quantity
          }}</span>
        </div>

        <div class="field">
          <label>Authorizer *</label>
          <select
            v-model="withdrawalForm.authorizer_id"
            :class="{ invalid: withdrawalErrors.authorizer_id }"
          >
            <option value="">Select authorizer…</option>
            <option v-for="user in users" :key="user.id" :value="user.id">
              {{ user.name }}
            </option>
          </select>
          <span v-if="withdrawalErrors.authorizer_id" class="field-error">{{
            withdrawalErrors.authorizer_id
          }}</span>
        </div>

        <div class="field">
          <label>Notes / Cohort (optional)</label>
          <input
            v-model="withdrawalForm.notes"
            placeholder="Cohort, purpose…"
          />
        </div>

        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? "Saving…" : "Register Withdrawal" }}
        </button>
      </form>

      <!-- TRANSFER TAB -->
      <form
        v-else-if="activeTab === 'transfer'"
        @submit.prevent="submitTransfer"
      >
        <h3>Register Location Transfer</h3>
        <AlertBanner
          v-if="transferErrors._server"
          :message="transferErrors._server"
          type="error"
          @close="transferErrors._server = null"
        />

        <div class="field">
          <label>Item *</label>
          <select
            v-model="transferForm.item_id"
            :class="{ invalid: transferErrors.item_id }"
          >
            <option value="">Select item…</option>
            <option v-for="item in items" :key="item.id" :value="item.id">
              {{ item.code }} — {{ item.name }} ({{ item.location }})
            </option>
          </select>
          <span v-if="transferErrors.item_id" class="field-error">{{
            transferErrors.item_id
          }}</span>
        </div>

        <div class="field">
          <label>Quantity *</label>
          <input
            v-model.number="transferForm.quantity"
            type="number"
            min="1"
            :class="{ invalid: transferErrors.quantity }"
          />
          <span v-if="transferErrors.quantity" class="field-error">{{
            transferErrors.quantity
          }}</span>
        </div>

        <div class="field">
          <label>Destination *</label>
          <select
            v-model="transferForm.destination"
            :class="{ invalid: transferErrors.destination }"
          >
            <option value="">Select destination…</option>
            <option v-for="loc in LOCATIONS" :key="loc" :value="loc">
              {{ loc }}
            </option>
          </select>
          <span v-if="transferErrors.destination" class="field-error">{{
            transferErrors.destination
          }}</span>
        </div>

        <div class="field">
          <label>Authorizer (optional)</label>
          <select v-model="transferForm.authorizer_id">
            <option value="">Select authorizer…</option>
            <option v-for="user in users" :key="user.id" :value="user.id">
              {{ user.name }}
            </option>
          </select>
        </div>

        <div class="field">
          <label>Notes (optional)</label>
          <input
            v-model="transferForm.notes"
            placeholder="Reason for transfer…"
          />
        </div>

        <button type="submit" :disabled="loading" class="btn-primary">
          {{ loading ? "Saving…" : "Register Transfer" }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.page-title {
  font-size: 1.4rem;
  color: #1a202c;
  margin-bottom: 1.25rem;
}

.tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1.25rem;
  border-bottom: 2px solid #e2e8f0;
  padding-bottom: 0.5rem;
}

.tab-btn {
  background: none;
  border: none;
  padding: 0.5rem 1.25rem;
  font-size: 0.95rem;
  cursor: pointer;
  color: #718096;
  border-radius: 4px 4px 0 0;
  font-weight: 500;
}

.tab-btn.active {
  color: #3182ce;
  border-bottom: 2px solid #3182ce;
  margin-bottom: -2px;
  font-weight: 600;
}
.tab-btn:hover:not(.active) {
  background: #f7fafc;
}

.form-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 1.75rem;
  max-width: 560px;
}

.form-card h3 {
  font-size: 1.1rem;
  margin-bottom: 1.25rem;
  color: #2d3748;
}

.field {
  display: flex;
  flex-direction: column;
  margin-bottom: 1.1rem;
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
  font-size: 0.9rem;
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

.btn-primary {
  margin-top: 0.5rem;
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
