import { Link } from "react-router";

import { CheckIcon, FileIcon, UserCheckIcon } from "../components/ui.jsx";
import { useAuth } from "../context/AuthContext.jsx";

const STEPS = [
  {
    title: "Add your business profile",
    text: "Turnover for each year, start date, registrations, certificates and past projects.",
    icon: UserCheckIcon,
  },
  {
    title: "Upload a tender PDF",
    text: "AI reads the document and lists every eligibility requirement with its page number.",
    icon: FileIcon,
  },
  {
    title: "Get a clear result",
    text: "Eligible, not eligible or unclear for each requirement, with the reason and the exact tender text.",
    icon: CheckIcon,
  },
];

const PRINCIPLES = [
  ["AI reads, rules decide", "The AI only extracts requirements. Clear Python rules make every eligibility decision."],
  ["Every result has proof", "Each requirement shows the page number and the exact sentence from the tender."],
  ["No guessing", "If information is missing or cannot be checked, TenderFit says so instead of assuming."],
];

export default function HomePage() {
  const { user } = useAuth();
  const primaryLink = user ? "/dashboard" : "/register";

  return (
    <div className="space-y-14">
      <section className="rounded-2xl bg-navy-800 px-6 py-12 text-white sm:px-12 sm:py-16">
        <p className="text-sm font-semibold uppercase tracking-wider text-navy-200">For Indian businesses</p>
        <h1 className="mt-3 max-w-2xl text-3xl font-bold leading-tight text-white sm:text-4xl">
          Know if your business qualifies before you bid.
        </h1>
        <p className="mt-4 max-w-xl text-lg text-navy-100">
          Upload a government tender and see which eligibility conditions you meet, with page references
          for every answer.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link
            to={primaryLink}
            className="rounded-md bg-white px-5 py-2.5 text-sm font-semibold text-navy-800 hover:bg-navy-50"
          >
            {user ? "Go to my dashboard" : "Create a free account"}
          </Link>
          {!user && (
            <Link
              to="/login"
              className="rounded-md border border-white/30 px-5 py-2.5 text-sm font-semibold text-white hover:bg-white/10"
            >
              Log in
            </Link>
          )}
        </div>
      </section>

      <section>
        <h2 className="text-xl font-bold">How it works</h2>
        <ol className="mt-5 grid gap-4 md:grid-cols-3">
          {STEPS.map((step, index) => (
            <li key={step.title} className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex items-center gap-3">
                <span className="flex h-9 w-9 items-center justify-center rounded-full bg-navy-50 text-navy-700">
                  <step.icon />
                </span>
                <span className="text-sm font-semibold text-slate-500">Step {index + 1}</span>
              </div>
              <h3 className="mt-4 font-semibold">{step.title}</h3>
              <p className="mt-1 text-sm text-slate-600">{step.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <h2 className="text-xl font-bold">Built to be trusted</h2>
        <ul className="mt-5 grid gap-6 md:grid-cols-3">
          {PRINCIPLES.map(([title, text]) => (
            <li key={title} className="flex gap-3">
              <CheckIcon className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
              <div>
                <p className="font-semibold">{title}</p>
                <p className="mt-1 text-sm text-slate-600">{text}</p>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
