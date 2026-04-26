import { useEffect, useRef, useState } from "react";
import { uploadExcel, uploadDocumentOutline, uploadPptxReformat } from "../api/client";

export default function UploadMenu({ templateId, onSlidesLoaded, onOutlineReady }) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState({ excel: false, document: false, pptx: false });
  const menuRef = useRef(null);
  const excelInputRef = useRef(null);
  const documentInputRef = useRef(null);
  const pptxInputRef = useRef(null);

  useEffect(() => {
    function handleClickOutside(e) {
      if (menuRef.current && !menuRef.current.contains(e.target)) {
        setOpen(false);
      }
    }
    if (open) {
      document.addEventListener("mousedown", handleClickOutside);
    }
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [open]);

  function handleToggle() {
    if (!templateId) {
      alert("템플릿을 먼저 선택하세요");
      return;
    }
    setOpen((prev) => !prev);
  }

  const isAnyLoading = loading.excel || loading.document || loading.pptx;

  function handleItemClick(inputRef) {
    if (isAnyLoading) return;
    setOpen(false);
    inputRef.current?.click();
  }

  async function handleExcelChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    e.target.value = "";
    setLoading((prev) => ({ ...prev, excel: true }));
    try {
      const result = await uploadExcel(file, templateId);
      onSlidesLoaded(result.slides);
    } catch (err) {
      alert(err.message);
    } finally {
      setLoading((prev) => ({ ...prev, excel: false }));
    }
  }

  async function handleDocumentChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    e.target.value = "";
    setLoading((prev) => ({ ...prev, document: true }));
    try {
      const result = await uploadDocumentOutline(file, templateId);
      onOutlineReady(result.outline);
    } catch (err) {
      alert(err.message);
    } finally {
      setLoading((prev) => ({ ...prev, document: false }));
    }
  }

  async function handlePptxChange(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    e.target.value = "";
    setLoading((prev) => ({ ...prev, pptx: true }));
    try {
      const result = await uploadPptxReformat(file, templateId);
      onSlidesLoaded(result.slides);
    } catch (err) {
      alert(err.message);
    } finally {
      setLoading((prev) => ({ ...prev, pptx: false }));
    }
  }

  const itemStyle = {
    display: "block",
    width: "100%",
    padding: "9px 16px",
    background: "none",
    border: "none",
    textAlign: "left",
    fontSize: 13,
    cursor: "pointer",
    color: "#1E2A3A",
    whiteSpace: "nowrap",
  };

  const itemHoverStyle = {
    background: "#F0F4F8",
  };

  return (
    <div ref={menuRef} style={{ position: "relative" }}>
      <button
        onClick={handleToggle}
        style={{
          padding: "6px 14px",
          background: "#667788",
          color: "#fff",
          border: "none",
          borderRadius: 6,
          fontSize: 13,
          cursor: "pointer",
          fontWeight: 500,
        }}
      >
        파일 업로드 ▾
      </button>

      {open && (
        <div style={{
          position: "absolute",
          top: "calc(100% + 6px)",
          left: 0,
          background: "#fff",
          borderRadius: 6,
          boxShadow: "0 4px 16px rgba(0,0,0,0.18)",
          zIndex: 50,
          minWidth: 180,
          overflow: "hidden",
        }}>
          <button
            style={{ ...itemStyle, opacity: isAnyLoading ? 0.5 : 1 }}
            disabled={isAnyLoading}
            onClick={() => handleItemClick(excelInputRef)}
            onMouseEnter={(e) => { e.currentTarget.style.background = itemHoverStyle.background; }}
            onMouseLeave={(e) => { e.currentTarget.style.background = "none"; }}
          >
            {loading.excel ? "처리 중..." : "📊 Excel / CSV"}
          </button>
          <button
            style={{ ...itemStyle, opacity: isAnyLoading ? 0.5 : 1 }}
            disabled={isAnyLoading}
            onClick={() => handleItemClick(documentInputRef)}
            onMouseEnter={(e) => { e.currentTarget.style.background = itemHoverStyle.background; }}
            onMouseLeave={(e) => { e.currentTarget.style.background = "none"; }}
          >
            {loading.document ? "처리 중..." : "📄 Word / PDF"}
          </button>
          <button
            style={{ ...itemStyle, opacity: isAnyLoading ? 0.5 : 1 }}
            disabled={isAnyLoading}
            onClick={() => handleItemClick(pptxInputRef)}
            onMouseEnter={(e) => { e.currentTarget.style.background = itemHoverStyle.background; }}
            onMouseLeave={(e) => { e.currentTarget.style.background = "none"; }}
          >
            {loading.pptx ? "처리 중..." : "📑 PPT 재포맷"}
          </button>
        </div>
      )}

      <input
        ref={excelInputRef}
        type="file"
        accept=".xlsx,.csv"
        style={{ display: "none" }}
        onChange={handleExcelChange}
      />
      <input
        ref={documentInputRef}
        type="file"
        accept=".docx,.pdf"
        style={{ display: "none" }}
        onChange={handleDocumentChange}
      />
      <input
        ref={pptxInputRef}
        type="file"
        accept=".pptx"
        style={{ display: "none" }}
        onChange={handlePptxChange}
      />
    </div>
  );
}
