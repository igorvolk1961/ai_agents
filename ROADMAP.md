## AI Agent System Roadmap (Next Steps)

### 1) Stabilization and UX
- Align logs/messages and errors across agents/tools
- Verify Windows paths/encoding and file save flows
- Add minimal CLI flags to main_ai.py (task text, log level)

### 2) Orchestrator and Tools
- Keep OrchestratorAgent tool-first behavior (no invented data)
- Curate ORCHESTRATOR_TOOLS: only data-acquisition + orchestration tools
- Expose “optional” tools via feature flags (dummy/tools not required)

### 3) AI Agents Catalog
- Only real AI-agents with system prompts in `ai_agents/`
- Helper services (no LLM) in `ai_agents/helpers/`
- Writers: GenerateWorkPermitAgent, GenerateDeviationReportAgent (done) — template ready for new docs

### 4) Document Schemas and Templates
- Introduce `schemas/` for JSON schemas of documents (permit, report, future docs)
- Introduce `templates/` for text/markdown templates (filled by agents)
- Validate generated content against schemas before saving

### 5) Knowledge and Data Access
- Unify data inputs as WorkContext (date, weather, schedule, regulations)
- Standardize errors: document_not_found, data_unavailable
- Prepare RAG interface abstraction for future sources

### 6) Construction Pipeline Evolution
- Keep `ConstructionManager` as service (no LLM)
- Add plug-in steps for alternative analyses/deciders
- Optional: split analyze vs decide vs generate stages as discrete tools

### 7) Testing and Quality
- Add golden prompts for critical flows (permit, deviation report)
- Unit tests for tools (pure functions) and helpers
- Light integration test for OrchestratorAgent end-to-end

### 8) Observability
- Structured logging fields (agent, tool, latency, token stats)
- Minimal metrics: request count, tool_calls, failures

### 9) Security and Limits
- Centralize LLM limits (tokens, temperature, timeouts) in `data/llm_config.json`
- Input/output sanitization for tools; schema validation before save

### 10) Environments and Config
- Profiles for dev/stage/prod in `data/llm_config.*.json`
- Switch profile via env var/CLI flag

### 11) Entry Points and CLI
- main_ai.py: accept task, optional profile, optional dry-run
- Optional: separate entry for batch tasks/testing

### 12) Diagrams and Docs
- Keep `diagrams/` in sync with code names
- Add `docs/` with brief agent/tool catalog and data contracts

---
Short-term priorities: 1, 2, 3, 4, 6 (minimal), 7 (smoke), 9 (limits), 12.

