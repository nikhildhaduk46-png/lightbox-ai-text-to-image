import { useCallback, useEffect, useState } from "react";
import { deleteImage, fetchModels, generateImage, listImages } from "./api";
import Controls from "./components/Controls.jsx";
import Gallery from "./components/Gallery.jsx";
import Stage from "./components/Stage.jsx";

const emptyForm = {
  prompt: "",
  negative: "",
  backend: "api",
  model: "",
  width: 512,
  height: 512,
  steps: 4,
  guidance: 7,
  seed: "",
};

export default function App() {
  const [info, setInfo] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [images, setImages] = useState([]);
  const [current, setCurrent] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const [models, history] = await Promise.all([fetchModels(), listImages()]);
        const first = models.backends.api[0];
        setInfo(models);
        setForm((f) => ({ ...f, model: first.label, steps: first.default_steps }));
        setImages(history);
        if (history.length) setCurrent(history[0]);
      } catch (err) {
        setError(err.message);
      }
    })();
  }, []);

  const onSubmit = useCallback(
    async (e) => {
      e.preventDefault();
      if (!form.prompt.trim()) {
        setError("Write a prompt first. Describe what you want to see.");
        return;
      }
      setError("");
      setLoading(true);
      try {
        const item = await generateImage({
          prompt: form.prompt,
          negative_prompt: form.negative,
          backend: form.backend,
          model: form.model,
          width: form.width,
          height: form.height,
          steps: form.steps,
          guidance: form.guidance,
          seed: form.seed === "" ? null : Number(form.seed),
        });
        setCurrent(item);
        setImages((list) => [item, ...list.filter((i) => i.filename !== item.filename)]);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [form]
  );

  const reuse = (img) => {
    const m = img.meta || {};
    setForm((f) => ({
      ...f,
      prompt: m.prompt ?? f.prompt,
      negative: m.negative_prompt ?? "",
      backend: m.backend ?? f.backend,
      model: m.model_label ?? f.model,
      width: m.width ?? f.width,
      height: m.height ?? f.height,
      steps: m.steps ?? f.steps,
      guidance: m.guidance ?? f.guidance,
      seed: m.seed ?? "",
    }));
  };

  const remove = async (img) => {
    try {
      await deleteImage(img.filename);
      const rest = images.filter((i) => i.filename !== img.filename);
      setImages(rest);
      setCurrent(rest[0] || null);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="app">
      <header className="top">
        <h1>Lightbox</h1>
        <p>Turn a sentence into a picture with free open models.</p>
      </header>

      <main className="layout">
        <aside className="panel">
          {info ? (
            <Controls info={info} form={form} setForm={setForm} onSubmit={onSubmit} loading={loading} />
          ) : (
            <p className="hint">{error ? "Backend is not reachable." : "Loading models…"}</p>
          )}
        </aside>

        <div className="canvas">
          <Stage
            image={current}
            loading={loading}
            error={error}
            onDismiss={() => setError("")}
            onReuse={reuse}
            onDelete={remove}
          />
          <Gallery images={images} selected={current?.filename} onSelect={setCurrent} />
        </div>
      </main>
    </div>
  );
}
