import { useRef, useState } from "react";
import { t } from "../i18n";

/** File / camera picker with drag & drop, preview, replace and cancel. */
export default function ImagePicker({ file, previewUrl, onPick, onClear, disabled }) {
  const fileInput = useRef(null);
  const cameraInput = useRef(null);
  const [dragging, setDragging] = useState(false);

  const handle = (list) => {
    const f = list && list[0];
    if (f) onPick(f);
  };
  const onChange = (e) => {
    handle(e.target.files);
    e.target.value = ""; // lets the user pick the same file again
  };

  const inputs = (
    <>
      <input ref={fileInput} data-testid="file-input" type="file" accept="image/jpeg,image/png,image/webp"
             className="hidden" onChange={onChange} disabled={disabled} />
      {/* capture="environment" opens the phone camera where supported */}
      <input ref={cameraInput} data-testid="camera-input" type="file" accept="image/*" capture="environment"
             className="hidden" onChange={onChange} disabled={disabled} />
    </>
  );

  if (file && previewUrl) {
    return (
      <div className="card flex items-center gap-4 p-3">
        {inputs}
        <img src={previewUrl} alt={t("home.preview")} className="h-24 w-24 rounded-lg bg-white object-contain" />
        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium">{file.name}</p>
          <p className="text-xs text-navy-soft">{(file.size / 1024).toFixed(0)} Ko</p>
          <div className="mt-2 flex gap-2">
            <button type="button" className="btn-secondary !py-1.5" disabled={disabled}
                    onClick={() => fileInput.current.click()}>{t("home.replace")}</button>
            <button type="button" className="btn-secondary !py-1.5" disabled={disabled}
                    onClick={onClear}>{t("home.cancel")}</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => { e.preventDefault(); setDragging(false); if (!disabled) handle(e.dataTransfer.files); }}
      className={`rounded-xl border-2 border-dashed p-6 text-center transition ${
        dragging ? "border-amber bg-amber/10" : "border-navy/30 bg-linen-light"}`}
    >
      {inputs}
      <p className="font-medium">{t("home.drop")}</p>
      <div className="mt-3 flex flex-wrap justify-center gap-2">
        <button type="button" className="btn-dark" disabled={disabled}
                onClick={() => fileInput.current.click()}>{t("home.choose")}</button>
        <button type="button" className="btn-secondary" disabled={disabled}
                onClick={() => cameraInput.current.click()}>{t("home.camera")}</button>
      </div>
      <p className="mt-3 text-xs text-navy-soft">{t("home.hint")}</p>
    </div>
  );
}
