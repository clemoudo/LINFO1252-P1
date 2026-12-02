CC = gcc
CFLAGS = -Wall -Wextra -O0 -pthread

# Détection de Python (.venv en priorité)
PYTHON ?= $(shell if [ -f .venv/bin/python3 ]; then echo .venv/bin/python3; else echo python3; fi)

# Détection automatique des données studsrv les plus récentes dans data/
LATEST_STUDSRV = $(shell ls -td data/studsrv_* 2>/dev/null | head -n 1)
DATA ?= $(if $(LATEST_STUDSRV),$(LATEST_STUDSRV),data)

# Cible pour le benchmark (par défaut: all)
TARGET ?= all

# Fichier de feedback par défaut
FEEDBACK ?= feedback_studsrv.txt

# Sources et binaires Partie 1
SRCS_P1 = $(wildcard src/part1/*.c)
BINS_P1 = $(patsubst src/part1/%.c,bin/%,$(SRCS_P1))

# Sources et binaires Partie 2 (les verrous sont dans des en-têtes .h)
SRCS_P2 = $(wildcard src/part2/*.c)
BINS_P2 = $(patsubst src/part2/%.c,bin/%,$(SRCS_P2))
HEADERS_P2 = $(wildcard src/part2/*/*.h)

all: $(BINS_P1) $(BINS_P2)

bin/%: src/part1/%.c | bin
	$(CC) $(CFLAGS) $< -o $@

bin/%: src/part2/%.c $(HEADERS_P2) | bin
	$(CC) $(CFLAGS) $< -o $@

bin:
	mkdir -p bin

test: all
	@echo "=== Test philosophes ==="
	./bin/philosophes 2
	@echo "=== Test producer_consumer ==="
	./bin/producer_consumer 2 2
	@echo "=== Test reader_writer ==="
	./bin/reader_writer 2 2
	@echo "=== Test compare_lock (tas) ==="
	./bin/compare_lock tas 2
	@echo "=== Test compare_lock (tatas) ==="
	./bin/compare_lock tatas 2
	@echo "=== Test compare_lock (arguments invalides) ==="
	@! ./bin/compare_lock type_inconnu 2
	@! ./bin/compare_lock tas 0

benchmark: all
	./src/part1/benchmark_part1.sh $(TARGET) | ./data/save_data.sh

benchmark-part2: all
	./src/part2/benchmark_compare_lock.sh | ./data/save_data.sh

save-studsrv:
	@if [ -f "$(FEEDBACK)" ]; then \
		./data/save_data.sh --studsrv < "$(FEEDBACK)"; \
	else \
		echo "Collez le feedback studsrv ci-dessous (terminez avec Ctrl+D) :"; \
		./data/save_data.sh --studsrv; \
	fi

plot:
	$(PYTHON) graphes/generate_plot.py $(DATA)

clean:
	rm -rf bin
	rm -f projet1.zip
	find data -mindepth 1 -maxdepth 1 ! -name 'save_data.sh' ! -name 'studsrv_*' -exec rm -rf {} +
	find graphes -mindepth 1 -maxdepth 1 ! -name 'generate_plot.py' ! -name 'studsrv_*' -exec rm -rf {} +

zip: clean
	rm -f projet1.zip
	zip -r projet1.zip Makefile experiments.sh README.md src graphes/generate_plot.py $(if $(wildcard Rapport.pdf),Rapport.pdf)

.PHONY: all clean test benchmark benchmark-part2 save-studsrv plot clean zip
