import { t } from "../i18n";

/** Page numbers to show: first, last, current and its neighbours; "…" marks a gap. */
function pageItems(page, last) {
  const wanted = [1, page - 1, page, page + 1, last];
  if (page <= 3) wanted.push(2, 3, 4);
  if (page >= last - 2) wanted.push(last - 3, last - 2, last - 1);
  const pages = [...new Set(wanted)].filter((n) => n >= 1 && n <= last).sort((a, b) => a - b);
  return pages.flatMap((n, i) => (i > 0 && n - pages[i - 1] > 1 ? [`gap-${n}`, n] : [n]));
}

export default function Pagination({ page, last, onChange }) {
  return (
    <nav aria-label="Pagination" className="flex flex-wrap items-center justify-center gap-2 text-sm">
      <button type="button" className="btn-secondary" disabled={page <= 1} onClick={() => onChange(page - 1)}>{t("admin.prev")}</button>
      {pageItems(page, last).map((item) =>
        typeof item === "string" ? (
          <span key={item} aria-hidden="true">…</span>
        ) : (
          <button key={item} type="button" aria-current={item === page ? "page" : undefined}
                  className={item === page ? "btn-primary" : "btn-secondary"} onClick={() => onChange(item)}>
            {item}
          </button>
        ),
      )}
      <button type="button" className="btn-secondary" disabled={page >= last} onClick={() => onChange(page + 1)}>{t("admin.next")}</button>
    </nav>
  );
}
