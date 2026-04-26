import { useState, useCallback } from "react";

export function useStore() {
  const [templateId, setTemplateId] = useState(null);
  const [templateMeta, setTemplateMeta] = useState(null);
  const [slides, setSlides] = useState([]);
  const [currentSlideId, setCurrentSlideId] = useState(null);

  const currentSlide = slides.find((s) => s.id === currentSlideId) ?? slides[0] ?? null;

  const updateElement = useCallback((slideId, elementId, updates) => {
    setSlides((prev) =>
      prev.map((s) =>
        s.id !== slideId
          ? s
          : {
              ...s,
              elements: s.elements.map((el) =>
                el.id !== elementId ? el : { ...el, ...updates }
              ),
            }
      )
    );
  }, []);

  const addSlide = useCallback((newSlide) => {
    setSlides((prev) => {
      const maxOrder = prev.reduce((m, s) => Math.max(m, s.order), 0);
      const slide = { ...newSlide, order: maxOrder + 1 };
      return [...prev, slide];
    });
    setCurrentSlideId(newSlide.id);
  }, []);

  const removeSlide = useCallback((slideId) => {
    setSlides((prev) => {
      const filtered = prev.filter((s) => s.id !== slideId);
      return filtered.map((s, i) => ({ ...s, order: i + 1 }));
    });
    setCurrentSlideId((prev) => (prev === slideId ? null : prev));
  }, []);

  const reorderSlides = useCallback((oldIndex, newIndex) => {
    setSlides((prev) => {
      const arr = [...prev];
      const [moved] = arr.splice(oldIndex, 1);
      arr.splice(newIndex, 0, moved);
      return arr.map((s, i) => ({ ...s, order: i + 1 }));
    });
  }, []);

  const loadSlides = useCallback((newSlides) => {
    setSlides(newSlides);
    setCurrentSlideId(newSlides[0]?.id ?? null);
  }, []);

  return {
    templateId, setTemplateId,
    templateMeta, setTemplateMeta,
    slides, setSlides,
    currentSlideId, setCurrentSlideId,
    currentSlide,
    updateElement,
    addSlide,
    removeSlide,
    reorderSlides,
    loadSlides,
  };
}
