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

В этом репозитории фиксируются артефакты проектирования TestOps Copilot на базе Cloud.ru Evolution. Подробные детали архитектуры, API контракта и форматов обмена описаны в [docs/architecture.md](docs/architecture.md).
