import axios from "axios";

// ✅ Use env var in prod, fallback to relative path only in dev
const BASE_URL = import.meta.env.VITE_API_BASE || 
  (import.meta.env.DEV ? "/api/v1" : "https://hraibackendd.onrender.com/api/v1");

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      // ✅ Prevent redirect loop on login page
      if (!window.location.pathname.startsWith("/login")) {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        window.location.href = "/login";
      }
    }
    return Promise.reject(err);
  },
);

export function apiErrorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      return detail.map((x: any) => x.msg).join(", ");
    }

    return err.message;
  }

  return "Something went wrong.";
}