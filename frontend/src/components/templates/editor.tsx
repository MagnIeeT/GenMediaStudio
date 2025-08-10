"use client";

import { createTemplate, updateTemplate } from "@/actions/template";
import { EditorHeader } from "@/components/templates/editor-header";
import { Canvas } from "@/components/templates/editor/canvas";
import { useElements } from "@/components/templates/editor/hooks/use-elements";
import { useGuides } from "@/components/templates/editor/hooks/use-guides";
import { ElementsPanel } from "@/components/templates/editor/panels/elements-panel";
import { PlaceholderPanel } from "@/components/templates/editor/panels/placeholder-panel";
import { PropertiesPanel } from "@/components/templates/editor/panels/properties-panel";
import {
  Sidebar,
  SidebarContent,
  SidebarHeader,
  SidebarInset,
  SidebarMenuButton,
  SidebarProvider,
} from "@/components/ui/sidebar";
import type { Template } from "@/types/template";
import { Edit2Icon } from "lucide-react";
import { useLayoutEffect, useRef, useState } from "react";

export default function Editor({
  id,
  template,
}: {
  id?: string;
  template?: Template;
}) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ width: 1, height: 1 });
  const [aspectRatio, setAspectRatio] = useState(template?.aspectRatio ?? 1);
  const [name, setName] = useState(template?.name ?? "Untitled template");

  const {
    elements,
    setElements,
    selectedId,
    selectShape,
    addText,
    addImage,
    addShape,
    addHeadline,
    addBody,
    addCTA,
    addImagePlaceholder,
    placeholderExists,
    selectedShape,
    updateShape,
    moveForward,
    moveBackward,
    moveToFront,
    moveToBack,
    deleteShape,
  } = useElements(template?.elements);

  const { guides, getGuides, snapToGuides, hideGuides } = useGuides(size);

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

  return (
    <SidebarProvider className="flex h-full items-start" id="editor-sidebar">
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
          <ElementsPanel
            onAddText={addText}
            onAddImage={addImage}
            onAddShape={addShape}
          />
          <PlaceholderPanel
            onAddHeadline={addHeadline}
            onAddBody={addBody}
            onAddCTA={addCTA}
            onAddImagePlaceholder={addImagePlaceholder}
            placeholderExists={placeholderExists}
          />
          <PropertiesPanel
            selectedShape={selectedShape}
            onUpdateShape={updateShape}
            onMoveForward={moveForward}
            onMoveBackward={moveBackward}
            onMoveToFront={moveToFront}
            onMoveToBack={moveToBack}
            onDeleteShape={deleteShape}
            canvasWidth={size.width}
            canvasHeight={size.height}
          />
        </SidebarContent>
      </Sidebar>
      <SidebarInset className="h-full">
        <EditorHeader
          aspectRatio={aspectRatio}
          setAspectRatio={setAspectRatio}
          name={name}
          onNameChange={setName}
          onSave={async () => {
            if (id && template) {
              await updateTemplate(id, { name, elements, aspectRatio });
            } else {
              await createTemplate({ name, elements, aspectRatio });
            }
          }}
          disabled={elements.length === 0}
          placeholderExists={placeholderExists}
        />
        <div className="h-full bg-zinc-800 flex flex-col">
          <div
            className="flex-1 flex items-center justify-center p-4"
            ref={containerRef}
          >
            <Canvas
              width={size.width}
              height={size.height}
              elements={elements}
              selectedId={selectedId}
              guides={guides}
              onMouseDown={(e) => {
                const clickedOnEmpty = e.target === e.target.getStage();
                if (clickedOnEmpty) {
                  selectShape(null);
                }
              }}
              onSelectShape={selectShape}
              onUpdateShape={setElements}
              getGuides={getGuides}
              snapToGuides={snapToGuides}
              hideGuides={hideGuides}
            />
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  );
}
