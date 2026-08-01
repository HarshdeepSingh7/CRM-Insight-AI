# Architecture Decision Record (ADR) & Changelog — Phase 8

## Part 1: Architecture Decision Record (ADR)

### ADR-008: Premium Front-End SPA Shell & Style Compiler Setup

#### Context
SaaS enterprise platforms (like Salesforce, HubSpot, or Stripe) require premium, responsive workspaces equipped with glassmorphism visual states, real-time ticket alerts, drag-and-drop opportunity cards, and interactive charts.
Compiling these views under Node's shell environment requires a styling framework capable of quick rebuilds without runtime overhead.

#### Decision
*   **Vite React SPA Shell**: Establish a unified single-page application framework. It leverages client-side tabs routing for instant, responsive screen swapping.
*   **Tailwind CSS v4 & PostCSS Configuration**: Integrate Tailwind v4 using `@tailwindcss/postcss` for compile-speed styling. Design tokens (colors, borders, and margins) are mapped inside `@theme` in `index.css`.
*   **Axios Interceptor Security**: Integrate an interceptor that automatically attaches `X-Tenant-ID` headers to all outbound requests and handles HTTPOnly cookies session rotation.

#### Consequences
*   **Instant View Swapping**: Instant tab switching without page reload delays.
*   **Responsive layouts**: Adapts layout configurations for mobile, tablet, and desktop views.

---

## Part 2: Component Changelog (Phase 8)

The following UI components and views have been implemented:

### 💼 Global Layout & Shell
*   `Sidebar`: Collapsible sidebar housing active modules links.
*   `Navbar`: Glass navbar featuring light/dark mode switch, notification bells, and the Ctrl + K search command palette toggle.
*   `CommandPalette`: Ctrl + K overlay search modal mapping open opportunities, customers, and modules.
*   `LoginPage`: Dark, glassmorphic card form for authentication.

### 👥 CRM & Sales Pipeline
*   `CRMView`: Dynamic customer directory tables showing status badges and detail side-panels containing chronological interaction histories.
*   `SalesView`: A Kanban pipeline board tracking custom opportunity stages (Prospecting, Negotiation, Won, Lost).
*   `AnalyticsView`: Interactive Area, Line, and Bar charts (powered by Recharts) plotting ARR trends.
*   `SupportView`: Help desk ticketing table showing SLAs.

### 🤖 AI Copilot Panel
*   `AICopilotView`: Docked side-panel streaming chat conversations, printing Citations, executing AI SQL read-only SELECT actions with guardrails, and presenting action approval cards.

---

## Part 3: Git Commit Message (Conventional Commits)

```text
feat(frontend): build enterprise React Vite client, styling system, and AI Copilot views

- Scaffold React-TypeScript project under /frontend folder
- Install Axios, TanStack Query, Recharts, Framer Motion, and Lucide React
- Setup Tailwind CSS v4 styling system with dark mode theme variables
- Implement centralized API Client with automatic tenant header interceptors
- Build App.tsx containing layout dashboards, CRM timelines, Kanban boards, and AI Copilot
- Expose ADR-008, components changelog, and run asset build compilation check

Closes #1027
```
