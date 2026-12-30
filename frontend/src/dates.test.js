import { afterEach, expect, it, vi } from "vitest";

import { todayInIndia } from "./dates.js";

afterEach(() => vi.useRealTimers());

it("uses India's date, which is ahead of UTC late in the evening", () => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-12-30T20:00:00Z")); // 1:30 am on 31 December in India
  expect(todayInIndia()).toBe("2026-12-31");
});

it("returns the YYYY-MM-DD format that date inputs need", () => {
  expect(todayInIndia()).toMatch(/^\d{4}-\d{2}-\d{2}$/);
});
