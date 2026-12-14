export default function Gallery({ images, selected, onSelect }) {
  if (!images.length) return null;
  return (
    <section className="gallery" aria-label="Previous images">
      <h3>Your images ({images.length})</h3>
      <div className="strip">
        {images.map((img) => (
          <button
            type="button"
            key={img.filename}
            className={img.filename === selected ? "thumb on" : "thumb"}
            onClick={() => onSelect(img)}
            title={img.meta?.prompt}
          >
            <img src={img.url} alt={img.meta?.prompt || img.filename} loading="lazy" />
          </button>
        ))}
      </div>
    </section>
  );
}
