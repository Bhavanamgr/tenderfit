import { useEffect, useState } from "react";
import { Link } from "react-router";

import {
  Alert,
  Badge,
  Button,
  Card,
  CardHeader,
  CheckIcon,
  CrossIcon,
  EmptyState,
  InfoIcon,
  QuestionIcon,
  UserCheckIcon,
} from "./ui.jsx";
import { api, getErrorMessage } from "../services/api.js";
import { CATEGORY_LABELS } from "../labels.js";

const RESULT_META = {
  ELIGIBLE: {
    label: "Eligible",
    tone: "green",
    Icon: CheckIcon,
    banner: "border-emerald-200 bg-emerald-50",
    iconCircle: "bg-emerald-600 text-white",
    bar: "border-l-emerald-500",
    summary: "Your business meets every mandatory requirement that could be checked.",
  },
  NOT_ELIGIBLE: {
    label: "Not eligible",
    tone: "red",
    Icon: CrossIcon,
    banner: "border-red-200 bg-red-50",
    iconCircle: "bg-red-600 text-white",
    bar: "border-l-red-500",
    summary: "Your business does not meet at least one mandatory requirement.",
  },
  UNCLEAR: {
    label: "Unclear",
    tone: "amber",
    Icon: QuestionIcon,
    banner: "border-amber-200 bg-amber-50",
    iconCircle: "bg-amber-500 text-white",
    bar: "border-l-amber-400",
    summary: "Some mandatory requirements could not be confirmed. See what needs your attention below.",
  },
};

const CONFIRMED_META = { label: "Confirmed by you", tone: "navy", bar: "border-l-navy-500" };

function metaFor(item) {
  return item.user_confirmed ? CONFIRMED_META : RESULT_META[item.result] ?? RESULT_META.UNCLEAR;
}

function Stat({ label, value, className }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-4 py-3">
      <p className={`text-2xl font-bold ${className}`}>{value}</p>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
    </div>
  );
}

function ResultItem({ item, saving, onConfirm }) {
  const meta = metaFor(item);
  return (
    <li className={`rounded-lg border border-l-4 border-slate-200 bg-white p-4 ${meta.bar}`}>
      <div className="flex flex-wrap items-center gap-2">
        <Badge tone={meta.tone}>{meta.label}</Badge>
        <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
          {CATEGORY_LABELS[item.category] ?? item.category}
        </span>
        {!item.is_mandatory && <Badge>Optional</Badge>}
        <span className="ml-auto text-xs text-slate-500">Page {item.page_number}</span>
      </div>
      <p className="mt-2 font-semibold text-slate-900">{item.description}</p>
      <p className="mt-1 text-sm text-slate-700">{item.explanation}</p>
      <blockquote className="mt-3 rounded-md bg-slate-50 px-3 py-2 text-sm italic text-slate-600">
        "{item.source_quote}"
      </blockquote>
      {item.result === "UNCLEAR" && (
        <label className="mt-3 flex items-start gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            className="mt-0.5 h-4 w-4 rounded border-slate-300 accent-navy-700"
            checked={item.user_confirmed}
            disabled={saving}
            onChange={(event) => onConfirm(item, event.target.checked)}
          />
          I have checked this myself and my business meets this condition.
        </label>
      )}
    </li>
  );
}

export default function EligibilityPanel({ tenderId, hasRequirements, onResult, refreshKey }) {
  const [analysis, setAnalysis] = useState(null);
  const [checking, setChecking] = useState(false);
  const [error, setError] = useState("");
  const [savingId, setSavingId] = useState(null);

  useEffect(() => {
    api
      .get(`/tenders/${tenderId}/analyses`)
      .then((response) => setAnalysis(response.data[0] ?? null))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, [tenderId, refreshKey]);

  // tell the page whether a check has been run (for the progress steps)
  useEffect(() => {
    onResult?.(analysis !== null);
  }, [analysis, onResult]);

  async function checkEligibility() {
    setError("");
    setChecking(true);
    try {
      const response = await api.post(`/tenders/${tenderId}/analyses`);
      setAnalysis(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setChecking(false);
    }
  }

  async function setConfirmed(item, confirmed) {
    setError("");
    setSavingId(item.id);
    try {
      const response = await api.put(
        `/tenders/${tenderId}/analyses/${analysis.id}/results/${item.id}/confirmation`,
        { confirmed },
      );
      setAnalysis(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setSavingId(null);
    }
  }

  if (!hasRequirements) return null;

  const results = analysis?.results ?? [];
  const needsAttention = results.filter((r) => r.result === "NOT_ELIGIBLE" || (r.result === "UNCLEAR" && !r.user_confirmed));
  const met = results.filter((r) => r.result === "ELIGIBLE" || r.user_confirmed);
  const count = (result) => results.filter((r) => r.result === result && !r.user_confirmed).length;
  const confirmedCount = results.filter((r) => r.user_confirmed).length;
  const overall = analysis && (RESULT_META[analysis.overall_result] ?? RESULT_META.UNCLEAR);
  const changes = [
    analysis?.profile_changed && "your business profile",
    analysis?.requirements_changed && "the requirements found by AI",
  ].filter(Boolean);

  return (
    <Card>
      <CardHeader
        title="Eligibility result"
        description="Your business profile compared with each requirement, using clear rules."
        actions={
          <Button onClick={checkEligibility} disabled={checking}>
            {checking ? "Checking..." : analysis ? "Check again" : "Check eligibility"}
          </Button>
        }
      />

      {error && (
        <div className="mb-4">
          <Alert tone="error">
            {error}{" "}
            {error.includes("profile") && (
              <Link to="/profile" className="font-semibold underline">Go to your business profile</Link>
            )}
          </Alert>
        </div>
      )}

      {!analysis ? (
        <EmptyState title="Not checked yet">
          Click "Check eligibility" to compare these requirements with your business profile.
        </EmptyState>
      ) : (
        <div className="space-y-6">
          {changes.length > 0 && (
            <Alert tone="warning">
              This result may be out of date: {changes.join(" and ")} changed after this check. Click "Check
              again" to update it.
            </Alert>
          )}
          <div className={`flex flex-wrap items-center gap-4 rounded-xl border p-5 ${overall.banner}`}>
            <span className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-full ${overall.iconCircle}`}>
              <overall.Icon className="h-6 w-6" />
            </span>
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-600">Overall result</p>
              <p className="text-2xl font-bold text-slate-900">{overall.label}</p>
              <p className="mt-0.5 text-sm text-slate-700">{overall.summary}</p>
              {confirmedCount > 0 && (
                <p className="mt-1 flex items-start gap-1.5 text-sm text-navy-800">
                  <UserCheckIcon className="mt-0.5 h-4 w-4 shrink-0" />
                  This result includes {confirmedCount} condition{confirmedCount > 1 ? "s" : ""} you confirmed yourself.
                </p>
              )}
            </div>
            <p className="w-full text-xs text-slate-500 sm:w-auto">
              Checked {new Date(analysis.created_at).toLocaleString("en-IN")}
            </p>
          </div>

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Stat label="Eligible" value={count("ELIGIBLE")} className="text-emerald-700" />
            <Stat label="Confirmed by you" value={confirmedCount} className="text-navy-700" />
            <Stat label="Not eligible" value={count("NOT_ELIGIBLE")} className="text-red-700" />
            <Stat label="Unclear" value={count("UNCLEAR")} className="text-amber-700" />
          </div>

          {needsAttention.length > 0 && (
            <div>
              <h3 className="mb-3 font-semibold">Needs your attention ({needsAttention.length})</h3>
              <ul className="space-y-3">
                {needsAttention.map((item) => (
                  <ResultItem key={item.id} item={item} saving={savingId === item.id} onConfirm={setConfirmed} />
                ))}
              </ul>
            </div>
          )}

          {met.length > 0 && (
            <div>
              <h3 className="mb-3 font-semibold">Requirements met ({met.length})</h3>
              <ul className="space-y-3">
                {met.map((item) => (
                  <ResultItem key={item.id} item={item} saving={savingId === item.id} onConfirm={setConfirmed} />
                ))}
              </ul>
            </div>
          )}

          <div className="flex gap-2 rounded-md bg-slate-50 px-4 py-3 text-sm text-slate-600">
            <InfoIcon className="mt-0.5 h-4 w-4 shrink-0" />
            <p>
              This is an automated check to help you. Requirements were found by AI and decided by clear rules.
              Please verify every condition in the original tender document before applying.
            </p>
          </div>
        </div>
      )}
    </Card>
  );
}
