# Ledger — Product Requirements Document (PRD)

## 1. Product Overview
Ledger is an open-source, developer-first system of record for tracking, versioning, and evaluating execution workflows, with an initial focus on prompts and LLM interactions.

### Core Principles
- Reproducibility-first (immutable records, deterministic replay)
- CLI-first developer experience
- Extensible plugin architecture
- Minimal, composable, infrastructure-grade design

---

## 2. Problem Statement
Modern AI and workflow-driven systems lack:
- Reliable version control for prompts and execution inputs
- Reproducibility of outputs across time and environments
- Lightweight, developer-first tooling

Existing tools are either:
- Too heavy (observability-first)
- Too narrow (testing-only)
- Not extensible

---

## 3. Objectives (MVP: 4–6 Weeks)
- Build a working CLI-based system
- Enable prompt/workflow versioning
- Log executions immutably
- Support plugin-based execution providers
- Store and retrieve records reliably

---

## 4. Key Features

### Core (MVP)
1. Prompt Registry
   - Create, update, version prompts

2. Execution Ledger
   - Store input/output pairs
   - Immutable records

3. CLI Interface
   - Run prompts
   - View history

4. Plugin System
   - Pluggable execution providers

5. Storage Layer
   - PostgreSQL-backed persistence

---

## 5. Architecture

### Layers
- CLI Layer (Typer)
- Application Layer (use cases)
- Domain Layer (entities)
- Infrastructure Layer (DB, plugins)

### Flow
CLI → Application → Domain → Infrastructure → DB/Plugins

---

## 6. Data Model

### Prompt
- id
- name
- content
- version
- created_at

### Execution
- id
- prompt_id
- input
- output
- latency
- created_at

---

## 7. Tech Stack
- Python (FastAPI)
- Typer (CLI)
- SQLAlchemy
- PostgreSQL
- Pydantic
- Structlog

---

## 8. Plugin System

### Requirements
- Simple interface
- Registerable plugins
- Minimal boilerplate

### Interface
- execute(input: dict) -> dict

---

## 9. Non-Goals (MVP)
- No UI dashboard
- No auth system
- No advanced analytics

---

## 10. Success Metrics
- 1,000 GitHub stars in 30 days
- 50 contributors
- 10 plugins

---

