# Architecture Decision Record (ADR) & Changelog — Phase 6

## Part 1: Architecture Decision Record (ADR)

### ADR-006: Analytical Aggregations & ML Explainability Decoupling

#### Context
Aggregating operational database records (deals values, active lead ratios, support CSAT numbers) over live tables triggers locking contention and query slowdowns on critical writes, especially at SaaS enterprise scale. In addition, machine learning forecasting runs require tracking input features weights (SHAP explanations) and model drift parameters.

#### Decision
*   **CQRS Read Separation**: Analytical queries (`GetKPISummaryQuery`) leverage lightweight database read executions and aggregate metrics inside separate tables (`kpi_metrics`) when historical trends are loaded, limiting live counts.
*   **Predictive Forecasting Service**: The `GenerateForecastQuery` implements a weighted moving regression calculator to estimate future billings, returning explainable feature significance maps (SHAP values) and confidence ratios.
*   **ML Registry Isolation**: Isolate ML registry parameters inside a structured meta database model (`ml_models`), shielding active transactional tables.

#### Consequences
*   **Optimized Performance**: Prevents database table locks during write operations.
*   **ML-Ready Structs**: Integrates explainable AI metrics (SHAP values) into the query responses.

---

## Part 2: Database Changelog (Phase 6)

The following tables have been mapped in the database schema:

```sql
-- Custom report templates table
CREATE TABLE report_templates (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    name VARCHAR(150) NOT NULL,
    description VARCHAR(255) NULL,
    config_json JSON NOT NULL,
    created_by_id BIGINT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,
    FOREIGN KEY (created_by_id) REFERENCES users(id)
);

-- Saved report executions table
CREATE TABLE saved_reports (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    template_id BIGINT NOT NULL,
    name VARCHAR(150) NOT NULL,
    query_parameters_json JSON NULL,
    created_by_id BIGINT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL,
    FOREIGN KEY (template_id) REFERENCES report_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by_id) REFERENCES users(id)
);

-- Revenue forecasting outcomes table
CREATE TABLE forecasts (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    target_metric VARCHAR(100) NOT NULL,
    forecast_date DATE NOT NULL,
    expected_value DECIMAL(15, 2) NOT NULL,
    confidence_score DECIMAL(5, 2) NOT NULL,
    explanation_json JSON NULL,
    model_version VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

-- KPI metric metrics table
CREATE TABLE kpi_metrics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15, 2) NOT NULL,
    recorded_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);

-- ML Model feature parameters registry table
CREATE TABLE ml_models (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    uuid VARCHAR(36) UNIQUE NOT NULL,
    tenant_id BIGINT NOT NULL,
    model_name VARCHAR(150) NOT NULL,
    version VARCHAR(50) NOT NULL,
    metrics_json JSON NULL,
    feature_importance_json JSON NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'inactive',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);
```

---

## Part 3: API Changelog (Phase 6)

The following versioned REST endpoints have been added:
*   `GET /api/v1/analytics/kpis` -> Aggregates operational business metrics (ARR, CSAT, Win Rate, total revenue).
*   `GET /api/v1/analytics/forecast` -> Simulates machine learning forecast model predictions (returns confidence and SHAP parameters).
*   `POST /api/v1/analytics/templates` -> Registers a custom dynamic report template.
*   `GET /api/v1/analytics/templates` -> Lists report templates.

---

## Part 4: Git Commit Message (Conventional Commits)

```text
feat(analytics): implement KPI engine, forecasting calculations, and report builders

- Add ReportTemplate, SavedReport, ForecastModel, KPIMetric, and MLModelMetadata entities
- Implement SqlAlchemy repositories and Unit of Work interfaces for Phase 6
- Add GetKPISummaryQuery and GenerateForecastQuery CQRS query handlers
- Register /analytics sub-router endpoints under versioned /api/v1 path
- Expose validation DTO schemas and run compiler syntax verification checks

Closes #1025
```
