import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "/api",
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  },
);

// --- Auth ---
export const login = (email, password) =>
  api.post("/auth/login", { email, password });

// --- Items ---
export const fetchItems = (params) => api.get("/items", { params });
export const fetchItem = (id) => api.get(`/items/${id}`);
export const createItem = (payload) => api.post("/items", payload);
export const updateItem = (id, payload) => api.patch(`/items/${id}`, payload);
export const fetchItemMovements = (id) => api.get(`/items/${id}/movements`);

// --- Movements ---
export const registerEntry = (payload) => api.post("/movements/entry", payload);
export const registerWithdrawal = (payload) =>
  api.post("/movements/withdrawal", payload);
export const registerTransfer = (payload) =>
  api.post("/movements/transfer", payload);

// --- Loans ---
export const fetchLoans = (params) => api.get("/loans", { params });
export const fetchLoan = (id) => api.get(`/loans/${id}`);
export const createLoan = (payload) => api.post("/loans", payload);
export const registerReturn = (id, payload) =>
  api.patch(`/loans/${id}/return`, payload);

// --- Dashboard ---
export const fetchDashboard = () => api.get("/dashboard");

// --- Reports ---
export const downloadConsumptions = () =>
  api.get("/reports/consumptions", { responseType: "blob" });
export const fetchPrediction = (itemId) =>
  api.get(`/reports/predict/${itemId}`);

// --- Users ---
export const fetchUsers = () => api.get("/users");
export const createUser = (payload) => api.post("/users", payload);

export default api;
