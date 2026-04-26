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

// 주의: FormData 요청은 Content-Type 헤더를 브라우저에 맡겨야 함
// 기존 req() 헬퍼 우회, fetch 직접 사용

export async function uploadExcel(file, templateId, refineWithLlm = false) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("template_id", templateId);
  formData.append("refine_with_llm", refineWithLlm);
  const res = await fetch(`${BASE}/api/upload/excel`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err);
  }
  return res.json();
}

export async function uploadDocumentOutline(file, templateId) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("template_id", templateId);
  const res = await fetch(`${BASE}/api/upload/document/outline`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err);
  }
  return res.json();
}

export async function uploadDocumentFill(templateId, outline) {
  const res = await fetch(`${BASE}/api/upload/document/fill`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ template_id: templateId, outline }),
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err);
  }
  return res.json();
}

export async function uploadPptxReformat(file, templateId, refineWithLlm = false) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("template_id", templateId);
  formData.append("refine_with_llm", refineWithLlm);
  const res = await fetch(`${BASE}/api/upload/pptx-reformat`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err);
  }
  return res.json();
}
