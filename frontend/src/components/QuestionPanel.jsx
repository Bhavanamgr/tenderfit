import { useState } from "react";

import { inputClass } from "./Field.jsx";
import { Alert, Badge, Button, Card, CardHeader } from "./ui.jsx";
import { api, getErrorMessage } from "../services/api.js";

const EXAMPLES = ["What is the EMD amount?", "What is the last date for submission?", "Is there a pre-bid meeting?"];

function AnswerItem({ item }) {
  return (
    <li className="rounded-lg border border-slate-200 p-4">
      <p className="text-sm font-semibold text-slate-900">{item.question}</p>
      <p className={`mt-1 ${item.found ? "text-slate-800" : "text-slate-500"}`}>{item.answer}</p>
      {item.pages.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1.5">
          {item.pages.map((page) => (
            <Badge key={page} tone="navy">Page {page}</Badge>
          ))}
        </div>
      )}
      {item.sources.length > 0 && (
        <details className="mt-2 text-sm">
          <summary className="cursor-pointer text-navy-700">Show tender text used</summary>
          <div className="mt-2 space-y-2">
            {item.sources.map((source, index) => (
              <p key={index} className="rounded-md bg-slate-50 px-3 py-2 text-slate-600">
                <span className="font-semibold">Page {source.page_number}: </span>
                {source.text}
              </p>
            ))}
          </div>
        </details>
      )}
    </li>
  );
}

export default function QuestionPanel({ tenderId }) {
  const [question, setQuestion] = useState("");
  const [answers, setAnswers] = useState([]);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");

  async function ask(text) {
    setError("");
    setAsking(true);
    try {
      const response = await api.post(`/tenders/${tenderId}/questions`, { question: text });
      setAnswers((current) => [{ question: text, ...response.data }, ...current]);
      setQuestion("");
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setAsking(false);
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    ask(question.trim());
  }

  return (
    <Card>
      <CardHeader
        title="Ask about this tender"
        description="Answers come only from this tender, with page numbers. The first question takes a little longer."
      />
      <form onSubmit={handleSubmit} className="flex flex-col gap-3 sm:flex-row">
        <input
          className={`${inputClass.replace("mt-1.5 ", "")} flex-1`}
          placeholder="For example: What documents must be uploaded?"
          value={question}
          minLength={3}
          maxLength={500}
          required
          onChange={(event) => setQuestion(event.target.value)}
        />
        <Button disabled={asking}>{asking ? "Searching..." : "Ask"}</Button>
      </form>
      <div className="mt-3 flex flex-wrap gap-2">
        {EXAMPLES.map((example) => (
          <button
            key={example}
            type="button"
            disabled={asking}
            onClick={() => ask(example)}
            className="rounded-full border border-slate-300 px-3 py-1 text-xs text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            {example}
          </button>
        ))}
      </div>
      {error && (
        <div className="mt-4">
          <Alert tone="error">{error}</Alert>
        </div>
      )}
      {answers.length > 0 && (
        <ul className="mt-5 space-y-3">
          {answers.map((item, index) => (
            <AnswerItem key={answers.length - index} item={item} />
          ))}
        </ul>
      )}
    </Card>
  );
}
