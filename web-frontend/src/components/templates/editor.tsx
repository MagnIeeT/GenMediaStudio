"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
} from "@/components/ui/sidebar";
import Konva from "konva";
import {
  ArrowDownToLine,
  ArrowUpToLine,
  ChevronDown,
  ChevronUp,
  Edit2Icon,
} from "lucide-react";
import { useLayoutEffect, useRef, useState } from "react";
import {
  Image,
  Layer,
  Line,
  Rect,
  Stage,
  Text,
  Transformer,
} from "react-konva";
import useImage from "use-image";
import { EditorHeader } from "./editor-header";

interface ShapeProps {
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
}

interface Guide {
  points: number[];
  stroke: string;
}

interface SnapGuide {
  x?: number;
  y?: number;
  orientation: "V" | "H";
  snap: "start" | "center" | "end";
}

const URLImage = ({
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
  const [img] = useImage(shapeProps.src || "");
  const shapeRef = useRef<Konva.Image>(null);
  const trRef = useRef<Konva.Transformer>(null);

  useLayoutEffect(() => {
    if (isSelected && trRef.current && shapeRef.current) {
      trRef.current.nodes([shapeRef.current]);
      trRef.current.getLayer()?.batchDraw();
    }
  }, [isSelected]);

  return (
    <>
      <Image
        alt="image"
        onClick={onSelect}
        ref={shapeRef}
        {...shapeProps}
        image={img}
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

const TextNode = ({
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

const ShapeNode = ({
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

export default function Editor() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ width: 1, height: 1 });
  const [elements, setElements] = useState<ShapeProps[]>([]);
  const [selectedId, _selectShape] = useState<string | null>(null);
  const [aspectRatio, setAspectRatio] = useState(1);
  const [guides, setGuides] = useState<Guide[]>([]);

  const selectShape = (id: string | null) => {
    _selectShape(id);
  };

  const getGuides = (node: Konva.Node): SnapGuide[] => {
    const stage = node.getStage();
    if (!stage) return [];

    // const box = node.getClientRect();
    const vertical = [
      { x: 0, snap: "start" as const },
      { x: stage.width() / 2, snap: "center" as const },
      { x: stage.width(), snap: "end" as const },
    ];
    const horizontal = [
      { y: 0, snap: "start" as const },
      { y: stage.height() / 2, snap: "center" as const },
      { y: stage.height(), snap: "end" as const },
    ];

    return [
      ...vertical.map((guide) => ({
        ...guide,
        orientation: "V" as const,
      })),
      ...horizontal.map((guide) => ({
        ...guide,
        orientation: "H" as const,
      })),
    ];
  };

  const snapToGuides = (node: Konva.Node, guides: SnapGuide[]) => {
    let snappedX = node.x();
    let snappedY = node.y();
    const snappingThreshold = 10;
    const newGuides: Guide[] = [];

    guides.forEach((guide) => {
      const box = node.getClientRect();
      if (guide.orientation === "V" && guide.x !== undefined) {
        const guideV = guide.x;
        const nodeX =
          guide.snap === "start"
            ? node.x()
            : guide.snap === "center"
            ? node.x() + box.width / 2
            : node.x() + box.width;

        if (Math.abs(nodeX - guideV) < snappingThreshold) {
          snappedX =
            guide.snap === "start"
              ? guideV
              : guide.snap === "center"
              ? guideV - box.width / 2
              : guideV - box.width;
          newGuides.push({
            points: [guideV, 0, guideV, size.height],
            stroke: "rgb(0, 161, 255)",
          });
        }
      } else if (guide.orientation === "H" && guide.y !== undefined) {
        const guideH = guide.y;
        const nodeY =
          guide.snap === "start"
            ? node.y()
            : guide.snap === "center"
            ? node.y() + box.height / 2
            : node.y() + box.height;

        if (Math.abs(nodeY - guideH) < snappingThreshold) {
          snappedY =
            guide.snap === "start"
              ? guideH
              : guide.snap === "center"
              ? guideH - box.height / 2
              : guideH - box.height;
          newGuides.push({
            points: [0, guideH, size.width, guideH],
            stroke: "rgb(0, 161, 255)",
          });
        }
      }
    });

    setGuides(newGuides);
    return { x: snappedX, y: snappedY };
  };

  const hideGuides = () => {
    setGuides([]);
  };

  useLayoutEffect(() => {
    function updateSize() {
      if (containerRef.current) {
        const { offsetWidth, offsetHeight } = containerRef.current;
        let newWidth, newHeight;

        if (offsetWidth / offsetHeight > aspectRatio) {
          newHeight = offsetHeight;
          newWidth = offsetHeight * aspectRatio;
        } else {
          newWidth = offsetWidth;
          newHeight = offsetWidth / aspectRatio;
        }

        setSize({ width: newWidth, height: newHeight });
      }
    }
    window.addEventListener("resize", updateSize);
    updateSize();
    return () => window.removeEventListener("resize", updateSize);
  }, [aspectRatio]);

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

  const addImage = () => {
    setElements([
      ...elements,
      {
        x: 150,
        y: 150,
        width: 100,
        height: 100,
        src: "https://konvajs.org/assets/yoda.jpg",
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

  return (
    <SidebarProvider className="flex h-full items-start">
      <Sidebar collapsible="none" variant="inset">
        <SidebarHeader>
          <SidebarMenuButton size="lg" asChild>
            <a href="#">
              <div className="bg-violet-500 text-sidebar-primary-foreground flex aspect-square size-8 items-center justify-center rounded-lg">
                <Edit2Icon className="size-4" />
              </div>
              <div className="grid flex-1 text-left text-sm leading-tight">
                <span className="truncate font-medium">Template Editor</span>
                <span className="truncate text-xs text-zinc-400">
                  GenStudio
                </span>
              </div>
            </a>
          </SidebarMenuButton>
        </SidebarHeader>
        <SidebarContent>
          <SidebarGroup>
            <SidebarGroupLabel>Elements</SidebarGroupLabel>
            <SidebarMenu>
              <SidebarMenuItem>
                <SidebarMenuButton onClick={addText}>
                  Add Text
                </SidebarMenuButton>
              </SidebarMenuItem>
              <SidebarMenuItem>
                <SidebarMenuButton onClick={addImage}>
                  Add Image
                </SidebarMenuButton>
              </SidebarMenuItem>
              <SidebarMenuItem>
                <SidebarMenuButton onClick={addShape}>
                  Add Rectangle
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarGroup>
          <SidebarGroup>
            <SidebarGroupLabel>Properties</SidebarGroupLabel>
            <SidebarMenu className="p-2">
              {selectedShape ? (
                <div className="space-y-4">
                  <div>
                    <Label>Layer</Label>
                    <div className="flex items-center gap-2 mt-1">
                      <Button
                        size="icon"
                        variant="outline"
                        onClick={moveToBack}
                      >
                        <ArrowDownToLine />
                      </Button>
                      <Button
                        size="icon"
                        variant="outline"
                        onClick={moveBackward}
                      >
                        <ChevronDown />
                      </Button>
                      <Button
                        size="icon"
                        variant="outline"
                        onClick={moveForward}
                      >
                        <ChevronUp />
                      </Button>
                      <Button
                        size="icon"
                        variant="outline"
                        onClick={moveToFront}
                      >
                        <ArrowUpToLine />
                      </Button>
                    </div>
                  </div>
                  {selectedShape.text !== undefined && (
                    <div>
                      <Label>Font Size</Label>
                      <Input
                        type="number"
                        value={selectedShape.fontSize || 20}
                        onChange={(e) =>
                          updateShape({
                            fontSize: parseInt(e.target.value),
                          })
                        }
                      />
                    </div>
                  )}
                  {(selectedShape.text !== undefined ||
                    selectedShape.shapeType !== undefined) && (
                    <div>
                      <Label>Fill Color</Label>
                      <Input
                        type="color"
                        className="w-full p-1 h-10 border rounded mt-1"
                        value={selectedShape.fill || "#000000"}
                        onChange={(e) => updateShape({ fill: e.target.value })}
                      />
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-sm text-gray-500">No element selected</p>
              )}
            </SidebarMenu>
          </SidebarGroup>
        </SidebarContent>
      </Sidebar>
      <SidebarInset className="h-full">
        <EditorHeader
          aspectRatio={aspectRatio}
          setAspectRatio={setAspectRatio}
        />
        <div className="h-full bg-zinc-800 flex flex-col">
          <div
            className="flex-1 flex items-center justify-center p-4"
            ref={containerRef}
          >
            <div
              style={{
                width: size.width,
                height: size.height,
                backgroundColor: "white",
              }}
            >
              <Stage
                width={size.width}
                height={size.height}
                onMouseDown={(e) => {
                  const clickedOnEmpty = e.target === e.target.getStage();
                  if (clickedOnEmpty) {
                    selectShape(null);
                  }
                }}
              >
                <Layer>
                  {elements.map((element, i) => {
                    const isSelected = element.id === selectedId;
                    const onChange = (newAttrs: ShapeProps) => {
                      const newElements = [...elements];
                      newElements[i] = newAttrs;
                      setElements(newElements);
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
                          onSelect={() => selectShape(element.id)}
                          onChange={onChange}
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
                          onSelect={() => selectShape(element.id)}
                          onChange={onChange}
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
                          onSelect={() => selectShape(element.id)}
                          onChange={onChange}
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
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  );
}
