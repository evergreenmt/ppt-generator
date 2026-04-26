import { useState } from "react";
import { generateStructure, exportPptx } from "../api/client";
import UploadMenu from "./UploadMenu";

export default function Toolbar({ slides, templateId, onSlidesLoaded, onTemplateChange, templates, onOutlineReady }) {
  const [rawText, setRawText] = useState("");
  const [showGenerate, setShowGenerate] = useState(false);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState("");

  async function handleGenerate() {
    if (!rawText.trim()) return;
    setLoading(true);
    setError("");
    try {
      const result = await generateStructure(rawText, 12);
      onSlidesLoaded(result.slides);
      setShowGenerate(false);
    } catch (e) {
      setError("생성 실패: " + e.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleExport() {
    if (!slides.length) return;
    setExporting(true);
    try {
      await exportPptx({ template_id: templateId ?? "A", slides });
    } catch (e) {
      setError("다운로드 실패: " + e.message);
    } finally {
      setExporting(false);
    }
  }

  return (
    <div style={{
      height: 52, background: "#1E2A3A", display: "flex", alignItems: "center",
      padding: "0 16px", gap: 12, boxShadow: "0 2px 8px rgba(0,0,0,0.3)", zIndex: 10,
    }}>
      {/* 로고 */}
      <div style={{ color: "#FFFFFF", fontWeight: 700, fontSize: 16, marginRight: 8, letterSpacing: -0.5 }}>
        PPT Generator
      </div>

      {/* 템플릿 선택 */}
      <select
        value={templateId ?? ""}
        onChange={(e) => onTemplateChange(e.target.value)}
        style={{ padding: "4px 8px", borderRadius: 5, border: "none", fontSize: 13, background: "#2D3E52", color: "#fff", cursor: "pointer" }}
      >
        <option value="">템플릿 선택</option>
        {templates.map((t) => (
          <option key={t.template_id} value={t.template_id}>{t.name}</option>
        ))}
      </select>

      {/* AI 자동 생성 */}
      <button
        style={{ padding: "6px 14px", background: "#4A90E2", color: "#fff", border: "none", borderRadius: 6, fontSize: 13, cursor: "pointer", fontWeight: 500 }}
        onClick={() => setShowGenerate(!showGenerate)}
      >
        AI 자동 생성
      </button>

      <UploadMenu
        templateId={templateId}
        onSlidesLoaded={onSlidesLoaded}
        onOutlineReady={onOutlineReady}
      />

      <div style={{ flex: 1 }} />

      {/* 슬라이드 수 */}
      <span style={{ color: "#8899AA", fontSize: 13 }}>{slides.length}장</span>

      {/* 다운로드 */}
      <button
        style={{
          padding: "6px 18px", background: slides.length ? "#27AE60" : "#555",
          color: "#fff", border: "none", borderRadius: 6, fontSize: 13,
          cursor: slides.length ? "pointer" : "not-allowed", fontWeight: 600,
          opacity: exporting ? 0.7 : 1,
        }}
        onClick={handleExport}
        disabled={!slides.length || exporting}
      >
        {exporting ? "변환중..." : "다운로드 .pptx"}
      </button>

      {/* AI 생성 모달 */}
      {showGenerate && (
        <div style={{
          position: "fixed", inset: 0, background: "rgba(0,0,0,0.5)",
          display: "flex", alignItems: "center", justifyContent: "center", zIndex: 100,
        }}>
          <div style={{ background: "#fff", borderRadius: 10, padding: 28, width: 560, boxShadow: "0 8px 40px rgba(0,0,0,0.25)" }}>
            <div style={{ fontWeight: 700, fontSize: 17, marginBottom: 14, color: "#1E2A3A" }}>AI 자동 슬라이드 생성</div>
            <div style={{ fontSize: 13, color: "#666", marginBottom: 10 }}>
              보고할 내용을 자유롭게 입력하세요. AI가 슬라이드 구조로 변환합니다.
            </div>
            <textarea
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="예: 2025년 Q2 실적 보고&#10;매출 12% 증가, 영업이익 8% 개선&#10;주요 성과: 신규 고객 35사 확보&#10;향후 계획: 하반기 제품 출시 예정"
              style={{
                width: "100%", height: 180, padding: 12, border: "1.5px solid #ddd",
                borderRadius: 6, fontSize: 14, resize: "vertical", boxSizing: "border-box",
                fontFamily: "inherit",
              }}
            />
            {error && <div style={{ color: "#E74C3C", fontSize: 13, marginTop: 6 }}>{error}</div>}
            <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, marginTop: 16 }}>
              <button
                style={{ padding: "8px 18px", background: "#F0F0F0", border: "none", borderRadius: 6, fontSize: 14, cursor: "pointer" }}
                onClick={() => setShowGenerate(false)}
              >취소</button>
              <button
                style={{ padding: "8px 22px", background: loading ? "#aaa" : "#4A90E2", color: "#fff", border: "none", borderRadius: 6, fontSize: 14, cursor: "pointer", fontWeight: 600 }}
                onClick={handleGenerate}
                disabled={loading}
              >
                {loading ? "생성 중..." : "생성하기"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
