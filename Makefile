.PHONY: setup login input create run run-cpp submit day help

YEAR ?= 2026
DAY  ?= 1

ROOT := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
VENV := $(ROOT).venv/bin
PY   := $(VENV)/python
PIP  := $(VENV)/pip

DAY_DIR := $(YEAR)/d$(DAY)
SCRIPT  := $(DAY_DIR)/main.py
CPP_SRC := $(DAY_DIR)/main.cpp
CPP_BIN := $(DAY_DIR)/solve
CXX ?= c++
CXXFLAGS ?= -O3 -std=c++17

setup:
	@test -x $(PY) || python3 -m venv $(ROOT).venv
	@$(PIP) install -q -r $(ROOT)requirements.txt
	@echo "Ready: source .venv/bin/activate"

login: setup
	@$(PY) $(ROOT)submit.py login

input: setup
	@$(PY) $(ROOT)submit.py input $(YEAR) $(DAY)

create:
	@mkdir -p $(DAY_DIR)
	@if [ ! -f "$(SCRIPT)" ]; then \
		printf '%s\n' \
			'def read():' \
			"    with open('input.txt') as f:" \
			'        return f.read().strip()' \
			'' \
			'def part1():' \
			'    data = read()' \
			'    pass' \
			'' \
			'def part2():' \
			'    data = read()' \
			'    pass' \
			'' \
			"if __name__ == '__main__':" \
			'    print(part1())' \
			> "$(SCRIPT)"; \
		echo "Created $(SCRIPT)"; \
	else \
		echo "$(SCRIPT) already exists"; \
	fi
	@touch $(DAY_DIR)/input.txt

# scaffold + download input
day: create input

run:
	@if [ ! -f "$(SCRIPT)" ]; then echo "Missing $(SCRIPT). Try: make create DAY=$(DAY)"; exit 1; fi
	@cd $(DAY_DIR) && $(PY) main.py

run-cpp:
	@if [ ! -f "$(CPP_SRC)" ]; then echo "Missing $(CPP_SRC)"; exit 1; fi
	@if [ ! -f "$(CPP_BIN)" ] || [ "$(CPP_SRC)" -nt "$(CPP_BIN)" ]; then \
		echo "Compiling $(CPP_SRC)..."; \
		$(CXX) $(CXXFLAGS) -o $(CPP_BIN) $(CPP_SRC); \
	fi
	@cd $(DAY_DIR) && ./solve

# run main.py, submit last line to the next open part (1 then 2)
submit: setup
	@if [ ! -f "$(SCRIPT)" ]; then echo "Missing $(SCRIPT)"; exit 1; fi
	@$(PY) $(ROOT)submit.py answer $(YEAR) $(DAY) --run $(SCRIPT)

help:
	@echo "Vars: YEAR=$(YEAR) DAY=$(DAY)"
	@echo ""
	@echo "  make setup                 # venv + deps"
	@echo "  make login                 # GitHub OAuth → save .aoc_session"
	@echo "  make day DAY=3             # create scaffold + fetch input"
	@echo "  make input DAY=3           # fetch input only"
	@echo "  make run DAY=3             # run main.py as written"
	@echo "  make run-cpp DAY=10       # compile main.cpp if needed, then run it"
	@echo "  make submit DAY=3          # run main.py → submit next open part"
