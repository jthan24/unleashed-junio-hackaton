# Frontend Conventions

## Component Structure

Every Vue component uses `<script setup>` exclusively. The order inside a `.vue` file is always:

```vue
<script setup>
// 1. imports
// 2. props / emits
// 3. store references
// 4. reactive state (ref, reactive, computed)
// 5. lifecycle hooks
// 6. functions
</script>

<template>
  <!-- single root element -->
</template>

<style scoped>
/* only if needed; prefer utility classes */
</style>
```

Never use the Options API (`export default { data(), methods: {} }`). Never use `<script>` without `setup`.

## API Calls

All HTTP calls go through the single Axios instance at `src/services/api.js`. Components never import Axios directly.

Organize API functions by domain in `src/services/api.js`:

```js
// items
export const fetchItems = (params) => api.get('/items', { params })
export const fetchItem = (id) => api.get(`/items/${id}`)
export const createItem = (payload) => api.post('/items', payload)
export const updateItem = (id, payload) => api.patch(`/items/${id}`, payload)

// loans
export const fetchLoans = (params) => api.get('/loans', { params })
export const createLoan = (payload) => api.post('/loans', payload)
export const registerReturn = (id, payload) => api.patch(`/loans/${id}/return`, payload)
```

Always handle errors in the calling component using `try/catch` and display them via `AlertBanner`.

## Auth Store (Pinia)

```js
// src/stores/auth.js
export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') ?? null,
    user: null,
    role: null,
  }),
  actions: {
    async login(email, password) { ... },
    logout() {
      this.token = null
      this.user = null
      this.role = null
      localStorage.removeItem('token')
    },
  },
})
```

The Axios interceptor reads `authStore.token` on every request — no manual header management in components.

## Router and Auth Guard

Protected routes use a `meta: { requiresAuth: true }` flag. The global `beforeEach` guard redirects to `/login` if the token is absent:

```js
router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.token) return { name: 'login' }
})
```

Role-restricted pages (e.g. `UsersView`) also check `auth.role` in the guard or inside the component.

## Error and Loading States

Every view that fetches data follows this pattern:

```vue
<script setup>
const loading = ref(false)
const error = ref(null)
const items = ref([])

onMounted(async () => {
  loading.value = true
  try {
    const res = await fetchItems()
    items.value = res.data
  } catch (e) {
    error.value = e.response?.data?.detail ?? 'Unexpected error'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <AlertBanner v-if="error" :message="error" type="error" />
  <div v-else-if="loading">Loading...</div>
  <DataTable v-else :rows="items" />
</template>
```

Always show `AlertBanner` for errors. Always clear `error` before a retry.

## Reusable Components

### `AlertBanner.vue`
Props: `message: String`, `type: 'error' | 'success' | 'warning' | 'info'`
Emits: `close`

### `KpiCard.vue`
Props: `title: String`, `value: Number | String`, `subtitle: String (optional)`, `color: String (optional)`

### `DataTable.vue`
Props: `columns: Array<{ key, label }>`, `rows: Array<Object>`
Emits: `row-click`

### `NavBar.vue`
Reads `authStore.role` to show/hide role-restricted menu items. Contains the logout button.

## Form Validation

Validate required fields client-side before submitting. Show inline error messages next to each field, not only in `AlertBanner`. After a successful mutation, navigate back to the list view using `router.push()`.

```vue
<script setup>
const errors = reactive({})

function validate() {
  errors.name = payload.name ? null : 'Name is required'
  return !Object.values(errors).some(Boolean)
}

async function submit() {
  if (!validate()) return
  try {
    await createItem(payload)
    router.push({ name: 'items' })
  } catch (e) {
    errors._server = e.response?.data?.detail ?? 'Server error'
  }
}
</script>
```

## Route Names

Use named routes consistently:

| Name            | Path                  | View                  |
|-----------------|-----------------------|-----------------------|
| `login`         | `/login`              | `LoginView`           |
| `dashboard`     | `/`                   | `DashboardView`       |
| `items`         | `/items`              | `ItemsView`           |
| `item-detail`   | `/items/:id`          | `ItemDetailView`      |
| `item-create`   | `/items/new`          | `ItemFormView`        |
| `item-edit`     | `/items/:id/edit`     | `ItemFormView`        |
| `loans`         | `/loans`              | `LoansView`           |
| `loan-create`   | `/loans/new`          | `LoanFormView`        |
| `loan-return`   | `/loans/:id/return`   | `ReturnFormView`      |
| `movements`     | `/movements`          | `MovementsView`       |
| `reports`       | `/reports`            | `ReportsView`         |
| `users`         | `/users`              | `UsersView`           |
