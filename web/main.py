from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.testops_linter.rules import TestOpsLinter

app = FastAPI(title="TestOps Linter")


template = """
<!doctype html>
<html lang='ru'>
<head>
  <meta charset='utf-8'/>
  <title>TestOps Linter</title>
  <style>
    body { font-family: sans-serif; margin: 32px; }
    textarea { width: 100%; height: 320px; }
    pre { background: #111; color: #f5f5f5; padding: 12px; }
    .summary { margin-top: 16px; }
  </style>
</head>
<body>
  <h1>Проверка тестов</h1>
  <p>Вставьте код pytest-файла. Линтер добавит недостающие декораторы, AAA и expected шаг.</p>
  <form method="post" action="/lint" enctype="application/json" onsubmit="event.preventDefault(); runLint();">
    <textarea id="code" name="code" placeholder="def test_example():\n    pass"></textarea>
    <div class="summary">
      <button type="submit">Запустить</button>
      <label><input type="checkbox" id="fix"/> Применить автофиксы</label>
    </div>
  </form>
  <h2>Результат</h2>
  <pre id="output"></pre>
  <script>
    async function runLint() {
      const code = document.getElementById('code').value;
      const fix = document.getElementById('fix').checked;
      const response = await fetch('/lint', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({code, fix})
      });
      const data = await response.json();
      document.getElementById('output').textContent = JSON.stringify(data, null, 2);
    }
  </script>
</body>
</html>
"""


class LintRequest(BaseModel):
    code: str
    fix: bool = False


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    return HTMLResponse(template)


@app.post("/lint")
async def lint(req: LintRequest):
    if not req.code.strip():
        raise HTTPException(status_code=400, detail="code is empty")

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "temp_test.py"
        path.write_text(req.code)
        linter = TestOpsLinter(Path(tmpdir))
        violations = linter.lint_paths([path], apply_fixes=req.fix)
        return {
            "violations": [v.__dict__ for v in violations],
            "fixed_code": path.read_text() if req.fix else None,
        }
