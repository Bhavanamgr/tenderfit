import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";

import { api, getErrorMessage } from "../services/api.js";

export default function TenderDetailPage() {
  const { tenderId } = useParams();
  const [tender, setTender] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get(`/tenders/${tenderId}`)
      .then((response) => setTender(response.data))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }, [tenderId]);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!tender) return <p>Loading...</p>;

  return (
    <div className="space-y-6">
      <Link to="/tenders" className="text-blue-700 hover:underline">Back to tenders</Link>
      <h1 className="text-2xl font-bold">{tender.filename}</h1>
      <p className="text-gray-700">{tender.page_count} pages</p>

      {tender.status === "no_text" && (
        <p className="text-red-700">
          No readable text was found. This looks like a scanned PDF, which is not supported yet.
        </p>
      )}

      {tender.pages.map((page) => (
        <section key={page.page_number} className="rounded border border-gray-300 p-4">
          <h2 className="font-bold">Page {page.page_number}</h2>
          <p className="mt-2 whitespace-pre-wrap text-sm text-gray-800">
            {page.text || "(No text on this page)"}
          </p>
        </section>
      ))}
    </div>
  );
}
