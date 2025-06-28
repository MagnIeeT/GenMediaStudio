import { InteractRequest } from "@/types/api";
import { GenerateImageDto, GenerateImageResponse } from "@/types/image-gen";

class BaseApiService {
  protected getApiUrl() {
    const baseUrl = process.env.NEXT_PUBLIC_API_URL;
    if (!baseUrl) {
      throw new Error(
        "NEXT_PUBLIC_API_URL is not defined in the environment variables"
      );
    }
    return baseUrl;
  }

  protected async get(endpoint: string) {
    const response = await fetch(`${this.getApiUrl()}/${endpoint}`);
    if (!response.ok) {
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
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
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

class AgentService extends BaseApiService {
  interact(data: InteractRequest) {
    return this.post("interact", data);
  }
}

class ApiService {
  public images: ImageService;
  public agent: AgentService;

  constructor() {
    this.images = new ImageService();
    this.agent = new AgentService();
  }
}

export const api = new ApiService();

export default ApiService;
