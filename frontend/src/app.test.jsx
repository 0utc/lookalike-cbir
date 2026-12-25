import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import App from "./App";
import { SearchProvider } from "./SearchContext";

const category = { id: 1, slug: "chair", name_en: "Chairs", name_fr: "Chaises" };
const product = (id, extra = {}) => ({
  id, name: `Chaise ${id}`, category, brand: "Acme", description: "Une chaise.", price: 49.99,
  currency: "EUR", stock_quantity: 5, in_stock: true, image_url: `/images/${id}.jpg`, ...extra,
});
const json = (body, status = 200) => Promise.resolve(new Response(JSON.stringify(body), { status }));

/** Fake API: routes by URL. `overrides` lets a test replace one route. */
function mockApi(overrides = {}) {
  const routes = {
    "/api/v1/products/suggestions": () => json([product(1), product(2)]),
    "/api/v1/categories": () => json([category]),
    "/api/v1/search/image": () => json({ results: [{ rank: 1, score: 0.87, product: product(3) }],
      no_relevant_result: false, total: 1, model: "mobilenet_v2", threshold: 0 }),
    "/api/v1/search/text": () => json({ results: [{ rank: 1, score: null, product: product(4) }],
      no_relevant_result: false, total: 1, model: null, threshold: null }),
    ...overrides,
  };
  const fn = vi.fn((url) => {
    const key = Object.keys(routes).find((k) => String(url).startsWith(k));
    return key ? routes[key](url) : json({ error: { code: "not_found", message: "Ressource introuvable." } }, 404);
  });
  vi.stubGlobal("fetch", fn);
  return fn;
}

const renderApp = (path = "/") =>
  render(<MemoryRouter initialEntries={[path]}><SearchProvider><App /></SearchProvider></MemoryRouter>);
const png = (size = 100) => new File([new Uint8Array(size)], "chair.png", { type: "image/png" });
const searchButton = () => screen.getByRole("button", { name: /Rechercher|Recherche en cours/ });
const pickFile = (f) => fireEvent.change(screen.getByTestId("file-input"), { target: { files: [f] } });

describe("Home page", () => {
  it("shows suggestions and keeps the search button disabled until the input is valid", async () => {
    mockApi();
    renderApp();
    expect(await screen.findByText("Chaise 1")).toBeTruthy();
    expect(searchButton().disabled).toBe(true);
    fireEvent.change(screen.getByLabelText(/Décrivez le produit/), { target: { value: "   " } });
    expect(searchButton().disabled).toBe(true); // blank text is not valid
    fireEvent.change(screen.getByLabelText(/Décrivez le produit/), { target: { value: "chaise" } });
    expect(searchButton().disabled).toBe(false);
  });

  it("rejects an unsupported file and an oversized file with a clear message", async () => {
    mockApi();
    renderApp();
    pickFile(new File(["x"], "a.gif", { type: "image/gif" }));
    expect((await screen.findByRole("alert")).textContent).toContain("Format non pris en charge");
    expect(searchButton().disabled).toBe(true);
    pickFile(png(5 * 1024 * 1024 + 1));
    expect((await screen.findByRole("alert")).textContent).toContain("Image trop lourde");
  });

  it("previews a valid image, allows cancel, and searches with it", async () => {
    const fetchMock = mockApi();
    renderApp();
    pickFile(png());
    expect(await screen.findByAltText("Aperçu de l'image choisie")).toBeTruthy();
    expect(searchButton().disabled).toBe(false);
    fireEvent.click(screen.getByRole("button", { name: "Annuler" }));
    expect(searchButton().disabled).toBe(true);

    pickFile(png());
    await screen.findByAltText("Aperçu de l'image choisie");
    fireEvent.click(searchButton());
    expect(await screen.findByText("Chaise 3")).toBeTruthy(); // results page
    expect(screen.getByText("87 %")).toBeTruthy();            // similarity indicator
    const call = fetchMock.mock.calls.find(([u]) => u === "/api/v1/search/image");
    expect(call[1].method).toBe("POST");
    expect(call[1].body.get("image").name).toBe("chair.png");
  });

  it("shows the API error message, and a retry button on network failure", async () => {
    mockApi({ "/api/v1/search/image": () => json({ error: { code: "invalid_image", message: "Fichier illisible. Ce fichier n'est pas une image valide." } }, 422) });
    renderApp();
    pickFile(png());
    fireEvent.click(searchButton());
    expect((await screen.findByRole("alert")).textContent).toContain("Fichier illisible");

    mockApi({ "/api/v1/search/image": () => Promise.reject(new TypeError("Failed to fetch")) });
    fireEvent.click(searchButton());
    await waitFor(() => expect(screen.getByRole("alert").textContent).toContain("Connexion impossible"));
    expect(screen.getByRole("button", { name: "Réessayer" })).toBeTruthy();
  });

  it("runs a text-only search", async () => {
    const fetchMock = mockApi();
    renderApp();
    fireEvent.change(screen.getByLabelText(/Décrivez le produit/), { target: { value: "chaise" } });
    fireEvent.click(searchButton());
    expect(await screen.findByText("Chaise 4")).toBeTruthy();
    expect(fetchMock.mock.calls.some(([u]) => String(u).startsWith("/api/v1/search/text?q=chaise"))).toBe(true);
    expect(screen.queryByTestId("similarity")).toBeNull(); // no visual score for text search
  });
});

describe("Results page", () => {
  it("shows the 'no relevant result' message", async () => {
    mockApi({ "/api/v1/search/image": () => json({ results: [], no_relevant_result: true, total: 0, model: "mobilenet_v2", threshold: 0.5 }) });
    renderApp();
    pickFile(png());
    fireEvent.click(searchButton());
    expect(await screen.findByText("Aucun produit ne ressemble assez à votre image.")).toBeTruthy();
  });

  it("re-runs the search with the chosen filters and model", async () => {
    const fetchMock = mockApi();
    renderApp();
    pickFile(png());
    fireEvent.click(searchButton());
    await screen.findByText("Chaise 3");
    fireEvent.change(await screen.findByLabelText("Catégorie"), { target: { value: "chair" } });
    fireEvent.change(screen.getByLabelText("Modèle"), { target: { value: "dinov2_small" } });
    fireEvent.click(screen.getByLabelText("En stock"));
    fireEvent.click(screen.getByRole("button", { name: "Appliquer" }));
    await waitFor(() => expect(fetchMock.mock.calls.filter(([u]) => u === "/api/v1/search/image").length).toBe(2));
    const body = fetchMock.mock.calls.filter(([u]) => u === "/api/v1/search/image")[1][1].body;
    expect(body.get("category")).toBe("chair");
    expect(body.get("model")).toBe("dinov2_small");
    expect(body.get("in_stock")).toBe("true");
  });

  it("redirects to the home page when there is no search yet", async () => {
    mockApi();
    renderApp("/results");
    expect(await screen.findByLabelText(/Décrivez le produit/)).toBeTruthy();
  });
});

describe("Product page", () => {
  it("shows the product and similar products from the same category", async () => {
    mockApi({
      "/api/v1/products/7": () => json(product(7, { in_stock: false, stock_quantity: 0 })),
      "/api/v1/products?": () => json({ items: [product(7), product(8)], total: 2, page: 1, page_size: 7 }),
    });
    renderApp("/products/7");
    expect(await screen.findByRole("heading", { name: "Chaise 7" })).toBeTruthy();
    expect(screen.getByText("Rupture de stock")).toBeTruthy();
    expect(await screen.findByText("Produits similaires")).toBeTruthy();
    expect(screen.getByText("Chaise 8")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Trouver des produits similaires" })).toBeTruthy();
  });

  it("shows a message for an unknown product", async () => {
    mockApi();
    renderApp("/products/999");
    expect((await screen.findByRole("alert")).textContent).toContain("Produit introuvable");
  });
});
