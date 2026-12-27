import { Link, Outlet } from "react-router-dom";
import { t } from "../i18n";

export default function Layout() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="bg-navy text-linen">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <Link to="/" className="text-xl font-bold tracking-tight">
            {t("app.name")}<span className="text-amber">.</span>
          </Link>
          <nav className="flex items-center gap-4 text-sm">
            <Link to="/" className="hover:text-amber">{t("nav.home")}</Link>
            <Link to="/admin" className="hover:text-amber">{t("nav.admin")}</Link>
            <span className="rounded border border-linen/40 px-2 py-0.5 text-xs">FR</span>
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6">
        <Outlet />
      </main>
      <footer className="bg-navy py-4 text-center text-xs text-linen/80">
        <p className="mx-auto max-w-6xl px-4">{t("footer.note")}</p>
      </footer>
    </div>
  );
}
