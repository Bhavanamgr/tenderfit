import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import EligibilityPanel from "../components/EligibilityPanel.jsx";
import { api, getErrorMessage } from "../services/api.js";

const CATEGORY_LABELS = {
  turnover: "Turnover",
  experience: "Experience",
  certification: "Certification",
  similar_work: "Similar work",
  registration: "Registration",
  other: "Other",
};

const rupees = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

function RequirementCard({ requirement }) {
  const needsReview = requirement.review_status === "needs_review";
  return (
    <li className="rounded border border-gray-300 p-4">
      <div className="flex flex-wrap items-center gap-2 text-sm">
        <span className="rounded bg-gray-100 px-2 py-0.5 font-medium">
          {CATEGORY_LABELS[requirement.category] ?? requirement.category}
        </span>
        <span className="text-gray-700">Page {requirement.page_number}</span>
        {!requirement.is_mandatory && (
          <span className="rounded bg-gray-100 px-2 py-0.5">Not mandatory</span>
        )}
        {needsReview ? (
          <span className="rounded bg-amber-100 px-2 py-0.5 text-amber-900">
            Needs review: quote not found on this page
          </span>
        ) : (
          <span className="rounded bg-green-100 px-2 py-0.5 text-green-900">Quote verified</span>
        )}
      </div>
      <p className="mt-2 font-medium">{requirement.description}</p>
      {requirement.amount_rupees !== null && (
        <p className="text-sm text-gray-700">Amount: {rupees.format(requirement.amount_rupees)}</p>
      )}
      <blockquote className="mt-2 border-l-4 border-gray-300 pl-3 text-sm italic text-gray-700">
        "{requirement.source_quote}"
      </blockquote>
    </li>
  );
}

export default function TenderDetailPage() {
  const { tenderId } = useParams();
  const [tender, setTender] = useState(null);
  const [requirements, setRequirements] = useState([]);
  const [error, setError] = useState("");
  const [analyseError, setAnalyseError] = useState("");
  const [analysing, setAnalysing] = useState(false);

  useEffect(() => {
    Promise.all([api.get(`/tenders/${tenderId}`), api.get(`/tenders/${tenderId}/requirements`)])
      .then(([tenderResponse, requirementsResponse]) => {
        setTender(tenderResponse.data);
        setRequirements(requirementsResponse.data);
      })
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, [tenderId]);

  async function analyse() {
    setAnalyseError("");
    setAnalysing(true);
    try {
      const response = await api.post(`/tenders/${tenderId}/extract`);
      setRequirements(response.data);
    } catch (requestError) {
      setAnalyseError(getErrorMessage(requestError));
    } finally {
      setAnalysing(false);
    }
  }

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!tender) return <p>Loading...</p>;

  const needsReviewCount = requirements.filter((r) => r.review_status === "needs_review").length;

  return (
    <div className="space-y-6">
      <Link to="/tenders" className="text-blue-700 hover:underline">Back to tenders</Link>
      <div>
        <h1 className="text-2xl font-bold">{tender.filename}</h1>
        <p className="text-gray-700">{tender.page_count} pages</p>
      </div>

      {tender.status === "no_text" ? (
        <p className="text-red-700">
          No readable text was found. This looks like a scanned PDF, which is not supported yet.
        </p>
      ) : (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center gap-4">
            <h2 className="text-xl font-bold">Eligibility requirements</h2>
            <button
              onClick={analyse}
              disabled={analysing}
              className="rounded bg-blue-700 px-4 py-2 text-white hover:bg-blue-800 disabled:opacity-50"
            >
              {analysing ? "Analysing..." : requirements.length ? "Analyse again" : "Analyse with AI"}
            </button>
          </div>

          {analysing && <p className="text-gray-700">The AI is reading the tender. This can take up to a minute.</p>}
          {analyseError && <p role="alert" className="text-red-700">{analyseError}</p>}

          {requirements.length === 0 && !analysing ? (
            <p className="text-gray-700">Not analysed yet. Click the button to find the requirements.</p>
          ) : (
            <>
              <p className="text-sm text-gray-700">
                {requirements.length} requirements found
                {needsReviewCount > 0 && `, ${needsReviewCount} need review`}. These were extracted by AI:
                always check them against the original tender.
              </p>
              <ul className="space-y-3">
                {requirements.map((requirement) => (
                  <RequirementCard key={requirement.id} requirement={requirement} />
                ))}
              </ul>
            </>
          )}
        </section>
      )}

      <EligibilityPanel tenderId={tenderId} hasRequirements={requirements.length > 0} />

      <details className="rounded border border-gray-300 p-4">
        <summary className="cursor-pointer font-medium">Show page text</summary>
        <div className="mt-4 space-y-4">
          {tender.pages.map((page) => (
            <section key={page.page_number}>
              <h3 className="font-bold">Page {page.page_number}</h3>
              <p className="mt-1 whitespace-pre-wrap text-sm text-gray-800">
                {page.text || "(No text on this page)"}
              </p>
            </section>
          ))}
        </div>
      </details>
    </div>
  );
}
