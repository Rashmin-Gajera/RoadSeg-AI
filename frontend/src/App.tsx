import React, { useMemo, useRef, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [overlayAlpha, setOverlayAlpha] = useState(0.5);
  const [frameStride, setFrameStride] = useState(1);
  const [maskOnly, setMaskOnly] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resultUrl, setResultUrl] = useState<string | null>(null);

  const inputRef = useRef<HTMLInputElement | null>(null);

  const fileUrl = useMemo(() => (file ? URL.createObjectURL(file) : null), [file]);

  const onPick = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    setFile(f ?? null);
    setResultUrl(null);
    setError(null);
  };

  const onDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const f = e.dataTransfer.files?.[0];
    setFile(f ?? null);
    setResultUrl(null);
    setError(null);
  };

  const onDragOver = (e: React.DragEvent<HTMLDivElement>) => e.preventDefault();

  const submit = async () => {
    if (!file) return;
    setProcessing(true);
    setError(null);
    setResultUrl(null);

    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("overlay_alpha", String(overlayAlpha));
      fd.append("frame_stride", String(frameStride));
      fd.append("return_mask_only", String(maskOnly));

      const res = await fetch(`${API_URL}/segment-video`, {
        method: "POST",
        body: fd,
      });

      if (!res.ok) {
        const maybeJson = await res.json().catch(() => null);
        throw new Error(maybeJson?.error || `HTTP ${res.status}`);
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      setResultUrl(url);
    } catch (err: any) {
      setError(err.message || "Failed to process video.");
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="container-nice py-8">
      <header className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight">Video → Segmentation</h1>
        <p className="text-slate-600">Upload a video and get a semantic segmentation result. Powered by DeepLabV3.</p>
      </header>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="card">
          <div
            className="border-2 border-dashed border-slate-300 rounded-xl p-6 text-center bg-slate-50 cursor-pointer"
            onClick={() => inputRef.current?.click()}
            onDrop={onDrop}
            onDragOver={onDragOver}
          >
            {!file ? (
              <div>
                <p className="text-slate-600">Drag & drop a video here, or click to select</p>
                <p className="text-xs text-slate-400 mt-1">MP4 recommended. Start with short clips (10–20s).</p>
              </div>
            ) : (
              <div className="space-y-3">
                <p className="badge">{file.name}</p>
                {fileUrl && (
                  <video
                    key={fileUrl}
                    src={fileUrl}
                    controls
                    className="w-full rounded-lg shadow-sm bg-black"
                  />
                )}
              </div>
            )}
            <input ref={inputRef} className="hidden" type="file" accept="video/*" onChange={onPick} />
          </div>

          <div className="mt-6 space-y-4">
            <div>
              <label className="label">Overlay Alpha: {overlayAlpha.toFixed(2)}</label>
              <input
                className="slider"
                type="range"
                min={0}
                max={1}
                step={0.05}
                value={overlayAlpha}
                onChange={(e) => setOverlayAlpha(parseFloat(e.target.value))}
              />
            </div>
            <div>
              <label className="label">Frame Stride: {frameStride} (higher = faster, lower quality)</label>
              <input
                className="input"
                type="number"
                min={1}
                max={10}
                value={frameStride}
                onChange={(e) => setFrameStride(Math.max(1, Math.min(10, parseInt(e.target.value || "1", 10))))}
              />
            </div>
            <div className="flex items-center gap-2">
              <input id="maskOnly" type="checkbox" checked={maskOnly} onChange={(e) => setMaskOnly(e.target.checked)} />
              <label htmlFor="maskOnly" className="label">Return mask only (no overlay)</label>
            </div>

            <button className="button" onClick={submit} disabled={!file || processing}>
              {processing ? "Processing…" : "Segment Video"}
            </button>
            {error && <p className="text-rose-600 text-sm mt-2">Error: {error}</p>}
          </div>
        </div>

        <div className="card">
          <h2 className="text-xl font-semibold mb-3">Result</h2>
          {!resultUrl ? (
            <p className="text-slate-500">Your segmented video will appear here.</p>
          ) : (
            <div className="space-y-3">
              <video key={resultUrl} src={resultUrl} controls className="w-full rounded-lg bg-black shadow" />
              <div>
                <a
                  href={resultUrl}
                  download="segmented.mp4"
                  className="button"
                >
                  Download MP4
                </a>
              </div>
            </div>
          )}
          <div className="mt-6 text-xs text-slate-500">
            <p><strong>Heads up:</strong> Processing time grows with video length and resolution. Try a short clip first.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
