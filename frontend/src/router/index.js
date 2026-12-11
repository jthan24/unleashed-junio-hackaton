import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const routes = [
  {
    path: "/login",
    name: "login",
    component: () => import("@/views/LoginView.vue"),
  },
  {
    path: "/",
    name: "dashboard",
    component: () => import("@/views/DashboardView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/items",
    name: "items",
    component: () => import("@/views/ItemsView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/items/new",
    name: "item-create",
    component: () => import("@/views/ItemFormView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/items/:id",
    name: "item-detail",
    component: () => import("@/views/ItemDetailView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/items/:id/edit",
    name: "item-edit",
    component: () => import("@/views/ItemFormView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/loans",
    name: "loans",
    component: () => import("@/views/LoansView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/loans/new",
    name: "loan-create",
    component: () => import("@/views/LoanFormView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/loans/:id/return",
    name: "loan-return",
    component: () => import("@/views/ReturnFormView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/movements",
    name: "movements",
    component: () => import("@/views/MovementsView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/reports",
    name: "reports",
    component: () => import("@/views/ReportsView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/users",
    name: "users",
    component: () => import("@/views/UsersView.vue"),
    meta: { requiresAuth: true, requiresRole: "ADMINISTRADOR" },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  const auth = useAuthStore();
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: "login" };
  }
  if (to.meta.requiresRole && auth.role !== to.meta.requiresRole) {
    return { name: "dashboard" };
  }
});

export default router;
