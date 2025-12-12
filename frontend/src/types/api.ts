export interface RequirementsUploadPayload {
  sourceType: 'ui' | 'openapi';
  description?: string;
  file?: File;
}

export interface GenerationParameters {
  model: string;
  temperature: number;
  includeValidation: boolean;
}

export interface GeneratedArtifact {
  id: string;
  type: 'case' | 'autotest';
  title: string;
  summary: string;
  status: 'new' | 'validated' | 'exported';
  score?: number;
}

export interface ValidationReport {
  id: string;
  issues: string[];
  isValid: boolean;
}

export interface ExportResponse {
  target: 'gitlab' | 'allure';
  url?: string;
  message: string;
}
