"use client";

import { ShapeProps, SnapGuide } from "@/types/template";
import Konva from "konva";
import { useLayoutEffect, useRef } from "react";
import { Image, Rect, Transformer } from "react-konva";
import useImage from "use-image";

export const URLImage = ({
  shapeProps,
  isSelected,
  onSelect,
  onChange,
  getGuides,
  snapToGuides,
  hideGuides,
  canvasWidth,
  canvasHeight,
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
  canvasWidth: number;
  canvasHeight: number;
}) => {
  const [img] = useImage(shapeProps.src || "", "anonymous");
  const shapeRef = useRef<Konva.Image>(null);
  const trRef = useRef<Konva.Transformer>(null);

  useLayoutEffect(() => {
    if (isSelected && trRef.current && shapeRef.current) {
      trRef.current.nodes([shapeRef.current]);
      trRef.current.getLayer()?.batchDraw();
    }
  }, [isSelected]);

  const { position, size, ...rest } = shapeProps;
  const x = position.x * canvasWidth;
  const y = position.y * canvasHeight;
  const width = size.width * canvasWidth;
  const height = size.height * canvasHeight;

  if (!shapeProps.src) {
    return (
      <>
        <Rect
          {...rest}
          x={x}
          y={y}
          width={width}
          height={height}
          fill="#cccccc"
          onClick={onSelect}
          onTap={onSelect}
          ref={shapeRef as React.Ref<Konva.Rect>}
          draggable
          onDragMove={(e) => {
            const { x, y } = snapToGuides(e.target, getGuides(e.target));
            e.target.position({ x, y });
          }}
          onDragEnd={(e) => {
            const { x, y } = snapToGuides(e.target, getGuides(e.target));
            onChange({
              ...shapeProps,
              position: { x: x / canvasWidth, y: y / canvasHeight },
            });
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
                position: {
                  x: node.x() / canvasWidth,
                  y: node.y() / canvasHeight,
                },
                size: {
                  width: (node.width() * scaleX) / canvasWidth,
                  height: (node.height() * scaleY) / canvasHeight,
                },
              });
            }
          }}
        />
        {isSelected && <Transformer ref={trRef} />}
      </>
    );
  }

  return (
    <>
      <Image
        alt="image"
        onClick={onSelect}
        ref={shapeRef}
        {...rest}
        x={x}
        y={y}
        width={width}
        height={height}
        image={img}
        draggable
        onDragMove={(e) => {
          const { x, y } = snapToGuides(e.target, getGuides(e.target));
          e.target.position({ x, y });
        }}
        onDragEnd={(e) => {
          const { x, y } = snapToGuides(e.target, getGuides(e.target));
          onChange({
            ...shapeProps,
            position: { x: x / canvasWidth, y: y / canvasHeight },
          });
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
              position: {
                x: node.x() / canvasWidth,
                y: node.y() / canvasHeight,
              },
              size: {
                width: (node.width() * scaleX) / canvasWidth,
                height: (node.height() * scaleY) / canvasHeight,
              },
            });
          }
        }}
      />
      {isSelected && <Transformer ref={trRef} />}
    </>
  );
};
