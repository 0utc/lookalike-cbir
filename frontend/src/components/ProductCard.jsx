import { Link } from "react-router-dom";
import { formatPrice, t } from "../i18n";
import SimilarityBar from "./SimilarityBar";

export default function ProductCard({ product, score }) {
  return (
    <Link to={`/products/${product.id}`} className="card block overflow-hidden transition hover:shadow-md">
      <div className="aspect-square bg-white">
        <img src={product.image_url} alt={product.name} loading="lazy" className="h-full w-full object-contain" />
      </div>
      <div className="p-3">
        <h3 className="line-clamp-2 text-sm font-semibold" title={product.name}>{product.name}</h3>
        <p className="mt-1 text-xs text-navy-soft">{product.category.name_fr}</p>
        <div className="mt-1 flex items-center justify-between">
          <span className="font-bold">{formatPrice(product.price, product.currency)}</span>
          {!product.in_stock && <span className="text-xs text-danger">{t("product.outOfStock")}</span>}
        </div>
        <SimilarityBar score={score} />
      </div>
    </Link>
  );
}
