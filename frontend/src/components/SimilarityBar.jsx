import { t } from "../i18n";

export default function SimilarityBar({ score }) {
  if (score == null) return null;
  const pct = Math.round(Math.max(0, Math.min(1, score)) * 100);
  return (
    <div title={t("score.help")} className="mt-2" data-testid="similarity">
      <div className="flex justify-between text-xs text-navy-soft">
        <span>{t("score.label")}</span>
        <span className="font-semibold">{pct} %</span>
      </div>
      <div className="mt-1 h-2 overflow-hidden rounded-full bg-navy/10" role="progressbar"
           aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct} aria-label={t("score.label")}>
        <div className="h-full rounded-full bg-amber" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
