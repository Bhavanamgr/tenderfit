import { Navigate, Outlet } from "react-router";

import { useAuth } from "../context/AuthContext.jsx";

export default function ProtectedRoute() {
  const { user, loading } = useAuth();
  if (loading) return <p className="text-slate-600">Loading...</p>;
  return user ? <Outlet /> : <Navigate to="/login" replace />;
}
