import type { ShapeProps, Template } from "@/types/template";
import { useState } from "react";

const defaultTemplate: Omit<Template, "id" | "createdAt" | "updatedAt"> = {
  name: "Social Media Post",
  aspectRatio: 1,
  elements: [
    {
      id: "background",
      type: "shape",
      shapeType: "rect",
      position: { x: 0, y: 0 },
      size: { width: 1, height: 1 },
      fill: "#f0f0f0",
    },
    {
      id: "image",
      type: "image",
      placeholderType: "image",
      position: { x: 0.1, y: 0.1 },
      size: { width: 0.8, height: 0.45 },
    },
    {
      id: "headline",
      type: "text",
      placeholderType: "headline",
      position: { x: 0.1, y: 0.6 },
      size: { width: 0.8, height: 0.1 },
      text: "[Headline]",
      fontSize: 0.056,
      fill: "#333333",
    },
    {
      id: "body",
      type: "text",
      placeholderType: "body",
      position: { x: 0.1, y: 0.7 },
      size: { width: 0.8, height: 0.1 },
      text: "[Body]",
      fontSize: 0.032,
      fill: "#555555",
    },
    {
      id: "cta",
      type: "text",
      placeholderType: "cta",
      position: { x: 0.1, y: 0.8 },
      size: { width: 0.5, height: 0.1 },
      text: "[Call to Action]",
      fontSize: 0.036,
      fill: "#ffffff",
      background: "#007bff",
      padding: 0.03,
    },
  ],
};

export function useElements(initialElements?: ShapeProps[]) {
  const [elements, setElements] = useState<ShapeProps[]>(
    initialElements || defaultTemplate.elements
  );
  const [selectedId, selectShape] = useState<string | null>(null);

  function addText() {
    setElements([
      ...elements,
      {
        position: { x: 0.1, y: 0.1 },
        size: { width: 0.3, height: 0.1 },
        text: "New Text",
        id: `text${elements.length + 1}`,
        fill: "#000000",
        fontSize: 0.04,
        type: "text",
      },
    ]);
  }

  function addImage(src: string) {
    setElements([
      ...elements,
      {
        position: { x: 0.3, y: 0.3 },
        size: { width: 0.2, height: 0.2 },
        src,
        id: `image${elements.length + 1}`,
        type: "image",
      },
    ]);
  }

  function addShape() {
    setElements([
      ...elements,
      {
        position: { x: 0.2, y: 0.2 },
        size: { width: 0.2, height: 0.2 },
        fill: "#0000ff",
        id: `shape${elements.length + 1}`,
        type: "shape",
        shapeType: "rect",
      },
    ]);
  }

  function addHeadline() {
    setElements([
      ...elements,
      {
        position: { x: 0.1, y: 0.1 },
        size: { width: 0.8, height: 0.1 },
        text: "[Headline]",
        id: `headline`,
        fill: "#000000",
        fontSize: 0.04,
        type: "text",
        placeholderType: "headline",
      },
    ]);
  }

  function addBody() {
    setElements([
      ...elements,
      {
        position: { x: 0.1, y: 0.2 },
        size: { width: 0.8, height: 0.1 },
        text: "[Body]",
        id: `body`,
        fill: "#000000",
        fontSize: 0.028,
        type: "text",
        placeholderType: "body",
      },
    ]);
  }

  function addCTA() {
    setElements([
      ...elements,
      {
        position: { x: 0.1, y: 0.3 },
        size: { width: 0.5, height: 0.1 },
        text: "[Call to Action]",
        id: `cta`,
        fill: "#000000",
        fontSize: 0.032,
        type: "text",
        placeholderType: "cta",
      },
    ]);
  }

  function addImagePlaceholder() {
    setElements([
      ...elements,
      {
        position: { x: 0.3, y: 0.3 },
        size: { width: 0.2, height: 0.2 },
        id: `image`,
        type: "image",
        placeholderType: "image",
      },
    ]);
  }

  function placeholderExists(placeholderType: string) {
    return elements.some((el) => el.placeholderType === placeholderType);
  }

  const selectedShape =
    elements.find((shape) => shape.id === selectedId) || null;

  const updateShape = (newProps: Partial<ShapeProps>) => {
    if (!selectedShape) return;
    const index = elements.findIndex((s) => s.id === selectedId);
    if (index !== -1) {
      const newElements = [...elements];
      newElements[index] = { ...newElements[index], ...newProps };
      setElements(newElements);
    }
  };

  const moveForward = () => {
    if (!selectedShape) return;
    const index = elements.findIndex((s) => s.id === selectedId);
    if (index < elements.length - 1) {
      const newElements = [...elements];
      const [item] = newElements.splice(index, 1);
      newElements.splice(index + 1, 0, item);
      setElements(newElements);
    }
  };

  const moveBackward = () => {
    if (!selectedShape) return;
    const index = elements.findIndex((s) => s.id === selectedId);
    if (index > 0) {
      const newElements = [...elements];
      const [item] = newElements.splice(index, 1);
      newElements.splice(index - 1, 0, item);
      setElements(newElements);
    }
  };

  const moveToFront = () => {
    if (!selectedShape) return;
    const index = elements.findIndex((s) => s.id === selectedId);
    if (index < elements.length - 1) {
      const newElements = [...elements];
      const [item] = newElements.splice(index, 1);
      newElements.push(item);
      setElements(newElements);
    }
  };

  const moveToBack = () => {
    if (!selectedShape) return;
    const index = elements.findIndex((s) => s.id === selectedId);
    if (index > 0) {
      const newElements = [...elements];
      const [item] = newElements.splice(index, 1);
      newElements.unshift(item);
      setElements(newElements);
    }
  };

  const deleteShape = () => {
    if (!selectedShape) return;
    const newElements = elements.filter((el) => el.id !== selectedId);
    setElements(newElements);
    selectShape(null);
  };

  return {
    elements,
    setElements,
    selectedId,
    selectShape,
    addText,
    addImage,
    addShape,
    addHeadline,
    addBody,
    addCTA,
    addImagePlaceholder,
    placeholderExists,
    selectedShape,
    updateShape,
    moveForward,
    moveBackward,
    moveToFront,
    moveToBack,
    deleteShape,
  };
}
