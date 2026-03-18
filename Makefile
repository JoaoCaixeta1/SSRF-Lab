PROJECT_DIR := $(shell pwd)

PYTHON := python3
VENV_DIR := venv
DOCKER_COMPOSE := docker compose -f docker-compose.microservices.yml
K8S_NS := security-machine

.PHONY: help
help:
	@echo "Comandos disponíveis:"
	@echo "  make install        - cria o venv (se necessário) e instala dependências dos microservices"
	@echo "  make start          - sobe Postgres, RabbitMQ e microservices com docker-compose"
	@echo "  make stop           - derruba os containers do docker-compose"
	@echo "  make k8s-apply      - aplica todos os manifests do Kubernetes (namespace, db, rabbit, services)"
	@echo "  make k8s-delete     - remove todos os manifests do Kubernetes"

$(VENV_DIR)/bin/activate:
	$(PYTHON) -m venv $(VENV_DIR)

.PHONY: venv
venv: $(VENV_DIR)/bin/activate
	@echo "Venv criado em $(VENV_DIR)/"

.PHONY: install
install: venv
	. $(VENV_DIR)/bin/activate && \
	pip install -r services/users_api/requirements.txt \
	             -r services/audit_worker/requirements.txt \
	             -r services/report_api/requirements.txt

.PHONY: start
start:
	$(DOCKER_COMPOSE) up -d --build

.PHONY: stop
stop:
	$(DOCKER_COMPOSE) down

.PHONY: k8s-apply
k8s-apply:
	kubectl apply -f k8s/
	kubectl get pods -n $(K8S_NS)

.PHONY: k8s-delete
k8s-delete:
	kubectl delete -f k8s/ || true

