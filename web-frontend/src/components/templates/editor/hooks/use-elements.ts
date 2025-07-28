import type { ShapeProps } from "@/types/template";
import { useState } from "react";

export function useElements(initialElements: ShapeProps[] = []) {
  const [elements, setElements] = useState<ShapeProps[]>(initialElements);
  const [selectedId, _selectShape] = useState<string | null>(null);

  const selectShape = (id: string | null) => {
    _selectShape(id);
  };

  const addText = () => {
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
  };

  const addImage = (src: string) => {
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
  };

  const addShape = () => {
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
  };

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
    selectedShape,
    updateShape,
    moveForward,
    moveBackward,
    moveToFront,
    moveToBack,
    deleteShape,
  };
}
