import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import { describe, expect, it, vi } from "vitest";

import { useAuth } from "../context/AuthContext.jsx";
import ProtectedRoute from "./ProtectedRoute.jsx";

vi.mock("../context/AuthContext.jsx", () => ({ useAuth: vi.fn() }));

function openDashboard() {
  render(
    <MemoryRouter initialEntries={["/dashboard"]}>
      <Routes>
        <Route path="/login" element={<p>Login page</p>} />
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<p>Dashboard page</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  );
}

describe("ProtectedRoute", () => {
  it("sends visitors who aren't logged in to the login page", () => {
    useAuth.mockReturnValue({ user: null, loading: false });
    openDashboard();
    expect(screen.getByText("Login page")).toBeInTheDocument();
  });

  it("shows the page to a logged-in user", () => {
    useAuth.mockReturnValue({ user: { email: "owner@example.com" }, loading: false });
    openDashboard();
    expect(screen.getByText("Dashboard page")).toBeInTheDocument();
  });

  it("waits while the login is being checked", () => {
    useAuth.mockReturnValue({ user: null, loading: true });
    openDashboard();
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });
});
