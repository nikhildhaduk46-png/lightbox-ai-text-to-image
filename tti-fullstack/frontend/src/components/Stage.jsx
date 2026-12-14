import { useEffect, useState } from "react";

function Elapsed() {
  const [s, setS] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setS((v) => v + 1), 1000);
    return () => clearInterval(t);
  }, []);
  return <span className="timer">{s}s</span>;
}

export default function Stage({ image, loading, error, onDismiss, onReuse, onDelete }) {
  const m = image?.meta;
  return (
    <section className="stage" aria-live="polite">
      {error && (
        <div className="error" role="alert">
          <p>{error}</p>
          <button type="button" className="ghost" onClick={onDismiss}>
            Dismiss
          </button>
        </div>
      )}

      <div className={`frame ${loading ? "busy" : ""}`}>
        {loading && (
          <div className="loading">
            <div className="bar" />
            <p>
              Painting your image <Elapsed />
            </p>
            <small>API runs take 5–30 seconds. Local CPU runs can take a few minutes.</small>
          </div>
        )}
        {!loading && image && <img src={image.url} alt={m?.prompt || "Generated image"} />}
        {!loading && !image && (
          <div className="empty">
            <h2>Nothing on the table yet</h2>
            <p>Write a prompt on the left and press Generate image. Your pictures will collect in the strip below.</p>
          </div>
        )}
      </div>

      {image && !loading && (
        <div className="details">
          <p className="prompt-text">{m?.prompt}</p>
          <p className="facts">
            {m?.model} · {m?.width}×{m?.height} · {m?.steps} steps · seed {m?.seed}
          </p>
          <div className="actions">
            <a className="btn" href={image.url} download={image.filename}>
              Download PNG
            </a>
            <button type="button" className="btn" onClick={() => onReuse(image)}>
              Use these settings
            </button>
            <button type="button" className="btn danger" onClick={() => onDelete(image)}>
              Delete
            </button>
          </div>
        </div>
      )}
    </section>
  );
}
