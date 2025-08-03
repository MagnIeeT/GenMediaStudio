export interface ShapeProps {
  id: string;
  type: "text" | "image" | "shape";
  x: number;
  y: number;
  background?: string;
  fill?: string;
  fontSize?: number;
  height?: number;
  opacity?: number;
  padding?: number;
  placeholderType?: "headline" | "body" | "cta" | "image";
  shadowBlur?: number;
  shadowColor?: string;
  shadowOffsetX?: number;
  shadowOffsetY?: number;
  shapeType?: "rect";
  src?: string;
  stroke?: string;
  strokeWidth?: number;
  text?: string;
  width?: number;
}

export interface Template {
  id: string;
  name: string;
  elements: ShapeProps[];
  aspectRatio: number;
  createdAt: Date;
  updatedAt: Date;
}

export interface SnapGuide {
  x?: number;
  y?: number;
  orientation: "V" | "H";
  snap: "start" | "center" | "end";
}

export interface Guide {
  points: number[];
  stroke: string;
}
