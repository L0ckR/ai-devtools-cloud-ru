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
