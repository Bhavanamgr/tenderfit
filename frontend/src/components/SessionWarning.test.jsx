import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { useAuth } from "../context/AuthContext.jsx";
import SessionWarning from "./SessionWarning.jsx";

vi.mock("../context/AuthContext.jsx", () => ({ useAuth: vi.fn() }));

const MINUTE = 60_000;

function signedIn({ minutesLeft, refreshSession = vi.fn() }) {
  useAuth.mockReturnValue({
    user: { email: "owner@example.com" },
    expiresAt: Date.now() + minutesLeft * MINUTE,
    refreshSession,
  });
  return refreshSession;
}

beforeEach(() => {
  vi.useFakeTimers({ shouldAdvanceTime: true });
});

afterEach(() => vi.useRealTimers());

describe("SessionWarning", () => {
  it("stays hidden while plenty of time is left", () => {
    signedIn({ minutesLeft: 20 });
    render(<SessionWarning />);
    expect(screen.queryByText(/Your session ends/)).not.toBeInTheDocument();
  });

  it("appears 5 minutes before the login expires", () => {
    signedIn({ minutesLeft: 3 });
    render(<SessionWarning />);
    expect(screen.getByText(/Your session ends in 3 minutes/)).toBeInTheDocument();
  });

  it("appears once time passes", () => {
    signedIn({ minutesLeft: 6 });
    render(<SessionWarning />);
    expect(screen.queryByText(/Your session ends/)).not.toBeInTheDocument();
    act(() => vi.advanceTimersByTime(2 * MINUTE));
    expect(screen.getByText(/Your session ends in 4 minutes/)).toBeInTheDocument();
  });

  it("renews the login when the user asks", async () => {
    const refreshSession = signedIn({ minutesLeft: 2 });
    render(<SessionWarning />);
    await userEvent.click(screen.getByRole("button", { name: "Stay logged in" }));
    expect(refreshSession).toHaveBeenCalledOnce();
  });

  it("shows nothing when nobody is logged in", () => {
    useAuth.mockReturnValue({ user: null, expiresAt: null, refreshSession: vi.fn() });
    const { container } = render(<SessionWarning />);
    expect(container).toBeEmptyDOMElement();
  });
});
