import { useEffect, useState } from "react";
import { Link } from "react-router";

import { Alert, Badge, Button, Card, CardHeader, EmptyState, FileIcon, PageHeader } from "../components/ui.jsx";
import { api, getErrorMessage } from "../services/api.js";

const MAX_BYTES = 20 * 1024 * 1024;
const STATUS_BADGES = {
  ready: { label: "Ready", tone: "green" },
  no_text: { label: "Scanned PDF, no text", tone: "amber" },
  processing: { label: "Processing", tone: "gray" },
};

export default function TendersPage() {
  const [tenders, setTenders] = useState([]);
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [uploading, setUploading] = useState(false);
  const [inputKey, setInputKey] = useState(0);

  function loadTenders() {
    api
      .get("/tenders")
      .then((response) => setTenders(response.data))
      .catch((requestError) => setError(getErrorMessage(requestError)));
  }

  useEffect(() => {
    loadTenders();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setMessage("");
    if (file.size > MAX_BYTES) {
      setError("The PDF must be 20 MB or smaller");
      return;
    }
    const formData = new FormData();
    formData.append("file", file);
    setUploading(true);
    try {
      const response = await api.post("/tenders", formData);
      setMessage(`Uploaded ${response.data.filename} (${response.data.page_count} pages).`);
      setFile(null);
      setInputKey((key) => key + 1);
      loadTenders();
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setUploading(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Tenders"
        description="Upload a tender PDF, let AI find the eligibility requirements, then check them against your business profile."
      />

      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)]">
        <Card className="h-fit">
          <CardHeader title="Upload a tender" description="Text-based PDF, up to 20 MB." />
          <form onSubmit={handleSubmit} className="space-y-4">
            <label className="flex cursor-pointer flex-col items-center gap-2 rounded-lg border-2 border-dashed border-slate-300 bg-slate-50 px-4 py-8 text-center hover:border-navy-300 hover:bg-navy-50">
              <FileIcon className="h-8 w-8 text-navy-600" />
              <span className="text-sm font-semibold text-slate-800">
                {file ? file.name : "Choose a PDF file"}
              </span>
              <span className="text-xs text-slate-500">
                {file ? `${(file.size / 1024 / 1024).toFixed(1)} MB` : "Click to browse your computer"}
              </span>
              <input
                key={inputKey}
                type="file"
                accept="application/pdf,.pdf"
                required
                onChange={(event) => setFile(event.target.files[0] ?? null)}
                className="sr-only"
              />
            </label>
            {error && <Alert tone="error">{error}</Alert>}
            {message && <Alert tone="success">{message}</Alert>}
            <Button disabled={uploading || !file} className="w-full">
              {uploading ? "Uploading..." : "Upload PDF"}
            </Button>
          </form>
        </Card>

        <Card>
          <CardHeader title="Your tenders" description={`${tenders.length} uploaded`} />
          {tenders.length === 0 ? (
            <EmptyState title="No tenders yet">Upload your first tender PDF to get started.</EmptyState>
          ) : (
            <div className="-mx-5 overflow-x-auto sm:-mx-6">
              <table className="w-full min-w-[520px] text-left text-sm">
                <thead className="border-y border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                  <tr>
                    <th className="px-5 py-3 font-semibold sm:px-6">File</th>
                    <th className="px-3 py-3 font-semibold">Pages</th>
                    <th className="px-3 py-3 font-semibold">Status</th>
                    <th className="px-5 py-3 font-semibold sm:px-6">Uploaded</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {tenders.map((tender) => {
                    const status = STATUS_BADGES[tender.status] ?? { label: tender.status, tone: "gray" };
                    return (
                      <tr key={tender.id} className="hover:bg-slate-50">
                        <td className="px-5 py-3 sm:px-6">
                          <Link to={`/tenders/${tender.id}`} className="font-semibold text-navy-700 hover:underline">
                            {tender.filename}
                          </Link>
                        </td>
                        <td className="px-3 py-3 text-slate-600">{tender.page_count}</td>
                        <td className="px-3 py-3"><Badge tone={status.tone}>{status.label}</Badge></td>
                        <td className="px-5 py-3 text-slate-600 sm:px-6">
                          {new Date(tender.uploaded_at).toLocaleDateString("en-IN")}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
