import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { getProduct, getProducts, searchImage } from "../api";
import ErrorBanner from "../components/ErrorBanner";
import ProductGrid from "../components/ProductGrid";
import { formatPrice, t } from "../i18n";
import { useSearch } from "../SearchContext";

export default function Product() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { setSearch } = useSearch();
  const [product, setProduct] = useState(null);
  const [similar, setSimilar] = useState([]);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let alive = true;
    setProduct(null); setError(null); setSimilar([]);
    getProduct(id)
      .then(async (p) => {
        if (!alive) return;
        setProduct(p);
        const page = await getProducts({ category: p.category.slug, page_size: 7 }).catch(() => null);
        if (alive && page) setSimilar(page.items.filter((x) => x.id !== p.id).slice(0, 6));
      })
      .catch((e) => alive && setError(e));
    return () => { alive = false; };
  }, [id]);

  // "Find similar": use the product's own image as the query image.
  async function findSimilar() {
    setBusy(true);
    setError(null);
    try {
      const blob = await (await fetch(product.image_url)).blob();
      const image = new File([blob], `product-${product.id}.jpg`, { type: blob.type || "image/jpeg" });
      const response = await searchImage({ image });
      setSearch({ image, q: "", response });
      navigate("/results");
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }

  if (error && !product) {
    return (
      <div className="space-y-3">
        <ErrorBanner message={error.status === 404 ? t("product.notFound") : error.message} />
        <Link to="/" className="btn-secondary">{t("nav.home")}</Link>
      </div>
    );
  }
  if (!product) return <p className="py-10 text-center text-sm">{t("results.loading")}</p>;

  return (
    <div className="space-y-8">
      <button type="button" className="btn-secondary" onClick={() => navigate(-1)}>{t("product.back")}</button>
      <div className="grid gap-6 md:grid-cols-2">
        <div className="card aspect-square overflow-hidden bg-white">
          <img src={product.image_url} alt={product.name} className="h-full w-full object-contain" />
        </div>
        <div className="space-y-3">
          <h1 className="text-2xl font-bold">{product.name}</h1>
          <p className="text-sm text-navy-soft">{[product.brand, product.category.name_fr].filter(Boolean).join(" · ")}</p>
          <p className="text-3xl font-bold">{formatPrice(product.price, product.currency)}</p>
          <p className={`text-sm font-semibold ${product.in_stock ? "text-navy" : "text-danger"}`}>
            {product.in_stock ? t("product.inStock") : t("product.outOfStock")}
          </p>
          <p className="text-sm leading-relaxed">{product.description || t("product.noDescription")}</p>
          <ErrorBanner message={error?.message} />
          <button type="button" className="btn-primary" onClick={findSimilar} disabled={busy}>
            {busy ? t("home.searching") : t("product.findSimilar")}
          </button>
        </div>
      </div>
      {similar.length > 0 && (
        <section>
          <h2 className="mb-3 text-lg font-bold">{t("product.similar")}</h2>
          <ProductGrid items={similar.map((p) => ({ product: p }))} />
        </section>
      )}
    </div>
  );
}
