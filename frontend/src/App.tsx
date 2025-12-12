import { useEffect, useMemo, useState } from 'react';
import {
  exportArtifacts,
  fetchArtifacts,
  generateArtifacts,
  uploadRequirements,
  validateArtifact
} from './api/client';
import { GeneratedArtifact, GenerationParameters } from './types/api';

const DEFAULT_MODEL = 'cloudru-evolution';
const DEFAULT_TEMPERATURE = 0.2;

function Badge({ label }: { label: string }) {
  return <span className="badge">{label}</span>;
}

function Section({ title, description, children }: { title: string; description?: string; children: React.ReactNode }) {
  return (
    <section className="section">
      <h2>
        {title}
        {description ? <Badge label="workflow" /> : null}
      </h2>
      {description ? <p className="description">{description}</p> : null}
      {children}
    </section>
  );
}

export default function App() {
  const [requirementsId, setRequirementsId] = useState<string | null>(null);
  const [requirementsSource, setRequirementsSource] = useState<'ui' | 'openapi'>('ui');
  const [requirementsText, setRequirementsText] = useState('');
  const [requirementsFile, setRequirementsFile] = useState<File | null>(null);
  const [parameters, setParameters] = useState<GenerationParameters>({
    model: DEFAULT_MODEL,
    temperature: DEFAULT_TEMPERATURE,
    includeValidation: true
  });
  const [generated, setGenerated] = useState<GeneratedArtifact[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [infoMessage, setInfoMessage] = useState<string | null>(null);

  const tokensProvided = useMemo(() => {
    const llm = Boolean(import.meta.env.VITE_LLM_TOKEN);
    const gitlab = Boolean(import.meta.env.VITE_GITLAB_TOKEN);
    const allure = Boolean(import.meta.env.VITE_ALLURE_TOKEN);
    return { llm, gitlab, allure };
  }, []);

  useEffect(() => {
    fetchArtifacts()
      .then((artifacts) => setGenerated(artifacts))
      .catch(() => {
        // best-effort load; keep UI usable when backend is offline
      });
  }, []);

  const toggleSelection = (id: string) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]));
  };

  const handleUpload = async () => {
    setIsLoading(true);
    setError(null);
    setInfoMessage(null);
    try {
      const result = await uploadRequirements({
        sourceType: requirementsSource,
        description: requirementsText || undefined,
        file: requirementsFile || undefined
      });
      setRequirementsId(result.id);
      setInfoMessage('Исходные требования загружены. Теперь можно запустить генерацию.');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleGenerate = async () => {
    if (!requirementsId) {
      setError('Сначала загрузите UI-описание или файл OpenAPI.');
      return;
    }
    setIsLoading(true);
    setError(null);
    setInfoMessage(null);
    try {
      const artifacts = await generateArtifacts(requirementsId, parameters);
      setGenerated(artifacts);
      setSelectedIds(artifacts.map((item) => item.id));
      setInfoMessage('Генерация завершена. Можно валидировать или экспортировать артефакты.');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleValidate = async (artifactId: string) => {
    setIsLoading(true);
    setError(null);
    setInfoMessage(null);
    try {
      const report = await validateArtifact(artifactId);
      setGenerated((current) =>
        current.map((item) =>
          item.id === artifactId
            ? { ...item, status: report.isValid ? 'validated' : 'new', summary: report.issues.join('\n') || item.summary }
            : item
        )
      );
      setInfoMessage(report.isValid ? 'Артефакт успешно провалидирован.' : 'Найдены замечания. Проверьте описание артефакта.');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleExport = async (target: 'gitlab' | 'allure') => {
    if (!selectedIds.length) {
      setError('Выберите хотя бы один артефакт для экспорта.');
      return;
    }
    setIsLoading(true);
    setError(null);
    setInfoMessage(null);
    try {
      const response = await exportArtifacts(target, selectedIds);
      setInfoMessage(response.message + (response.url ? ` → ${response.url}` : ''));
      setGenerated((current) => current.map((item) => ({ ...item, status: target === 'gitlab' ? 'exported' : item.status })));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main>
      <header style={{ marginBottom: 16 }}>
        <h1>TestOps Copilot · Генерация тестов</h1>
        <p style={{ color: '#475569', margin: 0 }}>
          Загружайте UI-описания или OpenAPI, выбирайте модель и экспортируйте кейсы в GitLab и Allure.
        </p>
      </header>

      {!tokensProvided.llm || !tokensProvided.gitlab || !tokensProvided.allure ? (
        <div className="alert" style={{ marginBottom: 16 }}>
          <strong>Токены из .env не найдены.</strong> Проверьте VITE_LLM_TOKEN, VITE_GITLAB_TOKEN и VITE_ALLURE_TOKEN перед
          запуском фронтенда.
        </div>
      ) : null}

      {error ? <div className="alert">{error}</div> : null}
      {infoMessage ? <div className="section" style={{ border: '1px solid #cbd5e1' }}>{infoMessage}</div> : null}

      <Section title="Загрузка требований" description="UI-описание или файл OpenAPI для парсинга">
        <div className="grid two">
          <div>
            <label className="label" htmlFor="sourceType">
              Тип источника
            </label>
            <select
              id="sourceType"
              value={requirementsSource}
              onChange={(event) => setRequirementsSource(event.target.value as 'ui' | 'openapi')}
            >
              <option value="ui">UI-описание</option>
              <option value="openapi">OpenAPI</option>
            </select>
          </div>
          <div>
            <label className="label" htmlFor="fileInput">
              Файл (по желанию)
            </label>
            <input
              id="fileInput"
              type="file"
              accept={requirementsSource === 'openapi' ? '.yaml,.yml,.json' : undefined}
              onChange={(event) => setRequirementsFile(event.target.files?.[0] ?? null)}
            />
          </div>
        </div>
        <div style={{ marginTop: 12 }}>
          <label className="label" htmlFor="description">
            Текстовое описание требований
          </label>
          <textarea
            id="description"
            placeholder="Вставьте UI-описание или выдержку из OpenAPI"
            value={requirementsText}
            onChange={(event) => setRequirementsText(event.target.value)}
          />
        </div>
        <div style={{ marginTop: 12 }}>
          <button onClick={handleUpload} disabled={isLoading}>
            {isLoading ? 'Загрузка...' : 'Загрузить требования'}
          </button>
          {requirementsId ? <span style={{ marginLeft: 10 }}>ID требований: {requirementsId}</span> : null}
        </div>
      </Section>

      <Section title="Параметры генерации" description="Выбор LLM и опций выпуска тестов">
        <div className="grid two">
          <div>
            <label className="label" htmlFor="model">
              Модель
            </label>
            <input
              id="model"
              value={parameters.model}
              onChange={(event) => setParameters((prev) => ({ ...prev, model: event.target.value }))}
            />
          </div>
          <div>
            <label className="label" htmlFor="temperature">
              Температура
            </label>
            <input
              id="temperature"
              type="number"
              min={0}
              max={1}
              step={0.1}
              value={parameters.temperature}
              onChange={(event) => setParameters((prev) => ({ ...prev, temperature: Number(event.target.value) }))}
            />
          </div>
        </div>
        <label style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 12 }}>
          <input
            type="checkbox"
            checked={parameters.includeValidation}
            onChange={(event) => setParameters((prev) => ({ ...prev, includeValidation: event.target.checked }))}
          />
          Добавить шаг валидации артефактов
        </label>
        <div style={{ marginTop: 12 }}>
          <button onClick={handleGenerate} disabled={isLoading}>
            {isLoading ? 'Генерация...' : 'Сгенерировать кейсы/автотесты'}
          </button>
        </div>
      </Section>

      <Section title="Сгенерированные артефакты" description="Просмотр, валидация и экспорт">
        {generated.length === 0 ? (
          <p>Здесь появятся тест-кейсы и автотесты после генерации.</p>
        ) : (
          <div className="card-list">
            {generated.map((artifact) => (
              <div key={artifact.id} className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(artifact.id)}
                        onChange={() => toggleSelection(artifact.id)}
                        aria-label={`Выбрать артефакт ${artifact.title}`}
                      />
                      <strong>{artifact.title}</strong>
                      <Badge label={artifact.type === 'case' ? 'Test case' : 'Autotest'} />
                    </div>
                    <div style={{ marginTop: 4 }} className="status">
                      {artifact.status === 'validated' ? 'Провалидировано' : artifact.status === 'exported' ? 'Выгружено' : 'Черновик'}
                    </div>
                  </div>
                  {artifact.score !== undefined ? <Badge label={`score ${artifact.score}`} /> : null}
                </div>
                <p style={{ whiteSpace: 'pre-wrap', marginBottom: 8 }}>{artifact.summary}</p>
                <div className="inline-actions">
                  <button className="secondary" onClick={() => handleValidate(artifact.id)} disabled={isLoading}>
                    Проверить стандарты
                  </button>
                  <button className="ghost" onClick={() => toggleSelection(artifact.id)}>
                    {selectedIds.includes(artifact.id) ? 'Убрать из экспорта' : 'Добавить в экспорт'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
        <div style={{ marginTop: 12, display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <button onClick={() => handleExport('gitlab')} disabled={isLoading}>
            Экспорт в GitLab
          </button>
          <button className="secondary" onClick={() => handleExport('allure')} disabled={isLoading}>
            Экспорт в Allure
          </button>
        </div>
      </Section>
    </main>
  );
}
