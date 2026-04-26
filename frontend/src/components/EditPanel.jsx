// 오른쪽 속성 패널 - 선택된 슬라이드의 필드 직접 편집 + 폰트 크기 조절

export default function EditPanel({ slide, onUpdateElement }) {
  if (!slide) return (
    <div style={{ width: 260, background: "#FAFAFA", borderLeft: "1px solid #E0E0E0", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ color: "#CCC", fontSize: 13 }}>슬라이드를 선택하세요</div>
    </div>
  );

  return (
    <div style={{ width: 260, background: "#FAFAFA", borderLeft: "1px solid #E0E0E0", overflowY: "auto", padding: "14px 14px" }}>
      <div style={{ fontWeight: 700, fontSize: 13, color: "#333", marginBottom: 14, borderBottom: "1px solid #E8E8E8", paddingBottom: 8 }}>
        {slide.layout_name}
      </div>

      {slide.elements.map((el) => (
        <div key={el.id} style={{ marginBottom: 16 }}>
          <label style={{ fontSize: 11, fontWeight: 600, color: "#666", display: "block", marginBottom: 5 }}>
            {el.label}
          </label>

          {el.type === "textarea" ? (
            <textarea
              value={el.content}
              onChange={(e) => onUpdateElement(el.id, { content: e.target.value })}
              style={{
                width: "100%", minHeight: 90, padding: "7px 9px", border: "1.5px solid #DDD",
                borderRadius: 5, fontSize: 13, resize: "vertical", boxSizing: "border-box",
                fontFamily: "inherit", lineHeight: 1.5,
              }}
              placeholder={el.label}
            />
          ) : (
            <input
              type="text"
              value={el.content}
              onChange={(e) => onUpdateElement(el.id, { content: e.target.value })}
              style={{
                width: "100%", padding: "7px 9px", border: "1.5px solid #DDD",
                borderRadius: 5, fontSize: 13, boxSizing: "border-box",
              }}
              placeholder={el.label}
              maxLength={el.maxlen ?? 100}
            />
          )}

          {/* 폰트 크기 조절 */}
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 5 }}>
            <span style={{ fontSize: 10, color: "#999", width: 50 }}>폰트 {el.fontSize}pt</span>
            <input
              type="range"
              min={8}
              max={72}
              value={el.fontSize}
              onChange={(e) => onUpdateElement(el.id, { fontSize: Number(e.target.value) })}
              style={{ flex: 1, cursor: "pointer" }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
