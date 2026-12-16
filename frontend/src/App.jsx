import axios from "axios";
import { useEffect, useState } from "react";

export default function App() {
  const [project, setProject] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    axios
      .get("/api/about")
      .then((response) => setProject(response.data))
      .catch(() => setError("Could not reach the server."));
  }, []);

  return (
    <main className="mx-auto max-w-xl p-8">
      {error && <p className="text-red-700">{error}</p>}
      {!error && !project && <p>Loading...</p>}
      {project && (
        <>
          <h1 className="text-3xl font-bold">{project.name}</h1>
          <p className="mt-2 text-gray-700">{project.description}</p>
        </>
      )}
    </main>
  );
}
