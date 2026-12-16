import axios from "axios";

export const api = axios.create({ baseURL: "/api" });

export function getErrorMessage(error) {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (error.response?.status === 422) return "Please check the details you entered.";
  return "Something went wrong. Please try again.";
}
