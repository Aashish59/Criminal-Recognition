import { useEffect, useState } from "react";
import "./App.css";

const MATCH_THRESHOLD = 0.3; // keep the same as THRESHOLD in recognition.py
const GLYPHS = "ABCDEF0123456789#/<>";

/* ---------- Small helper pieces ---------- */

function UtcClock() {
  const [now, setNow] = useState(new Date());
  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);
  return <span>{now.toISOString().slice(11, 19)} UTC</span>;
}

// Shows random characters that settle into the real text
function DecodeText({ text }) {
  const [shown, setShown] = useState(0);
  useEffect(() => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let count = reduced ? text.length : 0;
    setShown(count);
    if (reduced) return;
    const step = Math.max(1, Math.ceil(text.length / 28));
    const timer = setInterval(() => {
      count += step;
      setShown(count);
      if (count >= text.length) clearInterval(timer);
    }, 35);
    return () => clearInterval(timer);
  }, [text]);

  const visible = [...text]
    .map((char, i) =>
      i < shown || char === " "
        ? char
        : GLYPHS[Math.floor(Math.random() * GLYPHS.length)]
    )
    .join("");

  return (
    <>
      <span className="sr-only">{text}</span>
      <span aria-hidden="true">{visible}</span>
    </>
  );
}

function StatusDot({ online }) {
  return <span className={online ? "dot blink online" : "dot blink"} />;
}

function Reticle() {
  const ticks = Array.from({ length: 36 }, (_, i) => i * 10);
  return (
    <svg
      viewBox="0 0 200 200"
      aria-hidden="true"
      className="reticle"
      fill="none"
      stroke="currentColor"
    >
      <g className="reticle-ring">
        {ticks.map((angle) => (
          <line
            key={angle}
            x1="100"
            x2="100"
            y1="6"
            y2={angle % 30 === 0 ? 15 : 10}
            transform={`rotate(${angle} 100 100)`}
          />
        ))}
      </g>
      <circle cx="100" cy="100" r="80" strokeWidth="0.6" strokeDasharray="50 12" />
      <path d="M100 20v24M100 156v24M20 100h24M156 100h24" />
    </svg>
  );
}

function SimilarityGauge({ distance, matched }) {
  const similarity = Math.min(1, Math.max(0, 1 - distance));
  const cutoff = 1 - MATCH_THRESHOLD;
  return (
    <div className={matched ? "gauge match" : "gauge"}>
      <div className="gauge-row">
        <span>Similarity score</span>
        <span className="gauge-score">{similarity.toFixed(3)}</span>
      </div>
      <div className="gauge-track">
        <div className="gauge-fill" style={{ width: `${similarity * 100}%` }} />
        <div className="gauge-cutoff" style={{ left: `${cutoff * 100}%` }} />
      </div>
      <div className="gauge-row">
        <span>Raw distance: {distance}</span>
        <span>White line: match cutoff ({cutoff.toFixed(2)})</span>
      </div>
    </div>
  );
}

function ComparePhoto({ src, label, file }) {
  const [failed, setFailed] = useState(false);
  return (
    <figure>
      <div className="compare-frame">
        {failed ? (
          <span>Photo unavailable</span>
        ) : (
          <img src={src} alt={label} onError={() => setFailed(true)} />
        )}
      </div>
      <figcaption>
        {label}
        <span className="file-name">{file}</span>
      </figcaption>
    </figure>
  );
}

/* ---------- Main app ---------- */

export default function App() {
  const [photo, setPhoto] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Display only: backend status and photo size for the HUD
  const [online, setOnline] = useState(false);
  const [size, setSize] = useState("");

  useEffect(() => {
    async function checkBackend() {
      try {
        const response = await fetch("/api/health");
        setOnline(response.ok);
      } catch {
        setOnline(false);
      }
    }
    checkBackend();
    const timer = setInterval(checkBackend, 10000);
    return () => clearInterval(timer);
  }, []);

  function choosePhoto(event) {
    const file = event.target.files[0];
    if (!file) return;
    setPhoto(file);
    setPreview(URL.createObjectURL(file));
    setResult(null);
    setError("");
  }

  async function identify() {
    setLoading(true);
    setResult(null);
    setError("");
    try {
      const form = new FormData();
      form.append("photo", photo);

      const response = await fetch("/api/identify", { method: "POST", body: form });
      if (response.status === 502) throw new Error("Backend not reachable");
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const matched = result?.possible_match;
  const scanning = loading || (preview && !result && !error);

  return (
    <>
      <div className="backdrop" aria-hidden="true" />
      <p className="banner">DEMO ONLY // ALL RECORDS FICTIONAL</p>

      <main className="page">
        <header className="top">
          <h1 className="title">Face Match <span>Demo</span></h1>
          <div className="telemetry">
            <span>SYS.VER // 4.09</span>
            <span><StatusDot online={online} />NEURAL_NET: {online ? "ONLINE" : "OFFLINE"}</span>
            <span><StatusDot online={online} />DB_NODES: {online ? "ACTIVE" : "OFFLINE"}</span>
            <span className="clock"><UtcClock /></span>
          </div>
        </header>

        <div className="panels">
          {/* Left: scanner */}
          <section>
            <h2 className="panel-title">Biometric scanner</h2>
            <label className="scanner">
              <input type="file" accept="image/*" onChange={choosePhoto} disabled={loading} />
              {preview ? (
                <img
                  src={preview}
                  alt="Your upload"
                  onLoad={(e) => setSize(`${e.target.naturalWidth} x ${e.target.naturalHeight}`)}
                />
              ) : (
                <span>Click to load a photo</span>
              )}
              <Reticle />
              {scanning && <span className={loading ? "laser fast" : "laser"} />}
            </label>

            <div className="scan-info">
              <span>{photo ? photo.name : "No photo loaded"}</span>
              <span>{size && `${size} px`}</span>
            </div>

            <div className="trigger-glow">
              <button className="trigger" onClick={identify} disabled={!photo || loading}>
                {loading ? "SCANNING BIOMETRICS..." : "FIND MATCH"}
              </button>
            </div>
          </section>

          {/* Right: dossier */}
          <section aria-live="polite">
            <h2 className="panel-title">Intelligence dossier</h2>
            <div className="dossier">
              {error && (
                <p className="verdict failed reveal">
                  <strong>Scan failed</strong>
                  {error}
                </p>
              )}

              {!result && !error && (
                <p className="waiting">
                  {loading ? "Comparing with saved records" : "Awaiting scan"}
                  <span className="blink"> _</span>
                </p>
              )}

              {result && (
                <div className="result reveal">
                  <p className={matched ? "verdict match" : "verdict"}>
                    <strong>{matched ? "Possible match" : "No match"}</strong>
                    {matched
                      ? "Not a confirmed identity. A person must review it."
                      : "No saved record is close enough."}
                  </p>

                  {matched && (
                    <dl className="facts">
                      <dt>Name</dt>
                      <dd className="person-name"><DecodeText text={result.person.name} /></dd>
                      <dt>Details</dt>
                      <dd><DecodeText text={result.person.details} /></dd>
                    </dl>
                  )}

                  <SimilarityGauge distance={result.distance} matched={matched} />

                  {matched ? (
                    <div className="compare">
                      <ComparePhoto src={preview} label="Uploaded" file={result.filename} />
                      <ComparePhoto
                        src={`/api/people/${result.person.id}/photo`}
                        label="Saved record"
                        file={`Record ${result.person.id}`}
                      />
                    </div>
                  ) : (
                    <span className="file-name">File: {result.filename}</span>
                  )}
                </div>
              )}
            </div>
          </section>
        </div>
      </main>
    </>
  );
}