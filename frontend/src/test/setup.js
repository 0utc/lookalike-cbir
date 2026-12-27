import { afterEach, vi } from "vitest";
import { cleanup } from "@testing-library/react";

// jsdom has no object URLs; the app only needs a string back.
URL.createObjectURL = vi.fn(() => "blob:preview");
URL.revokeObjectURL = vi.fn();

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});
