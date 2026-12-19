# Step 4: Live Operations Dashboard (`feat/step-4-angular-dashboard`)

## What Was Built
- Scaffolded with `@angular/cli@latest` (Standalone, Signals, Zoneless).
- `frontend/src/app/app.ts` & `app.html`:
  - `signal()` + `computed()` state for `rules`, `incidents`, `openIncidentsCount`, `activeRulesCount`, and `connected` status.
  - Rules panel (list + create `THRESHOLD` rule) and Incidents panel (`Acknowledge` / `Resolve`).
- Added `CORSMiddleware` in `backend/app/main.py` for `http://localhost:4200`.

## How to Run & Verify
```bash
# Terminal 1: Backend
make run

# Terminal 2: Angular Dashboard
cd pulseops/frontend && npm start
# Open http://localhost:4200
```
