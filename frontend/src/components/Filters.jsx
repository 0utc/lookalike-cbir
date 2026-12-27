import { useState } from "react";
import { t } from "../i18n";

const MODELS = [
  ["mobilenet_v2", "MobileNetV2"],
  ["dinov2_small", "DINOv2-Small"],
];

/** Filters panel (optional extension). Calls onApply({filters, model}) when the user clicks Apply. */
export default function Filters({ categories, initial, showModel, onApply, disabled }) {
  const [draft, setDraft] = useState(initial);
  const set = (k, v) => setDraft((d) => ({ ...d, [k]: v }));
  const reset = () => { const empty = { category: "", min_price: "", max_price: "", brand: "", in_stock: false, model: draft.model }; setDraft(empty); onApply(empty); };

  return (
    <form className="card space-y-3 p-4 text-sm"
          onSubmit={(e) => { e.preventDefault(); onApply(draft); }}>
      <h2 className="font-semibold">{t("filters.title")}</h2>
      <label className="block">
        <span className="mb-1 block text-navy-soft">{t("filters.category")}</span>
        <select className="field" value={draft.category} onChange={(e) => set("category", e.target.value)}>
          <option value="">{t("filters.all")}</option>
          {categories.map((c) => <option key={c.slug} value={c.slug}>{c.name_fr}</option>)}
        </select>
      </label>
      <fieldset>
        <legend className="mb-1 text-navy-soft">{t("filters.price")}</legend>
        <div className="flex gap-2">
          <input className="field" type="number" min="0" inputMode="decimal" placeholder={t("filters.min")}
                 aria-label={t("filters.min")} value={draft.min_price} onChange={(e) => set("min_price", e.target.value)} />
          <input className="field" type="number" min="0" inputMode="decimal" placeholder={t("filters.max")}
                 aria-label={t("filters.max")} value={draft.max_price} onChange={(e) => set("max_price", e.target.value)} />
        </div>
      </fieldset>
      <label className="block">
        <span className="mb-1 block text-navy-soft">{t("filters.brand")}</span>
        <input className="field" value={draft.brand} onChange={(e) => set("brand", e.target.value)} />
      </label>
      <label className="flex items-center gap-2">
        <input type="checkbox" checked={draft.in_stock} onChange={(e) => set("in_stock", e.target.checked)} />
        {t("filters.inStock")}
      </label>
      {showModel && (
        <label className="block">
          <span className="mb-1 block text-navy-soft">{t("filters.model")}</span>
          <select className="field" value={draft.model} onChange={(e) => set("model", e.target.value)}>
            {MODELS.map(([v, label]) => <option key={v} value={v}>{label}</option>)}
          </select>
        </label>
      )}
      <div className="flex gap-2">
        <button type="submit" className="btn-primary flex-1" disabled={disabled}>{t("filters.apply")}</button>
        <button type="button" className="btn-secondary" onClick={reset} disabled={disabled}>{t("filters.reset")}</button>
      </div>
    </form>
  );
}
