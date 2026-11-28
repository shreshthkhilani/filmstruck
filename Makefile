.PHONY: build test unit-test integration-test skill-test clean reinstall help

build:
	dotnet build src/FilmStruck.Cli/FilmStruck.Cli.csproj

test: unit-test integration-test skill-test

unit-test:
	dotnet test tests/FilmStruck.Cli.Tests/FilmStruck.Cli.Tests.csproj --verbosity normal

integration-test:
	./scripts/test.sh

skill-test: build
	FILMSTRUCK_TEST_DLL="$(CURDIR)/src/FilmStruck.Cli/bin/Debug/net9.0/FilmStruck.Cli.dll" python3 -B -m unittest discover -s tests/skills -v

clean:
	./scripts/clean.sh

reinstall:
	./scripts/reinstall.sh

help:
	@echo "make build            - Build the CLI"
	@echo "make test             - Run all tests (unit + integration + skill)"
	@echo "make unit-test        - Run unit tests only"
	@echo "make integration-test - Run integration tests only"
	@echo "make skill-test       - Test skill launcher and offline scratch workflow"
	@echo "make clean            - Clean build artifacts"
	@echo "make reinstall        - Reinstall CLI globally"
