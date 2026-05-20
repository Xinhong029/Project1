CC ?= cc
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic -O2
LDFLAGS ?=

BIN := cachetrace
SRC := src/main.c src/cache.c src/trace.c
OBJ := $(SRC:.c=.o)

.PHONY: all clean test

all: $(BIN)

$(BIN): $(OBJ)
	$(CC) $(CFLAGS) -o $@ $(OBJ) $(LDFLAGS)

%.o: %.c src/cache.h src/trace.h
	$(CC) $(CFLAGS) -c $< -o $@

test: all
	python3 -m unittest discover -s tests -v

clean:
	rm -f $(BIN) $(OBJ)
