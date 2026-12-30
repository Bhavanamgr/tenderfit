import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "../services/api.js";
import TendersPage from "./TendersPage.jsx";

vi.mock("../services/api.js", async (importOriginal) => ({
  ...(await importOriginal()),
  api: { get: vi.fn(), post: vi.fn() },
}));

const TENDER = {
  id: 3,
  filename: "Road Work Tender.pdf",
  status: "ready",
  page_count: 12,
  uploaded_at: "2026-12-28T10:00:00Z",
};

function showPage() {
  render(
    <MemoryRouter>
      <TendersPage />
    </MemoryRouter>,
  );
}

function pdf(sizeInBytes, name = "tender.pdf") {
  const file = new File(["%PDF-1.4"], name, { type: "application/pdf" });
  Object.defineProperty(file, "size", { value: sizeInBytes });
  return file;
}

// The test browser (jsdom) doesn't count a file added by a test as filling in the
// required file field, so it would block the form. Real browsers do, so the
// tests submit the form directly.
function submitUpload() {
  fireEvent.submit(screen.getByRole("button", { name: "Upload PDF" }).closest("form"));
}

beforeEach(() => {
  api.get.mockResolvedValue({ data: [TENDER] });
});

describe("TendersPage", () => {
  it("lists the user's tenders with a link to each", async () => {
    showPage();
    const link = await screen.findByRole("link", { name: "Road Work Tender.pdf" });
    expect(link).toHaveAttribute("href", "/tenders/3");
    expect(screen.getByText("Ready")).toBeInTheDocument();
  });

  it("keeps the upload button disabled until a file is chosen", async () => {
    showPage();
    expect(await screen.findByRole("button", { name: "Upload PDF" })).toBeDisabled();
  });

  it("refuses a file over 20 MB without sending it", async () => {
    showPage();
    await userEvent.upload(screen.getByLabelText(/Choose a PDF file/), pdf(21 * 1024 * 1024));
    expect(screen.getByRole("button", { name: "Upload PDF" })).toBeEnabled();
    submitUpload();
    expect(await screen.findByText("The PDF must be 20 MB or smaller")).toBeInTheDocument();
    expect(api.post).not.toHaveBeenCalled();
  });

  it("uploads a PDF and shows what was uploaded", async () => {
    api.post.mockResolvedValue({ data: { ...TENDER, id: 4, filename: "New Tender.pdf", page_count: 5 } });
    showPage();
    await userEvent.upload(screen.getByLabelText(/Choose a PDF file/), pdf(1024, "New Tender.pdf"));
    submitUpload();
    expect(await screen.findByText("Uploaded New Tender.pdf (5 pages).")).toBeInTheDocument();
    expect(api.post).toHaveBeenCalledWith("/tenders", expect.any(FormData));
  });
});
