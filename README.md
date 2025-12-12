# TestOps Copilot

Артефакт описывает проект TestOps Copilot для автоматизации QA на базе Cloud.ru Evolution. Основной документ с реализацией ключевых функций находится в `docs/testops-copilot-features.md`.

## Краткое содержание
- Индекс требований и тест-кейсов с трассировкой требований → кейсы → автотесты.
- Детектор дубликатов и пробелов в покрытии, проверка соответствия стандартам AAA и Allure.
- Генерация рекомендаций через LLM Cloud.ru и применение патчей автоматически.
- Метрики покрытия и отчеты, включая интеграцию с Allure/TestOps и GitLab CI.

## Дополнительно
- OpenAPI-спецификация Evolution Compute доступна в `openapi-v3.yaml` для генерации API-тестов.
- Для деталей реализации см. `docs/testops-copilot-features.md`.

# Архитектура
В этом репозитории фиксируются артефакты проектирования TestOps Copilot на базе Cloud.ru Evolution. Подробные детали архитектуры, API контракта и форматов обмена описаны в [docs/architecture.md](docs/architecture.md).

В репозитории появились первые утилитарные модули для TestOps Copilot:

- **Парсер UI-сценариев** (`src/testops_copilot/ui_parser.py`) — принимает упрощённое текстовое описание страницы, каталога, конфигураций сервисов и правил free tier и преобразует его в структуру `UIScenario` для дальнейшей генерации тестов.
- **Импорт и нормализация OpenAPI** (`src/testops_copilot/openapi_importer.py`) — загружает OpenAPI 3.0 спецификацию Evolution Compute, вытягивает схемы, параметры и CRUD-операции для VMs/Disks/Flavors и формирует основу для генерации тест-кейсов.

Оба модуля не зависят от внешних сервисов и могут использоваться в последующих этапах генерации ручных тест-кейсов и автотестов.

# TestOps Copilot Templates

Набор шаблонов и документации для генерации тест-кейсов и автотестов под TestOps Copilot. Материалы учитывают AAA-паттерн, требования к Allure и особенности сценариев Cloud.ru (UI-калькулятор цен и OpenAPI v3 API Evolution Compute).

## Содержание
- [Шаблоны промптов](docs/prompt-templates.md)
- [Цепочки вызовов backend](docs/backend-callchains.md)
- [Спецификация OpenAPI](openapi-v3.yaml)

## Что внутри
- Готовые промпты для генерации ручных кейсов и автотестов (UI и API) с безопасными ограничениями вывода и таймаутами.
- Контекст по UI-калькулятору и OpenAPI v3 для ускорения работы LLM.
- Рекомендации по построению цепочек вызовов backend для обработки запросов генерации и валидации.
# ai-devtools-cloud-ru


Утилиты для генерации Python-тестов в формате Allure TestOps as Code и их интеграции с GitLab API и Allure TestOps.

## Возможности
- Шаблонизация тест-кейсов с декораторами Allure и паттерном Arrange/Act/Assert.
- Поддержка Pytest-маркеров и параметризации.
- Экспорт сгенерированных файлов в GitLab через REST API v4.
- Импорт тестов и синхронизация запусков в Allure TestOps.

## Быстрый старт
1. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

2. Сгенерируйте тест-кейс:

   ```python
   from testops_copilot import (
       AllureMetadata,
       ParameterSet,
       TestCaseTemplate,
       render_test_case,
   )

   metadata = AllureMetadata(
       title="compute_disk_creation",
       severity="critical",
       epic="Compute",
       feature="Disks",
       story="Create disk",
       tags=["api", "smoke"],
       description="Ensure disk creation endpoint works",
       parameters={"disk_size": "Size of the disk in GiB"},
   )

   template = TestCaseTemplate(
       name="compute_disk_creation",
       arrange="payload = {'size': disk_size}",
       act="response = client.post('/disks', json=payload)",
       assert_section="assert response.status_code == 201",
       expected_result="Disk is created and returned",
       metadata=metadata,
       parametrization=ParameterSet(
           arguments=["disk_size"],
           values=[[50], [100]],
           ids=["small", "medium"],
       ),
       markers=["api"],
   )

   print(render_test_case(template))
   ```

3. Отправьте файл в GitLab:

   ```python
   from testops_copilot import GitLabExporter

   exporter = GitLabExporter(
       base_url="https://gitlab.example.com",
       project_id="123",
       private_token="<personal-access-token>",
   )

   exporter.commit_file(
       branch="main",
       file_path="tests/test_compute_disk_creation.py",
       content=render_test_case(template),
       commit_message="Add compute disk creation test",
   )
   ```

4. Импортируйте тесты в Allure TestOps:

   ```python
   from testops_copilot import AllureTestOpsClient

   testops = AllureTestOpsClient(
       base_url="https://allure.example.com",
       project_id="42",
       token="<api-token>",
   )

   testops.import_cases([render_test_case(template)])
   testops.sync_launch(launch_name="nightly", testplan_id="tp-123")
   ```
   
   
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
