const SIZES = [
  { id: "square", label: "Square", w: 512, h: 512 },
  { id: "portrait", label: "Portrait", w: 512, h: 768 },
  { id: "landscape", label: "Landscape", w: 768, h: 512 },
];

export default function Controls({ info, form, setForm, onSubmit, loading }) {
  const models = info.backends[form.backend];
  const current = models.find((m) => m.label === form.model) || models[0];
  const set = (patch) => setForm((f) => ({ ...f, ...patch }));

  const changeBackend = (backend) => {
    const first = info.backends[backend][0];
    set({ backend, model: first.label, steps: first.default_steps });
  };
  const changeModel = (label) => {
    const m = models.find((x) => x.label === label);
    set({ model: label, steps: m.default_steps });
  };

  const sizeId = SIZES.find((s) => s.w === form.width && s.h === form.height)?.id;

  return (
    <form className="controls" onSubmit={onSubmit}>
      <label className="field">
        <span>Prompt</span>
        <textarea
          rows={4}
          value={form.prompt}
          onChange={(e) => set({ prompt: e.target.value })}
          placeholder="A cozy wooden cabin in a snowy forest at night, warm window light, detailed"
        />
      </label>

      <label className="field">
        <span>Leave out</span>
        <input
          type="text"
          value={form.negative}
          disabled={!current.supports_negative}
          onChange={(e) => set({ negative: e.target.value })}
          placeholder={current.supports_negative ? "blurry, low quality, extra fingers" : "Not used by this model"}
        />
      </label>

      <div className="field">
        <span>Run on</span>
        <div className="segmented" role="group" aria-label="Backend">
          <button type="button" className={form.backend === "api" ? "on" : ""} onClick={() => changeBackend("api")}>
            Hugging Face API
          </button>
          <button type="button" className={form.backend === "local" ? "on" : ""} onClick={() => changeBackend("local")}>
            This computer
          </button>
        </div>
        {form.backend === "api" && !info.has_token && (
          <p className="hint warn">No HF_TOKEN found. Add it to backend/.env and restart the backend.</p>
        )}
        {form.backend === "local" && (
          <p className="hint">Needs requirements-local.txt installed. The first run downloads the model.</p>
        )}
      </div>

      <label className="field">
        <span>Model</span>
        <select value={current.label} onChange={(e) => changeModel(e.target.value)}>
          {models.map((m) => (
            <option key={m.label} value={m.label}>
              {m.label}
            </option>
          ))}
        </select>
      </label>

      <div className="field">
        <span>Shape</span>
        <div className="segmented" role="group" aria-label="Image shape">
          {SIZES.map((s) => (
            <button
              type="button"
              key={s.id}
              className={sizeId === s.id ? "on" : ""}
              onClick={() => set({ width: s.w, height: s.h })}
            >
              {s.label}
              <small>
                {s.w}×{s.h}
              </small>
            </button>
          ))}
        </div>
      </div>

      <label className="field">
        <span>
          Steps <b>{form.steps}</b>
        </span>
        <input
          type="range"
          min={1}
          max={current.max_steps}
          value={form.steps}
          onChange={(e) => set({ steps: Number(e.target.value) })}
        />
      </label>

      <label className="field">
        <span>
          Prompt strength <b>{current.supports_guidance ? form.guidance : "auto"}</b>
        </span>
        <input
          type="range"
          min={1}
          max={15}
          step={0.5}
          disabled={!current.supports_guidance}
          value={form.guidance}
          onChange={(e) => set({ guidance: Number(e.target.value) })}
        />
      </label>

      <div className="field">
        <span>Seed</span>
        <div className="seed-row">
          <input
            type="number"
            min={0}
            value={form.seed}
            onChange={(e) => set({ seed: e.target.value })}
            placeholder="Random"
          />
          <button type="button" className="ghost" onClick={() => set({ seed: "" })}>
            Random
          </button>
        </div>
      </div>

      <button className="primary" type="submit" disabled={loading}>
        {loading ? "Generating…" : "Generate image"}
      </button>
    </form>
  );
}
