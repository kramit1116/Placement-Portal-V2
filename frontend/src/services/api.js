const STORAGE_KEY = "placement_portal_auth";
const API_BASE = "http://localhost:5000/api";


export function getAuth() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw);
  } catch (error) {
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
  return auth && auth.user ? auth.user.role : "";
}


export function getDashboardRoute(role) {
  if (role === "admin") {
    return "/admin/dashboard";
  }
  if (role === "company") {
    return "/company/dashboard";
  }
  if (role === "student") {
    return "/student/dashboard";
  }
  return "/login";
}


export async function apiFetch(path, options = {}) {
  const headers = options.headers ? { ...options.headers } : {};
  const token = getToken();
  const body = options.body;
  const fetchOptions = {
    method: options.method || "GET",
    headers,
  };

  if (token) {
    fetchOptions.headers.Authorization = `Bearer ${token}`;
  }

  if (body instanceof FormData) {
    fetchOptions.body = body;
  } else if (body !== undefined) {
    fetchOptions.headers["Content-Type"] = "application/json";
    fetchOptions.body = JSON.stringify(body);
  }

  const response = await fetch(`${API_BASE}${path}`, fetchOptions);
  let data = {};

  try {
    data = await response.json();
  } catch (error) {
    data = { message: "Could not read server response" };
  }

  if (!response.ok) {
    throw {
      status: response.status,
      message: data.message || "Request failed",
      data,
    };
  }

  return data;
}


export async function downloadWithToken(path, filename) {
  const token = getToken();
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!response.ok) {
    throw new Error("Download failed");
  }

  const blob = await response.blob();
  const link = document.createElement("a");
  const url = window.URL.createObjectURL(blob);
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}
