import ProductCard from "./ProductCard";

// items: [{ product, score? }]
export default function ProductGrid({ items }) {
  return (
    <ul className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
      {items.map(({ product, score }) => (
        <li key={product.id}><ProductCard product={product} score={score} /></li>
      ))}
    </ul>
  );
}
