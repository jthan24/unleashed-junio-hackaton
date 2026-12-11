import { defineStore } from "pinia";
import { login as apiLogin } from "@/services/api";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: localStorage.getItem("token") ?? null,
    user: null,
    role: localStorage.getItem("role") ?? null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
  },

  actions: {
    async login(email, password) {
      const res = await apiLogin(email, password);
      const { access_token, role, name } = res.data;
      this.token = access_token;
      this.role = role;
      this.user = { email, name };
      localStorage.setItem("token", access_token);
      localStorage.setItem("role", role);
    },

    logout() {
      this.token = null;
      this.user = null;
      this.role = null;
      localStorage.removeItem("token");
      localStorage.removeItem("role");
    },
  },
});
