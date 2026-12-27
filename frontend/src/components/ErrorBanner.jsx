import { t } from "../i18n";

export default function ErrorBanner({ message, onRetry }) {
  if (!message) return null;
  return (
    <div role="alert" className="flex items-center justify-between gap-3 rounded-lg border border-danger/40 bg-danger/10 px-4 py-3 text-sm text-danger">
      <span>{message}</span>
      {onRetry && (
        <button type="button" className="btn-secondary !border-danger/50 !text-danger" onClick={onRetry}>
          {t("errors.retry")}
        </button>
      )}
    </div>
  );
}
