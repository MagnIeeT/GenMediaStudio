"use client";

import { ShapeNode } from "@/components/templates/editor/shapes/shape-node";
import { TextNode } from "@/components/templates/editor/shapes/text-node";
import { URLImage } from "@/components/templates/editor/shapes/url-image";
import { Guide, ShapeProps, SnapGuide } from "@/types/template";
import Konva from "konva";
import { KonvaEventObject } from "konva/lib/Node";
import { Layer, Line, Stage } from "react-konva";

export const Canvas = ({
  width,
  height,
  elements,
  selectedId,
  guides,
  onMouseDown,
  onSelectShape,
  onUpdateShape,
  getGuides,
  snapToGuides,
  hideGuides,
}: {
  width: number;
  height: number;
  elements: ShapeProps[];
  selectedId: string | null;
  guides: Guide[];
  onMouseDown: (e: KonvaEventObject<MouseEvent>) => void;
  onSelectShape: (id: string | null) => void;
  onUpdateShape: (props: ShapeProps[]) => void;
  getGuides: (node: Konva.Node) => SnapGuide[];
  snapToGuides: (
    node: Konva.Node,
    guides: SnapGuide[]
  ) => { x: number; y: number };
  hideGuides: () => void;
}) => {
  return (
    <div
      style={{
        width,
        height,
        backgroundColor: "white",
      }}
    >
      <Stage width={width} height={height} onMouseDown={onMouseDown}>
        <Layer>
          {elements.map((element, i) => {
            const isSelected = element.id === selectedId;
            const onChange = (newAttrs: ShapeProps) => {
              const newElements = [...elements];
              newElements[i] = newAttrs;
              onUpdateShape(newElements);
            };
            if (element.type === "text") {
              return (
                <TextNode
                  key={element.id}
                  shapeProps={element}
                  isSelected={isSelected}
                  getGuides={getGuides}
                  snapToGuides={snapToGuides}
                  hideGuides={hideGuides}
                  onSelect={() => onSelectShape(element.id)}
                  onChange={onChange}
                  canvasWidth={width}
                  canvasHeight={height}
                />
              );
            }
            if (element.type === "image") {
              return (
                <URLImage
                  key={element.id}
                  shapeProps={element}
                  isSelected={isSelected}
                  getGuides={getGuides}
                  snapToGuides={snapToGuides}
                  hideGuides={hideGuides}
                  onSelect={() => onSelectShape(element.id)}
                  onChange={onChange}
                  canvasWidth={width}
                  canvasHeight={height}
                />
              );
            }
            if (element.type === "shape") {
              return (
                <ShapeNode
                  key={element.id}
                  shapeProps={element}
                  isSelected={isSelected}
                  getGuides={getGuides}
                  snapToGuides={snapToGuides}
                  hideGuides={hideGuides}
                  onSelect={() => onSelectShape(element.id)}
                  onChange={onChange}
                  canvasWidth={width}
                  canvasHeight={height}
                />
              );
            }
            return null;
          })}
        </Layer>
        <Layer>
          {guides.map((guide, i) => (
            <Line
              key={i}
              points={guide.points}
              stroke={guide.stroke}
              strokeWidth={1}
              dash={[4, 6]}
            />
          ))}
        </Layer>
      </Stage>
    </div>
  );
};
