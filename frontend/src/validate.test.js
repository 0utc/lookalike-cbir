import { describe, expect, it } from "vitest";
import { MAX_BYTES, validateImage } from "./validate";

const file = (type, size) => ({ type, size });

describe("validateImage", () => {
  it("accepts JPEG, PNG and WebP up to 5 MB", () => {
    for (const type of ["image/jpeg", "image/png", "image/webp"]) {
      expect(validateImage(file(type, 1000))).toBeNull();
    }
    expect(validateImage(file("image/png", MAX_BYTES))).toBeNull();
  });
  it("rejects other formats", () => {
    expect(validateImage(file("image/gif", 1000))).toBe("errors.invalidType");
    expect(validateImage(file("application/pdf", 1000))).toBe("errors.invalidType");
    expect(validateImage(file("", 1000))).toBe("errors.invalidType");
  });
  it("rejects files above 5 MB and empty files", () => {
    expect(validateImage(file("image/png", MAX_BYTES + 1))).toBe("errors.tooLarge");
    expect(validateImage(file("image/png", 0))).toBe("errors.unreadable");
    expect(validateImage(null)).toBe("errors.unreadable");
  });
});
