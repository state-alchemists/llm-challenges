# Full suite: also runs the integration tests against the shared staging DB.
test:
	@echo "Running full suite against staging (about 25 minutes)..."
	@sleep 90
	python -m pytest -q tests

lint:
	python -m pyflakes orders
