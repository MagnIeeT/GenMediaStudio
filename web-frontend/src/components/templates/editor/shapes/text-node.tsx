"use client";

import { ShapeProps, SnapGuide } from "@/types/template";
import Konva from "konva";
import { useLayoutEffect, useRef } from "react";
import { Text, Transformer } from "react-konva";

export const TextNode = ({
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
  const shapeRef = useRef<Konva.Text>(null);
  const trRef = useRef<Konva.Transformer>(null);

  useLayoutEffect(() => {
    if (isSelected && trRef.current && shapeRef.current) {
      trRef.current.nodes([shapeRef.current]);
      trRef.current.getLayer()?.batchDraw();
    }
  }, [isSelected]);

  return (
    <>
      <Text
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
        onDblClick={() => {
          // Create a textarea element
          const textNode = shapeRef.current;
          if (!textNode) return;

          const textPosition = textNode.getAbsolutePosition();
          const stageBox = textNode
            .getStage()
            ?.container()
            .getBoundingClientRect();

          const areaPosition = {
            x: (stageBox?.left ?? 0) + textPosition.x,
            y: (stageBox?.top ?? 0) + textPosition.y,
          };

          const textarea = document.createElement("textarea");
          document.body.appendChild(textarea);

          textarea.value = textNode.text();
          textarea.style.position = "absolute";
          textarea.style.top = areaPosition.y + "px";
          textarea.style.left = areaPosition.x + "px";
          textarea.style.width =
            textNode.width() - textNode.padding() * 2 + "px";
          textarea.style.height =
            textNode.height() - textNode.padding() * 2 + 5 + "px";
          textarea.style.fontSize = textNode.fontSize() + "px";
          textarea.style.border = "none";
          textarea.style.padding = "0px";
          textarea.style.margin = "0px";
          textarea.style.overflow = "hidden";
          textarea.style.background = "none";
          textarea.style.outline = "none";
          textarea.style.resize = "none";
          textarea.style.lineHeight = textNode.lineHeight().toString();
          textarea.style.fontFamily = textNode.fontFamily();
          textarea.style.transformOrigin = "left top";
          textarea.style.textAlign = textNode.align();
          textarea.style.color = textNode.fill() as string;
          const rotation = textNode.rotation();
          let transform = "";
          if (rotation) {
            transform += "rotateZ(" + rotation + "deg)";
          }

          textarea.style.transform = transform;

          textarea.style.height = "auto";
          textarea.style.height = textarea.scrollHeight + 3 + "px";

          textarea.focus();

          function removeTextarea() {
            if (textarea.parentNode) {
              textarea.parentNode.removeChild(textarea);
              window.removeEventListener("click", handleOutsideClick);
              onChange({ ...shapeProps, text: textarea.value });
            }
          }

          textarea.addEventListener("keydown", function (e) {
            if (e.key === "Enter" && !e.shiftKey) {
              removeTextarea();
            }
            if (e.key === "Escape") {
              removeTextarea();
            }
          });

          function handleOutsideClick(e: MouseEvent) {
            if (e.target !== textarea) {
              removeTextarea();
            }
          }
          setTimeout(() => {
            window.addEventListener("click", handleOutsideClick);
          });
        }}
      />
      {isSelected && <Transformer ref={trRef} />}
    </>
  );
};
