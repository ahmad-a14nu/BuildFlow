# Demo project: static library "core" + executable "app",
# debug/release profiles, a test task, a CI workflow and a release guard.
# Recipe lines below MUST start with a TAB character.
CXX   := g++
BUILD ?= release

ifeq ($(BUILD),debug)
  CXXFLAGS := -O0 -g -Wall -DDEBUG
else
  CXXFLAGS := -O2 -Wall -Werror -DNDEBUG
endif
CXXFLAGS += -Iinclude

CORE_OBJS := src/core.o src/util.o

.PHONY: all tests ci release

all: app

libcore.a: $(CORE_OBJS)
	ar rcs $@ $^

app: src/main.o libcore.a
	$(CXX) $(CXXFLAGS) $< -L. -lcore -o $@

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

tests: app
	./app --test

ci:
	$(MAKE) BUILD=release app && $(MAKE) BUILD=release tests

release: tests
	@echo "release allowed: tests passed"
