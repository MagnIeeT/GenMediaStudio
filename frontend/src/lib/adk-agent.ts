import type { AdkAgentRunSsePayload, AdkAgentSession } from "@/types/adk-agent";

const API_BASE_URL =
  "https://genmedia-agent-service-535227831889.us-central1.run.app";

export class AgentService {
  private appName = "genmedia-agent-app";
  private userId: string;

  constructor(userId: string) {
    this.userId = userId;
  }

  private async requestJson<T>(
    endpoint: string,
    options?: RequestInit
  ): Promise<T> {
    const response = await this.request(endpoint, options);
    return response.json();
  }

  private async request(
    endpoint: string,
    options?: RequestInit
  ): Promise<Response> {
    const url = `${API_BASE_URL}${endpoint}`;
    const response = await fetch(url, {
      ...options,
      headers: {
        accept: "application/json, text/plain, */*",
        "Content-Type": "application/json",
        ...options?.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`API call failed: ${response.statusText}`);
    }

    return response;
  }

  async addSessionToEvalSet(evalSetId: string, sessionId: string) {
    return this.requestJson(
      `/apps/${this.appName}/eval_sets/${evalSetId}/add_session`,
      {
        method: "POST",
        body: JSON.stringify({ session_id: sessionId }),
      }
    );
  }

  async createEvalSet(evalSetId: string) {
    return this.requestJson(`/apps/${this.appName}/eval_sets/${evalSetId}`, {
      method: "POST",
    });
  }

  async createSession(): Promise<AdkAgentSession> {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions`,
      {
        method: "POST",
      }
    );
  }

  async createSessionWithId(sessionId: string): Promise<AdkAgentSession> {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}`,
      {
        method: "POST",
      }
    );
  }

  async deleteArtifact(sessionId: string, artifactName: string): Promise<void> {
    await this.request(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}/artifacts/${artifactName}`,
      {
        method: "DELETE",
      }
    );
  }

  async deleteEval(evalSetId: string, evalCaseId: string): Promise<void> {
    await this.request(
      `/apps/${this.appName}/eval_sets/${evalSetId}/evals/${evalCaseId}`,
      {
        method: "DELETE",
      }
    );
  }

  async deleteSession(sessionId: string): Promise<void> {
    await this.request(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}`,
      {
        method: "DELETE",
      }
    );
  }

  async getEval(evalSetId: string, evalCaseId: string) {
    return this.requestJson(
      `/apps/${this.appName}/eval_sets/${evalSetId}/evals/${evalCaseId}`
    );
  }

  async getEvalResult(evalResultId: string) {
    return this.requestJson(
      `/apps/${this.appName}/eval_results/${evalResultId}`
    );
  }

  async getSession(sessionId: string): Promise<AdkAgentSession> {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}`
    );
  }

  async listArtifactNames(sessionId: string): Promise<string[]> {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}/artifacts`
    );
  }

  async listArtifactVersions(
    sessionId: string,
    artifactName: string
  ): Promise<string[]> {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}/artifacts/${artifactName}/versions`
    );
  }

  async listEvalResults() {
    return this.requestJson(`/apps/${this.appName}/eval_results`);
  }

  async listEvalSets() {
    return this.requestJson(`/apps/${this.appName}/eval_sets`);
  }

  async listEvalsInEvalSet(evalSetId: string) {
    return this.requestJson(
      `/apps/${this.appName}/eval_sets/${evalSetId}/evals`
    );
  }

  async listSessions(): Promise<AdkAgentSession[]> {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions`
    );
  }

  async loadArtifact(sessionId: string, artifactName: string) {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}/artifacts/${artifactName}`
    );
  }

  async loadArtifactVersion(
    sessionId: string,
    artifactName: string,
    versionId: string
  ) {
    return this.requestJson(
      `/apps/${this.appName}/users/${this.userId}/sessions/${sessionId}/artifacts/${artifactName}/versions/${versionId}`
    );
  }

  async runEval(evalSetId: string) {
    return this.requestJson(
      `/apps/${this.appName}/eval_sets/${evalSetId}/run_eval`,
      {
        method: "POST",
      }
    );
  }

  async runSse(body: AdkAgentRunSsePayload): Promise<Response> {
    return this.request("/run_sse", {
      body: JSON.stringify(body),
      headers: { accept: "text/event-stream" },
      method: "POST",
    });
  }

  async updateEval(evalSetId: string, evalCaseId: string, data: unknown) {
    return this.requestJson(
      `/apps/${this.appName}/eval_sets/${evalSetId}/evals/${evalCaseId}`,
      {
        method: "PUT",
        body: JSON.stringify(data),
      }
    );
  }
}
