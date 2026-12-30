import { useEffect, useState } from "react";

import { useAuth } from "../context/AuthContext.jsx";
import { getErrorMessage, TOKEN_KEY } from "../services/api.js";
import { Button } from "./ui.jsx";

const WARNING_MS = 5 * 60 * 1000;

// Warns 5 minutes before the login expires, so nobody loses work they haven't saved.
export default function SessionWarning() {
  const { user, expiresAt, refreshSession } = useAuth();
  const [now, setNow] = useState(() => Date.now());
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user) return undefined;
    const timer = setInterval(() => setNow(Date.now()), 10_000);
    return () => clearInterval(timer);
  }, [user]);

  const timeLeft = expiresAt ? expiresAt - now : null;

  // Once the token has expired, go to the login page instead of letting the next save fail.
  useEffect(() => {
    if (user && timeLeft !== null && timeLeft <= 0) {
      sessionStorage.removeItem(TOKEN_KEY);
      window.location.assign("/login?expired=1");
    }
  }, [user, timeLeft]);

  if (!user || timeLeft === null || timeLeft > WARNING_MS || timeLeft <= 0) return null;

  async function stayLoggedIn() {
    setError("");
    setRefreshing(true);
    try {
      await refreshSession();
      setNow(Date.now());
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setRefreshing(false);
    }
  }

  const minutes = Math.max(1, Math.ceil(timeLeft / 60_000));
  return (
    <div className="border-b border-amber-200 bg-amber-50">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-3 px-4 py-3 text-sm text-amber-900 sm:px-6">
        <p className="flex-1">
          Your session ends in {minutes} minute{minutes > 1 ? "s" : ""}. Save your work, or stay logged in.
          {error && <span className="ml-1 font-semibold">{error}</span>}
        </p>
        <Button onClick={stayLoggedIn} disabled={refreshing}>
          {refreshing ? "Renewing..." : "Stay logged in"}
        </Button>
      </div>
    </div>
  );
}
