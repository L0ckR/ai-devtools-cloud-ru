# Test templates for Cloud.ru Calculator & Evolution Compute API

This folder contains reusable templates to bootstrap UI (Playwright) and API (pytest + httpx) coverage for the live calculator at https://cloud.ru/calculator. Each template is linked to a case entry in `tests/cases/test_cases.yaml` and relies on environment settings from `config/env.example.json` (override with your own file).

## Environment configuration

1. Copy the sample configuration and update secrets:

```bash
cp config/env.example.json config/env.local.json
```

2. Populate values:
- `ui.base_url` – Cloud.ru host (tests open `/calculator`).
   - `ui.auth.email` / `ui.auth.password` – credentials for sign-in (used when storage state is missing).
   - `ui.storage_state` – path to a Playwright storage state file (skip sign-in if pre-authenticated).
   - `api.base_url` – base endpoint for Evolution Compute (`https://compute.api.cloud.ru`).
   - `api.token` – `userPlaneApiToken` for authenticated requests.
   - `api.project_id` – project to scope list queries.

3. Export overrides if needed:

```bash
export PLAYWRIGHT_BASE_URL=https://cloud.ru
export COMPUTE_API_BASE_URL=https://compute.api.cloud.ru
export USERPLANE_API_TOKEN=***
```

## UI: Playwright

Run Playwright tests with the provided config (override `PLAYWRIGHT_BASE_URL` / `PLAYWRIGHT_STORAGE` for your environment). The
config targets `data-test-id` attributes exposed on https://cloud.ru/calculator:

```bash
PLAYWRIGHT_BASE_URL=https://cloud.ru npx playwright test --config=playwright.config.ts --project=chromium
```

Key templates:
- `tests/ui/templates/main_user_journey.spec.ts` – main catalog → calculator → order flow. Adds TestOps annotations via environment variables `TESTOPS_PROJECT` and `TESTOPS_PLAN`.
- `tests/ui/templates/calculator_interactions.spec.ts` – interactive calculators recalc totals and add estimates across products.

## API: pytest + httpx

Install dependencies first if needed:

```bash
pip install -r requirements.txt  # ensure httpx + pytest are available
```

Run the CRUD suite with your config:

```bash
pytest tests/api/templates --env-file=config/env.local.json -q
```

`tests/api/templates/test_compute_crud.py` contains parametrized CRUD coverage for VMs, Disks, and Flavors. Replace placeholder IDs (e.g., `image_id`, `flavor_id`) with valid values for your environment.

## Mapping to cases

`tests/cases/test_cases.yaml` tracks which template implements which case ID and which config keys must be provided. Integrate this mapping with your TestOps import pipeline or reporting hooks.
