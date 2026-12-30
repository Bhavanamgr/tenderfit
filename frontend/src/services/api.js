import axios from "axios";

export const TOKEN_KEY = "tenderfit_token";

export const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const loggingIn = error.config?.url === "/auth/login";
    if (error.response?.status === 401 && !loggingIn && sessionStorage.getItem(TOKEN_KEY)) {
      sessionStorage.removeItem(TOKEN_KEY);
      window.location.assign("/login?expired=1");
    }
    return Promise.reject(error);
  },
);

export function getErrorMessage(error) {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (error.response?.status === 422) {
    // Show our own validation messages, such as "Date cannot be in the future".
    const ownMessage = Array.isArray(detail) && detail.find((item) => item.msg?.startsWith("Value error, "));
    if (ownMessage) return ownMessage.msg.replace("Value error, ", "");
    return "Please check the details you entered.";
  }
  if (!error.response) return "Could not reach the server. Please check that TenderFit is running.";
  return "Something went wrong. Please try again.";
}
