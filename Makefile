.PHONY: test test-list lint report run sim

test-list:
	cd backend && .venv/bin/pytest --collect-only -q

test:
	cd backend && .venv/bin/pytest -v

report:
	cd backend && .venv/bin/pytest -v --html=reports/test_report.html --self-contained-html

lint:
	cd backend && .venv/bin/ruff check .

run:
	cd backend && .venv/bin/uvicorn app.main:app --reload --port 8000

sim:
	cd simulator && ../backend/.venv/bin/python simulator.py --devices 3 --interval 1.5 --cycles 5
