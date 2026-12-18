import { useEffect, useState } from "react";
import { Link } from "react-router";

import { api, getErrorMessage } from "../services/api.js";

const MAX_BYTES = 20 * 1024 * 1024;
const STATUS_LABELS = {
  ready: "Ready",
  no_text: "No readable text (scanned PDF)",
  processing: "Processing",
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
    <div className="space-y-8">
      <h1 className="text-2xl font-bold">Tenders</h1>

      <form onSubmit={handleSubmit} className="space-y-4 rounded border border-gray-300 p-4">
        <label className="block">
          Tender PDF (text-based, up to 20 MB)
          <input
            key={inputKey}
            type="file"
            accept="application/pdf,.pdf"
            required
            onChange={(event) => setFile(event.target.files[0] ?? null)}
            className="mt-1 block"
          />
        </label>
        {error && <p role="alert" className="text-red-700">{error}</p>}
        {message && <p role="status" className="text-green-800">{message}</p>}
        <button
          disabled={uploading || !file}
          className="rounded bg-blue-700 px-4 py-2 text-white hover:bg-blue-800 disabled:opacity-50"
        >
          {uploading ? "Uploading..." : "Upload PDF"}
        </button>
      </form>

      {tenders.length === 0 ? (
        <p className="text-gray-700">No tenders uploaded yet.</p>
      ) : (
        <table className="w-full text-left">
          <thead>
            <tr className="border-b border-gray-300">
              <th className="py-2">File</th>
              <th className="py-2">Pages</th>
              <th className="py-2">Status</th>
              <th className="py-2">Uploaded</th>
            </tr>
          </thead>
          <tbody>
            {tenders.map((tender) => (
              <tr key={tender.id} className="border-b border-gray-200">
                <td className="py-2">
                  <Link to={`/tenders/${tender.id}`} className="text-blue-700 hover:underline">
                    {tender.filename}
                  </Link>
                </td>
                <td className="py-2">{tender.page_count}</td>
                <td className="py-2">{STATUS_LABELS[tender.status] ?? tender.status}</td>
                <td className="py-2">{new Date(tender.uploaded_at).toLocaleDateString("en-IN")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
