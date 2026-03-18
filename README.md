## Laboratório de SSRF
O objetivo final é demonstrar a capacidade de:
1.  Identificar o risco (Ataque).
2.  Implementar a correção (Defesa).
3.  Verificar o código contra padrões de mercado (Verificação).

---

## Tecnologias Utilizadas

| Componente | Tecnologia |
| :--- | :--- |
| **API** | Python 3.x, FastAPI |
| **Servidor** | Uvicorn |
| **Banco de Dados** | PostgreSQL (via Docker) |
| **Autenticação** | JWT (JSON Web Tokens) e Bcrypt |

## Como Rodar o Laboratório

Para testar o ciclo completo na sua máquina, siga estas etapas.

### Pré-requisitos
* Python 3.x e `venv` (ambiente virtual).
* Docker Desktop rodando.

### 1. Setup e Instalação
```bash
# Clone o repositório
git clone [seu_link_aqui]
cd ssrf-lab
# Crie e ative o ambiente virtual
python3 -m venv venv
source venv/bin/activate
# Instale as dependências
pip3 install -r requirements.txt

---

## Projeto Final (ASA) — Microservices + ORM + Mensageria + Docker + Kubernetes

Este projeto implementa uma arquitetura em **microservices** para atender aos requisitos da disciplina ASA:

- **Arquitetura em microservices**: múltiplos serviços independentes, cada um com rotas HTTP e responsabilidades claras.
- **Rotas HTTP (FastAPI)**: endpoints documentados via Swagger (`/docs`) em cada API.
- **Camada de dados (ORM)**: SQLAlchemy + PostgreSQL (persistência de usuários e trilha de auditoria).
- **Camada de mensageria**: RabbitMQ (eventos publicados/consumidos entre serviços).
- **Containerização**: Dockerfiles por serviço + `docker-compose`.
- **Kubernetes**: manifests em `k8s/` para rodar em k3s/k8s.

### Microservices incluídos

- **`users_api`** (`services/users_api`): API de usuários (registro, login, perfil) com JWT e ORM. Publica eventos de auditoria no RabbitMQ.
- **`audit_worker`** (`services/audit_worker`): worker que consome eventos do RabbitMQ e grava no PostgreSQL (tabela `audit_events`).
- **`report_api`** (`services/report_api`): API para o laboratório de **SSRF (OWASP A10:2021)** com modo **vulnerável** e modo **corrigido** (bloqueio por allowlist e validações básicas).

---

## Como rodar com Docker Compose

Subir Postgres + RabbitMQ + microservices:

```bash
docker compose -f docker-compose.microservices.yml up --build
```

Serviços:

- **Users API**: `http://127.0.0.1:8000/docs`
- **Report API (SSRF)**: `http://127.0.0.1:8001/docs`
- **RabbitMQ UI**: `http://127.0.0.1:15672/` (user/pass: `admin`/`admin`)

---

- http://example.com
- http://admin:admin@ssrf-rabbitmq:15672/api/overview

## SSRF Lab

Endpoint:

- `POST /fetch` em `report_api`

Modo vulnerável (default no compose):

- `SSRF_MODE=vulnerable` permite buscar qualquer URL informada pelo usuário (exemplo clássico de SSRF).

Modo corrigido:

- `SSRF_MODE=fixed` habilita validação simples por allowlist (env `SSRF_ALLOWED_HOSTS`) e bloqueia `localhost`, IPs privados e hosts não permitidos.

---

## Como rodar no Kubernetes (k3s/k8s)

Manifests:

- `k8s/00-namespace.yaml`
- `k8s/01-secrets.yaml`
- `k8s/02-postgres.yaml`
- `k8s/03-rabbitmq.yaml`
- `k8s/04-users-api.yaml`
- `k8s/05-report-api.yaml`
- `k8s/06-audit-worker.yaml`

Aplicar:

```bash
kubectl apply -f k8s/
kubectl get pods -n security-machine
```
