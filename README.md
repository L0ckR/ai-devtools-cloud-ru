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
