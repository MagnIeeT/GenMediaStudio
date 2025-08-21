import { type AdkAgentSession, AdkClient } from "@kentandrian/google-adk";
import type { UIMessage } from "ai";

import { getSessionId, setSessionId } from "@/actions/cookie";

const API_BASE_URL =
  "https://genmedia-agent-service-535227831889.us-central1.run.app";

export class AgentService {
  private appName = "genmedia-agent-app";
  private agent: AdkClient;

  constructor(userId: string) {
    this.agent = new AdkClient({
      appName: this.appName,
      baseUrl: API_BASE_URL,
      userId,
    });
  }

  private async getSessionId(createNew = false) {
    let sessionId = await getSessionId();
    if (sessionId) {
      const sessions = await this.agent.sessions.list();
      if (!sessions.find((s) => s.id === sessionId)) sessionId = "";
    }
    if (!sessionId && createNew) {
      const newSession = await this.agent.sessions.create();
      sessionId = newSession.id;
      await setSessionId(sessionId);
    }
    return sessionId;
  }

  async getSession(sessionId?: string): Promise<AdkAgentSession | undefined> {
    const sId = sessionId ?? (await this.getSessionId());
    if (!sId) return;

    const sessions = await this.agent.sessions.list();
    if (sessions.find((s) => s.id === sId)) {
      return this.agent.sessions.get(sId);
    } else return;
  }

  async runSse(messages: UIMessage[]): Promise<Response> {
    const sessionId = await this.getSessionId(true);
    return this.agent.runSse(sessionId!, messages);
  }
}
