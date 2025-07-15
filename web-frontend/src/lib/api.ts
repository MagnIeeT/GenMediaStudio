import { InteractRequest } from "@/types/api";
import { BrandKit } from "@/types/brand-kit";
import { GenerateImageDto, GenerateImageResponse } from "@/types/image-gen";
import { VtonDto, VtonResponse } from "@/types/vton";

class BaseApiService {
  protected getApiUrl() {
    const baseUrl = process.env.API_URL;
    if (!baseUrl) {
      const message = "API_URL is not defined in the environment variables";
      console.error(message);
      throw new Error(message);
    }
    return baseUrl;
  }

  protected async get<U>(endpoint: string): Promise<U | null> {
    try {
      const response = await fetch(`${this.getApiUrl()}/${endpoint}`);
      if (!response.ok) {
        console.error(`GET /${endpoint} failed with status ${response.status}`);
        return null;
      }
      return response.json();
    } catch (error) {
      console.error(`GET /${endpoint} failed with error: ${error}`);
      return null;
    }
  }

  protected async post<T, U>(endpoint: string, data: T): Promise<U | null> {
    try {
      const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      });
      if (!response.ok) {
        console.error(`POST ${endpoint} failed with status ${response.status}`);
        return null;
      }
      return response.json();
    } catch (error) {
      console.error(`POST ${endpoint} failed with error: ${error}`);
      return null;
    }
  }

  protected async put<T, U>(endpoint: string, data: T): Promise<U | null> {
    try {
      const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      });
      if (!response.ok) {
        console.error(`PUT ${endpoint} failed with status ${response.status}`);
        return null;
      }
      return response.json();
    } catch (error) {
      console.error(`PUT ${endpoint} failed with error: ${error}`);
      return null;
    }
  }

  protected async delete(endpoint: string): Promise<boolean> {
    try {
      const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
        method: "DELETE",
      });
      if (!response.ok) {
        console.error(
          `DELETE ${endpoint} failed with status ${response.status}`
        );
        return false;
      }
      return true;
    } catch (error) {
      console.error(`DELETE ${endpoint} failed with error: ${error}`);
      return false;
    }
  }
}

class AgentService extends BaseApiService {
  async interact(data: InteractRequest) {
    return this.post("interact", data);
  }
}

class BrandKitService extends BaseApiService {
  async create(data: Omit<BrandKit, "id">): Promise<BrandKit | null> {
    return this.post<Omit<BrandKit, "id">, BrandKit>("brand-kits", data);
  }

  async getById(id: string): Promise<BrandKit | null> {
    return this.get<BrandKit>(`brand-kits/${id}`);
  }

  async list(): Promise<BrandKit[]> {
    const result = await this.get<BrandKit[]>("brand-kits");
    return result ?? [];
  }

  async update(id: string, data: BrandKit): Promise<BrandKit | null> {
    return this.put<BrandKit, BrandKit>(`brand-kits/${id}`, data);
  }

  async deleteById(id: string): Promise<boolean> {
    return this.delete(`brand-kits/${id}`);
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

class VtonService extends BaseApiService {
  async generate(data: VtonDto): Promise<VtonResponse | null> {
    return this.post<VtonDto, VtonResponse>("virtual-try-on", data);
  }
}

class ApiService {
  public agent: AgentService;
  public brandKits: BrandKitService;
  public images: ImageService;
  public vton: VtonService;

  constructor() {
    this.agent = new AgentService();
    this.brandKits = new BrandKitService();
    this.images = new ImageService();
    this.vton = new VtonService();
  }
}

export const api = new ApiService();

export default ApiService;
