import { useEffect, useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { getCategories, searchImage, searchText } from "../api";
import ErrorBanner from "../components/ErrorBanner";
import Filters from "../components/Filters";
import ProductGrid from "../components/ProductGrid";
import { t } from "../i18n";
import { useSearch } from "../SearchContext";

const EMPTY = { category: "", min_price: "", max_price: "", brand: "", in_stock: false, model: "mobilenet_v2" };

export default function Results() {
  const { search, setSearch } = useSearch();
  const [categories, setCategories] = useState([]);
  const [applied, setApplied] = useState(EMPTY);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => { getCategories().then(setCategories).catch(() => {}); }, []);

  if (!search) return <Navigate to="/" replace />;
  const { image, q, response } = search;

  async function apply(next) {
    const { model, ...filters } = next;
    setLoading(true);
    setError(null);
    try {
      const res = image ? await searchImage({ image, q, filters, model }) : await searchText(q, filters);
      setSearch({ image, q, response: res });
      setApplied(next);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }

  const results = response.results;
  const queryLabel = [q && t("results.queryText", { q }), image && t("results.queryImage")].filter(Boolean).join(" + ");
  const hasFilters = Object.entries(applied).some(([k, v]) => k !== "model" && v);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold">{t("results.title")}</h1>
          <p className="text-sm text-navy-soft">
            {queryLabel} · {results.length === 1 ? t("results.count1") : t("results.count", { n: results.length })}
            {results.length > 0 && image && ` · ${t("results.sorted")}`}
          </p>
        </div>
        <Link to="/" className="btn-secondary">{t("nav.newSearch")}</Link>
      </div>

      <div className="grid gap-4 lg:grid-cols-[16rem_1fr]">
        <details open>
          <summary className="btn-secondary mb-2 cursor-pointer lg:hidden">{t("filters.title")}</summary>
          <Filters categories={categories} initial={applied} showModel={Boolean(image)} onApply={apply} disabled={loading} />
        </details>

        <section aria-busy={loading}>
          <ErrorBanner message={error?.message} />
          {loading && <p className="py-6 text-center text-sm">{t("results.loading")}</p>}
          {!loading && results.length === 0 && (
            <div className="card space-y-3 p-8 text-center">
              <p className="font-semibold">
                {response.no_relevant_result && image && !hasFilters ? t("results.noRelevant") : t("results.noMatch")}
              </p>
              {response.no_relevant_result && image && <p className="text-sm text-navy-soft">{t("results.noRelevantHint")}</p>}
              <div className="flex justify-center gap-2">
                <Link to="/" className="btn-primary">{t("nav.newSearch")}</Link>
                <Link to="/" className="btn-secondary">{t("results.seeSuggestions")}</Link>
              </div>
            </div>
          )}
          {!loading && results.length > 0 && (
            <ProductGrid items={results.map((r) => ({ product: r.product, score: image ? r.score : null }))} />
          )}
        </section>
      </div>
    </div>
  );
}
