### Test Scripts

- **PowerShell-native Invoke-RestMethod**

```powershell
Invoke-RestMethod `
  -Uri http://127.0.0.1:8000/detect `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"file_modifications":30,"unique_files":25}'
```

- **Use Swagger UI (ZERO CLI)**
  - Open browser:

```arduino
http://127.0.0.1:8000/docs
```

- **Use Web UI**
  - open terminal
```bash
uvicorn src.api:app --reload
```

1. Click POST /detect
2. Click Try it out
3. Paste:

```json
{
  "file_modifications": 30,
  "unique_files": 25
}
```

```powershell
powershell -ExecutionPolicy Bypass -File simulate-activity.ps1
```
```powershell
powershell -ExecutionPolicy Bypass -File .\simulate-activity.ps1
```