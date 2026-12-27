// Thin client for the REST API (contract: docs/openapi.yaml). Errors keep the API's own message.
import { t } from "./i18n";

const BASE = "/api/v1";

export class ApiError extends Error {
  constructor(message, { status = 0, code = null, network = false } = {}) {
    super(message);
    this.status = status;
    this.code = code;
    this.network = network;
  }
}

async function request(path, options) {
  let res;
  try {
    res = await fetch(BASE + path, options);
  } catch {
    throw new ApiError(t("errors.network"), { network: true });
  }
  if (!res.ok) {
    let err = null;
    try {
      err = (await res.json()).error;
    } catch { /* body is not JSON */ }
    throw new ApiError(err?.message || t("errors.generic"), { status: res.status, code: err?.code });
  }
  return res.status === 204 ? null : res.json();
}

const clean = (obj) =>
  Object.fromEntries(Object.entries(obj).filter(([, v]) => v !== "" && v != null && v !== false));

export const getSuggestions = (limit = 12) => request(`/products/suggestions?limit=${limit}`);
export const getCategories = () => request("/categories");
export const getProduct = (id) => request(`/products/${id}`);
export const getProducts = (params = {}) =>
  request("/products?" + new URLSearchParams(clean(params)));

export const searchText = (q, filters = {}, topK = 20) =>
  request("/search/text?" + new URLSearchParams(clean({ q, ...filters, top_k: topK })));

export function searchImage({ image, q = "", filters = {}, model = "mobilenet_v2", topK = 20 }) {
  const form = new FormData();
  form.append("image", image);
  for (const [k, v] of Object.entries(clean({ q, ...filters, model, top_k: topK }))) form.append(k, String(v));
  return request("/search/image", { method: "POST", body: form });
}

// ---- admin (needs the X-Admin-Token header) ----
const adminHeaders = (token) => ({ "X-Admin-Token": token });

function productForm(values) {
  const form = new FormData();
  for (const [k, v] of Object.entries(clean({ ...values, image: undefined }))) form.append(k, String(v));
  if (values.image) form.append("image", values.image);
  return form;
}
export const createProduct = (token, values) =>
  request("/admin/products", { method: "POST", headers: adminHeaders(token), body: productForm(values) });
export const updateProduct = (token, id, values) =>
  request(`/admin/products/${id}`, { method: "PUT", headers: adminHeaders(token), body: productForm(values) });
export const deleteProduct = (token, id) =>
  request(`/admin/products/${id}`, { method: "DELETE", headers: adminHeaders(token) });
