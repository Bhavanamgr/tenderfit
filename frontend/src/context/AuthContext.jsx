import { createContext, useContext, useEffect, useState } from "react";

import { api, TOKEN_KEY } from "../services/api.js";

const AuthContext = createContext(null);

// When the token stops working, in milliseconds. The token's middle part holds "exp" in seconds.
function tokenExpiry(token) {
  try {
    const payload = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    return JSON.parse(atob(payload)).exp * 1000;
  } catch {
    return null;
  }
}

function saveToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
  return tokenExpiry(token);
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expiresAt, setExpiresAt] = useState(() => {
    const token = sessionStorage.getItem(TOKEN_KEY);
    return token ? tokenExpiry(token) : null;
  });

  useEffect(() => {
    if (!sessionStorage.getItem(TOKEN_KEY)) {
      setLoading(false);
      return;
    }
    api
      .get("/auth/me")
      .then((response) => setUser(response.data))
      .catch((error) => {
        if (error.response?.status === 401) sessionStorage.removeItem(TOKEN_KEY);
      })
      .finally(() => setLoading(false));
  }, []);

  async function login(email, password) {
    const form = new URLSearchParams({ username: email, password });
    const { data } = await api.post("/auth/login", form);
    setExpiresAt(saveToken(data.access_token));
    const me = await api.get("/auth/me");
    setUser(me.data);
  }

  // Swaps the token for a new 30-minute one (allowed for up to 8 hours after logging in).
  async function refreshSession() {
    const { data } = await api.post("/auth/refresh");
    setExpiresAt(saveToken(data.access_token));
  }

  function logout() {
    sessionStorage.removeItem(TOKEN_KEY);
    setUser(null);
    setExpiresAt(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, expiresAt, login, logout, refreshSession }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
