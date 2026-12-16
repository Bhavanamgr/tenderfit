import { useState } from "react";

import { api, getErrorMessage } from "../services/api.js";

export default function RegisterPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [registered, setRegistered] = useState(false);
  const [saving, setSaving] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSaving(true);
    try {
      await api.post("/auth/register", { email, password });
      setRegistered(true);
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setSaving(false);
    }
  }

  if (registered) {
    return <p className="text-green-800">Account created for {email}.</p>;
  }

  return (
    <form onSubmit={handleSubmit} className="max-w-sm space-y-4">
      <h1 className="text-2xl font-bold">Create an account</h1>

      <label className="block">
        Email
        <input
          type="email"
          required
          autoComplete="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          className="mt-1 w-full rounded border border-gray-400 px-3 py-2"
        />
      </label>

      <label className="block">
        Password (at least 8 characters)
        <input
          type="password"
          required
          minLength={8}
          maxLength={128}
          autoComplete="new-password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          className="mt-1 w-full rounded border border-gray-400 px-3 py-2"
        />
      </label>

      {error && <p role="alert" className="text-red-700">{error}</p>}

      <button
        disabled={saving}
        className="rounded bg-blue-700 px-4 py-2 text-white hover:bg-blue-800 disabled:opacity-50"
      >
        {saving ? "Creating..." : "Create account"}
      </button>
    </form>
  );
}
