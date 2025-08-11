import { getSessionId, setSessionId } from "@/actions/cookie";
import type { AdkAgentRunSsePayload, AdkAgentSession } from "@/types/adk-agent";
import type { UIMessage } from "ai";

const API_BASE_URL =
  "https://genmedia-agent-service-535227831889.us-central1.run.app";

export class AgentService {
  private appName = "genmedia-agent-app";
  private userId: string;

  constructor(userId: string) {
    this.userId = userId;
  }

  private async getSessionId(createNew = false) {
    let sessionId = await getSessionId();
    if (sessionId) {
      const sessions = await this.listSessions();
      if (!sessions.find((s) => s.id === sessionId)) sessionId = "";
    }
    if (!sessionId && createNew) {
      const newSession = await this.createSession();
      sessionId = newSession.id;
      await setSessionId(sessionId);
    }
    return sessionId;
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

  private transformMessagesToAdkNewMessage(
    messages: UIMessage[]
  ): AdkAgentRunSsePayload["newMessage"] {
    const lastMessage = messages[messages.length - 1];

    const parts = lastMessage.parts.map((part) => {
      switch (part.type) {
        case "text":
          return { text: part.text };
        case "file":
          const [_, base64Data] = part.url.split(",");
          return {
            inlineData: {
              data: base64Data,
              displayName: part.filename ?? "file",
              mimeType: part.mediaType,
            },
          };
        default:
          return {};
      }
    });

    return {
      parts,
      role: lastMessage.role,
    };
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

  async getSession(sessionId?: string): Promise<AdkAgentSession | undefined> {
    const sId = sessionId ?? (await this.getSessionId());
    if (!sId) return;

    const sessions = await this.listSessions();
    if (sessions.find((s) => s.id === sId)) {
      return this.requestJson(
        `/apps/${this.appName}/users/${this.userId}/sessions/${sId}`
      );
    } else return;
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

  async runSse(messages: UIMessage[]): Promise<Response> {
    const sessionId = await this.getSessionId(true);

    const newMessage = this.transformMessagesToAdkNewMessage(messages);
    const body: AdkAgentRunSsePayload = {
      appName: this.appName,
      userId: this.userId,
      sessionId: sessionId!,
      newMessage,
      streaming: true,
    };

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
