export interface ShapeProps {
  id: string;
  x: number;
  y: number;
  width?: number;
  height?: number;
  src?: string;
  text?: string;
  fontSize?: number;
  fill?: string;
  type: "text" | "image" | "shape";
  shapeType?: "rect";
  opacity?: number;
  stroke?: string;
  strokeWidth?: number;
  shadowBlur?: number;
  shadowColor?: string;
  shadowOffsetX?: number;
  shadowOffsetY?: number;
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
