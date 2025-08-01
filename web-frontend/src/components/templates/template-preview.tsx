"use client";

import { ShapeProps, Template } from "@/types/template";
import { useLayoutEffect, useRef, useState } from "react";
import { Image, Layer, Rect, Stage, Text } from "react-konva";
import useImage from "use-image";

const URLImage = ({ shapeProps }: { shapeProps: ShapeProps }) => {
  const [img] = useImage(shapeProps.src || "");
  return <Image {...shapeProps} alt="" image={img} />;
};

const TextNode = ({ shapeProps }: { shapeProps: ShapeProps }) => {
  return <Text {...shapeProps} />;
};

const ShapeNode = ({ shapeProps }: { shapeProps: ShapeProps }) => {
  return <Rect {...shapeProps} />;
};

export default function TemplatePreview({ template }: { template: Template }) {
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
        width={size.width}
        height={size.height}
        style={{ backgroundColor: "white" }}
      >
        <Layer>
          {template.elements.map((element) => {
            if (element.type === "text") {
              return <TextNode key={element.id} shapeProps={element} />;
            }
            if (element.type === "image") {
              return <URLImage key={element.id} shapeProps={element} />;
            }
            if (element.type === "shape") {
              return <ShapeNode key={element.id} shapeProps={element} />;
            }
            return null;
          })}
        </Layer>
      </Stage>
    </div>
  );
}
