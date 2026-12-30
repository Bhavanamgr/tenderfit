import { describe, expect, it } from "vitest";

import { getErrorMessage } from "./api.js";

function errorWith(status, detail) {
  return { response: { status, data: { detail } } };
}

describe("getErrorMessage", () => {
  it("shows the message the API sent", () => {
    expect(getErrorMessage(errorWith(409, "Email is already registered"))).toBe("Email is already registered");
  });

  it("shows our own validation message", () => {
    const detail = [{ loc: ["body", "started_on"], msg: "Value error, Date cannot be in the future" }];
    expect(getErrorMessage(errorWith(422, detail))).toBe("Date cannot be in the future");
  });

  it("uses a general message for other validation errors", () => {
    const detail = [{ loc: ["body", "gstin"], msg: "String should match pattern" }];
    expect(getErrorMessage(errorWith(422, detail))).toBe("Please check the details you entered.");
  });

  it("says when the server can't be reached", () => {
    expect(getErrorMessage({ message: "Network Error" })).toBe(
      "Could not reach the server. Please check that TenderFit is running.",
    );
  });

  it("has a fallback for anything else", () => {
    expect(getErrorMessage({ response: { status: 500, data: {} } })).toBe("Something went wrong. Please try again.");
  });
});
