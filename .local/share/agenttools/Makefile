# agenttools: shared Python library for the agent skills (srcs/), run via ~/.local/bin/agenttools.
#   make          create .venv and install requirements.txt
#   make test     run the library tests
#   make clean    remove .venv
#
# srcs/ holds only shared building blocks (proc, fit, rex, github). Skill-specific tools live in
# their skill's scripts/ and start with `#!/usr/bin/env agenttools`. Pin new libraries in
# requirements.txt.
PYTHON ?= python3
VENV   := .venv
PY     := $(VENV)/bin/python

.PHONY: all test clean

all: $(VENV)/.installed

$(VENV)/.installed: requirements.txt
	test -d $(VENV) || $(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --quiet --upgrade pip
	$(PY) -m pip install --quiet -r requirements.txt
	touch $@

test: all
	PYTHONPATH=srcs $(PY) -m unittest discover -s test -v

clean:
	rm -rf $(VENV)
