import type { Guide, SnapGuide } from "@/types/template";
import Konva from "konva";
import { useState } from "react";

export const useGuides = (size: { width: number; height: number }) => {
  const [guides, setGuides] = useState<Guide[]>([]);

  const getGuides = (node: Konva.Node): SnapGuide[] => {
    const stage = node.getStage();
    if (!stage) return [];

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

  return {
    guides,
    getGuides,
    snapToGuides,
    hideGuides,
  };
};
