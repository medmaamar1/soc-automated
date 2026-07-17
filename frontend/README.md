# SOC Automated Frontend

Next.js 14 (App Router) dashboard for real-time security monitoring, threat detection, and AI-driven SOC assistance.

## Features

| Page | Route | Description |
|------|-------|-------------|
| Security Overview | `/` | Live KPIs, alert volume charts, severity breakdowns, MTTR, agent health, top rules |
| Alerts | `/alerts` | Real-time SSE streaming, filtering, pagination, ML prediction badges |
| Incidents | `/incidents` | Queue management, severity classification, analyst feedback (upvote/downvote/comment) |
| Agents | `/agents` | Status, inventory drawer (CPU, RAM, OS, packages, processes), syscheck, rootcheck, vulns, SCA |
| MITRE ATT&CK | `/mitre` | Tactic/technique visualization, mapped alerts |
| Log Explorer | `/logs` | Full-text search, filter by agent/rule/severity, time range, export |
| Rule Tester | `/rules` | Browse rules, test log samples against rules |
| User Management | `/users` | CRUD with roles (admin, analyst, readonly, guest) |
| Trends | `/trends` | Historical charts (1h, 24h, 7d, 30d, 90d) |
| SCA | `/sca` | CIS benchmark compliance, per-policy pass/fail drill-down to individual checks |
| Settings | `/settings` | Theme, notifications, integrations, branding |

## AI Assistant

- Chat sidebar with 6 analyst personas
- Groq-powered agent with 24 tools (17 read + 7 write with confirmation)
- Configurable model settings (API key, temperature, max tokens)
- Rule explainer: click the spark button on any top rule → AI analyzes it

## Quick Start

```bash
# Docker (from project root)
docker compose up frontend -d

# Local dev
npm install
npm run dev
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `BACKEND_URL` | `http://localhost:8000` | Backend API URL (Docker: `http://backend:8000`) |
| `NEXT_PUBLIC_BACKEND_URL` | — | Exposed at `/settings` → About section (optional) |

The proxy rewrite rule in `next.config.js` forwards `/api/*` requests to `BACKEND_URL`.

## Dependencies

- `next@14.2.5`, `react@18.2.0`, `react-dom@18.2.0`
- `react-markdown@^10.1.0`, `remark-gfm@^4.0.1` (for chat markdown rendering)
- Fonts: Plus Jakarta Sans, Orbitron, Share Tech Mono (from @fontsource)
- Dev: TypeScript, ESLint, Jest, Testing Library

## Ports

| Port | Service |
|------|---------|
| `3000` | Frontend (Next.js dev server) |
