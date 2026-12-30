import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router";
import { describe, expect, it, vi } from "vitest";

import { useAuth } from "../context/AuthContext.jsx";
import LoginPage from "./LoginPage.jsx";

vi.mock("../context/AuthContext.jsx", () => ({ useAuth: vi.fn() }));

function showLogin(url = "/login", login = vi.fn()) {
  useAuth.mockReturnValue({ login });
  render(
    <MemoryRouter initialEntries={[url]}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/dashboard" element={<p>Dashboard page</p>} />
      </Routes>
    </MemoryRouter>,
  );
  return login;
}

async function fillIn(email, password) {
  await userEvent.type(screen.getByLabelText("Email"), email);
  await userEvent.type(screen.getByLabelText("Password"), password);
  await userEvent.click(screen.getByRole("button", { name: "Log in" }));
}

describe("LoginPage", () => {
  it("logs in and opens the dashboard", async () => {
    const login = showLogin("/login", vi.fn().mockResolvedValue());
    await fillIn("owner@example.com", "correct-password");
    expect(login).toHaveBeenCalledWith("owner@example.com", "correct-password");
    expect(await screen.findByText("Dashboard page")).toBeInTheDocument();
  });

  it("shows the API's message when the password is wrong", async () => {
    const wrongPassword = { response: { status: 401, data: { detail: "Incorrect email or password" } } };
    showLogin("/login", vi.fn().mockRejectedValue(wrongPassword));
    await fillIn("owner@example.com", "wrong-password");
    expect(await screen.findByText("Incorrect email or password")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Log in" })).toBeEnabled();
  });

  it("explains why the user was sent back to log in", () => {
    showLogin("/login?expired=1");
    expect(screen.getByText("Your session has expired. Please log in again.")).toBeInTheDocument();
  });
});
