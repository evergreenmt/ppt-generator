import { useState } from "react";
import { DndContext, closestCenter } from "@dnd-kit/core";
import { SortableContext, verticalListSortingStrategy, useSortable } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";

function SlideThumbnail({ slide, isActive, onClick, onDelete }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: slide.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  const bg = slide._bg ?? "#FFFFFF";
  const headerBg = slide._headerBg ?? null;

  return (
    <div
      ref={setNodeRef}
      style={style}
      {...attributes}
    >
      <div
        style={{
          display: "flex", alignItems: "center", gap: 8,
          marginBottom: 6, cursor: "pointer",
          padding: "4px 6px", borderRadius: 6,
          background: isActive ? "#E8F0FE" : "transparent",
          border: isActive ? "1.5px solid #4A90E2" : "1.5px solid transparent",
          transition: "all 0.1s",
        }}
        onClick={onClick}
      >
        {/* 드래그 핸들 */}
        <div
          {...listeners}
          style={{ cursor: "grab", color: "#999", padding: "0 2px", fontSize: 16, userSelect: "none" }}
        >⣿</div>

        {/* 썸네일 */}
        <div style={{
          width: 96, height: 54, background: bg, borderRadius: 3,
          position: "relative", overflow: "hidden", flexShrink: 0,
          border: "1px solid #ddd",
        }}>
          {headerBg && <div style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "12%", background: headerBg }} />}
          {slide._accent && <div style={{ position: "absolute", right: 0, top: 0, width: "8%", height: "100%", background: slide._accent }} />}
          {slide.elements.slice(0, 2).map((el, i) => (
            <div key={el.id} style={{
              position: "absolute",
              left: `${el.x}%`, top: `${el.y}%`, width: `${el.w}%`,
              fontSize: `${Math.max(4, el.fontSize * 0.1)}px`,
              color: el.color, fontWeight: el.bold ? "bold" : "normal",
              overflow: "hidden", whiteSpace: "nowrap", textOverflow: "ellipsis",
            }}>
              {el.content || el.label}
            </div>
          ))}
        </div>

        {/* 슬라이드 정보 */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: "#333", marginBottom: 2 }}>
            {slide.order}. {slide.layout_name}
          </div>
          <div style={{ fontSize: 10, color: "#888", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
            {slide.elements[0]?.content || "(제목 없음)"}
          </div>
        </div>

        {/* 삭제 버튼 */}
        <button
          style={{ background: "none", border: "none", color: "#ccc", fontSize: 16, cursor: "pointer", padding: "0 2px", lineHeight: 1 }}
          onClick={(e) => { e.stopPropagation(); onDelete(slide.id); }}
          title="슬라이드 삭제"
        >×</button>
      </div>
    </div>
  );
}

export default function SlidePanel({
  slides, currentSlideId, onSelect, onDelete, onReorder,
  layouts, onAddSlide, loading
}) {
  const [showPicker, setShowPicker] = useState(false);

  function handleDragEnd(event) {
    const { active, over } = event;
    if (active.id !== over?.id) {
      const oldIndex = slides.findIndex((s) => s.id === active.id);
      const newIndex = slides.findIndex((s) => s.id === over.id);
      onReorder(oldIndex, newIndex);
    }
  }

  return (
    <div style={{ width: 220, background: "#F8F9FA", borderRight: "1px solid #E0E0E0", display: "flex", flexDirection: "column", height: "100%" }}>
      <div style={{ padding: "12px 10px 8px", borderBottom: "1px solid #E8E8E8" }}>
        <div style={{ fontSize: 12, fontWeight: 600, color: "#555", marginBottom: 8 }}>슬라이드 목록</div>
        <button
          style={{
            width: "100%", padding: "6px 0", background: "#4A90E2", color: "#fff",
            border: "none", borderRadius: 6, fontSize: 13, cursor: "pointer", fontWeight: 500,
          }}
          onClick={() => setShowPicker(!showPicker)}
        >
          + 슬라이드 추가
        </button>

        {showPicker && (
          <div style={{ marginTop: 8, background: "#fff", border: "1px solid #ddd", borderRadius: 6, overflow: "hidden" }}>
            {layouts?.map((layout) => (
              <div
                key={layout.id}
                style={{ padding: "7px 12px", cursor: "pointer", fontSize: 12, borderBottom: "1px solid #F0F0F0" }}
                onMouseEnter={(e) => e.currentTarget.style.background = "#F0F4FF"}
                onMouseLeave={(e) => e.currentTarget.style.background = ""}
                onClick={() => { onAddSlide(layout.id); setShowPicker(false); }}
              >
                {layout.name}
              </div>
            ))}
          </div>
        )}
      </div>

      <div style={{ flex: 1, overflowY: "auto", padding: "8px 6px" }}>
        {loading && (
          <div style={{ textAlign: "center", color: "#999", fontSize: 13, padding: 20 }}>생성 중...</div>
        )}

        <DndContext collisionDetection={closestCenter} onDragEnd={handleDragEnd}>
          <SortableContext items={slides.map((s) => s.id)} strategy={verticalListSortingStrategy}>
            {slides.map((slide) => (
              <SlideThumbnail
                key={slide.id}
                slide={slide}
                isActive={slide.id === currentSlideId}
                onClick={() => onSelect(slide.id)}
                onDelete={onDelete}
              />
            ))}
          </SortableContext>
        </DndContext>

        {slides.length === 0 && !loading && (
          <div style={{ textAlign: "center", color: "#bbb", fontSize: 12, padding: "30px 0" }}>
            슬라이드 없음<br />위 버튼으로 추가하세요
          </div>
        )}
      </div>
    </div>
  );
}
