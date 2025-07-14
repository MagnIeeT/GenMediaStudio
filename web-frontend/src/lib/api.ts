import { InteractRequest } from "@/types/api";
import { BrandKit } from "@/types/brand-kit";
import { GenerateImageDto, GenerateImageResponse } from "@/types/image-gen";
import { VtonDto, VtonResponse } from "@/types/vton";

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
      throw new Error(`HTTP error! status: ${response.status}`);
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
      throw new Error(`HTTP error! status: ${response.status}`);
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
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  protected async delete(endpoint: string): Promise<void> {
    const response = await fetch(`${this.getApiUrl()}/${endpoint}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      console.error(await response.text());
      throw new Error(`HTTP error! status: ${response.status}`);
    }
  }
}

class AgentService extends BaseApiService {
  interact(data: InteractRequest) {
    return this.post("interact", data);
  }
}

class BrandKitService extends BaseApiService {
  create(data: Omit<BrandKit, "id">): Promise<BrandKit> {
    return this.post<Omit<BrandKit, "id">, BrandKit>("brand-kits", data);
  }

  getById(id: string): Promise<BrandKit> {
    return this.get<BrandKit>(`brand-kits/${id}`);
  }

  list(): Promise<BrandKit[]> {
    return this.get<BrandKit[]>("brand-kits");
  }

  update(id: string, data: BrandKit): Promise<BrandKit> {
    return this.put<BrandKit, BrandKit>(`brand-kits/${id}`, data);
  }

  deleteById(id: string): Promise<void> {
    return this.delete(`brand-kits/${id}`);
  }
}

class ImageService extends BaseApiService {
  getImageUrl(filename: string) {
    return `${this.getApiUrl()}/images/${filename}`;
  }

  generate(data: GenerateImageDto) {
    return this.post<GenerateImageDto, GenerateImageResponse>(
      "generate-image",
      data
    );
  }
}

class VtonService extends BaseApiService {
  generate(data: VtonDto) {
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
