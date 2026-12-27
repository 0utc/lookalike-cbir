import { useCallback, useEffect, useState } from "react";
import { createProduct, deleteProduct, getCategories, getProducts, updateProduct } from "../api";
import ErrorBanner from "../components/ErrorBanner";
import { formatPrice, t } from "../i18n";
import { validateImage } from "../validate";

const EMPTY = { name: "", category: "", brand: "", price: "", stock_quantity: "0", description: "", image: null };

export default function Admin() {
  const [token, setToken] = useState("");
  const [categories, setCategories] = useState([]);
  const [page, setPage] = useState(1);
  const [list, setList] = useState({ items: [], total: 0, page_size: 20 });
  const [form, setForm] = useState(null); // null = closed, else { id?: number, values }
  const [confirmId, setConfirmId] = useState(null);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);

  const load = useCallback(() => getProducts({ page, page_size: 20 }).then(setList).catch((e) => setError(e.message)), [page]);
  useEffect(() => { load(); }, [load]);
  useEffect(() => { getCategories().then(setCategories).catch(() => {}); }, []);

  const guard = (message) => (message === t("errors.generic") ? t("admin.unavailable") : message);

  async function run(action, doneKey) {
    setError(null); setNotice(null);
    if (!token) { setError(t("admin.needToken")); return; }
    try {
      await action();
      setNotice(t(doneKey));
      setForm(null); setConfirmId(null);
      load();
    } catch (e) {
      setError(guard(e.message));
    }
  }

  function save(e) {
    e.preventDefault();
    const { id, values } = form;
    const payload = { ...values, price: values.price, stock_quantity: values.stock_quantity };
    run(() => (id ? updateProduct(token, id, payload) : createProduct(token, payload)), "admin.saved");
  }

  const setValue = (k, v) => setForm((f) => ({ ...f, values: { ...f.values, [k]: v } }));
  const pickImage = (file) => {
    const problem = file && validateImage(file);
    if (problem) { setError(t(problem)); return; }
    setError(null); setValue("image", file);
  };
  const openEdit = (p) => setForm({ id: p.id, values: { name: p.name, category: p.category.slug, brand: p.brand || "",
    price: String(p.price), stock_quantity: String(p.stock_quantity), description: p.description || "", image: null } });
  const lastPage = Math.max(1, Math.ceil(list.total / list.page_size));

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold">{t("admin.title")}</h1>
      <label className="block max-w-sm">
        <span className="mb-1 block text-sm text-navy-soft">{t("admin.token")}</span>
        <input className="field" type="password" autoComplete="off" value={token} onChange={(e) => setToken(e.target.value)} />
      </label>
      <ErrorBanner message={error} />
      {notice && <p role="status" className="text-sm font-medium">{notice}</p>}

      <div className="flex items-center justify-between">
        <h2 className="font-semibold">{t("admin.products")} ({list.total})</h2>
        <button type="button" className="btn-primary" onClick={() => setForm({ values: EMPTY })}>{t("admin.add")}</button>
      </div>

      {form && (
        <form onSubmit={save} className="card grid gap-3 p-4 text-sm sm:grid-cols-2">
          <h2 className="font-semibold sm:col-span-2">{form.id ? t("admin.formEdit") : t("admin.formAdd")}</h2>
          <label>{t("admin.name")}<input required className="field mt-1" value={form.values.name} onChange={(e) => setValue("name", e.target.value)} /></label>
          <label>{t("admin.category")}
            <select required className="field mt-1" value={form.values.category} onChange={(e) => setValue("category", e.target.value)}>
              <option value="" />
              {categories.map((c) => <option key={c.slug} value={c.slug}>{c.name_fr}</option>)}
            </select>
          </label>
          <label>{t("admin.brand")}<input className="field mt-1" value={form.values.brand} onChange={(e) => setValue("brand", e.target.value)} /></label>
          <div className="grid grid-cols-2 gap-2">
            <label>{t("admin.price")}<input required type="number" min="0" step="0.01" className="field mt-1" value={form.values.price} onChange={(e) => setValue("price", e.target.value)} /></label>
            <label>{t("admin.stock")}<input type="number" min="0" className="field mt-1" value={form.values.stock_quantity} onChange={(e) => setValue("stock_quantity", e.target.value)} /></label>
          </div>
          <label className="sm:col-span-2">{t("admin.description")}<textarea rows={3} className="field mt-1" value={form.values.description} onChange={(e) => setValue("description", e.target.value)} /></label>
          <label className="sm:col-span-2">{t("admin.image")}
            <input type="file" accept="image/jpeg,image/png,image/webp" required={!form.id} className="field mt-1"
                   onChange={(e) => pickImage(e.target.files[0])} />
          </label>
          <div className="flex gap-2 sm:col-span-2">
            <button type="submit" className="btn-primary">{t("admin.save")}</button>
            <button type="button" className="btn-secondary" onClick={() => setForm(null)}>{t("home.cancel")}</button>
          </div>
        </form>
      )}

      <ul className="divide-y divide-navy/10 rounded-xl bg-linen-light ring-1 ring-navy/10">
        {list.items.map((p) => (
          <li key={p.id} className="flex flex-wrap items-center justify-between gap-2 p-3 text-sm">
            <span className="min-w-0 flex-1 truncate">#{p.id} · {p.name} · {formatPrice(p.price, p.currency)} · {p.stock_quantity} {t("admin.stockUnit")}</span>
            {confirmId === p.id ? (
              <span className="flex items-center gap-2">
                {t("admin.deleteConfirm")}
                <button type="button" className="btn-dark !py-1.5" onClick={() => run(() => deleteProduct(token, p.id), "admin.deleted")}>{t("admin.confirm")}</button>
                <button type="button" className="btn-secondary !py-1.5" onClick={() => setConfirmId(null)}>{t("home.cancel")}</button>
              </span>
            ) : (
              <span className="flex gap-2">
                <button type="button" className="btn-secondary !py-1.5" onClick={() => openEdit(p)}>{t("admin.edit")}</button>
                <button type="button" className="btn-secondary !py-1.5" onClick={() => setConfirmId(p.id)}>{t("admin.delete")}</button>
              </span>
            )}
          </li>
        ))}
      </ul>
      <div className="flex items-center justify-center gap-3 text-sm">
        <button type="button" className="btn-secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>{t("admin.prev")}</button>
        <span>{page} / {lastPage}</span>
        <button type="button" className="btn-secondary" disabled={page >= lastPage} onClick={() => setPage(page + 1)}>{t("admin.next")}</button>
      </div>
    </div>
  );
}
