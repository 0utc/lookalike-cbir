import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getSuggestions, searchImage, searchText } from "../api";
import ErrorBanner from "../components/ErrorBanner";
import ImagePicker from "../components/ImagePicker";
import ProductGrid from "../components/ProductGrid";
import { t } from "../i18n";
import { useSearch } from "../SearchContext";
import { validateImage } from "../validate";

export default function Home() {
  const navigate = useNavigate();
  const { setSearch } = useSearch();
  const [q, setQ] = useState("");
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [error, setError] = useState(null); // { message, network }
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState(null);
  const [suggestionsError, setSuggestionsError] = useState(false);

  // Random multi-category suggestions: a new draw at every visit.
  useEffect(() => {
    let alive = true;
    getSuggestions(12).then((s) => alive && setSuggestions(s)).catch(() => alive && setSuggestionsError(true));
    return () => { alive = false; };
  }, []);

  useEffect(() => () => previewUrl && URL.revokeObjectURL(previewUrl), [previewUrl]);

  const clearFile = () => { setFile(null); setPreviewUrl(null); };
  const pick = (f) => {
    const problem = validateImage(f);
    if (problem) { setError({ message: t(problem) }); return; }
    setError(null);
    setFile(f);
    setPreviewUrl(URL.createObjectURL(f));
  };

  // The button is enabled only for a valid image or a non-empty text.
  const canSearch = !loading && (file !== null || q.trim().length > 0);

  async function submit(e) {
    e?.preventDefault();
    if (!canSearch) return;
    setLoading(true);
    setError(null);
    try {
      const response = file
        ? await searchImage({ image: file, q: q.trim() })
        : await searchText(q.trim());
      setSearch({ image: file, q: q.trim(), response });
      navigate("/results");
    } catch (err) {
      setError({ message: err.message, network: err.network });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8">
      <form onSubmit={submit} className="mx-auto max-w-2xl space-y-4">
        <label className="block">
          <span className="mb-1 block text-sm font-medium">{t("home.textLabel")}</span>
          <input className="field" value={q} maxLength={200} disabled={loading}
                 placeholder={t("home.textPlaceholder")} onChange={(e) => setQ(e.target.value)} />
        </label>
        <ImagePicker file={file} previewUrl={previewUrl} onPick={pick} onClear={clearFile} disabled={loading} />
        <ErrorBanner message={error?.message} onRetry={error?.network ? submit : undefined} />
        <button type="submit" className="btn-primary w-full" disabled={!canSearch}>
          {loading ? t("home.searching") : t("home.search")}
        </button>
      </form>

      <section>
        <h2 className="mb-3 text-lg font-bold">{t("home.suggestions")}</h2>
        {suggestionsError && <p className="text-sm text-navy-soft">{t("home.suggestionsError")}</p>}
        {!suggestions && !suggestionsError && (
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4" aria-hidden="true">
            {Array.from({ length: 8 }, (_, i) => <div key={i} className="aspect-[3/4] animate-pulse rounded-xl bg-navy/10" />)}
          </div>
        )}
        {suggestions && <ProductGrid items={suggestions.map((product) => ({ product }))} />}
      </section>
    </div>
  );
}
