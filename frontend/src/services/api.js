import axios from "axios";

const STORAGE_KEY = "placement_portal_auth";

const api = axios.create({
  baseURL: "http://localhost:5000/api",
});

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function getAuth() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    localStorage.removeItem(STORAGE_KEY);
    return null;
  }
}

export function saveAuth(data) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  window.dispatchEvent(new Event("auth-changed"));
}

export function clearAuth() {
  localStorage.removeItem(STORAGE_KEY);
  window.dispatchEvent(new Event("auth-changed"));
}

export function getToken() {
  const auth = getAuth();
  return auth ? auth.token : "";
}

export function getRole() {
  const auth = getAuth();
  return auth?.user?.role ?? "";
}

export function getDashboardRoute(role) {
  const routes = {
    admin: "/admin/dashboard",
    company: "/company/dashboard",
    student: "/student/dashboard",
  };
  return routes[role] ?? "/login";
}

export async function apiFetch(path, options = {}) {
  const response = await api({
    url: path,
    method: options.method || "GET",
    data: options.body,
    headers: options.headers,
  });
  return response.data;
}

export async function downloadWithToken(path, filename) {
  const response = await api.get(path, { responseType: "blob" });

  const link = document.createElement("a");
  const url = window.URL.createObjectURL(response.data);
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}

export default api;