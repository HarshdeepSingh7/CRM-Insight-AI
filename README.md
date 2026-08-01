# 🚀 CRM Insight AI
### AI-Powered Enterprise Customer Relationship Management & Analytics Platform

![React](https://img.shields.io/badge/React-19-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![TypeScript](https://img.shields.io/badge/TypeScript-5.x-blue)
![Python](https://img.shields.io/badge/Python-3.12-yellow)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![License](https://img.shields.io/badge/License-MIT-green)

CRM Insight AI is a full-stack enterprise CRM platform that helps organizations manage the complete customer lifecycle—from lead generation to sales, billing, customer support, analytics, and AI-powered business intelligence.

Built using **React**, **FastAPI**, **SQLAlchemy**, **MySQL**, **Redis**, **RabbitMQ**, and **Docker**, the project follows **Clean Architecture** to ensure scalability, maintainability, and separation of concerns.

---

# ✨ Features

## 👥 Customer Relationship Management

- Customer Management (CRUD)
- Company Management
- Customer Activity Timeline
- Customer Search & Filters
- Duplicate Customer Merge
- Customer Profile Management

---

## 💼 Sales Pipeline

- Lead Management
- Deal Management
- Sales Pipeline
- Kanban Board
- Stage Transition
- Opportunity Tracking
- Revenue Tracking

---

## 📄 Billing & Finance

- Invoice Generation
- Payment Recording
- Revenue Dashboard
- Outstanding Invoice Tracking

---

## 🎫 Customer Support

- Support Ticket Management
- Ticket Replies
- Internal Notes
- SLA Tracking
- Customer Health Score

---

## 📊 Analytics & Business Intelligence

- Executive Dashboard
- KPI Monitoring
- Revenue Analytics
- Sales Forecasting
- Customer Growth Reports
- Interactive Charts

---

## 🤖 AI Business Copilot

- AI Chat Assistant
- Natural Language Queries
- Safe SQL Generation
- Action Approval Workflow
- AI Observability

---

## 🔐 Authentication & Security

- JWT Authentication
- Refresh Tokens
- Role-Based Access Control (RBAC)
- Permission Management
- Secure API Endpoints

---

## ⚙️ Enterprise Features

- Docker Support
- Redis Caching
- RabbitMQ Messaging
- REST APIs
- Swagger Documentation
- Clean Architecture
- Repository Pattern
- Unit of Work Pattern

---

# 🏗️ Architecture

The project follows **Clean Architecture**.

```
Frontend (React + TypeScript)
            │
            ▼
      FastAPI REST API
            │
─────────────────────────────────
Presentation Layer
─────────────────────────────────
Application Layer
─────────────────────────────────
Domain Layer
─────────────────────────────────
Infrastructure Layer
─────────────────────────────────
MySQL | Redis | RabbitMQ
```

---

# 🛠️ Tech Stack

## Frontend

- React 19
- TypeScript
- Vite
- Tailwind CSS
- Axios
- React Context API

## Backend

- FastAPI
- Python
- SQLAlchemy
- Pydantic
- JWT Authentication

## Database

- MySQL

## DevOps

- Docker
- Docker Compose
- Kubernetes Ready
- GitHub Actions

## Messaging & Cache

- Redis
- RabbitMQ

## AI

- OpenAI Ready
- Ollama Ready
- AI SQL Agent
- Prompt Templates

---

# 📂 Project Structure

```
CRMInsightAI
│
├── backend/
│   ├── app/
│   │   ├── domain/
│   │   ├── application/
│   │   ├── infrastructure/
│   │   ├── presentation/
│   │   └── schemas/
│
├── frontend/
│   ├── src/
│   ├── services/
│   ├── providers/
│   └── components/
│
├── docker/
├── .github/
└── README.md
```

---

# 🚀 Running the Project

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/CRMInsightAI.git
```

---

## Backend

```bash
cd backend

python -m venv .venv

.venv\Scripts\activate

pip install -r requirements.txt

python -m uvicorn app.main:app --reload
```

Backend runs on

```
http://localhost:8000
```

Swagger

```
http://localhost:8000/docs
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend runs on

```
http://localhost:5173
```

---

# 📸 Screenshots

## Login

> Add Screenshot Here

---

## Dashboard

> Add Screenshot Here

---

## Customer Management

> Add Screenshot Here

---

## Sales Pipeline

> Add Screenshot Here

---

## Analytics Dashboard

> Add Screenshot Here

---

## AI Copilot

> Add Screenshot Here

---

# 🔮 Future Enhancements

- Email Automation
- AI Voice Assistant
- Mobile Application
- Multi-Tenant SaaS
- WebSocket Notifications
- Predictive Customer Churn
- AI Recommendation Engine

---

# 📚 Learning Outcomes

This project helped me gain practical experience in:

- Full Stack Development
- FastAPI
- React
- TypeScript
- SQLAlchemy
- REST API Development
- Clean Architecture
- Repository Pattern
- JWT Authentication
- Docker
- Redis
- RabbitMQ
- Enterprise Software Design

---

# 👨‍💻 Author

**Harshdeep Singh**

LinkedIn:
https://linkedin.com/in/harshdeep-singh001/

GitHub:
https://github.com/HarshdeepSingh7

---

# ⭐ If you like this project

Please consider giving it a ⭐ on GitHub.
