// Client-side check of a query image. The server validates again (never trust the browser only).
export const MAX_BYTES = 5 * 1024 * 1024;
export const ALLOWED_TYPES = ["image/jpeg", "image/png", "image/webp"];

/** Return null if the file is acceptable, else the i18n key of the error message. */
export function validateImage(file) {
  if (!file) return "errors.unreadable";
  if (!ALLOWED_TYPES.includes(file.type)) return "errors.invalidType";
  if (file.size > MAX_BYTES) return "errors.tooLarge";
  if (file.size === 0) return "errors.unreadable";
  return null;
}
