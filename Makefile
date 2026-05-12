.PHONY: dev backend frontend eval test fmt clean

dev:
	@(cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000) & \
	(cd frontend && npm run dev) ; wait

backend:
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && . .venv/bin/activate && pytest -v

test-with-models:
	cd backend && . .venv/bin/activate && RUN_MODEL_TESTS=1 pytest -v

eval:
	cd backend && . .venv/bin/activate && python -c "from app.eval.rouge import score_dataset; import json,sys; print('use the /evaluation page in the UI')"

e2e:
	cd frontend && npx playwright test

clean:
	rm -rf backend/data/* backend/.pytest_cache backend/.venv frontend/node_modules frontend/dist
