"use client";

import { Button } from "@/components/ui/button";
import Konva from "konva";
import { useLayoutEffect, useRef, useState } from "react";
import { Image, Layer, Rect, Stage, Text, Transformer } from "react-konva";
import useImage from "use-image";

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
  shapeType?: "rect";
}

const URLImage = ({
  shapeProps,
  isSelected,
  onSelect,
  onChange,
}: {
  shapeProps: ShapeProps;
  isSelected: boolean;
  onSelect: () => void;
  onChange: (props: ShapeProps) => void;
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
        onDragEnd={(e) => {
          onChange({ ...shapeProps, x: e.target.x(), y: e.target.y() });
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
}: {
  shapeProps: ShapeProps;
  isSelected: boolean;
  onSelect: () => void;
  onChange: (props: ShapeProps) => void;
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
        onDragEnd={(e) => {
          onChange({ ...shapeProps, x: e.target.x(), y: e.target.y() });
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
}: {
  shapeProps: ShapeProps;
  isSelected: boolean;
  onSelect: () => void;
  onChange: (props: ShapeProps) => void;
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
        onDragEnd={(e) => {
          onChange({ ...shapeProps, x: e.target.x(), y: e.target.y() });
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
  const [size, setSize] = useState({ width: 0, height: 0 });
  const [texts, setTexts] = useState<ShapeProps[]>([]);
  const [images, setImages] = useState<ShapeProps[]>([]);
  const [shapes, setShapes] = useState<ShapeProps[]>([]);
  const [selectedId, _selectShape] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState("elements");

  const selectShape = (id: string | null) => {
    _selectShape(id);
    if (id) {
      setActiveTab("properties");
    } else {
      setActiveTab("elements");
    }
  };

  useLayoutEffect(() => {
    function updateSize() {
      if (containerRef.current) {
        setSize({
          width: containerRef.current.offsetWidth,
          height: containerRef.current.offsetHeight,
        });
      }
    }
    window.addEventListener("resize", updateSize);
    updateSize();
    return () => window.removeEventListener("resize", updateSize);
  }, []);

  const addText = () => {
    setTexts([
      ...texts,
      {
        x: 50,
        y: 50,
        text: "New Text",
        id: `text${texts.length + 1}`,
        fill: "#000000",
        fontSize: 20,
      },
    ]);
  };

  const addImage = () => {
    setImages([
      ...images,
      {
        x: 150,
        y: 150,
        width: 100,
        height: 100,
        src: "https://konvajs.org/assets/yoda.jpg",
        id: `image${images.length + 1}`,
      },
    ]);
  };

  const addShape = () => {
    setShapes([
      ...shapes,
      {
        x: 100,
        y: 100,
        width: 100,
        height: 100,
        fill: "blue",
        id: `shape${shapes.length + 1}`,
        shapeType: "rect",
      },
    ]);
  };

  const selectedShape =
    [...texts, ...images, ...shapes].find((shape) => shape.id === selectedId) ||
    null;

  const updateShape = (newProps: Partial<ShapeProps>) => {
    if (!selectedShape) return;

    const update = (items: ShapeProps[]) => {
      const index = items.findIndex((s) => s.id === selectedId);
      if (index !== -1) {
        const newItems = [...items];
        newItems[index] = { ...newItems[index], ...newProps };
        return newItems;
      }
      return items;
    };

    if (selectedShape.text !== undefined) {
      setTexts(update(texts));
    } else if (selectedShape.src !== undefined) {
      setImages(update(images));
    } else {
      setShapes(update(shapes));
    }
  };

  return (
    <div className="flex w-full h-full">
      <div className="w-72 border-r bg-zinc-700 flex flex-col">
        <div className="flex-shrink-0 border-b">
          <div className="flex">
            <button
              className={`flex-1 p-3 text-sm font-semibold ${
                activeTab === "elements"
                  ? "bg-zinc-600 border-b-2 border-blue-500"
                  : "text-zinc-500"
              }`}
              onClick={() => setActiveTab("elements")}
            >
              Elements
            </button>
            <button
              className={`flex-1 p-3 text-sm font-semibold ${
                activeTab === "properties"
                  ? "bg-zinc-600 border-b-2 border-blue-500"
                  : "text-zinc-500"
              }`}
              onClick={() => setActiveTab("properties")}
            >
              Properties
            </button>
          </div>
        </div>
        <div className="flex-1 p-4 space-y-4 overflow-y-auto">
          {activeTab === "elements" && (
            <div>
              <h3 className="text-lg font-semibold mb-4">Elements</h3>
              <Button onClick={addText} className="w-full">
                Add Text
              </Button>
              <Button onClick={addImage} className="w-full mt-2">
                Add Image
              </Button>
              <Button onClick={addShape} className="w-full mt-2">
                Add Rectangle
              </Button>
            </div>
          )}
          {activeTab === "properties" && (
            <div>
              <h3 className="text-lg font-semibold mb-4">Properties</h3>
              {selectedShape ? (
                <div className="space-y-4">
                  {selectedShape.text !== undefined && (
                    <div>
                      <label className="text-sm font-medium">Font Size</label>
                      <input
                        type="number"
                        className="w-full p-2 border rounded mt-1"
                        value={selectedShape.fontSize || 20}
                        onChange={(e) =>
                          updateShape({ fontSize: parseInt(e.target.value) })
                        }
                      />
                    </div>
                  )}
                  {(selectedShape.text !== undefined ||
                    selectedShape.shapeType !== undefined) && (
                    <div>
                      <label className="text-sm font-medium">Fill Color</label>
                      <input
                        type="color"
                        className="w-full p-1 h-10 border rounded mt-1"
                        value={selectedShape.fill || "#000000"}
                        onChange={(e) => updateShape({ fill: e.target.value })}
                      />
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-sm text-zinc-400">No element selected</p>
              )}
            </div>
          )}
        </div>
      </div>
      <div ref={containerRef} className="flex-1 h-full bg-zinc-800">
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
            {texts.map((text, i) => (
              <TextNode
                key={i}
                shapeProps={text}
                isSelected={text.id === selectedId}
                onSelect={() => {
                  selectShape(text.id);
                }}
                onChange={(newAttrs) => {
                  const txts = texts.slice();
                  txts[i] = newAttrs;
                  setTexts(txts);
                }}
              />
            ))}
            {images.map((image, i) => (
              <URLImage
                key={i}
                shapeProps={image}
                isSelected={image.id === selectedId}
                onSelect={() => {
                  selectShape(image.id);
                }}
                onChange={(newAttrs) => {
                  const imgs = images.slice();
                  imgs[i] = newAttrs;
                  setImages(imgs);
                }}
              />
            ))}
            {shapes.map((shape, i) => (
              <ShapeNode
                key={i}
                shapeProps={shape}
                isSelected={shape.id === selectedId}
                onSelect={() => {
                  selectShape(shape.id);
                }}
                onChange={(newAttrs) => {
                  const shps = shapes.slice();
                  shps[i] = newAttrs;
                  setShapes(shps);
                }}
              />
            ))}
          </Layer>
        </Stage>
      </div>
    </div>
  );
}
