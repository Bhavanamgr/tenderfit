import { useState } from "react";
import { Link } from "react-router";

import AuthCard from "../components/AuthCard.jsx";
import Field from "../components/Field.jsx";
import { Alert, Button } from "../components/ui.jsx";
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
    return (
      <AuthCard title="Account created" description={`Your account for ${email} is ready.`}>
        <Link
          to="/login"
          className="inline-flex w-full items-center justify-center rounded-md bg-navy-700 px-4 py-2 text-sm font-semibold text-white hover:bg-navy-800"
        >
          Continue to log in
        </Link>
      </AuthCard>
    );
  }

  return (
    <AuthCard
      title="Create your account"
      description="Free to use. You only need an email and a password."
      footer={
        <>
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-navy-700 hover:underline">Log in</Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        <Field
          label="Email"
          type="email"
          required
          autoComplete="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
        <Field
          label="Password"
          hint="At least 8 characters."
          type="password"
          required
          minLength={8}
          maxLength={128}
          autoComplete="new-password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />
        {error && <Alert tone="error">{error}</Alert>}
        <Button disabled={saving} className="w-full">
          {saving ? "Creating account..." : "Create account"}
        </Button>
      </form>
    </AuthCard>
  );
}
