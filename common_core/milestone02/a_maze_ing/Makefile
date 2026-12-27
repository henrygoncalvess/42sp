# As ferramentas (flake8, mypy, pytest, build) ficam no ambiente virtual .venv.
# O programa em si usa só a biblioteca padrão do Python.
VENV = .venv
BIN = $(VENV)/bin
MYPY_FLAGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	--disallow-untyped-defs --check-untyped-defs

# Cria o .venv e instala as ferramentas
install:
	python3 -m venv $(VENV)
	$(BIN)/pip install -r requirements.txt

run:
	python3 a_maze_ing.py config.txt

# Abre o depurador do Python: n = próxima linha, s = entra, c = continua
debug:
	python3 -m pdb a_maze_ing.py config.txt

clean:
	rm -rf __pycache__ */__pycache__ .mypy_cache .pytest_cache
	rm -rf build dist *.egg-info

lint:
	$(BIN)/flake8 .
	$(BIN)/mypy . $(MYPY_FLAGS)

lint-strict:
	$(BIN)/flake8 .
	$(BIN)/mypy . --strict

test:
	$(BIN)/python -m pytest -q

# Gera o .whl e o .tar.gz do mazegen na raiz do projeto
package:
	$(BIN)/python -m build --outdir .
	rm -rf *.egg-info

.PHONY: install run debug clean lint lint-strict test package
