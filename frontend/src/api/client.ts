import { GenerationParameters, GeneratedArtifact, RequirementsUploadPayload, ValidationReport, ExportResponse } from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
const LLM_TOKEN = import.meta.env.VITE_LLM_TOKEN;
const GITLAB_TOKEN = import.meta.env.VITE_GITLAB_TOKEN;
const ALLURE_TOKEN = import.meta.env.VITE_ALLURE_TOKEN;

const defaultHeaders = {
  ...(LLM_TOKEN ? { 'X-LLM-Token': LLM_TOKEN } : {}),
  ...(GITLAB_TOKEN ? { 'X-GitLab-Token': GITLAB_TOKEN } : {}),
  ...(ALLURE_TOKEN ? { 'X-Allure-Token': ALLURE_TOKEN } : {})
};

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || 'Request failed');
  }
  return response.json() as Promise<T>;
}

export async function uploadRequirements(payload: RequirementsUploadPayload): Promise<{ id: string }> {
  if (payload.file) {
    const formData = new FormData();
    formData.append('sourceType', payload.sourceType);
    formData.append('file', payload.file);
    if (payload.description) {
      formData.append('description', payload.description);
    }

    const response = await fetch(`${API_BASE_URL}/requirements`, {
      method: 'POST',
      headers: defaultHeaders,
      body: formData
    });
    return handleResponse(response);
  }

  const response = await fetch(`${API_BASE_URL}/requirements`, {
    method: 'POST',
    headers: {
      ...defaultHeaders,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      sourceType: payload.sourceType,
      description: payload.description
    })
  });
  return handleResponse(response);
}

export async function generateArtifacts(
  requirementsId: string,
  parameters: GenerationParameters
): Promise<GeneratedArtifact[]> {
  const response = await fetch(`${API_BASE_URL}/generation`, {
    method: 'POST',
    headers: {
      ...defaultHeaders,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ requirementsId, parameters })
  });
  return handleResponse(response);
}

export async function fetchArtifacts(): Promise<GeneratedArtifact[]> {
  const response = await fetch(`${API_BASE_URL}/artifacts`, {
    headers: defaultHeaders
  });
  return handleResponse(response);
}

export async function validateArtifact(artifactId: string): Promise<ValidationReport> {
  const response = await fetch(`${API_BASE_URL}/validation`, {
    method: 'POST',
    headers: {
      ...defaultHeaders,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ artifactId })
  });
  return handleResponse(response);
}

export async function exportArtifacts(
  target: 'gitlab' | 'allure',
  artifactIds: string[]
): Promise<ExportResponse> {
  const response = await fetch(`${API_BASE_URL}/export/${target}`, {
    method: 'POST',
    headers: {
      ...defaultHeaders,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ artifactIds })
  });
  return handleResponse(response);
}
