import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

export const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
});

api.interceptors.request.use((config) => {
  const tenantId = localStorage.getItem("crm_tenant_id") || "1";

  config.headers["X-Tenant-ID"] = tenantId;

  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers["Authorization"] = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (
      error.response?.status === 401 &&
      !originalRequest._retry &&
      !originalRequest.url.includes("/auth/login")
    ) {
      originalRequest._retry = true;

      try {
        const refreshResponse = await axios.post(
          `${API_BASE_URL}/auth/refresh`,
          {},
          {
            withCredentials: true,
          }
        );

        if (refreshResponse.data?.success) {
          localStorage.setItem(
            "access_token",
            refreshResponse.data.data.access_token
          );

          originalRequest.headers[
            "Authorization"
          ] = `Bearer ${refreshResponse.data.data.access_token}`;

          return api(originalRequest);
        }
      } catch {
        localStorage.removeItem("access_token");
      }
    }

    return Promise.reject(error);
  }
);