.PHONY: build test lint docker-build migrate dev run clean

# Variables
BINARY_NAME=payos-api
WORKER_BINARY=payos-worker
BUILD_DIR=bin
GO_FILES=$(shell find . -name '*.go' -not -path './vendor/*')
DOCKER_IMAGE=payos-api
DOCKER_TAG=latest

# Build
build:
	@echo "Building $(BINARY_NAME)..."
	@mkdir -p $(BUILD_DIR)
	go build -o $(BUILD_DIR)/$(BINARY_NAME) ./cmd/api/
	go build -o $(BUILD_DIR)/$(WORKER_BINARY) ./cmd/worker/

# Run
run: build
	./$(BUILD_DIR)/$(BINARY_NAME)

# Test
test:
	go test -v -race -coverprofile=coverage.txt ./...

test-integration:
	go test -v -tags=integration ./tests/integration/...

test-e2e:
	go test -v -tags=e2e ./tests/e2e/...

# Lint
lint:
	golangci-lint run ./...

# Docker
docker-build:
	docker build -t $(DOCKER_IMAGE):$(DOCKER_TAG) -f deploy/docker/Dockerfile .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

# Database
migrate:
	@echo "Running migrations..."
	go run ./cmd/api/ migrate up

migrate-down:
	go run ./cmd/api/ migrate down

# Development
dev:
	docker-compose up -d postgres redis
	go run ./cmd/api/

# Clean
clean:
	rm -rf $(BUILD_DIR)
	rm -f coverage.txt coverage.html

# Generate
generate:
	go generate ./...

# Format
fmt:
	gofmt -s -w $(GO_FILES)

# Vet
vet:
	go vet ./...
