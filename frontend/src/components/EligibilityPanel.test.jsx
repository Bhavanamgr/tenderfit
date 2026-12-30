import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "../services/api.js";
import EligibilityPanel from "./EligibilityPanel.jsx";

vi.mock("../services/api.js", async (importOriginal) => ({
  ...(await importOriginal()),
  api: { get: vi.fn(), post: vi.fn(), put: vi.fn() },
}));

function result(overrides) {
  return {
    id: 1,
    category: "turnover",
    description: "Average turnover of at least Rs 50 lakh",
    page_number: 2,
    source_quote: "shall be at least Rs. 50 lakh",
    is_mandatory: true,
    result: "ELIGIBLE",
    explanation: "Your average turnover is Rs 60 lakh.",
    user_confirmed: false,
    ...overrides,
  };
}

function analysis(overrides) {
  return {
    id: 7,
    overall_result: "UNCLEAR",
    created_at: "2026-12-29T03:22:47Z",
    profile_changed: false,
    requirements_changed: false,
    results: [
      result(),
      result({
        id: 2,
        category: "other",
        description: "Not blacklisted",
        result: "UNCLEAR",
        explanation: "This condition cannot be checked automatically.",
      }),
    ],
    ...overrides,
  };
}

function showPanel(props = {}) {
  return render(
    <MemoryRouter>
      <EligibilityPanel tenderId="5" hasRequirements {...props} />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  api.get.mockResolvedValue({ data: [analysis()] });
});

describe("EligibilityPanel", () => {
  it("shows nothing before the requirements are found", () => {
    const { container } = showPanel({ hasRequirements: false });
    expect(container).toBeEmptyDOMElement();
  });

  it("shows the overall result and each requirement", async () => {
    showPanel();
    expect(await screen.findByText("Overall result")).toBeInTheDocument();
    expect(screen.getAllByText("Unclear").length).toBeGreaterThan(0);
    expect(screen.getByText("Needs your attention (1)")).toBeInTheDocument();
    expect(screen.getByText("Requirements met (1)")).toBeInTheDocument();
    expect(api.get).toHaveBeenCalledWith("/tenders/5/analyses");
  });

  it("lets the user confirm an unclear condition", async () => {
    const confirmed = analysis({
      overall_result: "ELIGIBLE",
      results: [result(), result({ id: 2, category: "other", result: "UNCLEAR", user_confirmed: true })],
    });
    api.put.mockResolvedValue({ data: confirmed });
    showPanel();

    await userEvent.click(await screen.findByRole("checkbox"));

    expect(api.put).toHaveBeenCalledWith("/tenders/5/analyses/7/results/2/confirmation", { confirmed: true });
    expect(await screen.findByText(/includes 1 condition you confirmed yourself/)).toBeInTheDocument();
  });

  it("warns when the profile changed after the check", async () => {
    api.get.mockResolvedValue({ data: [analysis({ profile_changed: true })] });
    showPanel();
    expect(await screen.findByText(/This result may be out of date: your business profile changed/)).toBeInTheDocument();
  });

  it("does not warn when nothing changed", async () => {
    showPanel();
    await screen.findByText("Overall result");
    expect(screen.queryByText(/may be out of date/)).not.toBeInTheDocument();
  });

  it("links to the profile when the check needs one", async () => {
    api.get.mockResolvedValue({ data: [] });
    api.post.mockRejectedValue({
      response: { status: 400, data: { detail: "Please create your business profile first." } },
    });
    showPanel();

    await userEvent.click(await screen.findByRole("button", { name: "Check eligibility" }));

    expect(await screen.findByText("Please create your business profile first.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Go to your business profile" })).toHaveAttribute("href", "/profile");
  });

  it("reloads the result when the requirements are found again", async () => {
    const { rerender } = showPanel({ refreshKey: 0 });
    await screen.findByText("Overall result");
    rerender(
      <MemoryRouter>
        <EligibilityPanel tenderId="5" hasRequirements refreshKey={1} />
      </MemoryRouter>,
    );
    await vi.waitFor(() => expect(api.get).toHaveBeenCalledTimes(2));
  });
});
