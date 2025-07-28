"use client";

import { ShapeProps, SnapGuide } from "@/types/template";
import Konva from "konva";
import { useLayoutEffect, useRef } from "react";
import { Rect, Transformer } from "react-konva";

export const ShapeNode = ({
  shapeProps,
  isSelected,
  onSelect,
  onChange,
  getGuides,
  snapToGuides,
  hideGuides,
}: {
  shapeProps: ShapeProps;
  isSelected: boolean;
  onSelect: () => void;
  onChange: (props: ShapeProps) => void;
  getGuides: (node: Konva.Node) => SnapGuide[];
  snapToGuides: (
    node: Konva.Node,
    guides: SnapGuide[]
  ) => { x: number; y: number };
  hideGuides: () => void;
}) => {
  const shapeRef = useRef<Konva.Rect>(null);
  const trRef = useRef<Konva.Transformer>(null);

  useLayoutEffect(() => {
    if (isSelected && trRef.current && shapeRef.current) {
      trRef.current.nodes([shapeRef.current]);
      trRef.current.getLayer()?.batchDraw();
    }
  }, [isSelected]);

  return (
    <>
      <Rect
        onClick={onSelect}
        ref={shapeRef}
        {...shapeProps}
        draggable
        onDragMove={(e) => {
          const { x, y } = snapToGuides(e.target, getGuides(e.target));
          e.target.position({ x, y });
        }}
        onDragEnd={(e) => {
          const { x, y } = snapToGuides(e.target, getGuides(e.target));
          onChange({ ...shapeProps, x, y });
          hideGuides();
        }}
        onTransformEnd={() => {
          const node = shapeRef.current;
          if (node) {
            const scaleX = node.scaleX();
            const scaleY = node.scaleY();

            node.scaleX(1);
            node.scaleY(1);
            onChange({
              ...shapeProps,
              x: node.x(),
              y: node.y(),
              width: node.width() * scaleX,
              height: node.height() * scaleY,
            });
          }
        }}
      />
      {isSelected && <Transformer ref={trRef} />}
    </>
  );
};
