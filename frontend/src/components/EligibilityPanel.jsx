import { useEffect, useState } from "react";
import { Link } from "react-router";

import { api, getErrorMessage } from "../services/api.js";

const RESULT_STYLES = {
  ELIGIBLE: { label: "Eligible", badge: "bg-green-100 text-green-900", box: "border-green-300 bg-green-50" },
  NOT_ELIGIBLE: { label: "Not eligible", badge: "bg-red-100 text-red-900", box: "border-red-300 bg-red-50" },
  UNCLEAR: { label: "Unclear", badge: "bg-amber-100 text-amber-900", box: "border-amber-300 bg-amber-50" },
};

const SUMMARIES = {
  ELIGIBLE: "Your business meets every mandatory requirement that could be checked.",
  NOT_ELIGIBLE: "Your business does not meet at least one mandatory requirement.",
  UNCLEAR: "Some mandatory requirements could not be confirmed. See what is missing below.",
};

function ResultBadge({ result }) {
  const style = RESULT_STYLES[result] ?? RESULT_STYLES.UNCLEAR;
  return <span className={`rounded px-2 py-0.5 text-sm font-medium ${style.badge}`}>{style.label}</span>;
}

export default function EligibilityPanel({ tenderId, hasRequirements }) {
  const [analysis, setAnalysis] = useState(null);
  const [checking, setChecking] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get(`/tenders/${tenderId}/analyses`)
      .then((response) => setAnalysis(response.data[0] ?? null))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, [tenderId]);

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

  if (!hasRequirements) return null;

  const count = (result) => analysis.results.filter((r) => r.result === result).length;
  const overall = analysis && (RESULT_STYLES[analysis.overall_result] ?? RESULT_STYLES.UNCLEAR);

  return (
    <section className="space-y-4">
      <div className="flex flex-wrap items-center gap-4">
        <h2 className="text-xl font-bold">Eligibility check</h2>
        <button
          onClick={checkEligibility}
          disabled={checking}
          className="rounded bg-blue-700 px-4 py-2 text-white hover:bg-blue-800 disabled:opacity-50"
        >
          {checking ? "Checking..." : analysis ? "Check again" : "Check eligibility"}
        </button>
      </div>

      {error && (
        <p role="alert" className="text-red-700">
          {error}{" "}
          {error.includes("profile") && (
            <Link to="/profile" className="underline">Go to your profile</Link>
          )}
        </p>
      )}

      {!analysis ? (
        <p className="text-gray-700">
          Compare these requirements with your business profile to see if you are eligible.
        </p>
      ) : (
        <>
          <div className={`rounded border-2 p-4 ${overall.box}`}>
            <p className="text-sm text-gray-700">Overall result</p>
            <p className="text-3xl font-bold">{overall.label}</p>
            <p className="mt-1">{SUMMARIES[analysis.overall_result]}</p>
            <p className="mt-2 text-sm text-gray-700">
              {count("ELIGIBLE")} eligible, {count("NOT_ELIGIBLE")} not eligible, {count("UNCLEAR")} unclear.
              Checked on {new Date(analysis.created_at).toLocaleString("en-IN")}.
            </p>
          </div>

          <ul className="space-y-3">
            {analysis.results.map((item) => (
              <li key={item.id} className="rounded border border-gray-300 p-4">
                <div className="flex flex-wrap items-center gap-2">
                  <ResultBadge result={item.result} />
                  {!item.is_mandatory && (
                    <span className="rounded bg-gray-100 px-2 py-0.5 text-sm">Optional</span>
                  )}
                  <span className="text-sm text-gray-700">Page {item.page_number}</span>
                </div>
                <p className="mt-2 font-medium">{item.description}</p>
                <p className="mt-1">{item.explanation}</p>
                <p className="mt-2 border-l-4 border-gray-300 pl-3 text-sm italic text-gray-600">
                  "{item.source_quote}"
                </p>
              </li>
            ))}
          </ul>

          <p className="text-sm text-gray-600">
            This is an automated check to help you. Please verify every condition in the original tender
            document before applying.
          </p>
        </>
      )}
    </section>
  );
}
