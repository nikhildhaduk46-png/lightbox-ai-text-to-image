// Backend se baat karne wale saare functions yahin hain.
function errorText(data, status) {
  if (data && typeof data.detail === "string") return data.detail;
  if (data && Array.isArray(data.detail)) return data.detail.map((d) => d.msg).join("; ");
  return `Request failed (${status})`;
}

async function request(url, options) {
  let res;
  try {
    res = await fetch(url, options);
  } catch {
    throw new Error("Cannot reach the backend. Start it with: uvicorn app.main:app --port 8000");
  }
  let data = null;
  try {
    data = await res.json();
  } catch {
    /* body empty ya JSON nahi */
  }
  if (!res.ok) throw new Error(errorText(data, res.status));
  return data;
}

export const fetchModels = () => request("/api/models");

export const listImages = () => request("/api/images").then((d) => d.images);

export const generateImage = (payload) =>
  request("/api/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

export const deleteImage = (filename) =>
  request(`/api/images/${encodeURIComponent(filename)}`, { method: "DELETE" });
