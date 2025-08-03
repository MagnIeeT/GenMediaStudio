"use client";

import { ShapeNode } from "@/components/templates/editor/shapes/shape-node";
import { TextNode } from "@/components/templates/editor/shapes/text-node";
import { URLImage } from "@/components/templates/editor/shapes/url-image";
import { Template } from "@/types/template";
import Konva from "konva";
import { RefObject, useLayoutEffect, useRef, useState } from "react";
import { Layer, Stage } from "react-konva";

export default function TemplatePreview({
  template,
  stageRef,
}: {
  template: Template;
  stageRef?: RefObject<Konva.Stage | null>;
}) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ width: 1, height: 1 });

  useLayoutEffect(() => {
    function updateSize() {
      if (containerRef.current) {
        const { offsetWidth, offsetHeight } = containerRef.current;
        let newWidth, newHeight;

        if (offsetWidth / offsetHeight > template.aspectRatio) {
          newHeight = offsetHeight;
          newWidth = offsetHeight * template.aspectRatio;
        } else {
          newWidth = offsetWidth;
          newHeight = offsetWidth / template.aspectRatio;
        }

        setSize({ width: newWidth, height: newHeight });
      }
    }
    window.addEventListener("resize", updateSize);
    updateSize();
    return () => window.removeEventListener("resize", updateSize);
  }, [template.aspectRatio]);

  return (
    <div className="w-full h-full" ref={containerRef}>
      <Stage
        className="flex justify-center items-center bg-gray-100"
        width={size.width}
        height={size.height}
        ref={stageRef}
      >
        <Layer>
          {template.elements.map((element) => {
            if (element.type === "text") {
              return (
                <TextNode
                  key={element.id}
                  shapeProps={element}
                  canvasWidth={size.width}
                  canvasHeight={size.height}
                  isSelected={false}
                  onSelect={() => {}}
                  onChange={() => {}}
                  getGuides={() => []}
                  snapToGuides={() => ({ x: 0, y: 0 })}
                  hideGuides={() => {}}
                />
              );
            }
            if (element.type === "image") {
              return (
                <URLImage
                  key={element.id}
                  shapeProps={element}
                  canvasWidth={size.width}
                  canvasHeight={size.height}
                  isSelected={false}
                  onSelect={() => {}}
                  onChange={() => {}}
                  getGuides={() => []}
                  snapToGuides={() => ({ x: 0, y: 0 })}
                  hideGuides={() => {}}
                />
              );
            }
            if (element.type === "shape") {
              return (
                <ShapeNode
                  key={element.id}
                  shapeProps={element}
                  canvasWidth={size.width}
                  canvasHeight={size.height}
                  isSelected={false}
                  onSelect={() => {}}
                  onChange={() => {}}
                  getGuides={() => []}
                  snapToGuides={() => ({ x: 0, y: 0 })}
                  hideGuides={() => {}}
                />
              );
            }
            return null;
          })}
        </Layer>
      </Stage>
    </div>
  );
}
