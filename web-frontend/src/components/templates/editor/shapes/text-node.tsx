"use client";

import { ShapeProps, SnapGuide } from "@/types/template";
import Konva from "konva";
import { useLayoutEffect, useRef } from "react";
import { Group, Rect, Text, Transformer } from "react-konva";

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
  const groupRef = useRef<Konva.Group>(null);
  const textRef = useRef<Konva.Text>(null);
  const rectRef = useRef<Konva.Rect>(null);
  const trRef = useRef<Konva.Transformer>(null);

  useLayoutEffect(() => {
    if (isSelected && trRef.current && groupRef.current) {
      trRef.current.nodes([groupRef.current]);
      trRef.current.getLayer()?.batchDraw();
    }
  }, [isSelected]);

  useLayoutEffect(() => {
    if (textRef.current && rectRef.current) {
      rectRef.current.width(textRef.current.width());
      rectRef.current.height(textRef.current.height());
      rectRef.current.getLayer()?.batchDraw();
    }
  }, [
    shapeProps.text,
    shapeProps.fontSize,
    shapeProps.width,
    shapeProps.background,
  ]);

  return (
    <>
      <Group
        ref={groupRef}
        x={shapeProps.x}
        y={shapeProps.y}
        draggable
        onClick={onSelect}
        onTap={onSelect}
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
          const node = groupRef.current;
          if (node) {
            const scaleX = node.scaleX();
            const scaleY = node.scaleY();
            node.scaleX(1);
            node.scaleY(1);
            onChange({
              ...shapeProps,
              x: node.x(),
              y: node.y(),
              width: (textRef.current?.width() || 0) * scaleX,
              height: (textRef.current?.height() || 0) * scaleY,
            });
          }
        }}
      >
        {shapeProps.background && (
          <Rect ref={rectRef} fill={shapeProps.background} cornerRadius={5} />
        )}
        <Text
          ref={textRef}
          {...shapeProps}
          x={0}
          y={0}
          onDblClick={() => {
            if (shapeProps.placeholderType) return;
            const textNode = textRef.current;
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

            textarea.value = textNode.text() || "";
            textarea.style.position = "absolute";
            textarea.style.top = areaPosition.y + "px";
            textarea.style.left = areaPosition.x + "px";
            textarea.style.width =
              textNode.width() - (textNode.padding() ?? 0) * 2 + "px";
            textarea.style.height =
              textNode.height() - (textNode.padding() ?? 0) * 2 + 5 + "px";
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
      </Group>
      {isSelected && <Transformer ref={trRef} />}
    </>
  );
};
