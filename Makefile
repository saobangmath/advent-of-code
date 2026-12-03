.PHONY: setup login input create run run1 run2 submit submit1 submit2 day help

YEAR ?= 2026
DAY  ?= 1
PART ?= 1

ROOT := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
VENV := $(ROOT).venv/bin
PY   := $(VENV)/python
PIP  := $(VENV)/pip

DAY_DIR := $(YEAR)/d$(DAY)
SCRIPT  := $(DAY_DIR)/main.py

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

run1:
	@if [ ! -f "$(SCRIPT)" ]; then echo "Missing $(SCRIPT)"; exit 1; fi
	@cd $(DAY_DIR) && $(PY) -c "from main import part1; print(part1())"

run2:
	@if [ ! -f "$(SCRIPT)" ]; then echo "Missing $(SCRIPT)"; exit 1; fi
	@cd $(DAY_DIR) && $(PY) -c "from main import part2; print(part2())"

# calls part1()/part2() directly — no need to edit main()
submit: setup
	@if [ ! -f "$(SCRIPT)" ]; then echo "Missing $(SCRIPT)"; exit 1; fi
	@$(PY) $(ROOT)submit.py answer $(YEAR) $(DAY) $(PART) --run $(SCRIPT)

submit1:
	@$(MAKE) submit PART=1 YEAR=$(YEAR) DAY=$(DAY)

submit2:
	@$(MAKE) submit PART=2 YEAR=$(YEAR) DAY=$(DAY)

help:
	@echo "Vars: YEAR=$(YEAR) DAY=$(DAY) PART=$(PART)"
	@echo ""
	@echo "  make setup                 # venv + deps"
	@echo "  make login                 # GitHub OAuth → save .aoc_session"
	@echo "  make day DAY=3             # create scaffold + fetch input"
	@echo "  make input DAY=3           # fetch input only"
	@echo "  make run DAY=3             # run main.py as written"
	@echo "  make run1 DAY=3            # print part1()"
	@echo "  make run2 DAY=3            # print part2()"
	@echo "  make submit1 DAY=3         # call part1() and submit"
	@echo "  make submit2 DAY=3         # call part2() and submit"
