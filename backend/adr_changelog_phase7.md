# Architecture Decision Record (ADR) & Changelog — Phase 7

## Part 1: Architecture Decision Record (ADR)

### ADR-007: Enterprise AI Business Copilot Platform Isolation & SQL Guardrails

#### Context
Integrating LLMs directly into transactional CRM data paths triggers two critical vulnerabilities:
1.  **Dangerous Query Actions (exfiltration/destruction)**: Allowing natural-language-to-SQL agents to run mutative operations (`DROP`, `DELETE`, `UPDATE`) can corrupt database records.
2.  **Unapproved AI Execution**: Allowing an AI to run automated tasks (e.g. generating invoices or sending campaign emails) without an administrator's validation can cause data leaks or financial damage.

#### Decision
*   **SQL Guardrails Compilation Check**: Establish an abstract `AiSqlAgent` service that runs regex checks over compiled queries, blocking mutative keyword strings and allowing only read-only `SELECT` operations.
*   **Human-in-the-Loop Action Approvals**: Design a dedicated `ActionApproval` workflow model. Any AI-suggested transaction action remains in a `pending` state, requiring an administrator's explicit POST request to execute.
*   **Decoupled Telemetry Logging**: Write telemetry logs (latency speeds, pricing costs, token accounts, prompt revisions) to a separate log model (`ai_logs`), shielding active operational database transaction paths.

#### Consequences
*   **Strict Security Isolation**: Guarantees read-only analytical database lookups.
*   **Safe Action Execution**: Ensures that all automated tasks must undergo human validation.

---

## Part 2: Database Changelog (Phase 7)

The following tables have been mapped in the database schema:

```sql
-- Chat conversations table
CREATE TABLE ai_conversations (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    title VARCHAR(200) NOT NULL DEFAULT 'New Conversation',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Chat messages thread table
CREATE TABLE ai_chat_messages (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    conversation_id BIGINT NOT NULL,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    citations_json JSON NULL,
    charts_json JSON NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,
    FOREIGN KEY (conversation_id) REFERENCES ai_conversations(id) ON DELETE CASCADE
);

-- Custom prompt templates table
CREATE TABLE prompt_templates (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    name VARCHAR(100) UNIQUE NOT NULL,
    template_text TEXT NOT NULL,
    version VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    category VARCHAR(50) NOT NULL DEFAULT 'system',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

-- Action approvals (Human-in-the-loop gate) table
CREATE TABLE action_approvals (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    message_id BIGINT NOT NULL,
    action_type VARCHAR(100) NOT NULL,
    action_parameters_json JSON NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    approved_by_user_id BIGINT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,
    FOREIGN KEY (message_id) REFERENCES ai_chat_messages(id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by_user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- AI Observability telemetry log table
CREATE TABLE ai_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    prompt_version VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    tokens_used INT NOT NULL DEFAULT 0,
    cost DECIMAL(10, 6) NOT NULL DEFAULT 0.000000,
    latency_ms INT NOT NULL DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'success',
    error_message TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);
```

---

## Part 3: API Changelog (Phase 7)

The following versioned REST endpoints have been added:
*   `POST /api/v1/copilot/chat` -> Coordinates LLM Chat completions, tracking pricing cost logs.
*   `POST /api/v1/copilot/sql` -> Compiles natural language to SQL and runs read-only `SELECT` queries with strict keyword guardrails.
*   `GET /api/v1/copilot/approvals` -> Lists pending actions created by the AI Copilot.
*   `POST /api/v1/copilot/approvals/{approval_uuid}/approve` -> Approves and executes a pending action (e.g. creating a task).

---

## Part 4: Git Commit Message (Conventional Commits)

```text
feat(ai): implement business copilot, SQL guardrails agent, and action engine approvals

- Add AIConversation, AIChatMessage, PromptTemplate, ActionApproval, and AIObservabilityLog entities
- Implement SqlAlchemy repositories and Unit of Work interfaces for Phase 7
- Add ApproveAIActionCommand and execution handler for the Action Engine
- Create LlmGateway and AiSqlAgent service with strict query validation guardrails
- Register /copilot sub-router endpoints under versioned /api/v1 path
- Expose validation DTO schemas and run compiler syntax verification checks

Closes #1026
```
