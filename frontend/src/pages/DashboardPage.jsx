import { useEffect, useState } from "react";
import { Link } from "react-router";

import { Alert, Badge, Card, CardHeader, EmptyState, PageHeader } from "../components/ui.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { api, getErrorMessage } from "../services/api.js";

const RESULT_BADGES = {
  ELIGIBLE: { label: "Eligible", tone: "green" },
  NOT_ELIGIBLE: { label: "Not eligible", tone: "red" },
  UNCLEAR: { label: "Unclear", tone: "amber" },
};

function Stat({ label, value, note, className = "text-slate-900" }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <p className="text-sm font-medium text-slate-600">{label}</p>
      <p className={`mt-2 text-3xl font-bold ${className}`}>{value}</p>
      {note && <p className="mt-1 text-xs text-slate-500">{note}</p>}
    </div>
  );
}

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/dashboard")
      .then((response) => setData(response.data))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, []);

  if (error) return <Alert tone="error">{error}</Alert>;
  if (!data) return <p className="text-slate-600">Loading dashboard...</p>;

  const notChecked = data.total_tenders - data.checked_tenders;

  return (
    <div>
      <PageHeader
        title="Dashboard"
        description={`Signed in as ${user.email}`}
        actions={
          <Link
            to="/tenders"
            className="rounded-md bg-navy-700 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-navy-800"
          >
            Upload a tender
          </Link>
        }
      />

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <Stat label="Tenders uploaded" value={data.total_tenders} />
        <Stat
          label="Checked"
          value={data.checked_tenders}
          note={notChecked > 0 ? `${notChecked} not checked yet` : null}
        />
        <Stat label="Eligible" value={data.eligible} className="text-emerald-700" />
        <Stat label="Not eligible" value={data.not_eligible} className="text-red-700" />
        <Stat label="Needs review" value={data.unclear} className="text-amber-700" />
      </div>

      <Card className="mt-6">
        <CardHeader title="Recent checks" description="The latest eligibility result for each tender." />
        {data.recent.length === 0 ? (
          <EmptyState title="No checks yet">
            Fill in your <Link to="/profile" className="font-semibold text-navy-700 hover:underline">business profile</Link>,
            then upload a tender and click "Check eligibility".
          </EmptyState>
        ) : (
          <ul className="divide-y divide-slate-100">
            {data.recent.map((check) => {
              const badge = RESULT_BADGES[check.overall_result] ?? RESULT_BADGES.UNCLEAR;
              return (
                <li key={check.tender_id} className="flex flex-wrap items-center gap-3 py-3">
                  <Link
                    to={`/tenders/${check.tender_id}`}
                    className="min-w-0 flex-1 truncate font-semibold text-navy-700 hover:underline"
                  >
                    {check.filename}
                  </Link>
                  <Badge tone={badge.tone}>{badge.label}</Badge>
                  <span className="text-sm text-slate-500">
                    {new Date(check.checked_at).toLocaleDateString("en-IN")}
                  </span>
                </li>
              );
            })}
          </ul>
        )}
      </Card>
    </div>
  );
}
