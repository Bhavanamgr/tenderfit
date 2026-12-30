import { useEffect, useState } from "react";

import Field, { SelectField } from "../components/Field.jsx";
import { CertificationRows, ProjectRows } from "../components/ProfileLists.jsx";
import TurnoverRows from "../components/TurnoverRows.jsx";
import { Alert, Button, Card, CardHeader, PageHeader } from "../components/ui.jsx";
import { todayInIndia } from "../dates.js";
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

  if (!form) return <p className="text-slate-600">{error || "Loading your profile..."}</p>;

  return (
    <form onSubmit={handleSubmit}>
      <PageHeader
        title="Business profile"
        description="These details are compared with each tender's eligibility rules. Missing details are shown as Unclear, never guessed."
      />

      <div className="space-y-6">
        <Card>
          <CardHeader title="Business details" />
          <div className="grid gap-5 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <Field
                label="Business name"
                required
                maxLength={200}
                value={form.name}
                onChange={(event) => update("name", event.target.value)}
              />
            </div>
            <SelectField
              label="Business type"
              value={form.business_type}
              onChange={(event) => update("business_type", event.target.value)}
            >
              {Object.entries(BUSINESS_TYPES).map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </SelectField>
            <Field
              label="Business start date (optional)"
              hint="Used to work out years of experience."
              type="date"
              max={todayInIndia()}
              value={form.started_on}
              onChange={(event) => update("started_on", event.target.value)}
            />
            <Field
              label="GSTIN (optional)"
              hint="15 characters, letters and numbers."
              pattern="[0-9A-Z]{15}"
              maxLength={15}
              value={form.gstin}
              onChange={(event) => update("gstin", event.target.value.toUpperCase())}
            />
            <Field
              label="Udyam registration number (optional)"
              hint="For micro, small and medium enterprises."
              maxLength={30}
              value={form.udyam_number}
              onChange={(event) => update("udyam_number", event.target.value)}
            />
          </div>
        </Card>

        <TurnoverRows rows={form.turnovers} onChange={(rows) => update("turnovers", rows)} />
        <CertificationRows rows={form.certifications} onChange={(rows) => update("certifications", rows)} />
        <ProjectRows rows={form.projects} onChange={(rows) => update("projects", rows)} />

        <div className="sticky bottom-0 -mx-4 border-t border-slate-200 bg-white/95 px-4 py-4 sm:mx-0 sm:rounded-xl sm:border sm:shadow-sm">
          <div className="flex flex-wrap items-center justify-end gap-3">
            {error && <Alert tone="error">{error}</Alert>}
            {saved && <Alert tone="success">Profile saved.</Alert>}
            <Button disabled={saving}>{saving ? "Saving..." : "Save profile"}</Button>
          </div>
        </div>
      </div>
    </form>
  );
}
