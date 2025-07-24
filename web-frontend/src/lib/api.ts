import { InteractRequest } from "@/types/api";
import { BrandKit } from "@/types/brand-kit";
import { GenerateImageDto, GenerateImageResponse } from "@/types/image-gen";
import {
  GetSavedModelsResponse,
  SaveModelRequest,
  SavedModel,
} from "@/types/model";
import {
  GenerateProductContextualizationImageRequest,
  GenerateProductContextualizationImageResponse,
  GetProductContextualizationsResponse,
  ProductContextualization,
  SaveProductContextualizationRequest,
  SavedProductContextualization,
} from "@/types/product-contextualization";
import {
  GenerateProductPhotoshootImageRequest,
  GenerateProductPhotoshootImageResponse,
  GetSavedProductPhotoshootResultsResponse,
  SaveProductPhotoshootResultRequest,
  SaveProductPhotoshootResultResponse,
  SavedProductPhotoshootResult,
  SuggestProductPhotoshootPromptRequest,
  SuggestProductPhotoshootPromptResponse,
} from "@/types/product-photoshoot";
import {
  GenerateProductVideoRequest,
  GenerateProductVideoResponse,
  ListProductVideosResponse,
  VideoJob,
} from "@/types/product-video";
import {
  AdVideoGenerationRequest,
  AdVideoGenerationResponse,
  AdVideoStatusResponse,
  FinalizeAdVideoRequest,
  FinalizeAdVideoResponse,
  SceneGenerationRequest,
  SceneGenerationResponse,
} from "@/types/video-ads";
import {
  GenerateVtonRequest,
  GenerateVtonResponse,
  SaveVtonRequest,
  Vton,
} from "@/types/vton";

class BaseApiService {
  protected getApiUrl() {
    const baseUrl = process.env.API_URL;
    if (!baseUrl) {
      throw new Error("API_URL is not defined in the environment variables");
    }
    return baseUrl;
  }

  protected async get<U>(endpoint: string): Promise<U> {
    const response = await fetch(`${this.getApiUrl()}/${endpoint}`);
    if (!response.ok) {
      console.error(await response.text());
      throw new Error(
        `[ApiService] GET /${endpoint} failed with status: ${response.status}`
      );
    }
    return response.json();
  }

  protected async post<T, U>(endpoint: string, data: T): Promise<U> {
    const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) {
      console.error(await response.text());
      throw new Error(
        `[ApiService] POST /${endpoint} failed with status: ${response.status}`
      );
    }
    return response.json();
  }

  protected async put<T, U>(endpoint: string, data: T): Promise<U> {
    const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) {
      console.error(await response.text());
      throw new Error(
        `[ApiService] PUT /${endpoint} failed with status: ${response.status}`
      );
    }
    return response.json();
  }

  protected async delete(endpoint: string): Promise<void> {
    const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      console.error(await response.text());
      throw new Error(
        `[ApiService] DELETE /${endpoint} failed with status: ${response.status}`
      );
    }
  }
}

class AgentService extends BaseApiService {
  async interact(data: InteractRequest) {
    return this.post("interact", data);
  }
}

class BrandKitService extends BaseApiService {
  async create(
    teamId: string,
    data: Omit<BrandKit, "id">
  ): Promise<BrandKit | null> {
    return this.post<Omit<BrandKit, "id">, BrandKit>(
      `brand-kits/team/${teamId}`,
      data
    );
  }

  async getById(teamId: string, brandKitId: string): Promise<BrandKit | null> {
    return this.get<BrandKit>(`brand-kits/${brandKitId}/team/${teamId}`);
  }

  async list(
    teamId: string,
    page: number = 1,
    pageSize: number = 10
  ): Promise<BrandKit[]> {
    try {
      const result = await this.get<BrandKit[]>(
        `brand-kits/team/${teamId}?page=${page}&page_size=${pageSize}`
      );
      return result ?? [];
    } catch (error) {
      console.error(error);
      return [];
    }
  }

  async update(
    teamId: string,
    brandKitId: string,
    data: BrandKit
  ): Promise<{ success: boolean; payload: { id: string } } | null> {
    return this.put<BrandKit, { success: boolean; payload: { id: string } }>(
      `brand-kits/${brandKitId}/team/${teamId}`,
      data
    );
  }

  async deleteById(teamId: string, brandKitId: string) {
    return this.delete(`brand-kits/${brandKitId}/team/${teamId}`);
  }

  async extractFromUrl(url: string): Promise<BrandKit | null> {
    return this.post<{ url: string }, BrandKit>("brand-kits/extract-from-url", {
      url,
    });
  }
}

class ImageService extends BaseApiService {
  getImageUrl(filename: string) {
    return `${this.getApiUrl()}/images/${filename}`;
  }

  async generate(
    data: GenerateImageDto
  ): Promise<GenerateImageResponse | null> {
    return this.post<GenerateImageDto, GenerateImageResponse>(
      "generate-image",
      data
    );
  }
}

class ProductContextualizationService extends BaseApiService {
  async generateImage(
    data: GenerateProductContextualizationImageRequest
  ): Promise<GenerateProductContextualizationImageResponse | null> {
    return this.post<
      GenerateProductContextualizationImageRequest,
      GenerateProductContextualizationImageResponse
    >("product-recontext", data);
  }

  async saveResult(
    teamId: string,
    data: SaveProductContextualizationRequest
  ): Promise<SavedProductContextualization | null> {
    return this.post<
      SaveProductContextualizationRequest,
      SavedProductContextualization
    >(`product-recontext/save/team/${teamId}`, data);
  }

  async list(
    teamId: string
  ): Promise<GetProductContextualizationsResponse | null> {
    return this.get<GetProductContextualizationsResponse>(
      `product-recontext/team/${teamId}`
    );
  }

  async getById(
    teamId: string,
    ctxId: string
  ): Promise<ProductContextualization | null> {
    const products = await this.get<GetProductContextualizationsResponse>(
      `product-recontext/team/${teamId}`
    );
    return (
      products.product_contextualizations.find((p) => p.id === ctxId) ?? null
    );
  }
}

class ProductPhotoshootService extends BaseApiService {
  async generateImage(
    data: GenerateProductPhotoshootImageRequest
  ): Promise<GenerateProductPhotoshootImageResponse | null> {
    return this.post<
      GenerateProductPhotoshootImageRequest,
      GenerateProductPhotoshootImageResponse
    >("product-photoshoot/generate-image", data);
  }

  async suggestPrompt(
    data: SuggestProductPhotoshootPromptRequest
  ): Promise<SuggestProductPhotoshootPromptResponse | null> {
    return this.post<
      SuggestProductPhotoshootPromptRequest,
      SuggestProductPhotoshootPromptResponse
    >("product-photoshoot/suggest-prompt", data);
  }

  async save(
    teamId: string,
    data: SaveProductPhotoshootResultRequest
  ): Promise<SaveProductPhotoshootResultResponse | null> {
    return this.post<
      SaveProductPhotoshootResultRequest,
      SaveProductPhotoshootResultResponse
    >(`product-photoshoot/save/team/${teamId}`, data);
  }

  async list(
    teamId: string
  ): Promise<GetSavedProductPhotoshootResultsResponse | null> {
    return this.get<GetSavedProductPhotoshootResultsResponse>(
      `product-photoshoot/team/${teamId}`
    );
  }

  async getById(
    teamId: string,
    photoshootId: string
  ): Promise<SavedProductPhotoshootResult | null> {
    const products = await this.get<GetSavedProductPhotoshootResultsResponse>(
      `product-photoshoot/team/${teamId}`
    );
    return (
      products.product_photoshoots.find((p) => p.id === photoshootId) ?? null
    );
  }
}

class ProductVideoService extends BaseApiService {
  async generateVideo(
    teamId: string,
    data: GenerateProductVideoRequest
  ): Promise<GenerateProductVideoResponse | null> {
    return this.post<GenerateProductVideoRequest, GenerateProductVideoResponse>(
      `video-generation/team/${teamId}`,
      data
    );
  }

  async list(
    teamId: string,
    pageSize: number = 10,
    pageToken?: string
  ): Promise<ListProductVideosResponse | null> {
    let url = `video-generation/team/${teamId}?page_size=${pageSize}`;
    if (pageToken) {
      url += `&page_token=${pageToken}`;
    }
    return this.get<ListProductVideosResponse>(url);
  }

  async getById(teamId: string, jobId: string): Promise<VideoJob | null> {
    return this.get<VideoJob>(`video-generation/${jobId}/team/${teamId}`);
  }
}

class VtonService extends BaseApiService {
  async generate(
    data: GenerateVtonRequest
  ): Promise<GenerateVtonResponse | null> {
    return this.post<GenerateVtonRequest, GenerateVtonResponse>(
      "virtual-try-on",
      data
    );
  }

  async save(
    teamId: string,
    data: SaveVtonRequest
  ): Promise<{ success: boolean; payload: { id: string } } | null> {
    return this.post<
      SaveVtonRequest,
      { success: boolean; payload: { id: string } }
    >(`virtual-try-on/save/team/${teamId}`, data);
  }

  async list(teamId: string): Promise<{ vtons: Vton[] } | null> {
    return this.get<{ vtons: Vton[] }>(`virtual-try-on/team/${teamId}`);
  }

  async getById(teamId: string, vtonId: string): Promise<Vton | null> {
    return this.get<Vton>(`virtual-try-on/${vtonId}/team/${teamId}`);
  }
}

class ModelService extends BaseApiService {
  async save(
    teamId: string,
    data: SaveModelRequest
  ): Promise<SavedModel | null> {
    return this.post<SaveModelRequest, SavedModel>(
      `models/save/team/${teamId}`,
      data
    );
  }

  async list(teamId: string): Promise<GetSavedModelsResponse | null> {
    return this.get<GetSavedModelsResponse>(`models/team/${teamId}`);
  }

  async getById(teamId: string, modelId: string): Promise<SavedModel | null> {
    const models = await this.get<GetSavedModelsResponse>(
      `models/team/${teamId}`
    );
    return models.models.find((m) => m.id === modelId) ?? null;
  }
}

class VideoAdsService extends BaseApiService {
  async generate(
    data: SceneGenerationRequest
  ): Promise<SceneGenerationResponse | null> {
    return this.post<SceneGenerationRequest, SceneGenerationResponse>(
      "scene-generation",
      data
    );
  }

  async generateVideo(
    teamId: string,
    data: AdVideoGenerationRequest
  ): Promise<AdVideoGenerationResponse | null> {
    return this.post<AdVideoGenerationRequest, AdVideoGenerationResponse>(
      `ad-video-generation/team/${teamId}`,
      data
    );
  }

  async getStatus(
    teamId: string,
    adId: string
  ): Promise<AdVideoStatusResponse[]> {
    return this.get<AdVideoStatusResponse[]>(
      `ad-video-generation/status/team/${teamId}/ad/${adId}`
    );
  }

  async finalize(
    teamId: string,
    data: FinalizeAdVideoRequest
  ): Promise<FinalizeAdVideoResponse> {
    return this.post<FinalizeAdVideoRequest, FinalizeAdVideoResponse>(
      `media-merge/stitch/team/${teamId}`,
      data
    );
  }

  async getFinalVideo(
    teamId: string,
    jobId: string
  ): Promise<FinalizeAdVideoResponse> {
    return this.get<FinalizeAdVideoResponse>(
      `media-merge/stitch/${jobId}/team/${teamId}`
    );
  }
}

class ApiService {
  public agent: AgentService;
  public brandKits: BrandKitService;
  public images: ImageService;
  public models: ModelService;
  public productPhotoshoot: ProductPhotoshootService;
  public productContextualization: ProductContextualizationService;
  public productVideo: ProductVideoService;
  public videoAds: VideoAdsService;
  public vton: VtonService;

  constructor() {
    this.agent = new AgentService();
    this.brandKits = new BrandKitService();
    this.images = new ImageService();
    this.models = new ModelService();
    this.productContextualization = new ProductContextualizationService();
    this.productPhotoshoot = new ProductPhotoshootService();
    this.productVideo = new ProductVideoService();
    this.videoAds = new VideoAdsService();
    this.vton = new VtonService();
  }
}

export const api = new ApiService();

export default ApiService;
