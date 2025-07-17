import { listModelsAction } from "@/actions/model";
import { TitleBar } from "@/components/title-bar";
import { EntityImage } from "@/components/ui/entity-image";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import models from "@/data/prebuilt_input_models_vton.json";
import { Plus, VenetianMask } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Models",
};

export default async function Page() {
  const modelsResponse = await listModelsAction();
  const hasModels = modelsResponse && modelsResponse.models.length > 0;

  return (
    <>
      <TitleBar
        title="Virtual Try-on Models"
        description="The models for your virtual try-on images."
      />
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Made by You</h2>
        </div>
        {hasModels ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {modelsResponse.models.map((model) => (
              <Link key={model.id} href={`/assets/models/${model.id}`}>
                <div className="aspect-square relative overflow-hidden rounded-lg">
                  <EntityImage
                    src={model.image.signed_url}
                    alt={model.name}
                    draggable={false}
                    fill
                    className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                  />
                </div>
              </Link>
            ))}
          </div>
        ) : (
          <div className="flex items-center justify-center h-full">
            <NonIdealState
              icon={
                <VenetianMask className="w-16 h-16 text-muted-foreground" />
              }
              title="No Models Yet"
              description="You don't have any models yet. Get started by adding one."
              action={{
                label: "Add Model",
                href: "/assets/models/new",
              }}
            />
          </div>
        )}
      </div>
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Samples</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {models.models.map((model) => (
            <Link key={model.id} href={`/assets/models/${model.id}`}>
              <div className="aspect-square relative overflow-hidden rounded-lg">
                <EntityImage
                  src={model.image.signed_url}
                  alt={model.name}
                  draggable={false}
                  fill
                  className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                />
              </div>
            </Link>
          ))}
        </div>
      </div>
      <Fab href="/assets/models/new" tooltip="New Model">
        <Plus />
      </Fab>
    </>
  );
}
