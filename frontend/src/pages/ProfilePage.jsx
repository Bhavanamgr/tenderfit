import { useEffect, useState } from "react";

import Field from "../components/Field.jsx";
import { CertificationRows, ProjectRows } from "../components/ProfileLists.jsx";
import TurnoverRows from "../components/TurnoverRows.jsx";
import { api, getErrorMessage } from "../services/api.js";

const EMPTY_PROFILE = {
  name: "",
  business_type: "proprietorship",
  started_on: "",
  gstin: "",
  udyam_number: "",
  turnovers: [],
  certifications: [],
  projects: [],
};

const BUSINESS_TYPES = {
  proprietorship: "Proprietorship",
  partnership: "Partnership",
  llp: "LLP",
  private_limited: "Private limited company",
  public_limited: "Public limited company",
  other: "Other",
};

function toForm(profile) {
  return {
    ...profile,
    started_on: profile.started_on ?? "",
    gstin: profile.gstin ?? "",
    udyam_number: profile.udyam_number ?? "",
  };
}

function toRequest(form) {
  return {
    ...form,
    started_on: form.started_on || null,
    gstin: form.gstin || null,
    udyam_number: form.udyam_number || null,
  };
}

export default function ProfilePage() {
  const [form, setForm] = useState(null);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api
      .get("/profile")
      .then((response) => setForm(toForm(response.data)))
      .catch((requestError) => {
        if (requestError.response?.status === 404) setForm(EMPTY_PROFILE);
        else setError(getErrorMessage(requestError));
      });
  }, []);

  function update(field, value) {
    setSaved(false);
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSaving(true);
    try {
      const response = await api.put("/profile", toRequest(form));
      setForm(toForm(response.data));
      setSaved(true);
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setSaving(false);
    }
  }

  if (!form) return <p>{error || "Loading..."}</p>;

  return (
    <form onSubmit={handleSubmit} className="max-w-xl space-y-6">
      <h1 className="text-2xl font-bold">Business profile</h1>

      <Field
        label="Business name"
        required
        maxLength={200}
        value={form.name}
        onChange={(event) => update("name", event.target.value)}
      />
      <label className="block">
        Business type
        <select
          value={form.business_type}
          onChange={(event) => update("business_type", event.target.value)}
          className="mt-1 block w-full rounded border border-gray-400 px-3 py-2"
        >
          {Object.entries(BUSINESS_TYPES).map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
      </label>
      <Field
        label="Business start date (optional)"
        type="date"
        value={form.started_on}
        onChange={(event) => update("started_on", event.target.value)}
      />
      <Field
        label="GSTIN, 15 characters (optional)"
        pattern="[0-9A-Z]{15}"
        maxLength={15}
        value={form.gstin}
        onChange={(event) => update("gstin", event.target.value.toUpperCase())}
      />
      <Field
        label="Udyam registration number (optional)"
        maxLength={30}
        value={form.udyam_number}
        onChange={(event) => update("udyam_number", event.target.value)}
      />

      <TurnoverRows rows={form.turnovers} onChange={(rows) => update("turnovers", rows)} />
      <CertificationRows rows={form.certifications} onChange={(rows) => update("certifications", rows)} />
      <ProjectRows rows={form.projects} onChange={(rows) => update("projects", rows)} />

      {error && <p role="alert" className="text-red-700">{error}</p>}
      {saved && <p role="status" className="text-green-800">Profile saved.</p>}

      <button
        disabled={saving}
        className="rounded bg-blue-700 px-4 py-2 text-white hover:bg-blue-800 disabled:opacity-50"
      >
        {saving ? "Saving..." : "Save profile"}
      </button>
    </form>
  );
}
