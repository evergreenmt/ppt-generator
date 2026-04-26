import { useState } from "react";
import { uploadDocumentFill } from "../api/client";

const LAYOUT_OPTIONS = [
  { value: "표지A", label: "표지A" },
  { value: "장페이지A", label: "장페이지A" },
  { value: "내지A", label: "내지A" },
  { value: "내지B", label: "내지B" },
  { value: "항목구분표_나눔형", label: "항목구분표_나눔형" },
  { value: "이벤트A", label: "이벤트A" },
];

export default function OutlineReviewModal({ outline, templateId, onConfirm, onClose }) {
  const [editedOutline, setEditedOutline] = useState(() =>
    outline.map((item) => ({ ...item }))
  );
  const [loading, setLoading] = useState(false);

  function handleTitleChange(index, value) {
    setEditedOutline((prev) =>
      prev.map((item, i) => (i === index ? { ...item, title: value } : item))
    );
  }

  function handleLayoutChange(index, value) {
    setEditedOutline((prev) =>
      prev.map((item, i) => (i === index ? { ...item, suggested_layout_id: value } : item))
    );
  }

  async function handleConfirm() {
    setLoading(true);
    try {
      const result = await uploadDocumentFill(templateId, editedOutline);
      onConfirm(result.slides);
    } catch (err) {
      alert(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{
      position: "fixed",
      inset: 0,
      background: "rgba(0,0,0,0.5)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      zIndex: 200,
    }}>
      <div style={{
        background: "#fff",
        borderRadius: 10,
        padding: 28,
        width: 680,
        maxHeight: "80vh",
        overflowY: "auto",
        boxShadow: "0 8px 40px rgba(0,0,0,0.25)",
      }}>
        <div style={{ fontWeight: 700, fontSize: 18, marginBottom: 10, color: "#1E2A3A" }}>
          슬라이드 구조 확인
        </div>
        <div style={{ fontSize: 13, color: "#666", marginBottom: 18 }}>
          아래 슬라이드 구성을 검토하고 필요하면 수정하세요. 확인 후 AI가 본문을 채웁니다.
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {editedOutline.map((item, index) => (
            <div key={index} style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              padding: "8px 10px",
              background: "#F8F9FA",
              borderRadius: 6,
            }}>
              <span style={{ minWidth: 28, textAlign: "center", color: "#8899AA", fontSize: 13, fontWeight: 600 }}>
                {item.order ?? index + 1}
              </span>
              <input
                type="text"
                value={item.title}
                onChange={(e) => handleTitleChange(index, e.target.value)}
                style={{
                  flex: 1,
                  padding: "6px 10px",
                  border: "1.5px solid #ddd",
                  borderRadius: 5,
                  fontSize: 13,
                  fontFamily: "inherit",
                }}
              />
              <select
                value={item.suggested_layout_id ?? ""}
                onChange={(e) => handleLayoutChange(index, e.target.value)}
                style={{
                  padding: "6px 8px",
                  border: "1.5px solid #ddd",
                  borderRadius: 5,
                  fontSize: 13,
                  background: "#fff",
                  cursor: "pointer",
                }}
              >
                {LAYOUT_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          ))}
        </div>

        <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, marginTop: 22 }}>
          <button
            onClick={onClose}
            disabled={loading}
            style={{
              padding: "8px 18px",
              background: "#F0F0F0",
              border: "none",
              borderRadius: 6,
              fontSize: 14,
              cursor: "pointer",
            }}
          >
            취소
          </button>
          <button
            onClick={handleConfirm}
            disabled={loading}
            style={{
              padding: "8px 22px",
              background: loading ? "#aaa" : "#4A90E2",
              color: "#fff",
              border: "none",
              borderRadius: 6,
              fontSize: 14,
              cursor: loading ? "not-allowed" : "pointer",
              fontWeight: 600,
            }}
          >
            {loading ? "생성 중..." : "AI로 본문 채우기"}
          </button>
        </div>
      </div>
    </div>
  );
}
