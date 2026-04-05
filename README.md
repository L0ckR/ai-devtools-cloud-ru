# TestOps Copilot

TestOps Copilot — агентная система на базе Cloud.ru Evolution Foundation Model для генерации и оптимизации тестов. Фокус задачи:

- автоматическая генерация ручных кейсов в формате **Allure TestOps as Code (Python)**;
- выпуск e2e автотестов (UI Playwright и API pytest+httpx) на основе кейсов и спецификаций;
- оптимизация покрытия (Coverage Radar: поиск дублей, пробелов, дрейфа сценариев);
- проверка соответствия стандартам AAA и Allure (метки, декораторы, ожидаемые результаты).

## Состав репозитория
- `testops_copilot/` — основной пакет:
  - модели и шаблоны Allure (`case_models.py`, `templates.py`);
  - интеграции GitLab и Allure TestOps (`gitlab_export.py`, `allure_testops.py`);
  - клиент LLM для Cloud.ru Evolution (`llm_client.py`);
  - парсеры входных данных (`ui_parser.py`, `openapi_importer.py`);
  - оркестратор высокого уровня (`copilot.py`) для сборки промптов и публикации артефактов.
- `docs/` — архитектура, цепочки вызовов backend и промпт-шаблоны.
- `openapi-v3.yaml` — публичная спецификация Evolution Compute для API кейсов.
- `tests/` — базовые проверки рендеринга шаблонов и интеграций.
- `frontend/` — React + TypeScript интерфейс для загрузки требований, запуска генерации и экспорта тестов (Vite).

## Быстрый старт
1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

2. Сформируйте промпт для UI-калькулятора и получите код кейса:
   ```python
   from pathlib import Path

   from testops_copilot import (
       AllureMetadata,
       LLMClient,
       ParameterSet,
       TestCaseTemplate,
       TestOpsCopilot,
   )

   llm = LLMClient(api_key="<evolution-api-key>", base_url="https://gigachat.devices.sbercloud.ru")
   copilot = TestOpsCopilot(llm_client=llm)
   scenario = copilot.parse_ui_outline(
       """
       Page: Price calculator landing — hero, navigation
       Action: Open calculator → Page loads
       Catalog: Compute — cards show price/month
       Configuration: Compute cpu=4, ram=8GiB
       Free tier: Compute vcpu=1, ram=1GiB
       """
   )

   ui_prompt = copilot.build_ui_prompt(scenario)
   ui_cases = copilot.generate_ui_cases(ui_prompt)

   template = TestCaseTemplate(
       name="compute_disk_creation",
       arrange="payload = {'size': 100}",
       act="response = client.post('/disks', json=payload)",
       assert_section="assert response.status_code == 201",
       expected_result="Disk is created and returned",
       metadata=AllureMetadata(
           title="compute_disk_creation",
           severity="critical",
           epic="Compute",
           feature="Disks",
           story="Create disk",
           tags=["api", "smoke"],
           description="Ensure disk creation endpoint works",
           parameters={"disk_size": "Size of the disk in GiB"},
       ),
       parametrization=ParameterSet(arguments=["disk_size"], values=[[50], [100]], ids=["small", "medium"]),
       markers=["api"],
   )

   rendered = copilot.render_case(template)
   print(ui_prompt)
   print(ui_cases)
   print(rendered)
   ```

3. Постройте промпт для API на основе OpenAPI 3.0:
   ```python
   api_spec = copilot.load_openapi(Path("openapi-v3.yaml"))
   api_prompt = copilot.build_api_prompt(api_spec, resources=["vms", "disks", "flavors"])
   api_cases = copilot.generate_api_cases(api_prompt)

   print(api_prompt)
    print(api_cases)
   ```

4. Получите эмбеддинги требований для дедупликации или Coverage Radar:
   ```python
   requirements = [
       "VM creation requires name, image and flavor",
       "Delete disk returns 204 when removal succeeds",
   ]
   vectors = copilot.embed_requirements(requirements)
   print(vectors)
   ```

5. Опубликуйте файл в GitLab и импортируйте в Allure (опционально):
   ```python
   from testops_copilot import AllureTestOpsClient, GitLabExporter

   copilot.gitlab_exporter = GitLabExporter(
       base_url="https://gitlab.example.com",
       project_id="123",
       private_token="<personal-access-token>",
   )
   copilot.allure_client = AllureTestOpsClient(
       base_url="https://allure.example.com",
       project_id="42",
       token="<api-token>",
   )

   copilot.publish_case(
       template=template,
       file_path="tests/test_compute_disk_creation.py",
       branch="main",
       commit_message="Add compute disk creation test",
   )
   copilot.import_into_allure([rendered])
   ```

## Запуск фронтенда
1. Создайте файл конфигурации из примера и добавьте токены LLM, GitLab и Allure, а также адрес backend:
   ```bash
   cd frontend
   cp .env.example .env
   # Обновите VITE_API_BASE_URL, VITE_LLM_TOKEN, VITE_GITLAB_TOKEN, VITE_ALLURE_TOKEN
   ```

2. Установите зависимости NodeJS и запустите Vite в режиме разработки:
   ```bash
   npm install
   npm run dev
   ```

3. Интерфейс будет доступен по умолчанию на http://localhost:5173. Он поддерживает загрузку UI-описаний/OpenAPI,
   выбор модели и температуры, запуск генерации/валидации тестов, а также экспорт артефактов в GitLab и Allure.

## Дополнительные материалы
- Архитектура и контракты API: `docs/architecture.md`
- Цепочки вызовов backend: `docs/backend-callchains.md`
- Промпт-шаблоны и контекст по Cloud.ru: `docs/prompt-templates.md`
- Перечень реализованных функций и Coverage Radar: `docs/testops-copilot-features.md`
   
   
# TestOps Linter

Простой линтер для проверки тестов по правилам TestOps Copilot:

- контроль AAA (Arrange/Act/Assert);
- наличие Allure декораторов (title, tag, label owner);
- наличие шага с ожидаемым результатом;
- автофиксы для импортов, декораторов, маркеров AAA и шага expected.

## CLI

```bash
python -m src.testops_linter.cli --path tests              # только проверка
python -m src.testops_linter.cli --path tests --fix        # применить автофиксы
```

## Веб-интерфейс

```bash
uvicorn web.main:app --reload --port 8000
```

Откройте `http://localhost:8000` и вставьте код теста: API вернет список нарушений и исправленный код (если включен `fix`).

## CI

GitHub Actions запускает линтер для папки `tests` на каждом пуше/PR.
Репозиторий сфокусирован на поддержании изначальной задачи: генерация кейсов/автотестов, оптимизация покрытия и соответствие стандартам Allure + AAA.
