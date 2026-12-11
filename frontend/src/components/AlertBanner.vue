<script setup>
defineProps({
  message: { type: String, required: true },
  type: {
    type: String,
    default: "error",
    validator: (v) => ["error", "success", "warning", "info"].includes(v),
  },
});

defineEmits(["close"]);
</script>

<template>
  <div :class="['alert', `alert--${type}`]">
    <span>{{ message }}</span>
    <button class="alert__close" @click="$emit('close')" aria-label="Close">
      ✕
    </button>
  </div>
</template>

<style scoped>
.alert {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
  font-size: 0.875rem;
}

.alert--error {
  background: #fff5f5;
  border: 1px solid #feb2b2;
  color: #c53030;
}
.alert--success {
  background: #f0fff4;
  border: 1px solid #9ae6b4;
  color: #276749;
}
.alert--warning {
  background: #fffaf0;
  border: 1px solid #fbd38d;
  color: #c05621;
}
.alert--info {
  background: #ebf8ff;
  border: 1px solid #90cdf4;
  color: #2a69ac;
}

.alert__close {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 0.85rem;
  color: inherit;
  margin-left: 1rem;
  opacity: 0.7;
}

.alert__close:hover {
  opacity: 1;
}
</style>
