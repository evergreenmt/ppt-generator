const BASE = "";

async function req(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err);
  }
  return res;
}

export async function fetchTemplates() {
  return (await req("/api/templates")).json();
}

export async function fetchTemplate(id) {
  return (await req(`/api/templates/${id}`)).json();
}

export async function generateStructure(raw_text, max_slides = 10) {
  return (await req("/api/generate/structure", {
    method: "POST",
    body: JSON.stringify({ raw_text, max_slides }),
  })).json();
}

export async function refineText(content, context = "") {
  return (await req("/api/generate/refine", {
    method: "POST",
    body: JSON.stringify({ content, context }),
  })).json();
}

export async function createBlankSlide(template_id, layout_id, order) {
  return (await req(`/api/generate/blank-slide?template_id=${template_id}&layout_id=${layout_id}&order=${order}`, {
    method: "POST",
  })).json();
}

export async function exportPptx(presentation) {
  const res = await req("/api/export/pptx", {
    method: "POST",
    body: JSON.stringify(presentation),
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "presentation.pptx";
  a.click();
  URL.revokeObjectURL(url);
}
