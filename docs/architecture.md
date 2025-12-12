# Архитектура TestOps Copilot

## Диаграмма компонентов
```mermaid
flowchart LR
    subgraph Frontend
        FE[React/TypeScript SPA]
    end

    subgraph Backend
        API[FastAPI REST API]
        Parser[Парсер требований]
        LLM[LLM Orchestrator]
        CaseGen[Генератор тест-кейсов]
        AutoGen[Генератор автотестов]
        Optimizer[Оптимизатор/валидатор]
    end

    subgraph Integrations
        EvolutionAPI[Cloud.ru Evolution Foundation Model]
        ComputeAPI[Cloud.ru Evolution Compute API]
        GitLab[GitLab API]
        Allure[Allure TestOps API]
    end

    subgraph Storage
        DB[(PostgreSQL/SQLite)]
        Repo[(Git репозиторий)]
    end

    FE <--> API
    API --> Parser
    API --> LLM
    API --> CaseGen
    API --> AutoGen
    API --> Optimizer
    API --> DB
    API --> Repo

    LLM --> EvolutionAPI
    AutoGen --> ComputeAPI
    Repo --> GitLab
    CaseGen --> Allure
```

## API контракт между Frontend и FastAPI
Все ответы оформляются в формате JSON. Авторизация — Bearer token (GitLab PAT или внутренний токен скоупа `frontend`). Коды ошибок используют стандартные HTTP‑статусы.

### Схемы
- **RequirementUpload**: `{ "source": "ui" | "openapi", "title": "string", "content": "string (markdown|yaml)", "tags": ["string"], "projectId": "string" }`
- **GenerationOptions**: `{ "llmModel": "evolution-<version>", "locale": "ru|en", "strictMode": true|false, "targets": ["allure", "playwright", "pytest"], "optimize": true|false }`
- **TestCase**: `{ "id": "string", "title": "string", "suite": "string", "steps": [ {"action": "string", "expected": "string"} ], "labels": ["string"], "severity": "blocker|critical|major|normal|minor" }`
- **AutomationArtifact**: `{ "type": "allure|playwright|pytest", "path": "string", "code": "string" }`
- **ValidationIssue**: `{ "type": "aaa|decorator|label|coverage", "message": "string", "location": "string" }`

### Эндпоинты
- `POST /requirements`: загрузка UI‑текстов или OpenAPI. Тело — `RequirementUpload`. Ответ — `{ "requirementId": "uuid" }`.
- `GET /requirements/{id}`: получение сохранённого требования. Ответ — `RequirementUpload` + метаданные (`createdAt`, `status`).
- `POST /generate/test-cases`: генерирует ручные кейсы из требования. Тело — `{ "requirementId": "uuid", "options": GenerationOptions }`. Ответ — `{ "cases": [TestCase], "artifacts": [AutomationArtifact?] }`.
- `POST /generate/automation`: формирует автотесты из ранее сгенерированных кейсов. Тело — `{ "caseIds": ["uuid"], "framework": "playwright|pytest", "options": GenerationOptions }`. Ответ — `{ "artifacts": [AutomationArtifact] }`.
- `POST /optimize`: оптимизация существующего набора. Тело — `{ "projectId": "string", "caseIds": ["uuid"], "options": GenerationOptions }`. Ответ — `{ "recommendations": [ValidationIssue], "mergedCases": [TestCase] }`.
- `POST /validate`: проверка стандартов (AAA, метки, декораторы). Тело — `{ "caseIds": ["uuid"] }`. Ответ — `{ "issues": [ValidationIssue] }`.
- `POST /integrations/gitlab/commit`: публикация результатов в репозиторий. Тело — `{ "projectId": "string", "branch": "string", "artifacts": [AutomationArtifact], "message": "string" }`. Ответ — `{ "mergeRequestUrl": "string" }`.
- `POST /integrations/allure/upload`: экспорт кейсов/результатов. Тело — `{ "projectId": "string", "cases": [TestCase], "results": [AutomationArtifact?] }`. Ответ — `{ "status": "queued|done" }`.

## Форматы обмена данными
- **UI спецификации** — Markdown/Asciidoc с явными секциями: `# Контекст`, `## Actors`, `## User flow`, `## Acceptance Criteria`. Каждая секция парсится бэкендом в структурированное дерево шагов.
- **OpenAPI** — загрузка файла/строки OpenAPI 3.0 (JSON или YAML). Бэкенд валидирует, нормализует схемы и сохраняет `components/schemas` и `paths` для генерации API‑тестов.
- **Allure as Code** — Python‑модули с декларативными тест‑кейсам, оформленные декораторами `@allure.title`, `@allure.severity`, `@allure.label`, шаги через контекстные менеджеры `with allure.step()`. Возврат на фронт в `AutomationArtifact.code`.

## Требуемые секреты
- `EVOLUTION_API_KEY` — для Cloud.ru Evolution Foundation Model.
- `USER_PLANE_API_TOKEN` — bearer‑токен для Evolution Compute API.
- `GITLAB_PAT` — персональный токен GitLab для коммитов и MR.
- `ALLURE_TOKEN` — токен доступа к Allure TestOps API.
