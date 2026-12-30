import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import EligibilityPanel from "../components/EligibilityPanel.jsx";
import QuestionPanel from "../components/QuestionPanel.jsx";
import { Alert, Badge, Button, Card, CardHeader, CheckIcon, FileIcon } from "../components/ui.jsx";
import { api, getErrorMessage } from "../services/api.js";
import { CATEGORY_LABELS } from "../labels.js";

const rupees = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

function Steps({ hasText, hasRequirements, checked }) {
  const steps = [
    { label: "PDF text read", done: hasText },
    { label: "Requirements found by AI", done: hasRequirements },
    { label: "Eligibility checked by rules", done: checked, current: hasRequirements },
  ];
  return (
    <ol className="flex flex-wrap gap-x-6 gap-y-2 text-sm">
      {steps.map((step, index) => (
        <li key={step.label} className="flex items-center gap-2">
          <span
            className={`flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold ${
              step.done ? "bg-emerald-600 text-white" : step.current ? "bg-navy-700 text-white" : "bg-slate-200 text-slate-600"
            }`}
          >
            {step.done ? <CheckIcon className="h-3.5 w-3.5" /> : index + 1}
          </span>
          <span className={step.done || step.current ? "font-medium text-slate-800" : "text-slate-500"}>
            {step.label}
          </span>
        </li>
      ))}
    </ol>
  );
}

function RequirementItem({ requirement }) {
  const needsReview = requirement.review_status === "needs_review";
  return (
    <li className="py-4 first:pt-0 last:pb-0">
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
          {CATEGORY_LABELS[requirement.category] ?? requirement.category}
        </span>
        {!requirement.is_mandatory && <Badge>Optional</Badge>}
        {needsReview ? (
          <Badge tone="amber">Needs review: quote not found on page</Badge>
        ) : (
          <Badge tone="green">Quote verified</Badge>
        )}
        <span className="ml-auto text-xs text-slate-500">Page {requirement.page_number}</span>
      </div>
      <p className="mt-1.5 font-medium text-slate-900">{requirement.description}</p>
      {requirement.amount_rupees !== null && (
        <p className="text-sm text-slate-600">Amount: {rupees.format(requirement.amount_rupees)}</p>
      )}
      <p className="mt-2 border-l-2 border-slate-200 pl-3 text-sm italic text-slate-600">
        "{requirement.source_quote}"
      </p>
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
  const [deleting, setDeleting] = useState(false);
  const navigate = useNavigate();
  const [checked, setChecked] = useState(false);
  // goes up each time the requirements are found again, so the result reloads
  const [requirementsVersion, setRequirementsVersion] = useState(0);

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
      setRequirementsVersion((version) => version + 1);
    } catch (requestError) {
      setAnalyseError(getErrorMessage(requestError));
    } finally {
      setAnalysing(false);
    }
  }

  async function deleteTender() {
    if (!window.confirm(`Delete "${tender.filename}" and all its results? This cannot be undone.`)) return;
    setDeleting(true);
    try {
      await api.delete(`/tenders/${tenderId}`);
      navigate("/tenders");
    } catch (requestError) {
      setError(getErrorMessage(requestError));
      setDeleting(false);
    }
  }

  if (error) return <Alert tone="error">{error}</Alert>;
  if (!tender) return <p className="text-slate-600">Loading tender...</p>;

  const hasText = tender.status !== "no_text";
  const hasRequirements = requirements.length > 0;
  const needsReviewCount = requirements.filter((r) => r.review_status === "needs_review").length;

  const analyseButton = (
    <Button variant={hasRequirements ? "secondary" : "primary"} onClick={analyse} disabled={analysing}>
      {analysing ? "Reading tender..." : hasRequirements ? "Find requirements again" : "Find requirements with AI"}
    </Button>
  );

  return (
    <div className="space-y-6">
      <Link to="/tenders" className="text-sm font-semibold text-navy-700 hover:underline">
        &larr; Back to tenders
      </Link>

      <Card>
        <div className="flex flex-wrap items-start gap-4">
          <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-navy-50 text-navy-700">
            <FileIcon className="h-6 w-6" />
          </span>
          <div className="min-w-0 flex-1">
            <h1 className="break-words text-xl font-bold sm:text-2xl">{tender.filename}</h1>
            <p className="mt-1 text-sm text-slate-600">
              {tender.page_count} pages, uploaded {new Date(tender.uploaded_at).toLocaleDateString("en-IN")}
            </p>
          </div>
          <Button variant="danger" onClick={deleteTender} disabled={deleting}>
            {deleting ? "Deleting..." : "Delete"}
          </Button>
        </div>
        <div className="mt-5 border-t border-slate-100 pt-4">
          <Steps hasText={hasText} hasRequirements={hasRequirements} checked={checked} />
        </div>
      </Card>

      {!hasText && (
        <Alert tone="warning">
          No readable text was found. This looks like a scanned PDF, which is not supported yet.
        </Alert>
      )}

      {hasText && !hasRequirements && (
        <Card>
          <CardHeader
            title="Find the eligibility requirements"
            description="AI reads the tender and lists each requirement with its page number and exact quote. This can take up to a minute."
            actions={analyseButton}
          />
          {analyseError && <Alert tone="error">{analyseError}</Alert>}
        </Card>
      )}

      <EligibilityPanel
        tenderId={tenderId}
        hasRequirements={hasRequirements}
        onResult={setChecked}
        refreshKey={requirementsVersion}
      />

      {hasText && <QuestionPanel tenderId={tenderId} />}

      {hasRequirements && (
        <Card>
          <CardHeader
            title={`Requirements found by AI (${requirements.length})`}
            description={
              needsReviewCount > 0
                ? `${needsReviewCount} need review because their quote was not found on the page.`
                : "Every quote was found on its page in the tender."
            }
            actions={analyseButton}
          />
          {analyseError && (
            <div className="mb-4">
              <Alert tone="error">{analyseError}</Alert>
            </div>
          )}
          <ul className="divide-y divide-slate-100">
            {requirements.map((requirement) => (
              <RequirementItem key={requirement.id} requirement={requirement} />
            ))}
          </ul>
        </Card>
      )}

      <details className="group rounded-xl border border-slate-200 bg-white shadow-sm">
        <summary className="cursor-pointer px-5 py-4 font-semibold text-slate-800 sm:px-6">
          Show the tender's page text
        </summary>
        <div className="space-y-5 border-t border-slate-100 px-5 py-5 sm:px-6">
          {tender.pages.map((page) => (
            <section key={page.page_number}>
              <h3 className="text-sm font-semibold text-slate-500">Page {page.page_number}</h3>
              <p className="mt-1 whitespace-pre-wrap text-sm text-slate-800">
                {page.text || "(No text on this page)"}
              </p>
            </section>
          ))}
        </div>
      </details>
    </div>
  );
}
