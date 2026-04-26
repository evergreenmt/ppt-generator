import { useEffect, useState } from "react";
import { fetchTemplates, fetchTemplate, createBlankSlide } from "./api/client";
import { useStore } from "./stores/useStore";
import Toolbar from "./components/Toolbar";
import SlidePanel from "./components/SlidePanel";
import SlideCanvas from "./components/SlideCanvas";
import EditPanel from "./components/EditPanel";
import OutlineReviewModal from "./components/OutlineReviewModal";
import "./App.css";

// 슬라이드 데이터에 미리보기 메타 정보 병합
function withPreviewMeta(slide, layoutMeta) {
  if (!layoutMeta) return slide;
  const p = layoutMeta.preview ?? {};
  return {
    ...slide,
    _bg: p.bg ?? "#FFFFFF",
    _headerBg: p.header_bg ?? null,
    _accent: p.accent ?? null,
  };
}

export default function App() {
  const store = useStore();
  const [templates, setTemplates] = useState([]);
  const [templateDetail, setTemplateDetail] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [pendingOutline, setPendingOutline] = useState(null);

  useEffect(() => {
    fetchTemplates().then(setTemplates).catch(console.error);
  }, []);

  async function handleTemplateChange(id) {
    store.setTemplateId(id);
    if (!id) { setTemplateDetail(null); return; }
    const detail = await fetchTemplate(id).catch(() => null);
    setTemplateDetail(detail);
    store.setTemplateMeta(detail);
  }

  function getLayoutMeta(layoutId) {
    return templateDetail?.layouts?.find((l) => l.id === layoutId) ?? null;
  }

  async function handleAddSlide(layoutId) {
    if (!store.templateId) { alert("템플릿을 먼저 선택하세요"); return; }
    const slide = await createBlankSlide(store.templateId, layoutId, store.slides.length + 1);
    const meta = getLayoutMeta(layoutId);
    store.addSlide(withPreviewMeta(slide, meta));
  }

  function handleSlidesLoaded(rawSlides) {
    const enriched = rawSlides.map((s) => withPreviewMeta(s, getLayoutMeta(s.layout_id)));
    store.loadSlides(enriched);
  }

  const slidesWithMeta = store.slides.map((s) => withPreviewMeta(s, getLayoutMeta(s.layout_id)));
  const currentSlide = slidesWithMeta.find((s) => s.id === store.currentSlideId) ?? null;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh", fontFamily: "Pretendard, 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif" }}>
      <Toolbar
        slides={store.slides}
        templateId={store.templateId}
        templates={templates}
        onTemplateChange={handleTemplateChange}
        onSlidesLoaded={handleSlidesLoaded}
        onOutlineReady={setPendingOutline}
      />

      <div style={{ display: "flex", flex: 1, overflow: "hidden" }}>
        <SlidePanel
          slides={slidesWithMeta}
          currentSlideId={store.currentSlideId}
          onSelect={store.setCurrentSlideId}
          onDelete={store.removeSlide}
          onReorder={store.reorderSlides}
          layouts={templateDetail?.layouts}
          onAddSlide={handleAddSlide}
          loading={generating}
        />

        {/* 메인 캔버스 영역 */}
        <div style={{
          flex: 1, background: "#E8ECF0", overflow: "hidden", padding: 24,
        }}>
          <SlideCanvas
            slide={currentSlide}
            onUpdateElement={(elementId, updates) =>
              store.updateElement(store.currentSlideId, elementId, updates)
            }
          />
        </div>

        <EditPanel
          slide={currentSlide}
          onUpdateElement={(elementId, updates) =>
            store.updateElement(store.currentSlideId, elementId, updates)
          }
        />
      </div>
      {pendingOutline && (
        <OutlineReviewModal
          outline={pendingOutline}
          templateId={store.templateId}
          onConfirm={(slides) => { handleSlidesLoaded(slides); setPendingOutline(null); }}
          onClose={() => setPendingOutline(null)}
        />
      )}
    </div>
  );
}
