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
      x: 0,
      y: 0,
      width: 500,
      height: 500,
      fill: "#f0f0f0",
    },
    {
      id: "image",
      type: "image",
      placeholderType: "image",
      x: 50,
      y: 50,
      width: 400,
      height: 250,
    },
    {
      id: "headline",
      type: "text",
      placeholderType: "headline",
      x: 50,
      y: 325,
      width: 400,
      text: "[Headline]",
      fontSize: 28,
      fill: "#333333",
    },
    {
      id: "body",
      type: "text",
      placeholderType: "body",
      x: 50,
      y: 375,
      width: 400,
      text: "[Body]",
      fontSize: 16,
      fill: "#555555",
    },
    {
      id: "cta",
      type: "text",
      placeholderType: "cta",
      x: 50,
      y: 425,
      width: 250,
      text: "[Call to Action]",
      fontSize: 18,
      fill: "#ffffff",
      background: "#007bff",
      padding: 15,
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
        x: 50,
        y: 50,
        text: "New Text",
        id: `text${elements.length + 1}`,
        fill: "#000000",
        fontSize: 20,
        type: "text",
      },
    ]);
  }

  function addImage(src: string) {
    setElements([
      ...elements,
      {
        x: 150,
        y: 150,
        width: 100,
        height: 100,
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
        x: 100,
        y: 100,
        width: 100,
        height: 100,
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
        x: 50,
        y: 50,
        text: "[Headline]",
        id: `headline`,
        fill: "#000000",
        fontSize: 20,
        type: "text",
        placeholderType: "headline",
      },
    ]);
  }

  function addBody() {
    setElements([
      ...elements,
      {
        x: 50,
        y: 100,
        text: "[Body]",
        id: `body`,
        fill: "#000000",
        fontSize: 14,
        type: "text",
        placeholderType: "body",
      },
    ]);
  }

  function addCTA() {
    setElements([
      ...elements,
      {
        x: 50,
        y: 150,
        text: "[Call to Action]",
        id: `cta`,
        fill: "#000000",
        fontSize: 16,
        type: "text",
        placeholderType: "cta",
      },
    ]);
  }

  function addImagePlaceholder() {
    setElements([
      ...elements,
      {
        x: 150,
        y: 150,
        width: 100,
        height: 100,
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
