.PHONY: install run analyze test debug clean lint lint-strict wheel

install:
	@echo "No third-party packages are required."

run:
	python3 a_maze_ing.py config.default.txt

analyze:
	python3 maze_analyzer.py output.txt

test:
	python3 -m unittest discover -s tests -v

debug:
	python3 -m pdb a_maze_ing.py config.default.txt

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .mypy_cache

lint:
	python -m flake8 .
	python -m mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict:
	python -m flake8 .
	python -m mypy . --strict

wheel:
	python3 -m pip wheel --no-deps --no-build-isolation \
		--wheel-dir . .
