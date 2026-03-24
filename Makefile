PROJECT_NAME=adk-tw-coastal-guardian
IMAGE_NAME=simonliu-moltbot/$(PROJECT_NAME)

.PHONY: build run dev

build:
	docker build -t $(IMAGE_NAME) .

run:
	docker run --rm -it -p 8000:8000 --env-file .env -v "$(PWD)":/app $(IMAGE_NAME)

dev:
	adk web . --reload_agents --port 8000 --host 0.0.0.0
