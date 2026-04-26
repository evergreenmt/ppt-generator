import { useRef, useState, useEffect } from "react";
import { refineText } from "../api/client";

// 16:9 미리보기 캔버스 (논리 해상도: 960×540, 컨테이너에 맞게 CSS scale 적용)
const W = 960;
const H = 540;

function pct(val, total) {
  return `${val}%`;
}

function ElementBox({ el, onUpdate, isEditing, onStartEdit, onEndEdit }) {
  const ref = useRef(null);
  const [refining, setRefining] = useState(false);

  const style = {
    position: "absolute",
    left: pct(el.x),
    top: pct(el.y),
    width: pct(el.w),
    height: pct(el.h),
    fontSize: `${el.fontSize * (W / 960)}px`,
    fontWeight: el.bold ? "bold" : "normal",
    color: el.color,
    outline: isEditing ? "2px solid #4A90E2" : "1px dashed transparent",
    cursor: "text",
    padding: "2px 4px",
    boxSizing: "border-box",
    overflow: "hidden",
    whiteSpace: "pre-wrap",
    wordBreak: "break-word",
    lineHeight: 1.4,
    borderRadius: "2px",
    background: isEditing ? "rgba(74,144,226,0.08)" : "transparent",
    transition: "outline 0.15s",
    userSelect: isEditing ? "text" : "none",
  };

  function handleBlur() {
    onUpdate("content", ref.current?.innerText ?? "");
    onEndEdit();
  }

  async function handleRefine() {
    if (!ref.current?.innerText) return;
    setRefining(true);
    try {
      const { content } = await refineText(ref.current.innerText);
      onUpdate("content", content);
      if (ref.current) ref.current.innerText = content;
    } finally {
      setRefining(false);
    }
  }

  return (
    <div
      style={{ position: "absolute", left: pct(el.x), top: pct(el.y), width: pct(el.w), height: pct(el.h) }}
    >
      <div
        ref={ref}
        contentEditable={isEditing}
        suppressContentEditableWarning
        style={style}
        onClick={onStartEdit}
        onBlur={handleBlur}
        dangerouslySetInnerHTML={isEditing ? undefined : { __html: el.content?.replace(/\n/g, "<br>") || `<span style="opacity:0.35">${el.label}</span>` }}
      />
      {isEditing && (
        <button
          style={{
            position: "absolute", right: 0, top: "-22px",
            fontSize: "11px", padding: "1px 6px", background: "#4A90E2",
            color: "#fff", border: "none", borderRadius: "3px", cursor: "pointer",
            opacity: refining ? 0.6 : 1,
          }}
          onMouseDown={(e) => { e.preventDefault(); handleRefine(); }}
        >
          {refining ? "처리중..." : "AI 다듬기"}
        </button>
      )}
    </div>
  );
}

export default function SlideCanvas({ slide, onUpdateElement }) {
  const [editingId, setEditingId] = useState(null);
  const containerRef = useRef(null);
  const [scale, setScale] = useState(1);

  useEffect(() => {
    function updateScale() {
      if (!containerRef.current) return;
      const { width, height } = containerRef.current.getBoundingClientRect();
      const sx = (width - 48) / W;
      const sy = (height - 48) / H;
      setScale(Math.min(sx, sy, 1));
    }
    updateScale();
    const ro = new ResizeObserver(updateScale);
    if (containerRef.current) ro.observe(containerRef.current);
    return () => ro.disconnect();
  }, []);

  if (!slide) {
    return (
      <div ref={containerRef} style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", color: "#999", fontSize: 18 }}>
        슬라이드를 선택하거나 추가하세요
      </div>
    );
  }

  const bg = slide._bg ?? "#FFFFFF";
  const headerBg = slide._headerBg ?? null;
  const accent = slide._accent ?? null;

  return (
    <div ref={containerRef} style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center" }}>
    <div
      style={{
        width: W, height: H, position: "relative", background: bg,
        borderRadius: 6, overflow: "hidden",
        boxShadow: "0 4px 24px rgba(0,0,0,0.18)", flexShrink: 0,
        transform: `scale(${scale})`, transformOrigin: "center center",
      }}
      onClick={(e) => { if (e.target === e.currentTarget) setEditingId(null); }}
    >
      {/* 헤더 바 */}
      {headerBg && (
        <div style={{ position: "absolute", left: 0, top: 0, width: "100%", height: `${700000 / 6858000 * 100}%`, background: headerBg, zIndex: 0 }} />
      )}
      {/* 오른쪽 악센트 */}
      {accent && (
        <div style={{ position: "absolute", right: 0, top: 0, width: `${900000 / 12192000 * 100}%`, height: "100%", background: accent, zIndex: 0 }} />
      )}

      {slide.elements.map((el) => (
        <ElementBox
          key={el.id}
          el={el}
          isEditing={editingId === el.id}
          onStartEdit={() => setEditingId(el.id)}
          onEndEdit={() => setEditingId(null)}
          onUpdate={(field, val) => onUpdateElement(el.id, { [field]: val })}
        />
      ))}
    </div>
    </div>
  );
}
