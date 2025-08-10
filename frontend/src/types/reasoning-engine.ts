interface PackageSpec {
  pickleObjectGcsUri: string;
  dependencyFilesGcsUri: string;
  requirementsGcsUri: string;
  pythonVersion: string;
}

interface ClassMethod {
  api_mode: string;
  name: string;
  parameters: object;
  description: string | null;
}

interface DeploymentSpec {
  env: { name: string; value: string }[];
}

interface Spec {
  packageSpec: PackageSpec;
  classMethods: ClassMethod[];
  deploymentSpec: DeploymentSpec;
  agentFramework: string;
}

export interface ReasoningEngine {
  name: string;
  displayName: string;
  spec: Spec;
  createTime: string;
  updateTime: string;
}

export interface ListReasoningEnginesResponse {
  reasoningEngines: ReasoningEngine[];
}
