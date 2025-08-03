"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
} from "@/components/ui/sidebar";
import { ShapeProps } from "@/types/template";
import {
  ArrowDownToLine,
  ArrowUpToLine,
  ChevronDown,
  ChevronUp,
  Trash2,
} from "lucide-react";

export const PropertiesPanel = ({
  selectedShape,
  onUpdateShape,
  onMoveForward,
  onMoveBackward,
  onMoveToFront,
  onMoveToBack,
  onDeleteShape,
  canvasWidth,
  canvasHeight,
}: {
  selectedShape: ShapeProps | null;
  onUpdateShape: (props: Partial<ShapeProps>) => void;
  onMoveForward: () => void;
  onMoveBackward: () => void;
  onMoveToFront: () => void;
  onMoveToBack: () => void;
  onDeleteShape: () => void;
  canvasWidth: number;
  canvasHeight: number;
}) => {
  return (
    <SidebarGroup>
      <SidebarGroupLabel>Properties</SidebarGroupLabel>
      <SidebarMenu className="p-2">
        {selectedShape ? (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-2">
              <div>
                <Label>X</Label>
                <Input
                  type="number"
                  value={Math.round(
                    (selectedShape.position?.x || 0) * canvasWidth
                  )}
                  onChange={(e) =>
                    onUpdateShape({
                      position: {
                        ...selectedShape.position,
                        x: parseInt(e.target.value) / canvasWidth,
                      },
                    })
                  }
                />
              </div>
              <div>
                <Label>Y</Label>
                <Input
                  type="number"
                  value={Math.round(
                    (selectedShape.position?.y || 0) * canvasHeight
                  )}
                  onChange={(e) =>
                    onUpdateShape({
                      position: {
                        ...selectedShape.position,
                        y: parseInt(e.target.value) / canvasHeight,
                      },
                    })
                  }
                />
              </div>
              <div>
                <Label>Width</Label>
                <Input
                  type="number"
                  value={Math.round(
                    (selectedShape.size?.width || 0) * canvasWidth
                  )}
                  onChange={(e) =>
                    onUpdateShape({
                      size: {
                        ...selectedShape.size,
                        width: parseInt(e.target.value) / canvasWidth,
                      },
                    })
                  }
                />
              </div>
              <div>
                <Label>Height</Label>
                <Input
                  type="number"
                  value={Math.round(
                    (selectedShape.size?.height || 0) * canvasHeight
                  )}
                  onChange={(e) =>
                    onUpdateShape({
                      size: {
                        ...selectedShape.size,
                        height: parseInt(e.target.value) / canvasHeight,
                      },
                    })
                  }
                />
              </div>
            </div>
            <div>
              <Label>Layer</Label>
              <div className="flex items-center gap-2 mt-1">
                <Button size="icon" variant="outline" onClick={onMoveToBack}>
                  <ArrowDownToLine />
                </Button>
                <Button size="icon" variant="outline" onClick={onMoveBackward}>
                  <ChevronDown />
                </Button>
                <Button size="icon" variant="outline" onClick={onMoveForward}>
                  <ChevronUp />
                </Button>
                <Button size="icon" variant="outline" onClick={onMoveToFront}>
                  <ArrowUpToLine />
                </Button>
              </div>
            </div>
            {selectedShape.text !== undefined && (
              <div>
                <Label>Font Size</Label>
                <Input
                  type="number"
                  value={Math.round(
                    (selectedShape.fontSize || 0) * canvasHeight
                  )}
                  onChange={(e) =>
                    onUpdateShape({
                      fontSize: parseInt(e.target.value) / canvasHeight,
                    })
                  }
                />
              </div>
            )}
            {selectedShape.text !== undefined && (
              <div>
                <Label>Padding</Label>
                <Input
                  type="number"
                  value={Math.round(
                    (selectedShape.padding || 0) * canvasHeight
                  )}
                  onChange={(e) =>
                    onUpdateShape({
                      padding: parseInt(e.target.value) / canvasHeight,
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
                  onChange={(e) => onUpdateShape({ fill: e.target.value })}
                />
              </div>
            )}
            <div>
              <Label>Opacity</Label>
              <Input
                type="number"
                min="0"
                max="1"
                step="0.1"
                value={selectedShape.opacity || 1}
                onChange={(e) =>
                  onUpdateShape({ opacity: parseFloat(e.target.value) })
                }
              />
            </div>
            <div>
              <Label>Stroke Color</Label>
              <Input
                type="color"
                className="w-full p-1 h-10 border rounded mt-1"
                value={selectedShape.stroke || "#000000"}
                onChange={(e) => onUpdateShape({ stroke: e.target.value })}
              />
            </div>
            <div>
              <Label>Stroke Width</Label>
              <Input
                type="number"
                value={selectedShape.strokeWidth || 0}
                onChange={(e) =>
                  onUpdateShape({ strokeWidth: parseInt(e.target.value) })
                }
              />
            </div>
            <div>
              <Label>Shadow Color</Label>
              <Input
                type="color"
                className="w-full p-1 h-10 border rounded mt-1"
                value={selectedShape.shadowColor || "#000000"}
                onChange={(e) => onUpdateShape({ shadowColor: e.target.value })}
              />
            </div>
            <div>
              <Label>Shadow Blur</Label>
              <Input
                type="number"
                value={selectedShape.shadowBlur || 0}
                onChange={(e) =>
                  onUpdateShape({ shadowBlur: parseInt(e.target.value) })
                }
              />
            </div>
            <Button
              variant="destructive"
              size="sm"
              onClick={onDeleteShape}
              className="w-full"
            >
              <Trash2 className="w-4 h-4 -mt-0.5" />
              Delete
            </Button>
          </div>
        ) : (
          <p className="text-sm text-gray-500">No element selected</p>
        )}
      </SidebarMenu>
    </SidebarGroup>
  );
};
