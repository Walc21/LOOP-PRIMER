# Histórico evolutivo e atualizações de sessão — article-loop

> Gerado por `scripts/ai_history.py`. O histórico Git e os ADRs são reconstruídos; as atualizações de sessão vêm do ledger append-only `docs/ai_sessions.jsonl`.

## Baseline registrado

- Fingerprint das fontes: `52812cd02773b53fe30154537f9094fba63c5e1c89f83ffda7c5a3014ae1e689`
- Registrado em: `2026-12-26T21:44:28Z`
- Git: branch `feat/adr138-s60-expansao-tarefas`, HEAD `f26cea919609`
- Arquivos relevantes: 448

## Evolução reconstruída do versionamento

| Marco | Intervalo | Commits | Evolução inferida | Áreas tocadas |
|---|---:|---:|---|---|
| M0/M0.5 | 2026-08-12 | 1 | Auditoria de compatibilidade, segurança e fixação da arquitetura canônica. | AGENTS.md, PLANS.md, docs/architecture.md, docs/compatibility.md, docs/decisions.md |
| M0.6 | 2026-08-12 | 1 | Completude de paths e ordem transacional do pipeline. | PLANS.md, docs/architecture.md, docs/decisions.md |
| M1/M1.1 | 2026-08-13 | 1 | Scaffold, catálogo de papéis e contratos condicionais em JSON Schema. | .gitignore, .prime/agent/APPEND_SYSTEM.md, .prime/agent/prompts/.gitkeep, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/… |
| M2 | 2026-08-13 | 4 | Máquina de estados, event log encadeado, replay e recuperação durável. | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/arti… |
| M3 | 2026-08-13..2026-09-07 | 8 | Ingestão PDF/ZIP offline, preservação do original e baseline v0000. | .gitignore, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/ingestion.p… |
| sem marco explícito | 2026-08-13..2026-12-26 | 238 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .env.example, .github/ISSUE_TEMPLATE/bug_report.md, .github/ISSUE_TEMPLATE/feature_request.md, .github/copilot-instructions.md, .github/dependabot.yml, .github/pull_request_templa… |
| M4 | 2026-08-13..2026-12-08 | 4 | Prompts imutáveis, overlays e compilação content-addressed dos 21 papéis. | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/prompts.py, .prime/handoffs/04_para_05.md, PLANS.md, control/fixtu… |
| M5 | 2026-08-13..2026-08-14 | 4 | Blackboard, grafo de impacto, views fechadas e ativação esparsa. | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/arti… |
| M6 | 2026-08-14..2026-12-08 | 21 | Orquestração RLM hierárquica reentrante por receipts duráveis. | .gitignore, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/adapters.py… |
| M7 | 2026-08-14..2026-12-08 | 9 | Síntese, merge isolado, challenger write-once e 13 gates locais. | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/claim_source.py, .prime/agent/skills/article-loop/src/article_loop… |
| M8 | 2026-08-27..2026-09-01 | 3 | Júri externo cego, inversão consistente e meta-revisão. | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/handoffs/08_para_09.md, PLANS.md, control/te… |
| M9 | 2026-08-28..2026-09-01 | 5 | Diagnóstico determinístico de progresso e refoco reversível. | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/diagnosis.py, .prime/agent/skills/article-loop/src/article_loop/ev… |
| M8/M9 | 2026-09-01 | 1 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | bin/bootstrap-deps.sh, bin/check.sh, bin/preflight.sh, bin/start-prime.sh, scripts/01_external_evaluator.py, scripts/02_stagnation_detector.py, scripts/03_refocus_generator.py |
| M0 | 2026-09-01 | 1 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | config/roles/M00.yaml, config/roles/S10.yaml, config/roles/S20.yaml, config/roles/S30.yaml, config/roles/S40.yaml, config/roles/S50.yaml, config/roles/W11.yaml |
| M2/M3 | 2026-09-01 | 1 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | control/test_m2_durable_state.py, control/test_m3_ingestion.py |
| M4/M5 | 2026-09-01 | 1 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | control/test_m4_prompts.py, control/test_m5_blackboard_activation.py |
| M10 | 2026-09-02..2026-09-03 | 2 | Política de compensação, decisão canônica e finalizador transacional. | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/diagnosis.py, .prime/ag… |
| M10.1 | 2026-09-03 | 1 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| M11 | 2026-09-03 | 2 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .prime/agent/APPEND_SYSTEM.md, .prime/agent/prompts/article-bootstrap.md, .prime/agent/prompts/article-checkpoint.md, .prime/agent/prompts/article-finalize.md, .prime/agent/prompt… |
| M12 | 2026-09-03..2026-12-08 | 4 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.p… |
| M12.5 | 2026-09-03..2026-09-04 | 9 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .github/workflows/ci.yml, .gitignore, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/sr… |
| M13 | 2026-09-04..2026-09-05 | 4 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .github/workflows/ci.yml, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_lo… |
| M13.1 | 2026-09-05 | 3 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/evalu… |
| M13.2 | 2026-09-06 | 4 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/agent/skills/article-loop/src/article_loop/e… |
| M14 | 2026-09-06 | 2 | Inferida dos assuntos dos commits; consulte a tabela exata abaixo. | .gitignore, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/articl… |

### Commits exatos

| Commit | Data | Marco | Assunto | Arquivos principais |
|---|---:|---|---|---|
| `cd508338e` | 2026-08-12 | M0/M0.5 | docs: checkpoint Marco 0 e 0.5 | AGENTS.md, PLANS.md, docs/architecture.md, docs/compatibility.md, docs/decisions.md |
| `e52a76dc0` | 2026-08-12 | M0.6 | docs: checkpoint Marco 0.6 | PLANS.md, docs/architecture.md, docs/decisions.md |
| `cf364b0b4` | 2026-08-13 | M1/M1.1 | feat: checkpoint M1 and M1.1 | .gitignore, .prime/agent/APPEND_SYSTEM.md, .prime/agent/prompts/.gitkeep, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/… |
| `dcdde49a2` | 2026-08-13 | M2 | feat: add durable state core for M2 | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/state_machine.py, .prime/agent/skills/article-loop/src/article_loo… |
| `3d2120be3` | 2026-08-13 | M2 | fix: complete M2 durable state recovery | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/article-loop/src/article_loop/state_machine.py, .prime/agent/skills… |
| `f2d84a43b` | 2026-08-13 | M2 | fix: harden M2 replay and event commits | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/store.py, .prime/handoffs/02_para_03.md, PLANS.md, control/test_m2_durable_state.py, d… |
| `fce02113e` | 2026-08-13 | M2 | fix: enforce M2 event schema contract | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/store.py, .prime/handoffs/02_para_03.md, PLANS.md, control/test_m2_durable_state.py, d… |
| `5786c542b` | 2026-08-13 | M3 | feat: implement M3 PDF ingestion baseline | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, .prime/ha… |
| `a8f44959f` | 2026-08-13 | M3 | fix: harden m3 ingestion recovery | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, .prime/handoffs/03_para_04.md, PLANS.md, README.md, config/gates.yaml |
| `804258504` | 2026-08-13 | M3 | fix: finalize M3 ingestion durability | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, .prime/handoffs/03_para_04.md, PLANS.md, control/test_m3_ingestion.py, d… |
| `246c93164` | 2026-08-13 | M3 | fix: bind source zip to M3 identity | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, .prime/handoffs/03_para_04.md, PLANS.md, control/test_m3_ingestion.py, d… |
| `bdc766cc4` | 2026-08-13 | sem marco explícito | fix: preserve rejected source zip provenance | .prime/agent/skills/article-loop/src/article_loop/ingestion.py, .prime/handoffs/03_para_04.md, PLANS.md, control/test_m3_ingestion.py |
| `9c35b37b7` | 2026-08-13 | M3 | Add local environment bootstrap | PLANS.md, README.md, bin/bootstrap-deps.sh, docs/decisions.md |
| `31d71caab` | 2026-08-13 | M4 | feat: implement M4 prompt contracts | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/prompts.py, .prime/handoffs/04_para_05.md, PLANS.md, control/fixtu… |
| `644d85983` | 2026-08-13 | M4 | fix: harden M4 prompt contracts | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/prompts.py, .prime/handoffs/04_para_05.md, PLANS.md, control/fixtu… |
| `de3da679a` | 2026-08-13 | M4 | fix: contain M4 schema paths | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/prompts.py, .prime/handoffs/04_para_05.md, PLANS.md, control/test_… |
| `4fde20a67` | 2026-08-13 | M5 | feat: implement M5 operational planner | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/arti… |
| `a35abecf0` | 2026-08-13 | M5 | fix: harden M5 operational planner | .prime/agent/skills/article-loop/src/article_loop/activation.py, .prime/agent/skills/article-loop/src/article_loop/blackboard.py, .prime/handoffs/05_para_06.md, PLANS.md, control/… |
| `72bec3424` | 2026-08-14 | M5 | fix: restore canonical M5 packet planning | .prime/agent/skills/article-loop/src/article_loop/activation.py, .prime/handoffs/05_para_06.md, PLANS.md, control/test_m5_blackboard_activation.py, docs/decisions.md |
| `d141f8e65` | 2026-08-14 | M5 | fix: preserve M5 cycle-zero critical coverage | .prime/agent/skills/article-loop/src/article_loop/activation.py, .prime/handoffs/05_para_06.md, PLANS.md, control/test_m5_blackboard_activation.py, docs/decisions.md |
| `ec1d8573e` | 2026-08-14 | M6 | feat: implement M6 RLM orchestration | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/age… |
| `43b1a6d6c` | 2026-08-14 | M6 | fix: harden M6 durable orchestration | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/age… |
| `17dda2af9` | 2026-08-14 | M6 | fix: close M6 orchestration invariants | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, .prime… |
| `325a47271` | 2026-08-14 | M6 | fix(m6): reconcile frozen receipts and canonical transitions | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, .prime/handoffs/06_para_07.md, PLANS.md, control/test_m6_orchestration.py |
| `d4e1d141a` | 2026-08-14 | M6 | fix(m6): validate checkpoints and frozen retries | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, .prime/handoffs/06_para_07.md, PLANS.md, control/test_m6_orchestration.py, docs/decisions.md |
| `d31838d7b` | 2026-08-14 | M6 | fix(m6): close activation plan validation | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, .prime/handoffs/06_para_07.md, PLANS.md, control/test_m6_orchestration.py, docs/decisions.md |
| `f5ec8ae58` | 2026-08-14 | M6 | fix(m6): accept impact-only W53 checkpoints | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, .prime/handoffs/06_para_07.md, PLANS.md, control/test_m6_orchestration.py, docs/decisions.md |
| `6f9e8b294` | 2026-08-14 | M7 | feat(m7): add local synthesis merge and gates | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthe… |
| `e619f8616` | 2026-08-14 | M7 | fix(m7): harden synthesis manifests and gates | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py, .prime/handoffs/07_para_08.md, PLANS.md, config/schemas… |
| `39d2e5a3d` | 2026-08-14 | M7 | fix(m7): close synthesis and gate integrity gaps | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py, .prime/handoffs/07_para_08.md, PLANS.md, control/test_m… |
| `a571d4a16` | 2026-08-14 | M7 | fix(m7): enforce canonical receipts and gates | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py, 07_para_08.md, PLANS.md, config/gates.yaml, config/sche… |
| `eec32aa19` | 2026-08-14 | M7 | fix(m7): close final gate and publication gaps | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py, .prime/handoffs/07_para_08.md, 07_para_08.md, PLANS.md,… |
| `f8264d61a` | 2026-08-27 | M8 | feat(m8): implement blind external jury evaluation and meta-review | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/handoffs/08_para_09.md, PLANS.md, control/te… |
| `765aac3e4` | 2026-08-28 | M9 | feat(m9): implement diagnosis and harden evaluation | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/diagnosis.py, .prime/agent/skills/article-loop/src/article_loop/ev… |
| `907af5057` | 2026-08-28 | M9 | fix(m9): recompute published diagnosis semantics | .prime/agent/skills/article-loop/src/article_loop/diagnosis.py, .prime/handoffs/08_para_09.md, .prime/handoffs/09_para_10.md, PLANS.md, control/test_m9_diagnosis.py, docs/decision… |
| `f9111838d` | 2026-09-01 | sem marco explícito | feat: initialize LOOP-PRIMER with CI workflows, community standards, and AI context layer | .github/ISSUE_TEMPLATE/bug_report.md, .github/ISSUE_TEMPLATE/feature_request.md, .github/pull_request_template.md, .github/workflows/ci.yml, .gitignore, .prime/agent/APPEND_SYSTEM… |
| `d1c6e571b` | 2026-09-01 | sem marco explícito | feat: initialize repository with README.md | README.md |
| `cf8b5845f` | 2026-09-01 | sem marco explícito | feat: add community standards, CI workflow, and initial project configuration | .github/ISSUE_TEMPLATE/bug_report.md, .github/ISSUE_TEMPLATE/feature_request.md, .github/pull_request_template.md, .github/workflows/ci.yml, .gitignore, CLAUDE.md |
| `947ee3a68` | 2026-09-01 | sem marco explícito | chore: initialize workspace and runtime directory sentinels | artifacts/extracted/.gitkeep, artifacts/original/.gitkeep, artifacts/rendered/.gitkeep, input/inbox/.gitkeep, logs/.gitkeep, prompts/immutable/.gitkeep |
| `327588161` | 2026-09-01 | sem marco explícito | feat(prompts): add immutable system prompts and role overlays | prompts/immutable/M00.md, prompts/immutable/S10.md, prompts/immutable/S20.md, prompts/immutable/S30.md, prompts/immutable/S40.md, prompts/immutable/S50.md |
| `06fce0af9` | 2026-09-01 | M8/M9 | feat(scripts): add M8-M9 CLI tools, finalizer, and preflight entrypoints | bin/bootstrap-deps.sh, bin/check.sh, bin/preflight.sh, bin/start-prime.sh, scripts/01_external_evaluator.py, scripts/02_stagnation_detector.py |
| `530e77df8` | 2026-09-01 | sem marco explícito | feat(ai): add deterministic AI context and history handoff utilities | scripts/ai_context.py, scripts/ai_handoff_common.py, scripts/ai_history.py |
| `87994b367` | 2026-09-01 | sem marco explícito | feat(config): add system, budgets, gates, and evaluation rubrics configuration | config/budgets.yaml, config/gates.yaml, config/rubrics/evaluation.yaml, config/system.yaml |
| `c7d5c2741` | 2026-09-01 | M0 | feat(config): add 21 specialized role definitions for M00, S10-S50, W11-W53 | config/roles/M00.yaml, config/roles/S10.yaml, config/roles/S20.yaml, config/roles/S30.yaml, config/roles/S40.yaml, config/roles/S50.yaml |
| `ae6986c08` | 2026-09-01 | sem marco explícito | feat(schemas): add JSON schemas for agent proposals, tasks, candidates, and decisions | config/schemas/agent-proposal.schema.json, config/schemas/agent-task.schema.json, config/schemas/candidate-manifest.schema.json, config/schemas/decision.schema.json, config/schema… |
| `1dc5ef4d9` | 2026-09-01 | sem marco explícito | feat(schemas): add JSON schemas for verdicts, math verifications, and finalization receipts | config/schemas/finalization-receipt.schema.json, config/schemas/gate-report.schema.json, config/schemas/jury-verdict.schema.json, config/schemas/math-evidence.schema.json, config/… |
| `850ada2d5` | 2026-09-01 | sem marco explícito | feat(core): add state_machine, store, and ingestion modules | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, .prime/agent/skills/article-loop/src/article_loop/st… |
| `7af5f15d6` | 2026-09-01 | sem marco explícito | feat(core): add prompts, blackboard, activation, and adapters modules | .prime/agent/skills/article-loop/src/article_loop/activation.py, .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/agent/skills/article-loop/src/article_loop/b… |
| `8ba877668` | 2026-09-01 | sem marco explícito | feat(core): add synthesis merge and 13 deterministic gates verifiers | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py |
| `ab0ae8ddc` | 2026-09-01 | sem marco explícito | feat(core): add hierarchical RLM orchestrator with durable receipts | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py |
| `c7c8ea368` | 2026-09-01 | M8 | feat(core): add M8 external blind evaluation engine | .prime/agent/skills/article-loop/src/article_loop/evaluation.py |
| `6114bf52f` | 2026-09-01 | M9 | feat(core): add M9 deterministic stagnation diagnosis engine | .prime/agent/skills/article-loop/src/article_loop/diagnosis.py |
| `6d4a905cf` | 2026-09-01 | M9 | feat(core): add M9 reversible CAS prompt refocus generator | .prime/agent/skills/article-loop/src/article_loop/refocus.py |
| `a2eae2076` | 2026-09-01 | sem marco explícito | docs(prime): add skill definitions and technical handoff milestones | .prime/agent/APPEND_SYSTEM.md, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/pyproject.toml, .prime/handoffs/02_para_03.md, .prime/handoffs/03_para_0… |
| `b74ba4c44` | 2026-09-01 | sem marco explícito | test(control): add fixtures and AI handoff verification tests | control/__init__.py, control/fixtures/m4/agent_proposal.json, control/fixtures/m4/agent_task.json, control/fixtures/m4/department_packet.json, control/fixtures/m4/prompt-snapshots… |
| `1573b6edf` | 2026-09-01 | sem marco explícito | test(control): add 20 schema contracts and state transition test suite | control/test_contracts.py |
| `aa15902f2` | 2026-09-01 | sem marco explícito | fix(scripts): remove stray backslash in ai_context.py test parser | scripts/ai_context.py |
| `ceb5ff7a6` | 2026-09-01 | M2/M3 | test(control): add M2 durable state and M3 ingestion test suites | control/test_m2_durable_state.py, control/test_m3_ingestion.py |
| `f5983ab2b` | 2026-09-01 | M4/M5 | test(control): add M4 prompt compilation and M5 activation test suites | control/test_m4_prompts.py, control/test_m5_blackboard_activation.py |
| `99b9bbf3c` | 2026-09-01 | M6 | test(control): add M6 orchestration and durable journal test suite | control/test_m6_orchestration.py |
| `440941468` | 2026-09-01 | M7 | test(control): add M7 synthesis merge and gates validation test suite | control/test_m7_synthesis_gates.py |
| `7a3e2e452` | 2026-09-01 | M8 | test(control): add M8 external blind evaluation test suite | control/test_m8_evaluation.py |
| `97a7b4a47` | 2026-09-01 | M9 | test(control): add M9 deterministic stagnation diagnosis test suite | control/test_m9_diagnosis.py |
| `4a588d729` | 2026-09-01 | sem marco explícito | docs(core): add architecture overview and Prime compatibility guides | docs/architecture.md, docs/compatibility.md |
| `48d518601` | 2026-09-01 | sem marco explícito | docs(adrs): add comprehensive architectural decision records (ADRs 001-024) | docs/decisions.md |
| `1ba3e0e33` | 2026-09-01 | sem marco explícito | docs(ai): add AI session history, jsonl ledger, and snapshot | docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `a3ffaa9d5` | 2026-09-01 | sem marco explícito | docs(spec): add AGENTS operational policy and PLANS milestone roadmap | AGENTS.md, PLANS.md |
| `af1b3d264` | 2026-09-01 | sem marco explícito | docs(ai): add consolidated AI_CONTEXT snapshot | AI_CONTEXT.md |
| `bb04d9803` | 2026-09-01 | sem marco explícito | fix(ai): reconcile tracked context with GitHub publication | .github/workflows/ci.yml, AI_CONTEXT.md, PLANS.md, README.md, control/test_ai_handoff.py, docs/AI_HISTORY.md |
| `f6bb6259a` | 2026-09-01 | sem marco explícito | chore(git): reconcile local and GitHub histories |  |
| `ff09de79c` | 2026-09-01 | sem marco explícito | docs(ai): record GitHub publication handoff | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `42ac80fa9` | 2026-09-01 | sem marco explícito | chore: sync CI workflows, schemas, requirements, and runtime sentinels | .github/workflows/ci.yml, .prime/agent/prompts/.gitkeep, bin/preflight.sh, config/schemas/decision.schema.json, requirements-dev.txt |
| `18773d774` | 2026-09-01 | sem marco explícito | feat(scripts): sync deterministic AI context and history handoff utilities | scripts/ai_context.py, scripts/ai_handoff_common.py, scripts/ai_history.py |
| `dd70d1179` | 2026-09-01 | sem marco explícito | feat(core): sync ingestion, activation, and adapters modules | .prime/agent/skills/article-loop/src/article_loop/activation.py, .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/agent/skills/article-loop/src/article_loop/i… |
| `998f5c41f` | 2026-09-01 | sem marco explícito | feat(core): sync synthesis, gates, and refocus modules | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/refocus.py, .prime/agent/skills/article-loop/src/article_loop/synthes… |
| `00dbd9ad0` | 2026-09-01 | sem marco explícito | feat(core): sync hierarchical RLM orchestrator | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py |
| `586ddcad9` | 2026-09-01 | sem marco explícito | feat(core): sync blind evaluation and meta-review engine | .prime/agent/skills/article-loop/src/article_loop/evaluation.py |
| `fd23224d1` | 2026-09-01 | sem marco explícito | feat(core): sync stagnation diagnosis engine | .prime/agent/skills/article-loop/src/article_loop/diagnosis.py |
| `f2bbcf3aa` | 2026-09-01 | sem marco explícito | test(control): sync tests for handoff, durable state, ingestion, prompts | control/test_ai_handoff.py, control/test_m2_durable_state.py, control/test_m3_ingestion.py, control/test_m4_prompts.py |
| `e3df0df8c` | 2026-09-01 | sem marco explícito | test(control): sync tests for activation, orchestration, synthesis/gates | control/test_m5_blackboard_activation.py, control/test_m6_orchestration.py, control/test_m7_synthesis_gates.py |
| `74ff710f6` | 2026-09-01 | sem marco explícito | test(control): sync test suite for blind evaluation | control/test_m8_evaluation.py |
| `e8eecce95` | 2026-09-01 | sem marco explícito | test(control): sync test suite for stagnation diagnosis | control/test_m9_diagnosis.py |
| `80ae9c8fd` | 2026-09-01 | sem marco explícito | docs(spec): sync AGENTS, CLAUDE, PLANS, and README | AGENTS.md, CLAUDE.md, PLANS.md, README.md |
| `7a6312210` | 2026-09-01 | sem marco explícito | docs(arch): sync architecture overview, compatibility, and ADRs | docs/architecture.md, docs/compatibility.md, docs/decisions.md |
| `b0600ac1e` | 2026-09-01 | sem marco explícito | docs(ai): sync session ledger, history and snapshot handoff | docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `fae5d251d` | 2026-09-01 | sem marco explícito | docs(ai): sync AI context snapshot | AI_CONTEXT.md |
| `929ad97f2` | 2026-09-02 | sem marco explícito | chore(git): publish local updates to GitHub repository |  |
| `35e2f80be` | 2026-09-02 | sem marco explícito | fix(repo): separate GitHub and AI integration | .github/copilot-instructions.md, AI_CONTEXT.md, GEMINI.md, PLANS.md, README.md, control/test_ai_handoff.py |
| `051f969db` | 2026-09-02 | sem marco explícito | fix(ci): restore GitHub Actions matrix | .github/workflows/ci.yml, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `35c1fa6f8` | 2026-09-02 | M10 | feat(m10): add deterministic decision finalizer | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/diagnosis.py, .prime/ag… |
| `9c598ba8a` | 2026-09-03 | M10 | feat(m10): harden finalization evidence and recovery | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/finalization.py, .prime/agent/skills/article-loop/src/article_loop/policy.py, AI_CONTE… |
| `1fec40893` | 2026-09-03 | M10.1 | chore(history): record M10.1 publication | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `87c26ae37` | 2026-09-03 | M11 | feat(m11): add local Prime Agent command integration | .prime/agent/APPEND_SYSTEM.md, .prime/agent/prompts/article-bootstrap.md, .prime/agent/prompts/article-checkpoint.md, .prime/agent/prompts/article-finalize.md, .prime/agent/prompt… |
| `af08c798d` | 2026-09-03 | M11 | chore(history): record M11 publication | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `e5eb78fbc` | 2026-09-03 | M12 | feat(m12): add durable budget observability | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent… |
| `dbf411c80` | 2026-09-03 | M12.5 | feat(m12.5): add deterministic inference routing | .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent… |
| `4961907ae` | 2026-09-03 | M12.5 | chore(history): record M12.5 publication | .prime/handoffs/12_5_para_13.md, AI_CONTEXT.md, PLANS.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `3858f0b94` | 2026-09-03 | M12.5 | chore(context): refresh M12.5 publication snapshot | AI_CONTEXT.md |
| `49fad01ca` | 2026-09-03 | M12.5 | fix(m12.5): normalize closed backend connections | .prime/agent/skills/article-loop/src/article_loop/inference_backends.py, .prime/handoffs/12_5_para_13.md, PLANS.md, control/test_m11_commands.py, control/test_m125_inference_routi… |
| `90c1e27b7` | 2026-09-03 | M12.5 | docs(m12.5): record green CI validation | .prime/handoffs/12_5_para_13.md, AI_CONTEXT.md, PLANS.md, README.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl |
| `ba316b50a` | 2026-09-03 | M12.5 | chore(context): refresh M12.5 CI snapshot | AI_CONTEXT.md |
| `e238b8891` | 2026-09-03 | M12.5 | feat(m12.5.1): add dual execution phase A | .github/workflows/ci.yml, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_lo… |
| `562cbbf28` | 2026-09-03 | M12.5 | chore(history): record M12.5.1 publication | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `007edeee5` | 2026-09-04 | M12.5 | feat(m12.5.1): promote proven routed inference path | .gitignore, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/art… |
| `b15526ef4` | 2026-09-04 | sem marco explícito | docs(ai): restore omitted security review session | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `e9cb259b5` | 2026-09-04 | M13 | feat(m13): prove offline system and delivery path | .github/workflows/ci.yml, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_lo… |
| `13fefd702` | 2026-09-04 | M13 | chore(context): finalize M13 local handoff | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `3d298da4a` | 2026-09-05 | M13 | Merge pull request #2 from Walc21/m13-system-delivery |  |
| `cadfafb88` | 2026-09-05 | M13.1 | wip(m13.1): preserve routed jury integration | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/agent/skills/article-loop/src/article_loop/i… |
| `ac49084f1` | 2026-09-05 | M13.1 | feat(m13.1): separate evaluator inference identity | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article_loop/rout… |
| `f08e1d2dc` | 2026-09-05 | M13.1 | docs(m13.1): close routed jury integration | AI_CONTEXT.md, PLANS.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/architecture.md |
| `ea2057cca` | 2026-09-05 | M13 | Merge pull request #3 from Walc21/m13-routed-jury-hardening |  |
| `27b836586` | 2026-09-05 | sem marco explícito | fix(ai-context): make session startup read-only | .github/copilot-instructions.md, .prime/agent/APPEND_SYSTEM.md, AGENTS.md, CLAUDE.md, GEMINI.md, PLANS.md |
| `f6c6b0562` | 2026-09-05 | sem marco explícito | docs(ai-context): publish read-only lifecycle checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `67910ec79` | 2026-09-05 | sem marco explícito | Merge pull request #4 from Walc21/chore/ai-context-lifecycle |  |
| `c7fee6b6b` | 2026-09-06 | M13.2 | feat(m13.2): harden structural execution boundaries | .prime/agent/skills/article-loop/src/article_loop/adapters.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/agent/skills/article-loop/src/article_loop/e… |
| `de9253491` | 2026-09-06 | M13.2 | Merge pull request #5 from Walc21/codex/m13.2-structural-hardening |  |
| `9176655e1` | 2026-09-06 | M13.2 | docs(m13.2): publish structural hardening checkpoint | AI_CONTEXT.md, PLANS.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/decisions.md |
| `816634ea4` | 2026-09-06 | M13.2 | Merge pull request #6 from Walc21/codex/m13.2.1-handoff |  |
| `e1daf66e9` | 2026-09-06 | M14 | feat(m14): add local control center | .gitignore, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/articl… |
| `fce6dfc0e` | 2026-09-06 | sem marco explícito | Merge pull request #7 from Walc21/codex/control-center |  |
| `9faed3499` | 2026-09-06 | sem marco explícito | Clarify canonical local control-center startup | .prime/agent/skills/article-loop/src/article_loop/control_center_static/index.html, .prime/agent/skills/article-loop/src/article_loop/control_center_static/styles.css, AI_CONTEXT.… |
| `ef39df85f` | 2026-09-06 | M14 | docs(readme): refresh M14 project overview | AI_CONTEXT.md, README.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `b406a9ded` | 2026-09-06 | sem marco explícito | fix(readme): retain handoff contract markers | AI_CONTEXT.md, README.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `ba90b7847` | 2026-09-06 | sem marco explícito | Merge pull request #8 from Walc21/codex/control-center-launcher |  |
| `edcba666e` | 2026-09-06 | M3 | feat(local): add isolated full-cycle entry and harden M3 | .gitignore, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, AI_CONTEXT.md, PLANS.md, control/test_local_loopback_full_cycle.py, control/test_m3_ingestion.py |
| `6ac799fac` | 2026-09-06 | sem marco explícito | docs(ai): checkpoint commit and PR publication | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `6753f0cd6` | 2026-09-06 | sem marco explícito | test(ci): make local cycle fixture self-contained | AI_CONTEXT.md, PLANS.md, control/test_local_loopback_full_cycle.py, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `3ae6ab7a6` | 2026-09-06 | sem marco explícito | Merge pull request #9 from Walc21/codex/local-loopback-full-cycle |  |
| `b16fb5205` | 2026-09-07 | sem marco explícito | docs: compact agent context routing | .github/copilot-instructions.md, .prime/agent/APPEND_SYSTEM.md, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/references/api-contracts.md, AGENTS.md,… |
| `2ff020dfe` | 2026-09-07 | sem marco explícito | Merge pull request #10 from Walc21/codex/lean-agent-context |  |
| `1e6f7d8e1` | 2026-09-07 | M3 | fix(m3): validate source readiness safely | .gitignore, .prime/agent/skills/article-loop/src/article_loop/ingestion.py, AI_CONTEXT.md, PLANS.md, control/test_ai_handoff.py, control/test_m3_ingestion.py |
| `58a2202cd` | 2026-09-07 | M3 | Merge pull request #11 from Walc21/codex/m3-real-source-ready |  |
| `6ff9267b3` | 2026-09-07 | M12 | fix(m12): harden routed execution readiness | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/infe… |
| `2db94e5a0` | 2026-09-07 | M12 | Merge pull request #12 from Walc21/codex/m12-execution-hardening |  |
| `8d7e5e020` | 2026-09-07 | M6 | feat(m6): add official single-task smoke | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/in… |
| `1a0e34a2b` | 2026-09-07 | M6 | Merge pull request #13 from Walc21/codex/m6-official-single-task-smoke |  |
| `4a22054bd` | 2026-09-07 | M6 | fix(m6): admit selected context before attempt | .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-loop/src/article_loop/m6_smoke.py, AI_CONTEXT.md, PLANS.md, config/schemas/m6-context-se… |
| `4a137bd83` | 2026-09-07 | M6 | Merge pull request #14 from Walc21/codex/m6-context-admission-hardening |  |
| `72e430606` | 2026-09-07 | M6 | fix(m6): bind authorization to ledger clock | .prime/agent/skills/article-loop/src/article_loop/m6_smoke.py, AI_CONTEXT.md, PLANS.md, control/test_m12_budget_observability.py, control/test_m6_official_smoke.py, docs/AI_HISTOR… |
| `af1187aa3` | 2026-09-07 | M6 | Merge pull request #15 from Walc21/codex/m6-budget-authorization-clock |  |
| `061d2124a` | 2026-09-08 | M6 | fix(m6): harden structured output admission | .prime/agent/skills/article-loop/src/article_loop/inference_backends.py, .prime/agent/skills/article-loop/src/article_loop/m6_smoke.py, AI_CONTEXT.md, PLANS.md, control/test_m1251… |
| `9757786bb` | 2026-09-08 | M6 | Merge pull request #16 from Walc21/codex/m6-structured-output-admission-hardening |  |
| `967bcf038` | 2026-09-08 | M6 | Ignore M6 runtime evidence locally | .gitignore, AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `2030a1b9d` | 2026-09-08 | M6 | Merge pull request #17 from Walc21/codex/ignore-m6-runtime-evidence |  |
| `d3848378e` | 2026-09-08 | sem marco explícito | docs: expand system architecture README | README.md |
| `bc0aaa753` | 2026-09-08 | sem marco explícito | Merge pull request #18 from Walc21/codex/readme-system-architecture-reference |  |
| `3de2b63bb` | 2026-09-08 | M6 | feat: add bounded M6 context segments | .prime/agent/skills/article-loop/src/article_loop/m6_smoke.py, AI_CONTEXT.md, PLANS.md, config/schemas/m6-context-selection.schema.json, control/test_m6_official_smoke.py, docs/AI… |
| `f8dd27e95` | 2026-09-08 | M6 | Merge pull request #19 from Walc21/codex/m6-bounded-context-selection |  |
| `82c5d8788` | 2026-09-19 | sem marco explícito | feat: unify maintenance runtime contracts | .github/ISSUE_TEMPLATE/bug_report.md, .github/pull_request_template.md, .github/workflows/ci.yml, .gitignore, .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/… |
| `b22f71d3e` | 2026-09-19 | sem marco explícito | Merge pull request #20 from Walc21/codex/maintenance-runtime-hardening |  |
| `bdcc873b9` | 2026-09-25 | sem marco explícito | Add Scorecard workflow for supply-chain security | .github/workflows/scorecard.yml |
| `ff9b151dc` | 2026-09-27 | sem marco explícito | Harden CI and add Python security scanning | .github/dependabot.yml, .github/workflows/ci.yml, .github/workflows/codeql.yml, .github/workflows/scorecard.yml, PLANS.md, docs/decisions.md |
| `8892ca528` | 2026-09-27 | sem marco explícito | chore(deps): bump ossf/scorecard-action from 2.4.1 to 2.4.4 | .github/workflows/scorecard.yml |
| `7a883c4a4` | 2026-09-27 | sem marco explícito | chore(deps): bump actions/upload-artifact from 4.6.1 to 7.0.1 | .github/workflows/scorecard.yml |
| `91e45b0c6` | 2026-09-27 | sem marco explícito | chore(deps): bump github/codeql-action/upload-sarif | .github/workflows/scorecard.yml |
| `ef7c53d54` | 2026-09-27 | sem marco explícito | chore(deps): bump actions/checkout from 4.2.2 to 7.0.1 | .github/workflows/scorecard.yml |
| `57dadb501` | 2026-09-27 | sem marco explícito | Verify CI dependencies with hash-locked requirements | .github/workflows/ci.yml, PLANS.md, docs/decisions.md, requirements-ci.txt |
| `62950be13` | 2026-09-27 | sem marco explícito | Merge pull request #22 from Walc21/dependabot/github_actions/ossf/scorecard-action-2.4.4 |  |
| `3d083a953` | 2026-09-27 | sem marco explícito | Merge pull request #23 from Walc21/dependabot/github_actions/actions/upload-artifact-7.0.1 |  |
| `4520d6298` | 2026-09-27 | sem marco explícito | Merge pull request #24 from Walc21/dependabot/github_actions/github/codeql-action/upload-sarif-4.38.2 |  |
| `7dad03006` | 2026-09-27 | sem marco explícito | Merge pull request #25 from Walc21/dependabot/github_actions/actions/checkout-7.0.1 |  |
| `649eb842d` | 2026-10-06 | sem marco explícito | Rename scorecard.yml to scorecarde.yml | .github/workflows/scorecard.yml, .github/workflows/scorecarde.yml |
| `a19794c5c` | 2026-10-06 | sem marco explícito | Add Scorecard workflow for supply-chain security | .github/workflows/scorecard.yml |
| `84eaeccf0` | 2026-10-08 | sem marco explícito | Initial plan |  |
| `40b47d54c` | 2026-10-08 | sem marco explícito | Merge pull request #27 from Walc21/copilot/fix-code-scanning-alerts |  |
| `ca7f38b78` | 2026-10-08 | sem marco explícito | Delete .github/workflows/scorecarde.yml | .github/workflows/scorecarde.yml |
| `da3bc5883` | 2026-10-08 | sem marco explícito | Add badges for CI, Python version, and license | README.md |
| `f81462acb` | 2026-10-08 | sem marco explícito | Add badges for CI and Python version to README | README.md |
| `519bfaadf` | 2026-10-11 | sem marco explícito | chore(deps): bump actions/checkout from 4.2.2 to 7.0.1 | .github/workflows/scorecard.yml |
| `1b4296740` | 2026-10-11 | sem marco explícito | chore(deps): bump rpds-py from 2026.6.3 to 2026.9.1 | requirements-ci.txt |
| `0900bfa66` | 2026-10-22 | sem marco explícito | Merge pull request #29 from Walc21/dependabot/github_actions/actions/checkout-7.0.1 |  |
| `0cfb03218` | 2026-10-22 | sem marco explícito | Merge pull request #30 from Walc21/dependabot/pip/rpds-py-2026.9.1 |  |
| `18241ef5f` | 2026-11-17 | sem marco explícito | feat(mvp): integrate local Ollama cycle and Qwen jury evidence | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/infer… |
| `26c474982` | 2026-11-17 | sem marco explícito | Merge pull request #74 from Walc21/codex/local-qwen-mvp |  |
| `85b252628` | 2026-11-17 | sem marco explícito | feat(mvp): publish the audited end-to-end Ollama cycle | .gitignore, .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/art… |
| `87a358b93` | 2026-11-17 | sem marco explícito | Merge pull request #75 from Walc21/codex/audited-local-mvp-evidence |  |
| `7eddb4ff9` | 2026-11-18 | sem marco explícito | fix(security): harden local execution and protect sensitive data | .github/workflows/scorecard.yml, .gitignore, .prime/agent/skills/article-loop/src/article_loop/control_center.py, .prime/agent/skills/article-loop/src/article_loop/gates.py, .prim… |
| `e05f197fd` | 2026-11-18 | sem marco explícito | Merge pull request #76 from Walc21/codex/security-privacy-hardening |  |
| `5e35ef966` | 2026-11-18 | sem marco explícito | Update README.md | README.md |
| `48a902a4e` | 2026-12-07 | sem marco explícito | feat(amkl): verify closed Lean proofs in an isolated environment | .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean, .prime/agent/skills/article-loop/src/article_loop/amkl/__init_… |
| `ced8a67e4` | 2026-12-07 | sem marco explícito | feat(amkl): publish certified lemmas with immutable roots and receipts | .prime/agent/skills/article-loop/src/article_loop/amkl/library.py, control/amkl_lean_integration.py |
| `888ee911b` | 2026-12-07 | sem marco explícito | feat(amkl): validate evidence, proof reuse and adaptive planning offline | .prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean, .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py, .prime/agent/skills/article-loop/src/articl… |
| `dd5902d55` | 2026-12-07 | sem marco explícito | docs(amkl): record offline validation and operational blocker | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/relatorio-amkl.md |
| `fe8b7fde5` | 2026-12-08 | M12 | feat(amkl): share M12 wall budget and reconcile typed Lean receipts | .prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.py, .prime/agent/skills/article-loop/src/article_loop/amkl/formal_receipts.py, .prime/agent/skills/article-… |
| `e173a968b` | 2026-12-08 | sem marco explícito | fix(amkl): guard formal verification against unauthorized test doubles | .prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.py, .prime/agent/skills/article-loop/src/article_loop/amkl/verification.py, control/test_amkl_formal_budget… |
| `08a8471ce` | 2026-12-08 | sem marco explícito | test(amkl): include formal receipt in the exact schema catalog | control/test_contracts.py |
| `30f74dccb` | 2026-12-08 | sem marco explícito | feat(amkl): integrate audited formal cycles with routed execution | .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/art… |
| `251115745` | 2026-12-08 | sem marco explícito | docs(amkl): record operational validation and regression blocker | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/relatorio-amkl.md |
| `f6ead3053` | 2026-12-08 | M6 | fix(m6): bind subsequent cycles to the published champion | .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, PLANS.md, control/test_m8_evaluation.py, docs/decisions.md |
| `6b5286aa1` | 2026-12-08 | sem marco explícito | feat(amkl): audit target certifications and operation costs by cycle | .prime/agent/skills/article-loop/src/article_loop/amkl/metrics.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/arti… |
| `a61b226f9` | 2026-12-08 | sem marco explícito | feat(amkl): seed transfer attempts from audited construction runs | .prime/agent/skills/article-loop/src/article_loop/amkl/library.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/arti… |
| `e1b2ac2a8` | 2026-12-08 | sem marco explícito | test(amkl): certify the finite sum example with Mathlib | control/amkl_mathlib_example.py |
| `44bc06e6e` | 2026-12-08 | sem marco explícito | docs(amkl): consolidate offline readiness and experimental gaps | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/relatorio-amkl.md |
| `f77ec58ec` | 2026-12-08 | sem marco explícito | fix(amkl): bind worker context to a bounded receipt history | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article… |
| `ee49374ec` | 2026-12-08 | sem marco explícito | feat(amkl): record exclusive experimental time by phase | .prime/agent/skills/article-loop/src/article_loop/amkl/metrics.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/arti… |
| `f5e0d4f35` | 2026-12-08 | M7 | docs(amkl): record phase measurements and the M7 acceptance boundary | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/relatorio-amkl.md |
| `1544fd047` | 2026-12-08 | sem marco explícito | feat(amkl): audit formal evidence at terminal manuscript gates | .prime/agent/skills/article-loop/src/article_loop/amkl/timing.py, .prime/agent/skills/article-loop/src/article_loop/delivery.py, PLANS.md, control/amkl_operational_integration.py,… |
| `ed78e4f47` | 2026-12-08 | sem marco explícito | feat(amkl): anchor phase costs at formal publication | .prime/agent/skills/article-loop/src/article_loop/amkl/timing.py, PLANS.md, control/amkl_operational_integration.py, control/test_amkl.py, docs/decisions.md, scripts/local_loopbac… |
| `afadd9d65` | 2026-12-08 | sem marco explícito | docs(amkl): record checkpoint audit and formal timing evidence | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/relatorio-amkl.md |
| `183f23be9` | 2026-12-08 | sem marco explícito | docs(amkl): inventory experimental readiness gaps and incremental plan | PLANS.md |
| `6c26c261e` | 2026-12-08 | M7 | feat(m7): attest independent mathematical evidence | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/math_attestation.py, config/schemas/math-evidence-attested.schema.jso… |
| `719e6b0da` | 2026-12-08 | sem marco explícito | feat(amkl): revalidate claims after champion promotion | .prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py, control/amkl_continuity_integration.py, control/test_claim_revalidation.py, docs/decisions.md, scripts/loc… |
| `7a1d44a6a` | 2026-12-08 | sem marco explícito | feat(inference): closed provider catalog with offline-verified remote contract | .env.example, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/art… |
| `88eb6c969` | 2026-12-08 | sem marco explícito | feat(amkl): frozen mathematical corpus certified by the Lean verifier | control/amkl_corpus_integration.py, control/test_amkl_corpus.py, experiments/amkl-corpus-v1/MANIFEST.json, experiments/amkl-corpus-v1/README.md, experiments/amkl-corpus-v1/public/… |
| `44851fa22` | 2026-12-08 | sem marco explícito | feat(amkl): isolated condition planning and paired experiment metrics | control/amkl_attestation_integration.py, control/test_amkl_experiment.py, control/test_local_loopback_full_cycle.py, docs/decisions.md, experiments/amkl-protocol-v1/protocol.json,… |
| `15d16488b` | 2026-12-08 | sem marco explícito | test(amkl): inject disk-full faults and require formalized attested policies | PLANS.md, control/test_claim_revalidation.py, control/test_inference_providers.py, scripts/local_loopback_full_cycle.py |
| `6b3414b9e` | 2026-12-08 | sem marco explícito | docs(amkl): experimental readiness report | docs/relatorio-prontidao-experimental-amkl.md |
| `0fb21d471` | 2026-12-08 | sem marco explícito | docs(ai): checkpoint experimental readiness session | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `8f77a66ee` | 2026-12-08 | sem marco explícito | docs(amkl): define phase-one mathematical integrity contracts | PLANS.md, docs/decisions.md |
| `c7bbb2079` | 2026-12-08 | sem marco explícito | fix(amkl): verify omega helpers and recertify Lean 4.28 corpus | .prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean, control/amkl_lean_integration.py, experiments/amkl-corpus-v1/MANIFEST.json, experiments/amkl-corpus-v1/README.m… |
| `1852c8b58` | 2026-12-08 | M7 | fix(amkl): authenticate M7 execution evidence and bind Lean to reviewed sources | .prime/agent/skills/article-loop/src/article_loop/claim_source.py, .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/ma… |
| `0ffc8ab35` | 2026-12-08 | sem marco explícito | fix(amkl): require grounded claim lineage after promotion | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py, control/amkl_attestation_integratio… |
| `e99d09b75` | 2026-12-08 | sem marco explícito | docs(amkl): report phase-one findings and validation | docs/amkl-fase-01.md |
| `19884dec8` | 2026-12-08 | sem marco explícito | docs(ai): checkpoint AMKL mathematical integrity phase | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `a5a8d309d` | 2026-12-08 | sem marco explícito | docs(amkl): fix contracts for cumulative agency | PLANS.md, docs/decisions.md |
| `73e1f97a4` | 2026-12-08 | sem marco explícito | docs(amkl): bound verifier inventory reuse to file identity | docs/decisions.md |
| `9cff638cb` | 2026-12-08 | sem marco explícito | fix(amkl): persist admission stages and diagnose blocked graphs | .prime/agent/skills/article-loop/src/article_loop/amkl/library.py, control/amkl_lean_integration.py, control/test_amkl_formal_budget.py |
| `04083f763` | 2026-12-08 | sem marco explícito | perf(amkl): reuse verified Lean inventory digests in-process | .prime/agent/skills/article-loop/src/article_loop/amkl/verification.py, control/test_amkl.py |
| `970b64d53` | 2026-12-08 | sem marco explícito | fix(amkl): reopen staged results by content digest | .prime/agent/skills/article-loop/src/article_loop/amkl/library.py, control/amkl_lean_integration.py |
| `34afd9582` | 2026-12-08 | sem marco explícito | feat(amkl): schedule certified reductions and audit cumulative chains | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/amkl/search.py, .prime/agent/skills/article-loop/src/artic… |
| `82978c253` | 2026-12-08 | sem marco explícito | docs(amkl): scope inventory reuse to one read-only audit | docs/decisions.md |
| `9e8c6e337` | 2026-12-08 | sem marco explícito | perf(amkl): reuse a pinned verifier within each chain audit | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/amkl/transfer.py, .prime/agent/skills/article-loop/src/art… |
| `e3629fd11` | 2026-12-08 | sem marco explícito | test(amkl): pair cumulative transfer chains across conditions | control/amkl_cumulative_integration.py |
| `bfbbf9c25` | 2026-12-08 | sem marco explícito | docs(amkl): report validated cumulative phase two | docs/amkl-fase-02.md |
| `7880bc3aa` | 2026-12-08 | sem marco explícito | docs(ai): checkpoint validated AMKL phase two | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `e1501bd41` | 2026-12-08 | sem marco explícito | docs(amkl): specify phase three inference contracts | PLANS.md, docs/decisions.md |
| `65775bf37` | 2026-12-08 | sem marco explícito | feat(amkl): route inference by role across the closed provider catalog | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/infer… |
| `9634f7a00` | 2026-12-08 | sem marco explícito | fix(amkl): round provider charges exactly at ledger limits | .prime/agent/skills/article-loop/src/article_loop/inference.py, control/test_amkl_inference_configured.py |
| `35353ab3a` | 2026-12-08 | sem marco explícito | docs(amkl): report validated phase three inference | docs/amkl-fase-03.md |
| `8e8f2d3ec` | 2026-12-08 | sem marco explícito | docs(ai): checkpoint validated AMKL phase three | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `559a3f28a` | 2026-12-08 | sem marco explícito | docs(amkl): specify material A/B/C study contracts | PLANS.md, docs/decisions.md |
| `426eb2baf` | 2026-12-08 | sem marco explícito | feat(amkl): bind the material A/B/C census to delivery evidence | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/amkl/timing.py, control/test_amkl_study.py, docs/decisions… |
| `f7805638d` | 2026-12-08 | sem marco explícito | docs(amkl): record phase four validation and holdout custody | docs/amkl-fase-04.md, scripts/amkl_holdout_boundary.py |
| `4bc488ae0` | 2026-12-08 | sem marco explícito | docs(ai): checkpoint validated AMKL phase four | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `29172b8c9` | 2026-12-08 | sem marco explícito | fix(amkl): reverify approved gate reports after restore under another root | .prime/agent/skills/article-loop/src/article_loop/gates.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py, control/test_m7_math_attestation.py |
| `5be7ea28e` | 2026-12-08 | sem marco explícito | docs(amkl): record approved-report reread after restore under another root | docs/decisions.md |
| `3ee3636d9` | 2026-12-08 | sem marco explícito | docs(amkl): record final pilot release validation | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-fase-05.md, docs/auditoria-independente-amkl.md |
| `b60f5245f` | 2026-12-08 | sem marco explícito | docs(amkl): record post-pilot diagnostics and proposed ADRs 056-061 | AI_CONTEXT.md, PLANS.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/decisions.md |
| `971d84b8f` | 2026-12-08 | sem marco explícito | feat(amkl): declare verifier capabilities in proof views (ADR-058) | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/amkl/verification.py, PLANS.md, control/test_amkl_verifier… |
| `50167ff2e` | 2026-12-08 | sem marco explícito | feat(inference): project provider transport schemas by declared dialect (ADR-056) | .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article_loop/inference_backends.py, .prime/agent/skills/article-loop/src/artic… |
| `ee87ef31e` | 2026-12-08 | sem marco explícito | feat(amkl): carry Lean proofs in a dedicated proposal field (ADR-057) | .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/art… |
| `6e3026139` | 2026-12-08 | sem marco explícito | feat(amkl): dispatch scope review only with eligible extracts and add NO_OP (ADR-059) | .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/art… |
| `9dfaa7f09` | 2026-12-08 | sem marco explícito | feat(inference): bound generation, keep rejected output and debit unknown usage (ADR-060) | .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article_loop/inference_backends.py, .prime/agent/skills/article-loop/src/artic… |
| `09aff43fe` | 2026-12-08 | sem marco explícito | feat(inference): complete explicit remote routes with free pricing and data policy (ADR-061) | .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article_loop/i… |
| `996a538aa` | 2026-12-08 | M4 | test(m4): rebind prompt snapshots to the updated proposal schema | control/fixtures/m4/agent_task.json, control/fixtures/m4/prompt-snapshots.json |
| `4eb022940` | 2026-12-08 | sem marco explícito | docs(amkl): report post-pilot contract corrections and checkpoint | AI_CONTEXT.md, PLANS.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-pos-piloto.md |
| `ea2623d00` | 2026-12-08 | sem marco explícito | checkpoint(amkl): preserve validated implementation before P02 execution | .env.example, .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loo… |
| `b667ef3ae` | 2026-12-08 | sem marco explícito | checkpoint(amkl): preserve P02 execution results and audit evidence | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-operational-validation-plan.md, docs/evidence/amkl-p02-execution/terminal-audit.json |
| `1d56daae2` | 2026-12-08 | sem marco explícito | docs(amkl): diagnose P02 prefill and benchmark local CUDA | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-operational-validation-plan.md, docs/evidence/amkl-local-inference/diagnostic-summary.j… |
| `1b35ad1eb` | 2026-12-08 | sem marco explícito | docs(amkl): verify local thinking control and jury accuracy | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-operational-validation-plan.md, docs/evidence/amkl-local-evaluator/validation-summary.j… |
| `7e837d5fc` | 2026-12-08 | sem marco explícito | docs(amkl): update architecture, mathematical foundations and operational documentation | AI_CONTEXT.md, README.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `c194f5e16` | 2026-12-08 | sem marco explícito | feat(amkl): enforce per-call generation budgets | .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/in… |
| `cc0bd2ae3` | 2026-12-08 | sem marco explícito | docs(amkl): inventory generation limits and operating controls | README.md, docs/amkl-generation-budget-audit.md |
| `bbfd109fc` | 2026-12-08 | sem marco explícito | docs(amkl): record generation budget checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `c9c65ccec` | 2026-12-08 | sem marco explícito | docs(amkl): validate remote generation admission | docs/amkl-validacao-transporte-remoto.md, docs/examples/openrouter-generation-preflight-proposta.patch |
| `c4f643d97` | 2026-12-08 | sem marco explícito | docs(amkl): record remote backend validation checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `c1319e6b0` | 2026-12-09 | sem marco explícito | feat(amkl): scope OmniRoute Luna selection to localhost 2128 | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article… |
| `52fe8611a` | 2026-12-09 | sem marco explícito | docs(amkl): record Luna 2128 operating limits | README.md, docs/amkl-omniroute-luna-2128.md |
| `c159497dc` | 2026-12-09 | sem marco explícito | docs(amkl): publish Luna 2128 validation checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `020c48b60` | 2026-12-09 | sem marco explícito | fix(amkl): use OmniRoute Luna on port 20128 | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article… |
| `df902a346` | 2026-12-09 | sem marco explícito | docs(amkl): checkpoint corrected OmniRoute port | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `93c66d2de` | 2026-12-09 | sem marco explícito | docs(amkl): record operator Luna connectivity test | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-omniroute-luna-20128.md |
| `6e86368a5` | 2026-12-09 | sem marco explícito | docs(amkl): verify Luna catalog and offline suite | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-omniroute-luna-20128.md |
| `36227c0a3` | 2026-12-09 | sem marco explícito | Pronto para execução final adaptado ao OmniRoute | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, scripts/ai_context.py |
| `7c380295c` | 2026-12-09 | sem marco explícito | feat(amkl): add Luna local generation acceptance profile | .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_… |
| `e5e3172f2` | 2026-12-09 | sem marco explícito | docs(amkl): record Luna local generation checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `94fdb1bb6` | 2026-12-09 | sem marco explícito | feat(amkl): bind Luna v4 to a verified USD 10 run budget | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article… |
| `c5f0bd350` | 2026-12-09 | sem marco explícito | docs(amkl): checkpoint Luna financial preflight | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `7ef55a42c` | 2026-12-09 | sem marco explícito | fix(amkl): standardize OmniRoute Luna v4 transport | .prime/agent/skills/article-loop/src/article_loop/inference_backends.py, AI_CONTEXT.md, PLANS.md, bin/run-omniroute-luna.sh, control/fixtures/omniroute-luna-diagnostics.json, cont… |
| `d40cde05c` | 2026-12-09 | sem marco explícito | docs(amkl): add OmniRoute Luna terminal tutorial | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/amkl-omniroute-luna-local.md, docs/contracts/omniroute-luna-transport.md |
| `9d4d63e47` | 2026-12-09 | sem marco explícito | feat(amkl): Luna exploratory profile and structural contracts (ADR-066..075) | .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/art… |
| `ea451a9a4` | 2026-12-09 | sem marco explícito | docs(amkl): record ADR-066..075, plans and checkpoint | AI_CONTEXT.md, PLANS.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/decisions.md |
| `5b4cf19d1` | 2026-12-09 | sem marco explícito | docs: add empty OmniRoute inference guide | docs/OMNIROUTE_INFERENCE_GUIDE.md |
| `06263a45f` | 2026-12-09 | sem marco explícito | docs: define local consolidation decisions | PLANS.md, README.md, docs/decisions.md |
| `9c781a461` | 2026-12-09 | sem marco explícito | fix: recover safe local journal readers from PR 55 | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/journal_io.py, .prime/agent/skills/article-loop/src/article_loop/obs… |
| `95eb43eb5` | 2026-12-09 | sem marco explícito | fix: bind generation budgets and effective deadlines | .prime/agent/skills/article-loop/src/article_loop/inference_providers.py, control/test_amkl_luna_20128.py, scripts/local_loopback_full_cycle.py |
| `82ad6286d` | 2026-12-09 | sem marco explícito | docs: publish local consolidation checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `0816e57b7` | 2026-12-10 | sem marco explícito | fix(adr-075): validate protocol-owned affected claims | .prime/agent/skills/article-loop/src/article_loop/inference.py, control/test_adr069_failure_containment.py, control/test_adr075_review_contract.py |
| `c7fb59d86` | 2026-12-10 | sem marco explícito | fix(adr-075): honor structured scope review precedence | .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, control/test_adr075_review_contract.py, … |
| `878e7901b` | 2026-12-10 | sem marco explícito | docs: record targeted ADR-075 correction checkpoint | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json |
| `4fc62e97f` | 2026-12-10 | sem marco explícito | Merge pull request #81 from Walc21/feature/amkl |  |
| `a4ae47921` | 2026-12-10 | sem marco explícito | docs: inventory accepted LOOP-PRIMER input templates | README.md, docs/templates-entrada.md |
| `c57726e94` | 2026-12-10 | sem marco explícito | Freeze LOOP-PRIMER model handoffs and direct admission | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/execu… |
| `9941b8495` | 2026-12-10 | sem marco explícito | Record first full live AMKL execution and Luna contracts | .prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/art… |
| `724e59f1b` | 2026-12-10 | sem marco explícito | Preserve pinned Lean verifier for historical AMKL corpus | .prime/agent/skills/article-loop/pyproject.toml, .prime/agent/skills/article-loop/src/article_loop/amkl/VerifyPR81.lean, .prime/agent/skills/article-loop/src/article_loop/amkl/ope… |
| `c9aa35d8c` | 2026-12-11 | sem marco explícito | Registra a segunda execução completa do LOOP-PRIMER | AI_CONTEXT.md, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json, docs/execucoes/divisibilidade/README.md, docs/execucoes/divisibilidade/champion-v0001.tex |
| `1d0d9d40c` | 2026-12-11 | sem marco explícito | Merge pull request #82 from Walc21/codex/segunda-execucao-verdadeira |  |
| `b89d6b8cb` | 2026-12-11 | sem marco explícito | Implementa ADR-094 e ADR-095: diagnósticos S30, tolerância Pareto e julgamento extra | .prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.py, .prime/agent/skills/article-loop/src/article_loop/amkl/formal_receipts.py, .prime/agent/skills/article-… |
| `6778e0d1b` | 2026-12-11 | sem marco explícito | Consolida as três promoções e registra os ajustes do ciclo | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_… |
| `e38af3601` | 2026-12-12 | sem marco explícito | Organiza acervo histórico e valida operação independente | .github/copilot-instructions.md, .gitignore, .prime/agent/APPEND_SYSTEM.md, .prime/agent/skills/article-loop/SKILL.md, .prime/handoffs/02_para_03.md, .prime/handoffs/03_para_04.md |
| `feb3d4b6a` | 2026-12-12 | sem marco explícito | Registra aceitação offline da versão integrada | arquivo-historico/README.md, arquivo-historico/orientacao/AI_CONTEXT.md, arquivo-historico/orientacao/ai_snapshot.json, docs/AI_HISTORY.md, docs/ai_sessions.jsonl |
| `4e8ae0fe2` | 2026-12-12 | sem marco explícito | Merge pull request #83 from Walc21/reorganização-e-arquivamento |  |
| `46a24912d` | 2026-12-12 | sem marco explícito | Integra seleção de modelos, terminal e ALBERT | .prime/agent/skills/article-loop/src/article_loop/albert.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_lo… |
| `37f89b799` | 2026-12-12 | sem marco explícito | Merge pull request #84 from Walc21/liberdade-de-modelos |  |
| `9f2cab461` | 2026-12-12 | sem marco explícito | Dimensiona inferência por contexto e registra execução OmniRoute | .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_lo… |
| `338e58591` | 2026-12-12 | sem marco explícito | Adiciona devolução justificada antes do júri | .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/in… |
| `8959712ee` | 2026-12-12 | sem marco explícito | Adota LaTeX como fonte e integra o agente de manutenção | .prime/agent/prompts/article-bootstrap.md, .prime/agent/skills/article-loop/SKILL.md, .prime/agent/skills/article-loop/src/article_loop/__init__.py, .prime/agent/skills/article-lo… |
| `b4c9c0ebc` | 2026-12-12 | sem marco explícito | Merge pull request #85 from Walc21/sanitização-afrouxamento |  |
| `1ebef5049` | 2026-12-13 | sem marco explícito | Corrige contratos dos workers e registra teste real com ALBERT | .prime/agent/skills/article-loop/src/article_loop/albert.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_lo… |
| `51a0ab08e` | 2026-12-13 | sem marco explícito | Corrige W31, replace_text disjunto e certificação ALBERT (ADR-114) | .prime/agent/skills/article-loop/src/article_loop/albert.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/scie… |
| `6eb3647c9` | 2026-12-13 | sem marco explícito | PRECISO SOCAR O ALBERT | .prime/agent/skills/article-loop/src/article_loop/albert.py, .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/infe… |
| `dd036faff` | 2026-12-13 | sem marco explícito | Simplifica o loop e registra o histórico das execuções | .prime/agent/skills/article-loop/src/article_loop/albert.py, .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py, .prime/agent/skills/article-loop/src/article_lo… |
| `f6d8816a4` | 2026-12-13 | sem marco explícito | Merge pull request #86 from Walc21/arrumar-workers |  |
| `1ed759a58` | 2026-12-13 | sem marco explícito | Reutiliza a lista canônica no preflight Luna | arquivo-historico/orientacao/AI_CONTEXT.md, arquivo-historico/orientacao/ai_snapshot.json, docs/AI_HISTORY.md, docs/ai_sessions.jsonl, scripts/local_loopback_full_cycle.py |
| `e9d8b40ab` | 2026-12-13 | sem marco explícito | Merge pull request #87 from Walc21/arrumar-workers |  |
| `42958aae8` | 2026-12-21 | sem marco explícito | ADR-124: corrige isolamento bwrap, continuidade multiciclo, PDF+ZIP e contratos Luna | .prime/agent/skills/article-loop/src/article_loop/delivery.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/agent/skills/article-loop/src/article_loop/e… |
| `3f6a7e314` | 2026-12-21 | sem marco explícito | ADR-125: libera modelos explícitos no OmniRoute 20128 e variantes de esforço | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article… |
| `ef49eb545` | 2026-12-22 | sem marco explícito | Merge pull request #90 from Walc21/fix/adr124-multicycle-pdf-zip-luna |  |
| `467019f2a` | 2026-12-24 | sem marco explícito | feat(cli): expand model catalog and add live animated loop visualizer (ADR-126/127) | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/orchestrator.py, README.md, arquivo-historico/orientacao/A… |
| `450b4a9a3` | 2026-12-24 | sem marco explícito | Merge pull request #91 from Walc21/feat/adr127-cli-control-center-visualizer |  |
| `17f028ca3` | 2026-12-25 | sem marco explícito | feat(cli): catálogo vivo do OmniRoute e janela de escolha de arquivos (ADR-128/129) | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_lo… |
| `7edfdfcc7` | 2026-12-25 | sem marco explícito | Merge pull request #92 from Walc21/feat/adr128-129-catalogo-vivo-janela-arquivos |  |
| `54bde827c` | 2026-12-25 | sem marco explícito | docs(readme): descreve o catálogo vivo e a janela de arquivos (ADR-128/129) | README.md |
| `8059ad698` | 2026-12-25 | sem marco explícito | Merge pull request #93 from Walc21/docs/readme-catalogo-vivo-janela-arquivos |  |
| `83e62001f` | 2026-12-25 | sem marco explícito | chore: move tentativas encerradas e documentos sem uso para o acervo (ADR-130) | README.md, arquivo-historico/INDICE.md, arquivo-historico/README.md, arquivo-historico/evidencias-versionadas/amkl-p2520/amkl-p2520-material-w31-support.json, arquivo-historico/ev… |
| `7628b8e57` | 2026-12-25 | sem marco explícito | Merge pull request #94 from Walc21/chore/adr130-higiene-acervo-historico |  |
| `da9b73049` | 2026-12-25 | sem marco explícito | feat(cli): busca de modelos, volta entre páginas e menu ao fim da run (ADR-131) | README.md, arquivo-historico/orientacao/AI_CONTEXT.md, arquivo-historico/orientacao/PLANS.md, arquivo-historico/orientacao/ai_snapshot.json, control/test_loop_primer_terminal.py, … |
| `5d03af005` | 2026-12-25 | sem marco explícito | Merge pull request #95 from Walc21/feat/adr131-cli-busca-voltar-menu-final |  |
| `0b064dee8` | 2026-12-25 | sem marco explícito | fix(omniroute): aceita o nome reportado pelo gateway para agy, fb e gld (ADR-132) | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article… |
| `685f9677d` | 2026-12-25 | sem marco explícito | docs: registra o checkpoint do ADR-132 | arquivo-historico/orientacao/AI_CONTEXT.md, arquivo-historico/orientacao/ai_snapshot.json, docs/AI_HISTORY.md, docs/ai_sessions.jsonl |
| `d481193d2` | 2026-12-25 | sem marco explícito | Merge pull request #96 from Walc21/claude/trusting-shannon-bb4b23 |  |
| `25a138fa4` | 2026-12-25 | sem marco explícito | fix(omniroute): usa a janela de contexto real de cada modelo (ADR-133) | .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article_loop/inference_backends.py, .prime/agent/skills/article-loop/src/artic… |
| `08bed568b` | 2026-12-25 | sem marco explícito | Merge pull request #97 from Walc21/fix/adr133-contexto-automatico |  |
| `5f5e8cac2` | 2026-12-25 | sem marco explícito | fix(omniroute): elimina recusas de resposta por defeito de forma (ADR-134) | .prime/agent/skills/article-loop/src/article_loop/execution.py, .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article… |
| `9050fbf8e` | 2026-12-25 | sem marco explícito | Merge pull request #98 from Walc21/fix/adr134-saida-estruturada |  |
| `6ac0274c9` | 2026-12-25 | sem marco explícito | perf(ciclo): chamadas simultâneas por fase e menos tokens (ADR-135) | .prime/agent/skills/article-loop/src/article_loop/budget.py, .prime/agent/skills/article-loop/src/article_loop/evaluation.py, .prime/agent/skills/article-loop/src/article_loop/exe… |
| `4683b6e40` | 2026-12-25 | sem marco explícito | fix(omniroute): Gemini pelo Antigravity recebe todas as opções de edição (ADR-136) | .prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py, .prime/agent/skills/article-loop/src/article_loop/inference.py, .prime/agent/skills/article-loop/src/article… |
| `bfb9fdf7a` | 2026-12-25 | sem marco explícito | Merge branch 'perf/ciclo-latencia-tokens' (ADR-135 e ADR-136) |  |
| `e2f72f84d` | 2026-12-25 | sem marco explícito | docs(ia): checkpoint dos ADRs 135 e 136 | arquivo-historico/orientacao/AI_CONTEXT.md, arquivo-historico/orientacao/ai_snapshot.json, docs/AI_HISTORY.md, docs/ai_sessions.jsonl |
| `2b194b42d` | 2026-12-26 | sem marco explícito | feat(ciclo): fatos por contrato, erros do júri e fusão por trecho (ADR-137) | .prime/agent/skills/article-loop/src/article_loop/role_harness.py, .prime/agent/skills/article-loop/src/article_loop/synthesis.py, README.md, arquivo-historico/orientacao/PLANS.md… |
| `9f45c0fee` | 2026-12-26 | sem marco explícito | docs(ia): checkpoint do ADR-137 | arquivo-historico/orientacao/AI_CONTEXT.md, arquivo-historico/orientacao/ai_snapshot.json, docs/AI_HISTORY.md, docs/ai_sessions.jsonl |
| `fcd29a39a` | 2026-12-26 | sem marco explícito | Merge pull request #99 from Walc21/perf/ciclo-latencia-tokens |  |
| `f26cea919` | 2026-12-26 | sem marco explícito | Merge pull request #100 from Walc21/feat/adr137-harness-contratos |  |

## Decisões arquiteturais

- ADR-046 — Minimização de dados nos verificadores e na Central
- ADR-045 — Permissões mínimas e análise estática na CI
- ADR-044 — Equipe efêmera de manutenção e runtime Python canônico
- ADR-043 — Segmentos canônicos de linhas na seleção de contexto M6
- ADR-042 — Smoke oficial M6 limitado a uma tarefa routed
- ADR-040 — Contexto escalonado para agentes sem perda de autoridade
- ADR-041 — Barreira operacional routed antes do primeiro smoke
- ADR-039 — Ciclo local autorizado por composição das APIs canônicas
- ADR-038 — M14: inicialização exclusivamente pelo servidor local canônico
- ADR-037 — M14: Central de Controle local como camada de projeção e comando canônico
- ADR-036 — M13.2: hardening estrutural de fronteiras de execução e júri
- ADR-035 — M13.1: julgamento routed com identidade de avaliador separada
- ADR-034 — M13: aceitação offline e auditoria independente da entrega
- ADR-001 — O repositório possui estado durável próprio
- ADR-002 — Topologia lógica 1 + 5 + 15 e profundidade RLM 2
- ADR-003 — Mensagem curta, arquivo canônico
- ADR-004 — Júri cego separado de autoria e promoção
- ADR-005 — Gates determinísticos locais antes de autonomia
- ADR-006 — Sem chamadas pagas, dependências ou runtime nesta fase
- ADR-007 — Arquitetura canônica dos Prompts 01–13
- ADR-008 — Ordem transacional do pipeline
- ADR-009 — Contratos declarativos e validação local do Marco 1
- ADR-010 — Contratos condicionais antes do estado durável
- ADR-011 — Log encadeado e snapshot derivado para o estado durável
- ADR-012 — Recuperação conservadora e identificadores de execução seguros
- ADR-013 — Replay semântico e commit transacional do event log
- ADR-014 — Validação estrutural integral do evento antes de commit e no replay
- ADR-015 — Ingestão M3 conservadora, offline e versionada
- ADR-016 — Correção final de integridade e recuperação da ingestão M3
- ADR-017 — Limites de escrita e ordem de evidência da ingestão M3
- ADR-018 — Identidade completa de `source.zip` na execução M3
- ADR-019 — Bootstrap portátil limitado ao ambiente local de ingestão
- ADR-020 — Prompts M4 imutáveis, content-addressed e compostos localmente
- ADR-021 — Blackboard append-only e planejamento determinístico de M5
- ADR-022 — Orquestração RLM por receipts duráveis no M6
- ADR-023 — M7: síntese congelada e challenger write-once
- ADR-024 — M8: Júri Externo Cego, Inversão Consistente e Meta-Review
- ADR-025 — M9: Detecção Determinística de Estagnação, Diagnóstico Canônico e Refoco Reversível
- ADR-026 — Handoff compacto e histórico de sessões para agentes de IA
- ADR-027 — Separação de audiências e histórico Git publicável
- ADR-028 — M10: política pura e finalização transacional por referência
- ADR-029 — M10.1: pacote final canônico e recuperação coberta por fase
- ADR-030 — M11: comandos locais e integração Prime Agent fail-closed
- ADR-031 — M12: orçamento durável e observabilidade fail-closed
- ADR-032 — M12.5: routing determinístico governado pelo ledger M12
- ADR-033 — M12.5.1 Phase A: execução dual ligada ao contrato M6
- ADR-034 — Ciclo de contexto de IA: início read-only e checkpoint explícito
- ADR-040 — Recuperação limitada de saída estruturada local
- ADR-047 — Camada de conhecimento matemático adaptativo
- ADR-048 — Contabilização e auditoria de operações formais AMKL
- ADR-049 — Atestação independente da correção matemática no M7
- ADR-050 — Revalidação de afirmações após a promoção
- ADR-053 — Fragmento Lean 4.28.0 da fase 1
- ADR-051 — Catálogo fechado de provedores de inferência
- ADR-052 — Condições experimentais isoladas e métricas pareadas da AMKL
- ADR-054 — Agência cumulativa, transferência e estágio formal
- ADR-055 — Inferência por papel no runner AMKL
- ADR-056 — Projeção de schema compatível com cada provedor
- ADR-057 — Campo dedicado às demonstrações Lean
- ADR-058 — Capacidades do verificador declaradas no prompt
- ADR-059 — Pré-condições de despacho e operação NO_OP
- ADR-060 — Limites de geração, evidência rejeitada e consumo desconhecido
- ADR-061 — Rotas remotas explícitas sobre a infraestrutura existente
- ADR-062 — Gateway OmniRoute em loopback como rota remota
- ADR-065 — Controle local de geração para OmniRoute Luna
- ADR-066 — Perfil exploratório Luna sem atestação criptográfica
- ADR-067 — Triagem de propostas antes da admissão na síntese
- ADR-068 — Alinhamento do objetivo científico e dos contratos de produção
- ADR-069 — Conformidade estrutural e tolerância a falhas individuais
- ADR-070 — Admissibilidade formal e validação integral da entrada
- ADR-071 — Orçamento de entrada: bloco de schema duplicado
- ADR-072 — Verificação de disponibilidade do OmniRoute
- ADR-073 — Papéis editoriais respondem somente `no_op`
- ADR-074 — Separação entre produção formal e edição de arquivos
- ADR-075 — Integridade das dependências e conformidade dos revisores
- ADR-076 — Leitura segura dos journals M2 e M6
- ADR-077 — Prazo e orçamento efetivos no runner configurado
- ADR-078 — Adaptação local das respostas às etapas
- ADR-079 — Início direto e remoção dos tetos financeiros
- ADR-080 — Esforço formal e submissão do alvo antes da revisão
- ADR-081 — Contexto da revisão de escopo
- ADR-082 — Revisão das entregas de W31–W33
- ADR-083 — Composição de provas em S30
- ADR-084 — Apoio local para a enumeração do W32
- ADR-085 — Apoio local para máximo e empates no W33
- ADR-086 — Apoio local para a composição do W31
- ADR-087 — Solução explícita e prova na avaliação cega de P2520
- ADR-088 — Revisão inicial antes da produção formal
- ADR-089 — Apêndice reproduzível a partir de provas certificadas
- ADR-090 — Agenda M5 e despacho canônico M6
- ADR-091 — Destino das provas e entrada do ciclo seguinte
- ADR-092 — Mensagens Luna e nova entrega formal
- ADR-093 — Verificador Lean do corpus histórico
- ADR-094 — Diagnósticos Lean estruturados e orientação de revisão em S30
- ADR-095 — Tolerância de apresentação na promoção e julgamento adicional auditável
- ADR-097 — Acervo histórico local
- ADR-098 — Operação independente do acervo
- ADR-099 — Seleção de modelos Luna por papel
- ADR-100 — Terminal interativo e parada ao concluir ciclos
- ADR-101 — Formalização pelo ALBERT
- ADR-102 — Continuidade da síntese após falta de parecer técnico
- ADR-103 — Parecer S20 antes do fechamento coletivo
- ADR-104 — Inferência dimensionada pelo contexto
- ADR-105 — Dependências entre propostas e encaminhamento a S20
- ADR-106 — Devolução de insumos antes do júri
- ADR-107 — Agente de manutenção após parada
- ADR-108 — Fonte LaTeX e cópias vinculadas
- ADR-109 — Substituição de trechos na fonte editorial
- ADR-110 — Mensagens de API com contexto por tarefa
- ADR-111 — Ciclo rejeitado e retorno ao champion
- ADR-112 — Normalização de operações vazias e reparo do W31
- ADR-113 — Escrita verificável de W31 no perfil ALBERT
- ADR-114 — Operações `replace_text` disjuntas, testemunhos ALBERT e diagnóstico estruturado
- ADR-115 — Resposta compacta de W31 e prévia LaTeX para S20
- ADR-116 — Tradução de LaTeX antes da ingestão
- ADR-117 — Diagnóstico técnico sanitizado do ALBERT e cola de gramática Leanify para W31
- ADR-118 — Geração dos workers sem teto específico por papel
- ADR-119 — Espera por modelo e deduplicação da revisão técnica
- ADR-120 — Contexto técnico compacto e sem perda de evidência
- ADR-121 — Devolver leitura incompleta ao tradutor Luna
- ADR-122 — Loop de revisão direto no TeX
- ADR-123 — Janela mínima para platô global
- ADR-124 — Continuidade multiciclo, isolamento AppArmor e entrada PDF+ZIP
- ADR-125 — Liberdade de modelos explícitos no OmniRoute 20128 e variantes de esforço
- ADR-126 — Contexto de revisão em PDF+ZIP e janela declarada em `--context-only`
- ADR-127 — Centro de Controle CLI: catálogo completo de modelos e esquema animado persistente
- ADR-128 — Catálogo vivo do OmniRoute e substituição automática antes do plano
- ADR-129 — Escolha de arquivos pela janela do gerenciador de arquivos
- ADR-130 — Tentativas encerradas no acervo histórico
- ADR-131 — Navegação do terminal: busca, volta e menu ao fim da run
- ADR-132 — Prefixo e nome reportado do mesmo provedor no OmniRoute
- ADR-133 — Janela de contexto real de cada modelo
- ADR-134 — Resposta estruturada: rota sem schema no transporte e defeitos de forma
- ADR-135 — Ciclo mais rápido e com menos tokens
- ADR-136 — Gemini pelo Antigravity recebe todas as opções de edição
- ADR-137 — Harness dos contratos, constatações do júri e fusão por trecho
- ADR-138 — Tarefas dinâmicas (S70) e expansão por assuntos relacionados (S60)

## Atualizações de sessão

### 2026-09-01T09:19:46Z — Implementado o handoff automático e compacto para novas sessões de IA, com contexto atual content-addressed, histórico evolutivo e protocolo obrigatório de início e encerramento.

- Session ID: `session-35ff672e405b8ae45f46`
- Fingerprint final: `7342646896943b59286c34a66b5d4c09dae9770e0d829e0a9fd659f9a1ea9aa4`
- Git final: `907af5057315`; status relevante: 12 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos
- Esta sessão inicializou o primeiro baseline; a evolução anterior é reconstruída do Git/ADRs, não tratada como adição de todos os arquivos.

**Mudanças**

- Analisados e conectados 151 arquivos relevantes do repositório, o histórico de 35 commits, 26 ADRs, os marcos M0–M9, 21 papéis, 20 schemas e 303 testes detectados por AST.
- Adicionados scripts/ai_context.py, scripts/ai_history.py e scripts/ai_handoff_common.py com publicação atômica, idempotência, inventário completo e ausência de rede/modelos/dependências novas.
- Adicionados gatilhos auto-descobertos em AGENTS.md, CLAUDE.md e .prime/agent/APPEND_SYSTEM.md; o README aponta para o contexto atual.
- Adicionado control/test_ai_handoff.py e documentados ADR-026, arquitetura auxiliar e progresso em PLANS.md.

**Decisões**

- O fingerprint exclui os próprios artefatos gerados, ambientes, caches e conteúdo sensível; inclui por hash o estado/runtime científico ignorado pelo Git, sem incorporar seu conteúdo.
- O histórico combina evolução factual reconstruída de Git/ADRs com um resumo semântico estruturado obrigatório ao fim de cada sessão.
- O registrador de histórico nunca roda no início; após o encerramento, o contexto é regenerado para incorporar o novo baseline.

**Validações**

- python3 -m py_compile nos três utilitários e no novo teste: aprovado.
- python3 -m unittest -q control.test_ai_handoff control.test_contracts: 56 testes aprovados.
- Segunda geração de AI_CONTEXT.md e --check: idempotência aprovada antes do encerramento.
- Regressão integral iniciou 303 testes e encerrou com 12 falhas e 181 erros ambientais, todos convergindo para ausência do executável pdflatex; nenhuma dependência foi instalada.
- git diff --check: aprovado.

**Riscos/limites**

- pdflatex não está instalado; por isso a regressão que depende da ingestão M3 não pôde ser validada integralmente nesta máquina.
- Nenhum arquivo pode obrigar um cliente de IA que ignore deliberadamente instruções auto-descobertas; AGENTS.md, CLAUDE.md e APPEND_SYSTEM.md cobrem os runtimes previstos pelo projeto.
- Mudanças de bytes são detectadas automaticamente, mas intenção e decisões semânticas ainda exigem um resumo honesto da IA no encerramento.

**Próximos passos**

- M10 continua pendente e não foi iniciado; implementar política de compensação, decisão canônica e finalizador somente em sessão autorizada e separada.

### 2026-09-01T09:20:21Z — Corrigida a incorporação do histórico no contexto para não repetir a linha de cabeçalho da tabela de marcos.

- Session ID: `session-349098e294a13203aa59`
- Fingerprint final: `790634e49232fc6bf5ef4ed3e0536f1426a4d7c3ab1c36eec14468754572b721`
- Git final: `907af5057315`; status relevante: 12 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- scripts/ai_context.py agora seleciona somente linhas de marcos M0–M13, excluindo o cabeçalho genérico da tabela.
- control/test_ai_handoff.py ganhou regressão que proíbe o cabeçalho duplicado.

**Decisões**

- O ledger anterior permaneceu append-only; a correção pós-encerramento foi registrada em nova entrada em vez de reescrever a sessão anterior.

**Validações**

- python3 -m py_compile scripts/ai_context.py control/test_ai_handoff.py: aprovado.
- python3 -m unittest -q control.test_ai_handoff control.test_contracts: 56 testes aprovados.
- git diff --check: aprovado.

**Riscos/limites**

- Permanece o bloqueio ambiental de pdflatex já registrado na sessão anterior.

**Próximos passos**

- Regenerar AI_CONTEXT.md e confirmar baseline, ausência de delta e idempotência.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `control/test_ai_handoff.py` | `97665823ebd9` | `b660fd15651b` |
| modified | `scripts/ai_context.py` | `2445867b9d90` | `4009029f532f` |

### 2026-09-01T09:48:32Z — Reexecutada com sucesso a regressão integral após a instalação local do pdflatex pelo usuário; o bloqueio ambiental anterior foi resolvido.

- Session ID: `session-2e596a2acf9f4bb2beb3`
- Fingerprint final: `790634e49232fc6bf5ef4ed3e0536f1426a4d7c3ab1c36eec14468754572b721`
- Git final: `907af5057315`; status relevante: 12 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nenhum arquivo-fonte foi alterado nesta sessão; foi realizada somente validação do ambiente e da suíte completa.

**Decisões**

- A instalação do pdflatex é agora suficiente para atravessar a ingestão M3 e validar a regressão M0–M9 nesta máquina.

**Validações**

- command -v pdflatex: /usr/bin/pdflatex; pdfTeX 3.141592653-2.6-1.40.28, TeX Live 2025/Debian.
- python3 -m unittest discover -s control -p 'test_*.py' -q: 303 testes executados em 244.057s, resultado OK, código de saída 0.

**Riscos/limites**

- Permaneceu somente o aviso esperado da fixture negativa M3: Duplicate name: a.tex; não houve falha ou erro.

**Próximos passos**

- M10 permanece pendente; a suíte integral atual está verde para servir de baseline antes de qualquer implementação futura.

### 2026-09-01T11:38:01Z — Precheck do M10 interrompido antes da implementação porque a árvore Git já continha AI_CONTEXT.md modificado; nenhum código, contrato científico, plano, ADR, estado ou versão do M10 foi alterado.

- Session ID: `session-b623adc6ee93e8333134`
- Fingerprint final: `b179c30014db09573fa09040ceb77f26251c885e51a06f99839bef6cf578d8f0`
- Git final: `f9111838d8dc`; status relevante: 0 item(ns)
- Delta factual: 7 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Nenhuma mudança funcional do M10 foi realizada; somente o snapshot inicial obrigatório foi regenerado e esta conclusão diagnóstica foi registrada conforme AGENTS.md.

**Decisões**

- Aplicado fail-closed ao requisito de árvore Git limpa; M10 não foi iniciado.

**Validações**

- python3 scripts/ai_context.py: status current; AI_CONTEXT.md regenerado com sucesso.
- git status --porcelain=v1: M AI_CONTEXT.md antes da implementação.
- git merge-base --is-ancestor 907af50 HEAD e 765aac3 HEAD: ambos retornaram sucesso; checkpoints M9 são ancestrais do HEAD f911183.

**Riscos/limites**

- A árvore permanece divergente e não pode receber o commit único do M10 sem uma decisão explícita sobre o AI_CONTEXT.md gerado.

**Próximos passos**

- Limpar ou autorizar a incorporação do AI_CONTEXT.md atual em um baseline separado; então reiniciar o precheck completo do M10.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.github/ISSUE_TEMPLATE/bug_report.md` | `-` | `6e7f0c070911` |
| added | `.github/ISSUE_TEMPLATE/feature_request.md` | `-` | `bf3b8ec7c497` |
| added | `.github/pull_request_template.md` | `-` | `42ee22ace252` |
| added | `.github/workflows/ci.yml` | `-` | `fa6e9e693cbe` |
| added | `CONTRIBUTING.md` | `-` | `88dd6a0e2eb0` |
| added | `LICENSE` | `-` | `0d0db335dda4` |
| added | `SECURITY.md` | `-` | `1adf19468e39` |
| modified | `README.md` | `73b055ebb203` | `767c7f78d10c` |

### 2026-09-01T11:52:21Z — Reconciliada a implementação de contexto/histórico para IA com o commit posterior de publicação no GitHub, preservando as adições comunitárias e restaurando o comportamento perdido.

- Session ID: `session-97c4dfa331be26096a7e`
- Fingerprint final: `6f2971f08a5feaa6c15b713cedfa0dc50a255fd5378145820f6c83a17f5bd51c`
- Git final: `f9111838d8dc`; status relevante: 6 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- A comparação content-addressed comprovou que scripts, gatilhos, testes, plano, arquitetura e ADR originais sobreviveram byte a byte; o commit posterior adicionou sete arquivos e substituiu somente README.md.
- O README de apresentação do GitHub foi preservado, recebeu novamente o gatilho obrigatório para IAs e passou a declarar corretamente que M10 e os scripts 04/05 continuam pendentes e inertes.
- scripts/ai_context.py agora limita o README incorporado, normaliza espaços finais de previews e exclui AI_CONTEXT.md, AI_HISTORY.md, ai_sessions.jsonl e ai_snapshot.json do preview Git para impedir autorreferência.
- O workflow de CI passou a instalar TeX/Poppler e executar a descoberta integral M0-M9; control/test_ai_handoff.py cobre as quatro superfícies de gatilho, preview limitado e idempotência com AI_CONTEXT.md rastreado.

**Decisões**

- As sete adições comunitárias da sessão do GitHub foram mantidas; nenhuma versão, candidato, estado científico ou componente M10 foi alterado.
- Artefatos gerados permanecem rastreados, mas são excluídos do próprio preview Git; mudanças de fontes continuam aparecendo no fingerprint e no delta.

**Validações**

- Comparação do snapshot original contra a árvore posterior: 7 arquivos adicionados, 1 modificado (README.md), 0 removidos; 11 arquivos centrais conferidos por SHA-256 e idênticos.
- python3 -m unittest -q control.test_ai_handoff control.test_contracts: 59 testes aprovados.
- python3 -m unittest discover -s control -p 'test_*.py' -q: 306 testes aprovados em 178.248s.
- python3 -m py_compile dos utilitários/teste, duas gerações idempotentes de AI_CONTEXT.md e git diff --check: aprovados.

**Riscos/limites**

- AI_CONTEXT.md é um artefato gerado rastreado e pode mudar após novos commits ou fontes; execute o gerador no início e novamente no encerramento conforme AGENTS.md.

**Próximos passos**

- M10 permanece pendente e deve ser iniciado somente em uma sessão separada e autorizada; esta reconciliação não executou artigo, modelos ou rede.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.github/workflows/ci.yml` | `fa6e9e693cbe` | `ab1a06f9a6af` |
| modified | `PLANS.md` | `287b35b3576f` | `e5fdc5c8c8d1` |
| modified | `README.md` | `767c7f78d10c` | `c4b17d42beac` |
| modified | `control/test_ai_handoff.py` | `b660fd15651b` | `9de410fac395` |
| modified | `docs/decisions.md` | `6526bb3da3fd` | `276e9d1c0e9e` |
| modified | `scripts/ai_context.py` | `4009029f532f` | `43b8ac9858f5` |

### 2026-09-01T12:18:53Z — Preparada a publicação da reconciliação no GitHub e preservados os históricos local e remoto; o push não foi aplicado porque a máquina não possui credencial HTTPS, GitHub CLI ou chave SSH autorizada.

- Session ID: `session-af3c5e022c055dd4c430`
- Fingerprint final: `6f2971f08a5feaa6c15b713cedfa0dc50a255fd5378145820f6c83a17f5bd51c`
- Git final: `f6bb6259a874`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Criado o commit bb04d98 com a reconciliação validada do contexto, README, testes e CI.
- Os históricos sem ancestral comum foram unidos pelo merge f6bb625 com origin/main como segundo pai e árvore idêntica à versão local validada; a branch local foi renomeada de master para main.

**Decisões**

- Foi recusado force-push. Como o remoto tinha zero arquivos exclusivos ausentes localmente, o merge de preservação manteve todos os commits remotos no grafo e exatamente a árvore local validada.

**Validações**

- git fetch --prune origin confirmou main como branch padrão e origin/master removida.
- Comparação de árvores: remote_only_count=0, local_only_count=1; tree antes e depois do merge f6bb625 permaneceu a89f954bea809c2b427ac7f768737590ecfe805c.
- git push --set-upstream origin main foi recusado antes de qualquer atualização remota com could not read Username; gh ausente e SSH respondeu Permission denied (publickey).

**Riscos/limites**

- Os commits estão somente na máquina local até o usuário autenticar HTTPS ou SSH para github.com.

**Próximos passos**

- Após autenticação do GitHub nesta máquina, repetir git push --set-upstream origin main e verificar o SHA remoto.

### 2026-09-02T17:07:54Z — Reparada a integração local com Git/GitHub e separadas as superfícies Markdown humanas das entradas para IAs, preservando integralmente a árvore funcional e sem iniciar M10, modelos ou o pipeline científico.

- Session ID: `session-github-ai-repair-20260902`
- Fingerprint final: `458c1f41f6f40316728d43cafff1963444cb4dd292577c91fea20e12280db1bf`
- Git final: `8f6f59e95746`; status relevante: 3 item(ns)
- Delta factual: 2 adicionados, 6 modificados, 0 removidos

**Mudanças**

- A raiz efetiva do projeto foi elevada de EXECLOOP/ para a pasta de trabalho; o repositório Git vazio da pasta-pai foi movido para backup recuperável e restou um único .git na raiz.
- O merge artificial de históricos independentes saiu de main; o grafo anterior foi preservado em backup/pre-github-repair-20260902 e a árvore final foi condensada em um único commit descendente de origin/main.
- README.md ficou dedicado à apresentação pública; GEMINI.md e .github/copilot-instructions.md foram adicionados, convergindo com AGENTS.md, CLAUDE.md e a integração Prime para a política canônica de IA.
- AI_CONTEXT.md deixou de persistir caminho absoluto, branch e HEAD, deixou de incorporar README/AGENTS/inventário completo e ganhou truncamento de diff em limite de linha; a saída aponta ao snapshot detalhado.
- Os launchers e scripts de ativação da .venv local foram corrigidos para a raiz atual, sem rede ou instalação de dependências.

**Decisões**

- Preservar AI_CONTEXT.md versionado para leitores remotos, mas torná-lo portátil e compacto; manter README.md humano e usar adaptadores específicos para descoberta por IA.
- Não usar force-push nem alterar o remoto durante o reparo; preparar main para publicação normal por fast-forward e conservar backups locais.

**Validações**

- python3 -m unittest discover -s control -p 'test_*.py' -q após elevar a raiz: 307 testes aprovados em 222.705s.
- python3 -m unittest -q control.test_ai_handoff control.test_contracts: 60 testes aprovados; python3 -m py_compile nas fontes/scripts/testes: aprovado.
- Validador local leu 48 arquivos Markdown em UTF-8 e encontrou zero links relativos quebrados; git diff --check passou após corrigir o truncamento em meio de linha.
- git rev-list --left-right --count origin/main...main retornou 0 1 e git merge-base --is-ancestor origin/main main retornou sucesso; main possui um único commit local de pai único.
- Ativação da .venv, import de jsonschema/PyYAML, pip 25.1.1 e jsonschema CLI 4.10.3 funcionaram na nova raiz.

**Riscos/limites**

- git fetch/push via HTTPS continua bloqueado por ausência de credencial; origin/main é a última referência remota disponível localmente e nenhuma publicação foi alegada.
- O grafo anterior permanece somente na branch local de backup e o .git vazio anterior permanece em backup fora da raiz; não devem ser publicados.

**Próximos passos**

- Autenticar o GitHub nesta máquina, executar git fetch origin, confirmar novamente o fast-forward e então git push origin main; verificar o SHA e a CI no remoto.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.github/copilot-instructions.md` | `-` | `c72d16e8330e` |
| added | `GEMINI.md` | `-` | `e2cbfe965d39` |
| modified | `PLANS.md` | `e5fdc5c8c8d1` | `3a87aa4bac8d` |
| modified | `README.md` | `c4b17d42beac` | `5602c8f20915` |
| modified | `control/test_ai_handoff.py` | `9de410fac395` | `8a96f1d415b2` |
| modified | `docs/architecture.md` | `15c0171b2569` | `45f6cf230dd1` |
| modified | `docs/decisions.md` | `276e9d1c0e9e` | `452734f3f329` |
| modified | `scripts/ai_context.py` | `43b8ac9858f5` | `26aa077994cc` |

### 2026-09-02T17:16:51Z — Explicado como autorizar publicação no GitHub a partir do Codex local; nenhuma fonte, configuração ou contrato do projeto foi alterado.

- Session ID: `session-github-publish-auth-guidance-20260902`
- Fingerprint final: `458c1f41f6f40316728d43cafff1963444cb4dd292577c91fea20e12280db1bf`
- Git final: `f831dece33fb`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nenhuma alteração funcional ou documental foi realizada; somente o handoff diagnóstico obrigatório foi registrado.

**Decisões**

- Recomendada autenticação interativa do GitHub CLI via navegador, sem fornecer senha ou token ao agente.

**Validações**

- Inspeção local confirmou origin HTTPS, branch main um commit à frente, GitHub CLI ausente e nenhum credential.helper configurado.

**Riscos/limites**

- A publicação continua indisponível até o usuário concluir pessoalmente a autenticação do GitHub nesta máquina.

**Próximos passos**

- Instalar o GitHub CLI, concluir gh auth login via navegador, executar gh auth setup-git e então autorizar explicitamente o push.

### 2026-09-02T17:23:25Z — Autenticação do GitHub validada e publicação preparada por reconciliação segura sobre o remoto atualizado, deixando main em condição fast-forward sem force-push.

- Session ID: `session-github-publish-20260902`
- Fingerprint final: `458c1f41f6f40316728d43cafff1963444cb4dd292577c91fea20e12280db1bf`
- Git final: `fc295e4363c4`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Após o fetch revelar 55 commits no remoto, o commit local corrigido foi preservado em backup/pre-publish-rebase-20260902 e reaplicado sobre origin/main mantendo exatamente a mesma árvore de conteúdo.

**Decisões**

- Preservar integralmente o histórico remoto e recusar push divergente; publicar somente por fast-forward, sem force-push.

**Validações**

- gh api user confirmou a conta autenticada Walc21 sem exibir credenciais.
- Após a reconciliação, origin/main...main apresentou 0 commits somente no remoto e 1 somente no local; origin/main é ancestral de main.
- A árvore antes e depois da reconciliação permaneceu idêntica no hash 1040b4e2d8690c32345a0d4d61cefe8151477a2f.
- Foram aprovados 60 testes direcionados, compilação dos arquivos Python versionados, git diff --check e verificação de atualidade do AI_CONTEXT.md.

**Riscos/limites**

- A execução de CI do GitHub só poderá ser confirmada depois do push.

**Próximos passos**

- Executar git push origin main e verificar a igualdade entre os SHAs local e remoto e o resultado do CI.

### 2026-09-02T17:30:21Z — Falhas da CI publicada foram diagnosticadas e corrigidas para restaurar a matriz GitHub Actions em Python 3.11, 3.12 e 3.13.

- Session ID: `session-github-ci-repair-20260902`
- Fingerprint final: `b94ca8b644688f7fc7471700095cdfe3a55a8ec3baee9cd69af72dbdcd53501a`
- Git final: `35e2f80bea39`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- O workflow passou a instalar ghostscript, dependência do comando gs usado pelos testes de ingestão, síntese, avaliação e diagnóstico.
- A reconstrução de IDs em evaluation.py foi refatorada para evitar expressão multilinha dentro de f-string e manter compatibilidade sintática com Python 3.11 sem alterar o conteúdo calculado.
- actions/checkout e actions/setup-python foram atualizadas para as releases oficiais atuais v7.0.1 e v7.0.0, eliminando o runtime Node.js obsoleto indicado pelo GitHub.

**Decisões**

- Corrigir a infraestrutura e a incompatibilidade declarada pela matriz em vez de remover testes ou abandonar o Python 3.11.

**Validações**

- O log da CI 33660817044 mostrou FileNotFoundError para gs em Python 3.12 e 3.13 e SyntaxError na f-string de evaluation.py em Python 3.11.
- A gramática Python 3.11 foi validada com ast.parse feature_version 3.11; todos os arquivos Python compilam no runtime local.
- O YAML do workflow foi analisado com sucesso e git diff --check não apontou erros.
- A suíte completa local aprovou 307 de 307 testes em 216.078 segundos.

**Riscos/limites**

- O resultado da nova matriz remota só será conhecido após publicar o commit de correção.

**Próximos passos**

- Criar e publicar o commit de correção de CI e acompanhar a nova execução do GitHub Actions até a conclusão.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.github/workflows/ci.yml` | `ab1a06f9a6af` | `fe0474481ca7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `023e6a921488` | `8babd430c3b6` |

### 2026-09-03T01:37:13Z — Implementado M10 localmente: política de decisão determinística, Decision content-addressed e finalizador transacional sem alterar bytes do challenger avaliado.

- Session ID: `session-m10-local-20260902`
- Fingerprint final: `16226d96eedb3e09ea014422a6ea373666ea247a741fe1851601cd07e963f861`
- Git final: `051f969db75b`; status relevante: 14 item(ns)
- Delta factual: 5 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Adicionados policy.py e finalization.py, a tabela fechada config/decision-policy.yaml, as CLIs 04/05 e a suíte control/test_m10_policy_finalization.py.
- A promoção cria versão histórica de champion com os mesmos bytes avaliados; Pareto e rejected recebem referências imutáveis; journal, fsync, rename e CAS protegem recuperação.
- Decision passou a exigir policy_config_hash; COMMITTING pode alcançar FINALIZED após revalidação; PLANS, ADR-028 e handoff 10_para_11 foram atualizados.

**Decisões**

- Nenhuma conexão, atualização ou commit no GitHub foi realizada; M11--M13, Prime Agent, modelos, rede e artigo real ficaram fora do escopo.
- A política usa a precedência fechada técnica, hard gate matemático, diagnóstico, julgamento inconclusivo e candidato avaliado; ambiguidade falha fechada.

**Validações**

- python3 -m unittest discover -s control -q: 316 testes aprovados em 214.956s; aviso Duplicate name a.tex pertence à fixture negativa M3.
- python3 -m unittest -q control.test_m10_policy_finalization control.test_contracts control.test_m2_durable_state: 91 testes aprovados em 11.927s.
- python3 -m py_compile dos módulos, CLIs e teste M10; git diff --check: aprovados.

**Riscos/limites**

- FINALIZE permanece fail-closed até reports finais locais aprovados para W22, W51 e W53; uma operação real continua requerendo autorização futura.

**Próximos passos**

- M11, se autorizado, deve começar com árvore limpa, AGENTS.md, docs/compatibility.md e .prime/handoffs/10_para_11.md, sem iniciar sessão Prime sem autorização específica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/finalization.py` | `-` | `7c7378019bd2` |
| added | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `-` | `051c4c6b8824` |
| added | `.prime/handoffs/10_para_11.md` | `-` | `490423c2a9dd` |
| added | `config/decision-policy.yaml` | `-` | `461def203733` |
| added | `control/test_m10_policy_finalization.py` | `-` | `53ba08cd6f50` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `da6ca10075ff` | `fafdc5caf46a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/state_machine.py` | `22268554a056` | `7f8ee90f7496` |
| modified | `PLANS.md` | `3a87aa4bac8d` | `71404a465d0f` |
| modified | `config/schemas/decision.schema.json` | `563503d4f74d` | `bbe604ff6464` |
| modified | `control/test_contracts.py` | `3c538170db94` | `6f5d25abde8c` |
| modified | `control/test_m2_durable_state.py` | `4b328ee7fc6a` | `ec7af622272b` |
| modified | `docs/decisions.md` | `452734f3f329` | `a869cadf7e11` |
| modified | `scripts/04_compensation_policy.py` | `7330a3953b54` | `7215917a1b87` |
| modified | `scripts/05_transactional_finalizer.py` | `9446896eae0b` | `6d379c3173b9` |

### 2026-09-03T02:00:55Z — Revisão e integração pré-publicação do M10 concluídas: política/finalizador reforçados, superfícies públicas sincronizadas e regressão integral aprovada.

- Session ID: `session-m10-prepublish-20260902`
- Fingerprint final: `921c248a2e2a15ed25f7429f73926349014d146386d22ad2e188e94e321b364c`
- Git final: `051f969db75b`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 15 modificados, 0 removidos

**Mudanças**

- Acrescentada revalidação Pareto nas oito dimensões, registrada na Decision e conferida pelo finalizador sob lock.
- Acrescentado checkpoint técnico imutável com contador e limite; a fachada finalize() passou a delegar ao finalizador M10.
- README, arquitetura, skill, handoff, contexto e testes de integração foram atualizados para M10 operacional.

**Decisões**

- Referências Pareto dominadas são preservadas como evidência histórica; fronteira divergente após a Decision falha fechada.
- A revalidação M9 aceita somente os sucessores M10 DECIDED ou COMMITTING do mesmo ciclo, mantendo a vinculação ao evento DIAGNOSED original.

**Validações**

- python3 -m unittest discover -s control -q: 319 testes aprovados em 217.578s; aviso de ZIP duplicado a.tex é fixture negativa esperada.
- python3 -m unittest -v control.test_m10_policy_finalization control.test_contracts control.test_m2_durable_state: 94 testes aprovados.
- py_compile, json.tool no schema Decision, git diff --check e git fetch --prune origin aprovados; origin/main e HEAD permanecem alinhados antes do commit.

**Riscos/limites**

- Nenhum artigo real, Prime Agent, modelo ou API paga foi executado; o checkpoint técnico é manual e não inicia retry automático.

**Próximos passos**

- Criar o commit M10 e publicar o fast-forward em origin/main conforme autorização do usuário.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `31e949e57dc8` | `a008817e7381` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `fafdc5caf46a` | `7687ae22a123` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/diagnosis.py` | `17a74d7bfd39` | `5c60264a38c7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/finalization.py` | `7c7378019bd2` | `5ee4a6f5f90e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `051c4c6b8824` | `086d71ecf13b` |
| modified | `.prime/handoffs/10_para_11.md` | `490423c2a9dd` | `780be8a5c4d1` |
| modified | `PLANS.md` | `71404a465d0f` | `d92a85224cd5` |
| modified | `README.md` | `5602c8f20915` | `355f4a13d8af` |
| modified | `config/schemas/decision.schema.json` | `bbe604ff6464` | `285c0e47f450` |
| modified | `control/test_ai_handoff.py` | `8a96f1d415b2` | `7eeb838fe65e` |
| modified | `control/test_contracts.py` | `6f5d25abde8c` | `273fe28e215e` |
| modified | `control/test_m10_policy_finalization.py` | `53ba08cd6f50` | `6bd8ac5a32e6` |
| modified | `docs/architecture.md` | `45f6cf230dd1` | `d6942938ab13` |
| modified | `docs/decisions.md` | `a869cadf7e11` | `38c2a4b299e0` |
| modified | `scripts/ai_context.py` | `26aa077994cc` | `3f7517e51d98` |

### 2026-09-03T04:11:47Z — Concluído o endurecimento M10.1 local: pacote final hash-bound, rederivação da Decision, recuperação pós-recibo e cobertura transacional ampliada, sem iniciar M11.

- Session ID: `session-m10.1-hardening-20260903`
- Fingerprint final: `5c57df597e90c7bd2b9a43adefadf9951b65264fcc901b5f710a1300688fa299`
- Git final: `35c1fa6f879e`; status relevante: 11 item(ns)
- Delta factual: 2 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Adicionados os schemas versionados FinalGateReport e FinalReport; FINALIZE valida W22/W51/W53, GateReport vigente, manifesto, PDF renderizado e relatório final pelos hashes SHA-256.
- A política rederiva a única disposição permitida antes do efeito; o finalizador rejeita Decision divergente e recupera receipt pendente sem repetir a mutação.
- Ampliados contratos, testes M10, README, arquitetura, skill, plano e ADR-029 para cobrir o protocolo final M10.1.

**Decisões**

- PDF renderizado e relatório final são somente evidência local publicada previamente; M10 revalida-os, não executa renderização, artigo, Prime Agent, modelo ou rede.
- A recuperação de COMMITTING com receipt exige revalidação completa do recibo esperado antes de registrar exclusivamente o evento/checkpoint pendente.

**Validações**

- python3 -m unittest discover -s control -q: 331 testes aprovados em 245.441s; aviso Duplicate name a.tex pertence à fixture negativa de ZIP.
- python3 -m unittest -q control.test_m10_policy_finalization.M10IntegrationTests.test_every_durable_fault_boundary_recovers_exactly_once control.test_m10_policy_finalization.M10IntegrationTests.test_two_processes_share_one_finalization_receipt control.test_m10_policy_finalization.M10IntegrationTests.test_global_plateau_finalizes_only_after_complete_hash_bound_package: 3 testes aprovados em 6.773s.
- python3 -m py_compile policy.py finalization.py e git diff --check: aprovados.

**Riscos/limites**

- CONTINUE_UNCHANGED e ABORT_TECHNICAL permanecem cobertos pela tabela fechada e pelos checkpoints; a fixture integral não produz esses dois estados sem adulterar evidência imutável.

**Próximos passos**

- Somente com nova autorização: revisar/commitar/publicar M10.1; M11 continua pendente e fora de escopo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `config/schemas/final-gate-report.schema.json` | `-` | `ede3c466919b` |
| added | `config/schemas/final-report.schema.json` | `-` | `dd19b7227a10` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `a008817e7381` | `2daf907bd773` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/finalization.py` | `5ee4a6f5f90e` | `0a7f109e9e2e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `086d71ecf13b` | `cda534151c1c` |
| modified | `PLANS.md` | `d92a85224cd5` | `ce451c209d1c` |
| modified | `README.md` | `355f4a13d8af` | `44c335cc2acd` |
| modified | `control/test_contracts.py` | `273fe28e215e` | `e14816e0f348` |
| modified | `control/test_m10_policy_finalization.py` | `6bd8ac5a32e6` | `3084e0cf69b9` |
| modified | `docs/architecture.md` | `d6942938ab13` | `71e182c75e53` |
| modified | `docs/decisions.md` | `38c2a4b299e0` | `540ce5851b09` |

### 2026-09-03T04:19:31Z — Publicado M10.1 no GitHub após commit e fast-forward normais em origin/main; nenhum código adicional foi alterado nesta sessão.

- Session ID: `session-m10.1-publish-20260903`
- Fingerprint final: `5c57df597e90c7bd2b9a43adefadf9951b65264fcc901b5f710a1300688fa299`
- Git final: `9c598ba8a373`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Commit 9c598ba reuniu o endurecimento M10.1, schemas finais, testes, documentação pública e artefatos de handoff já validados.

**Decisões**

- A publicação usou push normal de main, sem force-push, rebase, reset ou alteração de histórico remoto.

**Validações**

- git fetch --prune origin confirmou HEAD e origin/main alinhados antes do commit (0 e 0); git diff --check aprovado; git push origin main publicou 35c1fa6..9c598ba.

**Riscos/limites**

- M11--M13 continuam pendentes; não houve execução de artigo, Prime Agent, modelo, API paga ou instalação.

**Próximos passos**

- Nenhum passo pendente para M10.1; iniciar M11 somente sob autorização específica e com nova árvore limpa.

### 2026-09-03T05:00:04Z — Implementação local do M11 concluída: a camada operacional agora expõe as APIs existentes por uma ponte JSON-in/JSON-out, nove templates planos, check local e launcher Prime fail-closed; documentação, runbook, compatibilidade e handoff foram sincronizados sem iniciar M12.

- Session ID: `session-m11-local-20260903`
- Fingerprint final: `769f42631f2e59ed03609f618d6a2a3713c2f4e640d109ce57d98ed945e37dde`
- Git final: `1fec40893496`; status relevante: 22 item(ns)
- Delta factual: 13 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Adicionada scripts/article_loop_command.py como ponte única para bootstrap, preflight, run, status, checkpoint, pause, resume, stop e finalize, com validação de raiz/IDs/envelopes e dry-run padrão.
- Adicionados nove templates diretamente em .prime/agent/prompts/, guardrails M11 aditivos no APPEND_SYSTEM.md, check.sh, start-prime.sh e docs/runbook.md.
- Atualizados skill, arquitetura, compatibilidade, README, PLANS, ADR-030, testes M11 e handoff 11_para_12; settings.json foi deliberadamente omitido por ausência de schema confirmado.

**Decisões**

- O launcher só encaminha --skill e --prompt-template, após autorização/configuração explícitas, STOP ausente, preflight M3 e orçamento aprovados; defaults atuais continuam sem modelo e sem API paga.
- A ausência local do binário prime-agent não é compensada por instalação, opção global, sessão fake, credencial, rede, autonomous ou refine; o smoke test live fica pendente.

**Validações**

- python3 -m unittest discover -s control -q: 346 testes aprovados em 267.946s; o único aviso foi Duplicate name: a.tex da fixture negativa M3.
- python3 -m unittest -q control.test_contracts control.test_ai_handoff control.test_m11_commands: 75 testes aprovados.
- python3 -m py_compile scripts/article_loop_command.py control/test_m11_commands.py; bash -n bin/check.sh bin/start-prime.sh; git diff --check: aprovados.
- bash bin/check.sh e bash bin/start-prime.sh --dry-run --template article-run: aprovados, com prime_started=false e model_called=false; caminho live parou no orçamento fail-closed.
- HEAD permaneceu 1fec408934962f87bdedc3fce05e263a8f7c9f76 e não houve commit ou publicação.

**Riscos/limites**

- prime-agent não foi encontrado no PATH nem no caminho histórico documentado; shellcheck também não está disponível, portanto o smoke test real e essa análise permanecem pendentes.
- A integração live continua exigindo sessão Prime autorizada, PrimeRLMAdapter explícito, /rlm-max-depth 2 por sessão e configuração de orçamento/autorização futura.

**Próximos passos**

- Manter M12 e qualquer execução live fora desta árvore até nova autorização específica; quando houver instalação compatível, fazer somente o smoke test operacional autorizado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/prompts/article-bootstrap.md` | `-` | `e2c6a78b7ba5` |
| added | `.prime/agent/prompts/article-checkpoint.md` | `-` | `6281a032e06a` |
| added | `.prime/agent/prompts/article-finalize.md` | `-` | `4809390c52a0` |
| added | `.prime/agent/prompts/article-pause.md` | `-` | `48e6bd2a31e3` |
| added | `.prime/agent/prompts/article-preflight.md` | `-` | `17cdeb2c563e` |
| added | `.prime/agent/prompts/article-resume.md` | `-` | `933189537ff5` |
| added | `.prime/agent/prompts/article-run.md` | `-` | `2c71b663c2f5` |
| added | `.prime/agent/prompts/article-status.md` | `-` | `7e8853e4e29f` |
| added | `.prime/agent/prompts/article-stop.md` | `-` | `7d9a74a1302a` |
| added | `.prime/handoffs/11_para_12.md` | `-` | `3d11ea0dd239` |
| added | `control/test_m11_commands.py` | `-` | `041e9cc2ebf9` |
| added | `docs/runbook.md` | `-` | `081ced68a389` |
| added | `scripts/article_loop_command.py` | `-` | `626e29247e77` |
| modified | `.prime/agent/APPEND_SYSTEM.md` | `09f65d8308cc` | `00651a431820` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `2daf907bd773` | `030bc8b30701` |
| modified | `PLANS.md` | `ce451c209d1c` | `8ffcb5c9ec6c` |
| modified | `README.md` | `44c335cc2acd` | `9319ca1f60dd` |
| modified | `bin/check.sh` | `cebf4561239f` | `53cf8c2e4765` |
| modified | `bin/start-prime.sh` | `cebf4561239f` | `5805e1b6f491` |
| modified | `docs/architecture.md` | `71e182c75e53` | `5cdd7fde951e` |
| modified | `docs/compatibility.md` | `03174c609124` | `545e2ce3590f` |
| modified | `docs/decisions.md` | `540ce5851b09` | `bc0718acbe4e` |

### 2026-09-03T05:04:53Z — Commit e publicação da implementação local da M11 concluídos no repositório LOOP-PRIMER; a integração de comandos, templates, runbook, testes e guardrails foi enviada para origin/main sem iniciar execução científica, Prime Agent ou modelos.

- Session ID: `session-m11-publish-20260903`
- Fingerprint final: `769f42631f2e59ed03609f618d6a2a3713c2f4e640d109ce57d98ed945e37dde`
- Git final: `87c26ae37330`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Criado o commit 87c26ae (feat(m11): add local Prime Agent command integration) com os 26 arquivos preparados da M11.
- Publicado main para https://github.com/Walc21/LOOP-PRIMER.git via git push origin main, sem force push.

**Decisões**

- Manter o histórico de encerramento e o snapshot AI versionados junto do trabalho, conforme AGENTS.md, e registrar a publicação em uma sessão própria.

**Validações**

- git fetch --prune origin concluído; git rev-list --left-right --count HEAD...origin/main retornou 0 0 após o push; HEAD e origin/main apontam para 87c26ae.
- As validações locais da M11 permanecem registradas na sessão anterior: regressão completa 346 testes OK, testes dedicados 15/15 OK, py_compile, bash -n, git diff --check e smoke checks locais.

**Riscos/limites**

- A execução live permanece bloqueada por padrão e não foi iniciada; Prime Agent, modelos, APIs pagas e rede de execução científica não foram usados.

**Próximos passos**

- M12 permanece como próximo marco, sem ação adicional nesta sessão.

### 2026-09-03T05:18:47Z — Avaliada a prontidão para iniciar M12 após a publicação da M11; nenhum código, configuração, execução live, modelo, Prime Agent ou rede foi iniciado nesta sessão. O M12 permanece pendente e seu escopo foi separado das instruções de execução real.

- Session ID: `session-m12-readiness-20260903`
- Fingerprint final: `769f42631f2e59ed03609f618d6a2a3713c2f4e640d109ce57d98ed945e37dde`
- Git final: `af08c798df37`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nenhum arquivo de produto ou contrato M0--M11 foi alterado; somente o registro obrigatório desta sessão diagnóstica foi acrescentado.

**Decisões**

- Para iniciar M12, preservar defaults fail-closed e executar apenas implementação offline de orçamento durável, observabilidade e operação prolongada limitada; perfis e execução live continuam opt-in por run.

**Validações**

- Estado observado: main limpa e alinhada com origin/main antes do diagnóstico; M11 publicado em af08c79, com implementação em 87c26ae; a evidência da regressão M11 de 346 testes permanece no handoff 11_para_12.md.

**Riscos/limites**

- O binário Prime Agent não está disponível nesta sessão e a operação live real continua bloqueada; nenhum custo, modelo, credencial ou rede deve ser introduzido para começar o código M12.

**Próximos passos**

- Sob autorização explícita para implementar somente M12, repetir o precheck com suíte completa, inventariar fronteiras consumidoras e definir os contratos do BudgetLedger/observabilidade antes de editar.

### 2026-09-03T06:08:39Z — M12 implementado localmente sobre a base M11: ledger de orçamento durável, observabilidade estruturada redigida, perfis opt-in e status operacional; execução real permanece desabilitada e M13 não foi iniciado.

- Session ID: `session-8285cd8003cfdf5a27bb`
- Fingerprint final: `7580bfaf8dc057fa94fbb59c0b688b1f799b4c873a6647eacd838bb83ec692d2`
- Git final: `af08c798df37`; status relevante: 18 item(ns)
- Delta factual: 6 adicionados, 12 modificados, 0 removidos

**Mudanças**

- Adicionados BudgetLedger e StructuredLogger com eventos append-only/content-addressed, lock, reservas atômicas, reconciliação idempotente, UNCERTAIN, deadlines retomáveis, binding monotônico de configuração e status humano/JSON por limite.
- Adicionados schemas M12, configuração fail-closed, integração de status na ponte local e handoff .prime/handoffs/12_para_13.md; documentação e testes atualizados.

**Decisões**

- Preservar model_execution, APIs pagas, rede, perfis e dry-run desabilitados; live exige autorização explícita vinculada a run, perfil, hash, provider/modelo, teto e timestamp.
- Não alterar orchestrator, state machine, critérios científicos, gates ou conteúdo; não fazer commit/publicação nesta sessão.

**Validações**

- python3 -m unittest control.test_m12_budget_observability control.test_m11_commands control.test_contracts -q: 87 testes aprovados.
- python3 -m unittest discover -s control -q: 366 testes aprovados em 246.975s; somente warning esperado Duplicate name: a.tex no fixture negativo de ZIP.
- python3 -m py_compile nos módulos M12 e scripts/article_loop_command.py: OK; bash bin/check.sh: OK, prime_agent_discovered=false, model_execution_enabled=false, perfis desabilitados.

**Riscos/limites**

- Prime Agent não está disponível nesta máquina; nenhum smoke test live, modelo, rede ou operação prolongada real foi executado. Commit e publicação GitHub permanecem pendentes de autorização explícita.

**Próximos passos**

- Antes de M13, validar a árvore/histórico M12 e decidir explicitamente se deve haver commit; qualquer operação live exige nova configuração versionada e autorização específica por run.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `-` | `79e089767cc0` |
| added | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `-` | `843fb7b0eca7` |
| added | `.prime/handoffs/12_para_13.md` | `-` | `6b6381b53320` |
| added | `config/schemas/budget-event.schema.json` | `-` | `50a2c40ab3ad` |
| added | `config/schemas/observability-event.schema.json` | `-` | `e4d1ac474059` |
| added | `control/test_m12_budget_observability.py` | `-` | `4c18cab99ae3` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `030bc8b30701` | `e2400db7b022` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `7687ae22a123` | `14d02ad12848` |
| modified | `PLANS.md` | `8ffcb5c9ec6c` | `3e2b5a9540fa` |
| modified | `README.md` | `9319ca1f60dd` | `e3177b62485f` |
| modified | `bin/check.sh` | `53cf8c2e4765` | `7da00cfe872e` |
| modified | `config/budgets.yaml` | `3c70f903c84d` | `6000c58d4ea4` |
| modified | `control/test_contracts.py` | `e14816e0f348` | `feb03d159a19` |
| modified | `control/test_m11_commands.py` | `041e9cc2ebf9` | `344693b92f05` |
| modified | `docs/architecture.md` | `5cdd7fde951e` | `756dc8e755cb` |
| modified | `docs/decisions.md` | `bc0718acbe4e` | `aa038a86a30e` |
| modified | `docs/runbook.md` | `081ced68a389` | `f067531f3d3d` |
| modified | `scripts/article_loop_command.py` | `626e29247e77` | `09b6ae4eafc7` |

### 2026-09-03T19:09:00Z — Avaliação diagnóstica do estado atual após a publicação do M12: integridade local e regressão completa aprovadas, branch main alinhada ao origin/main, M13 ainda pendente e execução live corretamente bloqueada.

- Session ID: `session-m12-evaluation-20260903`
- Fingerprint final: `7580bfaf8dc057fa94fbb59c0b688b1f799b4c873a6647eacd838bb83ec692d2`
- Git final: `e5eb78fbce40`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nenhum arquivo de produto, contrato, configuração, código ou marco foi alterado; somente o registro obrigatório desta sessão diagnóstica e o contexto gerado foram atualizados.

**Decisões**

- Considerar o M12 tecnicamente saudável para avançar ao planejamento do M13, preservando os defaults fail-closed e sem autorizar Prime Agent, modelos, rede ou APIs pagas.

**Validações**

- bash bin/check.sh: status success; live_ready=false; model_execution_enabled=false; paid_apis_enabled=false; perfis calibration e overnight desabilitados; prime_agent_discovered=false.
- python3 -m unittest discover -s control -q: 366 testes aprovados em 231.770s; único warning conhecido Duplicate name: a.tex no fixture adversarial de ZIP.
- git rev-list --left-right --count HEAD...origin/main retornou 0 0; HEAD e origin/main apontam para e5eb78f feat(m12): add durable budget observability.

**Riscos/limites**

- O handoff 12_para_13.md ainda descreve corretamente a sessão de implementação pré-commit, mas sua frase de que não houve commit/publicação está desatualizada em relação ao estado atual e pode confundir o próximo operador.
- M13 possui objetivo geral, mas ainda carece de um plano detalhado e critérios sistêmicos específicos antes da implementação.

**Próximos passos**

- Se autorizado, planejar M13 em PLANS.md e docs/decisions.md, corrigir a superfície de handoff/publicação e então implementar testes sistêmicos e empacotamento sem executar o artigo real.

### 2026-09-03T20:22:56Z — M12.5 implementado como camada aditiva de routing de inferência governada pelo BudgetLedger M12, sem alterar M6 e sem iniciar M13; aceitação integral permanece aberta somente pelo smoke HTTP loopback bloqueado pelo sandbox.

- Session ID: `session-2dffb2bba91ea37f3f05`
- Fingerprint final: `42f5751f17afacc240f805894624af2f74ceb14298b9e5d6facf79791a1600ba`
- Git final: `e5eb78fbce40`; status relevante: 20 item(ns)
- Delta factual: 5 adicionados, 15 modificados, 0 removidos

**Mudanças**

- Adicionados registry, router, request/result/receipt, store write-once e runtime transacional em inference.py.
- Adicionados fake determinístico e backend local OpenAI-compatible limitado a loopback em inference_backends.py, além do schema de receipt.
- Estendidos autorização routed hash-bound, status, preflight/check, observabilidade, documentação, testes e handoff 12_5_para_13.

**Decisões**

- PrimeRLMAdapter.spawn(prompt, name) permaneceu intacto; seleção de modelo por filho foi registrada como unsupported_verified porque o Prime Agent não está instalado neste host.
- Targets pagos permanecem recusados porque M12 não possui enforcement monetário duro pré-chamada; defaults inference/local/remote/paid permanecem falsos.
- M12.5 não é executor de papel RLM: opera apenas pedidos derivados de AgentTask sem substituir handles, receipts ou hierarquia M6.

**Validações**

- python3 -m unittest discover -s control -q: 395 testes aprovados, 1 skip do fixture HTTP loopback.
- Suítes M12.5, M12, M11 e contratos: 116 testes aprovados, 1 skip do fixture HTTP loopback.
- py_compile dos Python alterados/criados, bash -n bin/check.sh, bin/check.sh, json.tool do schema e git diff --check: aprovados.
- bin/check.sh confirmou inference desabilitada, zero targets, paid_runtime_ready false, Prime não descoberto e policy hash estável.

**Riscos/limites**

- O sandbox recusou socket loopback e a elevação foi negada; o critério J não foi provado e M12.5 não foi marcado como integralmente aceito.
- shellcheck não está instalado; não houve instalação global.

**Próximos passos**

- Antes de M13, executar control.test_m125_inference_routing.M125LoopbackBackendTests em ambiente que permita socket local e confirmar todos os cenários HTTP.
- Manter Prime, modelos, rede remota e targets pagos desabilitados até nova autorização específica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `-` | `2b6a50fad3ad` |
| added | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `-` | `7158723dfaa6` |
| added | `.prime/handoffs/12_5_para_13.md` | `-` | `e73540e766e6` |
| added | `config/schemas/inference-receipt.schema.json` | `-` | `21ae25d44751` |
| added | `control/test_m125_inference_routing.py` | `-` | `a580527f775b` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `e2400db7b022` | `e222eb98ae1c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `14d02ad12848` | `09902d2c1a1f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `79e089767cc0` | `b0f41c695b43` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `843fb7b0eca7` | `bb380abefcb5` |
| modified | `PLANS.md` | `3e2b5a9540fa` | `f29dacfae80c` |
| modified | `README.md` | `e3177b62485f` | `99310c8e1ff7` |
| modified | `bin/check.sh` | `7da00cfe872e` | `811b45294a81` |
| modified | `config/budgets.yaml` | `6000c58d4ea4` | `bc9498cc9e79` |
| modified | `control/test_contracts.py` | `feb03d159a19` | `00fa5c6c2444` |
| modified | `docs/architecture.md` | `756dc8e755cb` | `5dd2e60cd660` |
| modified | `docs/compatibility.md` | `545e2ce3590f` | `0d9cefb2b755` |
| modified | `docs/decisions.md` | `aa038a86a30e` | `eb992674718f` |
| modified | `docs/runbook.md` | `f067531f3d3d` | `77c793dce656` |
| modified | `scripts/ai_context.py` | `3f7517e51d98` | `030ac491a33d` |
| modified | `scripts/article_loop_command.py` | `09b6ae4eafc7` | `fdd07a8a61cd` |

### 2026-09-03T20:28:25Z — Publicação do M12.5 concluída no GitHub por fast-forward, preservando a limitação declarada do smoke HTTP loopback e sem iniciar M13.

- Session ID: `session-8099f5a97e6e063424d5`
- Fingerprint final: `686362339e8f53fe7142b94031908e3133136fe3b8aadf602bdc362c273fa1f6`
- Git final: `dbf411c80ae0`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- Atualizados PLANS.md e o handoff 12_5_para_13.md com o commit e a publicação efetivamente observados.

**Decisões**

- A implementação e o registro de publicação permanecem em commits separados para que o histórico final reflita fatos já confirmados.
- Nenhum force-push, rebase, modelo, Prime Agent, target pago ou M13 foi executado.

**Validações**

- git fetch --prune origin e git rev-list confirmaram HEAD...origin/main em 0 0 antes do commit.
- bin/check.sh passou e as suítes M12.5/M12/M11/contratos executaram 116 testes com sucesso e 1 skip de loopback antes da publicação.
- Commit dbf411c publicado com sucesso: e5eb78f..dbf411c main -> main.

**Riscos/limites**

- O critério J do M12.5 continua pendente porque o sandbox não permite abrir o fixture HTTP loopback.

**Próximos passos**

- Executar o fixture loopback em ambiente permitido antes de declarar aceitação integral do M12.5 ou iniciar M13.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/handoffs/12_5_para_13.md` | `e73540e766e6` | `d1b564d69d81` |
| modified | `PLANS.md` | `f29dacfae80c` | `3d5999659a31` |

### 2026-09-03T21:27:30Z — Corrigiu a falha da CI M12.5 causada por conexão HTTP fechada sem resposta, publicou a correção e confirmou a matriz GitHub Actions Python 3.11–3.13 integralmente verde.

- Session ID: `session-87ecd36b0d1ddca820bd`
- Fingerprint final: `c2a68d3819a2b48ec4e0c3ef4fe42fd337ec12dc6baef2f17ebdc48632fb61e8`
- Git final: `49fad01ca1a0`; status relevante: 3 item(ns)
- Delta factual: 0 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Inference backend agora normaliza RemoteDisconnected, ConnectionResetError e BrokenPipeError diretos como BACKEND_FAILURE pós-envio.
- Cobertura socketless reproduz a exceção exata e testes M11 deixaram de depender da presença real do binário Prime no host.
- README, PLANS, ADR-032, compatibilidade e handoff M12.5 foram sincronizados com a correção e a evidência da CI.

**Decisões**

- Falhas de transporte após envio preservam sent=True e levam a reserva para UNCERTAIN; não há retry implícito nem ampliação de rede ou custo.
- A presença de prime-agent no PATH é diagnóstico, não autorização para sessão, modelo ou API.

**Validações**

- Suíte local completa: 396 testes passaram em 280.579s, com 1 skip explícito do fixture loopback bloqueado pelo sandbox.
- Subconjunto M12.5/M12/M11/contratos: 117 testes passaram, com 1 skip local.
- bin/check.sh passou com inference, execução de modelo e targets pagos desabilitados.
- GitHub Actions run 33807419247 passou em Python 3.11, 3.12 e 3.13; 399 testes por job em 213.130s, 248.472s e 233.922s, respectivamente.
- git diff --check passou após a sincronização documental.

**Riscos/limites**

- shellcheck permanece indisponível localmente e não foi instalado; o sandbox local continua sem socket loopback, mitigado pela matriz CI real.

**Próximos passos**

- M13 permanece não iniciado e requer solicitação própria; Prime Agent, modelo e targets pagos exigem autorização específica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `7158723dfaa6` | `65c9818e9c4e` |
| modified | `.prime/handoffs/12_5_para_13.md` | `d1b564d69d81` | `87908f4d39d0` |
| modified | `PLANS.md` | `3d5999659a31` | `3debcefda243` |
| modified | `README.md` | `99310c8e1ff7` | `1471a09b2065` |
| modified | `control/test_m11_commands.py` | `344693b92f05` | `bccd8c0c2165` |
| modified | `control/test_m125_inference_routing.py` | `a580527f775b` | `175fbc5fd342` |
| modified | `docs/compatibility.md` | `0d9cefb2b755` | `f532eaf0a54a` |
| modified | `docs/decisions.md` | `eb992674718f` | `b8a1c20354ac` |

### 2026-09-03T22:46:53Z — M12.5.1 Phase A implementada e validada localmente como ligação dual end-to-end por departamento, com contexto autorizado, privacidade por run, output científico durável, teto monetário inteiro e recovery sem reinferência; configuração e live permanecem deliberadamente inativos e M13 não foi iniciado.

- Session ID: `session-6c69bb7f70ed5c903379`
- Fingerprint final: `1e80fe6ddcc01dc9f783314b6f6795f52ea1ac71c946108a5bfea483e18b30fd`
- Git final: `ba316b50a707`; status relevante: 22 item(ns)
- Delta factual: 6 adicionados, 16 modificados, 0 removidos

**Mudanças**

- Adicionado execution.py com ExecutionPolicy, ContextMaterializer, RoutedControlAdapter, DualExecutionAdapter, DualExecutionController e readiness em três níveis.
- InferenceRuntime agora vincula context_hash e privacy_mode, publica output científico write-once antes do receipt, recupera crashes sem nova chamada e suporta pricing canônico e backend remoto HTTPS sem proxy ou redirect.
- BudgetLedger agora reserva, reconcilia e reporta custo inteiro sob teto de 10000000 microunits USD; autorização vincula teto e moeda, usage desconhecido conserva reserva e overrun bloqueia novas chamadas.
- Configuração ativa ganhou execution disabled, mapa vazio e privacy deny_remote; schema, CLI check/status, documentação, exemplo humano, inventário model-driven e handoff M12.5.1 foram sincronizados.
- Cobertura offline M12.5.1 adicionada para S10 routed e S20 Prime simulado, privacidade, contexto, custo, júri por model, backend remoto mockado, concorrência e recuperação.

**Decisões**

- Seleção ocorre apenas por departamento: Prime preserva spawn prompt/name e routed usa controle local persistente para Sxx com workers no InferenceRuntime, convergindo no receipt e DepartmentPacket M6.
- A capacidade monetária paid_runtime_ready é verdadeira no código, mas execution, inference, targets, routes, allow_paid e live continuam desabilitados até configuração e autorização humanas.
- Independência de júri recomenda comparação por model; independence_group legacy permanece interpretável.
- Prime 0.9.1 foi observado apenas por versão, portanto seleção de modelo por filho permanece unknown_on_current_version.

**Validações**

- python3 -m unittest discover -s control -q: 410 testes aprovados em 268.029s, com 1 skip histórico do fixture loopback.
- Suítes M12.5.1, M12.5 e M12 dedicadas: 63 testes aprovados, com 1 skip histórico.
- py_compile dos módulos Python alterados/criados e do teste M12.5.1: aprovado.
- git diff --check e bash -n bin/check.sh bin/start-prime.sh: aprovados.
- bin/check.sh: aprovado; implementation_ready=true, configuration_ready=false, live_ready=false, zero targets/rotas, deny_remote, teto 10000000 USD.

**Riscos/limites**

- Nenhum smoke Prime, modelo local/remoto, rede real, API paga, credencial ou artigo real foi executado; configuração humana permanece obrigatória.
- A seleção Prime de modelo por filho em 0.9.1 não foi auditada além da versão e permanece unknown_on_current_version.
- A matriz GitHub Actions Python 3.11-3.13 não foi disparada nesta sessão; o workflow existente executará os novos testes offline quando publicado.

**Próximos passos**

- Configuração humana futura deve escolher mapa S10-S50, targets e modelos, endpoints, preços, rotas, privacy mode e autorização de run sem gravar segredo.
- Qualquer smoke live precisa de pedido e autorização separados; M13 continua pendente.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `-` | `6f8d86ccf803` |
| added | `.prime/handoffs/12_5_1_human_configuration.md` | `-` | `c679cec819ee` |
| added | `control/test_m1251_dual_execution.py` | `-` | `35ee4e9c290a` |
| added | `docs/examples/m1251-human-configuration.yaml` | `-` | `26746a614b84` |
| added | `docs/m1251-phase-a-audit.md` | `-` | `81596d449460` |
| added | `docs/model-driven-surfaces.md` | `-` | `d1fb59e1b2b6` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `e222eb98ae1c` | `cf254794a433` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `09902d2c1a1f` | `36a0327810c3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `b0f41c695b43` | `f4fc7767d6ba` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `2b6a50fad3ad` | `5cfc2e6cd444` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `65c9818e9c4e` | `395c005c5cb7` |
| modified | `PLANS.md` | `3debcefda243` | `cfc7ee23f0f9` |
| modified | `README.md` | `1471a09b2065` | `d796aa3ec6e7` |
| modified | `bin/check.sh` | `811b45294a81` | `275ae836c32f` |
| modified | `config/budgets.yaml` | `bc9498cc9e79` | `dc93a24029f2` |
| modified | `config/schemas/inference-receipt.schema.json` | `21ae25d44751` | `76f33221f512` |
| modified | `control/test_m125_inference_routing.py` | `175fbc5fd342` | `d6c8ab02fb27` |
| modified | `docs/architecture.md` | `5dd2e60cd660` | `018f518aebba` |
| modified | `docs/compatibility.md` | `f532eaf0a54a` | `be929550d830` |
| modified | `docs/decisions.md` | `b8a1c20354ac` | `5f708176ecd7` |
| modified | `docs/runbook.md` | `77c793dce656` | `881f74e79ed6` |
| modified | `scripts/article_loop_command.py` | `fdd07a8a61cd` | `0699196206ee` |

### 2026-09-03T22:47:46Z — Correção documental final da M12.5.1: o handoff humano agora reproduz literalmente todos os campos obrigatórios do prompt, sem preencher provider, runtime, endpoint, modelo, capacidade, credencial, preço, privacidade, mapa, rota ou autorização.

- Session ID: `session-6a3c1d5e54217ee4379f`
- Fingerprint final: `0b054cba462067ce0b3592858ffda29ff3d7071c517e66f3707fe23f32db4770`
- Git final: `ba316b50a707`; status relevante: 22 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- A checklist HUMAN CONFIGURATION REQUIRED foi alinhada palavra por palavra ao contrato da Phase A.

**Decisões**

- Manter todos os campos humanos vazios; exemplos permanecem somente em docs/examples e a configuração ativa continua disabled.

**Validações**

- Leitura do trecho CODE COMPLETE até HUMAN CONFIGURATION REQUIRED confirmou os dois headings e os 15 campos exatos.
- git diff --check e bin/check.sh passaram após a correção documental.

**Riscos/limites**

- Configuração humana e qualquer smoke live continuam fora da Phase A.

**Próximos passos**

- O humano deverá preencher a checklist em fase posterior e autorizar separadamente qualquer execução live.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/handoffs/12_5_1_human_configuration.md` | `c679cec819ee` | `72b1a756244d` |

### 2026-09-03T22:48:42Z — Sincronização final da CI para M12.5.1 sem enfraquecer a matriz ou a suite.

- Session ID: `session-6cd6a464487f4b67221c`
- Fingerprint final: `eb05e97f915ce52ccdf84dd6a04f7a3796c78887835084ce2a816783ff9601b3`
- Git final: `ba316b50a707`; status relevante: 23 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Workflow CI renomeado para M0-M12.5.1 e passou a executar sintaxe shell e bin/check.sh antes da regressão descoberta automaticamente.

**Decisões**

- Preservar a matriz Python 3.11, 3.12 e 3.13 e o unittest discover completo; testes M12.5.1 permanecem offline e o backend remoto é mockado.

**Validações**

- YAML do workflow foi carregado por PyYAML; bash -n, bin/check.sh e git diff --check passaram.

**Riscos/limites**

- O workflow atualizado não foi disparado no GitHub nesta sessão; validação de CI remota ocorrerá somente após publicação futura.

**Próximos passos**

- Ao publicar futuramente, observar os três jobs 3.11-3.13 sem habilitar modelo, API ou target.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.github/workflows/ci.yml` | `fe0474481ca7` | `61350e140d71` |

### 2026-09-03T23:22:24Z — Publicação da M12.5.1 Phase A concluída no GitHub por fast-forward, incluindo correção pré-publicação do contrato executável de bin/check.sh e validação local/remota integral.

- Session ID: `session-709c7c983dca0c4e1fcc`
- Fingerprint final: `8126b4d30eb36acca6affdaa8c270321c31ba9c2c75ba77befd116ed0340f766`
- Git final: `e238b8891baa`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 3 modificados, 0 removidos

**Mudanças**

- Commit e238b88 (feat(m12.5.1): add dual execution phase A) publicou os 28 arquivos de implementação, contratos, testes, documentação e handoff em origin/main.
- O teste de scaffold passou a exigir bin/check.sh executável, preservando bin/start-prime.sh não executável e bin/preflight.sh executável, conforme a invocação literal da Phase A e da CI.

**Decisões**

- Publicar somente por push normal fast-forward, sem force-push ou reescrita; manter execução, modelos, targets remotos e APIs pagas desabilitados.

**Validações**

- git fetch --prune origin e git rev-list --left-right --count HEAD...origin/main confirmaram alinhamento 0 0 antes da publicação.
- python3 -m unittest discover -s control -p test_*.py -q passou com 410 testes e 1 skip em 255.130 s após a correção contratual.
- py_compile dos Python alterados, git diff --check, bash -n bin/check.sh bin/start-prime.sh, bin/check.sh e varredura de padrões óbvios de credenciais passaram.
- GitHub Actions run 33816899914 concluiu com sucesso a matriz Python 3.11, 3.12 e 3.13 para o commit e238b88.

**Riscos/limites**

- Configuração humana, endpoints, modelos, preços, credencial via ambiente e autorização live continuam ausentes; configuration_ready e live_ready permanecem false.

**Próximos passos**

- Preencher .prime/handoffs/12_5_1_human_configuration.md em uma fase humana posterior antes de qualquer smoke live; M13 permanece não iniciado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `cfc7ee23f0f9` | `c5f7127e3b7d` |
| modified | `control/test_contracts.py` | `00fa5c6c2444` | `aa3d80791b67` |
| modified | `docs/decisions.md` | `5f708176ecd7` | `83b3f1f550c5` |

### 2026-09-05T01:41:08Z — M12.5.1 clean promotion candidate finalized offline from baseline 562cbbf.

- Session ID: `session-3ec0ef358b1a25a76f99`
- Fingerprint final: `6312949b3a5dc49eb7a85f20f7dddf5b430c000a16b25b9e25be917cc663b8c7`
- Git final: `562cbbf28447`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 10 modificados, 0 removidos

**Mudanças**

- Promoted the final model-scientific-payload and LOOP-trusted-envelope composition with generic structured output and canonical downstream AgentProposal validation.
- Excluded the B1 branch-bound live smoke harness from the promotion because it was not a reusable fail-closed diagnostic.
- Updated PLANS.md and ADR-033 with the promoted ownership boundary and configuration limits.

**Decisões**

- Keep canonical AgentTask and AgentProposal schemas, M6 receipt identity validation, and inert budgets configuration unchanged.
- Do not retain an alternate model-supplied identity-constant path or an implicit-live diagnostic harness.

**Validações**

- Focused tests passed: test_m125_inference_routing 36 tests with 1 loopback skip; test_m1251_dual_execution 14; test_m6_orchestration 43.
- Full regression passed: python3 -m unittest discover -s control -q, 417 tests with 1 loopback skip.
- py_compile, git diff --check, bin/check.sh, schema/config diff, and tracked-artifact scan passed.

**Riscos/limites**

- No live model, provider, network call, remote target, paid API, or M13 execution occurred; human configuration is still required for any future live smoke.

**Próximos passos**

- Review and merge this one promotion commit only after separate authorization; do not configure or execute inference.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.gitignore` | `1d23a95bcdb4` | `293dc90f4e63` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `36a0327810c3` | `186ba528897d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `6f8d86ccf803` | `c777f1e7d74f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `5cfc2e6cd444` | `ab4a01e90de4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `395c005c5cb7` | `a538afb419e9` |
| modified | `PLANS.md` | `c5f7127e3b7d` | `bf3ba60f6e1a` |
| modified | `control/test_m1251_dual_execution.py` | `35ee4e9c290a` | `4a4206f336c4` |
| modified | `control/test_m125_inference_routing.py` | `d6c8ab02fb27` | `2a700ab8ead2` |
| modified | `control/test_m6_orchestration.py` | `748aab32dc74` | `c8a90dee0e45` |
| modified | `docs/decisions.md` | `83b3f1f550c5` | `7c9ca1da4295` |

### 2026-09-05T01:42:06Z — M12.5.1 clean promotion committed locally on m1251-promote-local.

- Session ID: `session-f63fe2314358a393aae7`
- Fingerprint final: `6312949b3a5dc49eb7a85f20f7dddf5b430c000a16b25b9e25be917cc663b8c7`
- Git final: `973d0d46e74f`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Created the single clean promotion commit 973d0d46e74fc9a9110669fab86ff3a5e89bc43e from baseline 562cbbf.

**Decisões**

- Keep the promotion local only: no push, no merge to main, no live configuration.

**Validações**

- Post-commit working tree was clean; the committed candidate had already passed focused tests, full 417-test regression, py_compile, git diff --check, bin/check.sh, schema/config invariants, and artifact scan.

**Riscos/limites**

- Remote providers, paid inference, and live smoke remain disabled; M13 remains unstarted.

**Próximos passos**

- A separately authorized reviewer may inspect or merge the single promotion commit; do not run inference without explicit human configuration and authorization.

### 2026-09-05T00:02:51Z — Revisão diagnóstica offline e somente leitura da arquitetura de segurança no HEAD 562cbbf, com mapeamento dos caminhos Prime e routed, recursos efetivos, fluxos privilegiados e controles por componente.

- Session ID: `session-5bc7ce151a9d498d5175`
- Fingerprint final: `8126b4d30eb36acca6affdaa8c270321c31ba9c2c75ba77befd116ed0340f766`
- Git final: `562cbbf28447`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nenhum código-fonte, configuração ou artefato científico foi alterado; somente o histórico/contexto obrigatório de handoff foi atualizado.

**Decisões**

- Manter separados os caminhos Prime, inferência local e inferência remota, além das autoridades independentes de ingestão, estado, síntese, júri e finalização.

**Validações**

- Inspeção estática offline com rg, nl e sed; HEAD confirmado como 562cbbf28447b6c4b3a4002aabedfd0a22a4bdcf; nenhum código da aplicação, modelo, Prime Agent ou serviço externo foi executado.

**Riscos/limites**

- Implementação externa do Prime Agent, permissões efetivas do host e serviço remoto/TLS não estão no repositório e permanecem pré-requisitos não verificados.

**Próximos passos**

- O agente principal deve verificar os fatos materiais e incorporar o threatModel e as divergências documentais ao resultado da varredura.

### 2026-09-05T02:45:32Z — M13 concluído como camada de aceitação de sistema e auditoria independente offline: ciclos sintéticos completos até promoção, Pareto e rejeição, com preservação do PDF original e checkpoint local revisável sobre b15526e.

- Session ID: `session-89af3d3114afa07a3873`
- Fingerprint final: `d935abdefc074d8bf3c6a6eaa9c67f0f0d51ca454592bc74a3d358e607f11879`
- Git final: `b15526ef4aca`; status relevante: 16 item(ns)
- Delta factual: 6 adicionados, 10 modificados, 0 removidos

**Mudanças**

- Adicionados control/m13_fixture.py, control/test_m13_system_delivery.py e scripts/m13_system_check.py: 25 cenários de aceitação e CLI com conservação opcional de evidência ou auditoria somente leitura.
- Adicionado article_loop.delivery.verify_delivery, exportado pela fachada: revalidação composta M3/M7/M8/M9/M10, manifesto/ponteiro/receipt/evento final e cadeia budget/route/output/inference receipt/M6.
- Estendida somente a revalidação explícita M9 para FINALIZATION_APPLIED do mesmo ciclo, sem autorizar refoco normal depois de conclusão.
- Atualizados PLANS, ADR-034, arquitetura, README, runbook, skill, handoff 13_final, descoberta do handoff final no gerador de contexto e rótulos da CI para M13.

**Decisões**

- Manter os schemas, 21 papéis, 16 estados e 9 ações intactos. Nenhuma dependência nova, configuração live, modelo, Prime Agent ou provedor remoto executado.
- Usar dublês apenas nas fronteiras externas e modelos fictícios distintos para provar independência no router. Adaptadores operacionais routed de júri/meta-review M8 permanecem posteriores.
- Auditoria cobre disposições PROMOTE/ARCHIVE_PARETO/REJECT em workspace quiescente e no caminho original; não fabrica o pacote terminal FINALIZE de M10.1.
- Encerrar com um único commit local na branch m13-system-delivery, sem push nem merge para main.

**Validações**

- python3 -m unittest control.test_m13_system_delivery -q: 25 testes OK, 0 skips.
- python3 scripts/m13_system_check.py --keep-workspace (novo caminho externo): PASS, 25 testes, 0 erros/falhas/skips, seguido de ciclo routed conservado com 3 chamadas fake reconciliadas.
- CLI --verify-root em processo independente: relatório idêntico ao conservado e inventário completo de bytes/modos inalterado.
- python3 -m unittest control.test_m9_diagnosis control.test_m10_policy_finalization control.test_ai_handoff -q: 82 testes OK em 141.514s.
- python3 -m unittest discover -s control -q: 445 testes OK, 0 skips, em 362.995s no Python 3.14.4; apenas fixtures HTTP loopback legados, sem rede externa.
- python3 -m unittest control.test_ai_handoff -q depois da sincronização documental: 8 testes OK.
- python3 -m py_compile scripts/*.py control/*.py .prime/agent/skills/article-loop/src/article_loop/*.py: OK. AST com feature_version=(3,11): 50 arquivos OK.
- git diff --check, git diff --cached --check e bin/check.sh: OK. Configuração segue execution/inference/local/remote/paid desabilitada e sem targets.
- git diff b15526e em config/system.yaml, budgets.yaml, schemas e roles: nenhum delta. Auditoria dos caminhos runtime rastreados encontrou somente .gitkeep; pesquisa contextual de segredos novos encontrou apenas api_key_env=None e nomes de arquivos proibidos em testes.
- PDF sintético original: 644 bytes; SHA-256 antes/depois 1a491e111064f6daae4011f46337a188de4e91337d692b3cc74b4b221d17501f, com modo e tamanho preservados.

**Riscos/limites**

- Aceitação offline não prova qualidade científica geral, júri routed live, Prime Agent live, provedor remoto ou pagamento. Nenhum artigo real executado.
- Python 3.11 local não possui jsonschema; nenhuma instalação foi feita. A matriz CI 3.11/3.12/3.13 não foi executada nesta sessão sem publicação.
- Receipts M6 preservam locators absolutos pelo contrato existente; não se promete migração por cópia nem igualdade byte a byte entre hosts. Relatório m13-delivery.json é derivado e a CLI recompõe a evidência autoritativa.

**Próximos passos**

- Revisar o commit local e executar a matriz CI somente quando houver autorização para publicação.
- Configuração de provedor, inferência live e adaptadores routed de júri/meta-review exigem trabalho e autorização separados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `-` | `a02991dcb9ea` |
| added | `.prime/handoffs/13_final.md` | `-` | `7f905635a87c` |
| added | `control/m13_fixture.py` | `-` | `ae2eb464e2f7` |
| added | `control/test_m13_system_delivery.py` | `-` | `4da13c01f8dd` |
| added | `docs/m13-system-acceptance.md` | `-` | `da913ee40db2` |
| added | `scripts/m13_system_check.py` | `-` | `5522dba9bbd4` |
| modified | `.github/workflows/ci.yml` | `61350e140d71` | `bf1d737ea098` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `cf254794a433` | `7177a152fcde` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `186ba528897d` | `2aa366464002` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/diagnosis.py` | `5c60264a38c7` | `fcb74adb4501` |
| modified | `PLANS.md` | `bf3ba60f6e1a` | `9308c5ab2da1` |
| modified | `README.md` | `d796aa3ec6e7` | `bf2c1e350275` |
| modified | `docs/architecture.md` | `018f518aebba` | `95593b17c02d` |
| modified | `docs/decisions.md` | `7c9ca1da4295` | `ac0e6d647793` |
| modified | `docs/runbook.md` | `881f74e79ed6` | `36e8d856a1aa` |
| modified | `scripts/ai_context.py` | `030ac491a33d` | `49f09af19c29` |

### 2026-09-05T02:47:51Z — Encerramento pós-commit de M13: implementação e documentação consolidadas no commit local e9cb259, com refresh final dos artefatos gerados de handoff.

- Session ID: `session-00f1ff5cffdb3d788812`
- Fingerprint final: `d935abdefc074d8bf3c6a6eaa9c67f0f0d51ca454592bc74a3d358e607f11879`
- Git final: `e9cb259b5325`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- O commit e9cb259 (feat(m13): prove offline system and delivery path) preservou a implementação validada e os 20 arquivos da entrega; nenhum código ou configuração de produto foi alterado depois dele.
- Atualização somente de docs/AI_HISTORY.md, docs/ai_sessions.jsonl, docs/ai_snapshot.json e AI_CONTEXT.md para incorporar o checkpoint Git real.

**Decisões**

- Usar um segundo commit exclusivamente de histórico/contexto: a verificação pós-commit confirmou que o preview Git gerado torna o snapshot textual anterior stale. Isso mantém o handoff atual sem reescrever ou emendar commits.
- Preservar main/origin/main em b15526e; nenhum push, merge para main ou execução live.

**Validações**

- Após e9cb259, git status --short estava vazio.
- python3 scripts/ai_context.py --check após o commit identificou stale no preview Git; fontes e fingerprint científico permaneceram os mesmos.
- Validação consolidada do código de e9cb259: aceitação M13 25 testes, adjacentes 82 testes, regressão completa 445 testes, 0 skips; py_compile, diff checks e bin/check.sh OK.
- Auditoria independente da evidência externa preservada: relatório idêntico e bytes/modos inalterados; PDF sintético de 644 bytes mantém SHA-256 1a491e111064f6daae4011f46337a188de4e91337d692b3cc74b4b221d17501f.

**Riscos/limites**

- Validação live e matriz CI remota permanecem não executadas; o checkpoint é exclusivamente local.

**Próximos passos**

- Revisar o checkpoint local. Publicação e validação live dependem de autorização separada.

### 2026-09-05T04:26:25Z — M13.1 encerrado: identidade de avaliador routed foi separada dos 21 papeis RLM e a documentacao final foi reconciliada.

- Session ID: `session-c26899f255e8b0ba8569`
- Fingerprint final: `954acc19950ddfe231af20e9534569f91156c9ba3dcf5728c1255d81abaf3062`
- Git final: `ac49084f1fe0`; status relevante: 3 item(ns)
- Delta factual: 2 adicionados, 10 modificados, 0 removidos

**Mudanças**

- InferenceRequest e InferenceReceipt distinguem actor evaluator de routing_role_id; receipts de avaliador usam o contrato 1.2.0.
- PLANS.md, ADR-035 e arquitetura registram compatibilidade legada, propriedade do protocolo pelo LOOP e replay duravel sem reinferencia.

**Decisões**

- routing_role_id e autoridade de politica, enquanto actor_id identifica juror ou meta-reviewer; avaliadores nao sao papeis canonicos.

**Validações**

- M13.1 14/14, regressao adjacente 135/135, check M13 25/25 offline e regressao completa 465/465 sem falhas, erros ou skips.
- control.test_ai_handoff: 8 testes passaram; git diff --check passou.

**Riscos/limites**

- Configuracao, autorizacao e chamadas live permanecem ausentes; nenhuma chamada externa, de modelo ou paga ocorreu.

**Próximos passos**

- Revisar o commit final local antes de qualquer publicacao; push, merge e PR permanecem fora do escopo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `-` | `6e0534886bc9` |
| added | `control/test_m131_routed_evaluation.py` | `-` | `3cf7058ec230` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `2aa366464002` | `aec1d2b67a19` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `f4fc7767d6ba` | `1fa4c6dfc435` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `8babd430c3b6` | `1c2da4a593f4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `ab4a01e90de4` | `7eb77ab24667` |
| modified | `PLANS.md` | `9308c5ab2da1` | `04b1bef26303` |
| modified | `config/schemas/inference-receipt.schema.json` | `76f33221f512` | `04326435eee4` |
| modified | `control/m13_fixture.py` | `ae2eb464e2f7` | `da4d3cd326d8` |
| modified | `control/test_m125_inference_routing.py` | `2a700ab8ead2` | `d8430f7f3acf` |
| modified | `docs/architecture.md` | `95593b17c02d` | `a68d45758893` |
| modified | `docs/decisions.md` | `ac0e6d647793` | `550ec38b4882` |

### 2026-09-05T05:00:25Z — Ciclo de contexto de IA redesenhado: início read-only e publicação somente em checkpoint explícito.

- Session ID: `session-7cd5dccaedab1ffa7fb9`
- Fingerprint final: `673811e8640f901cd6579e3b09ed7e1133a9003f07c76870aa39ca17faf8fbc5`
- Git final: `27b83658659e`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 11 modificados, 0 removidos

**Mudanças**

- As cinco superfícies de entrada agora leem AI_CONTEXT.md e usam ai_context.py --check apenas como inspeção read-only.
- O check agora informa fingerprints atual/armazenado/checkpoint e delta determinístico, sem escrever artefatos ou locks.
- O preview Git vivo foi removido de AI_CONTEXT.md para impedir o loop stale após commit.

**Decisões**

- Preservar publicação sem flags para compatibilidade, restringindo-a por contrato ao checkpoint explícito.

**Validações**

- 28 testes focados control.test_ai_handoff/control.test_m11_commands passaram; py_compile de scripts/ai_context.py e git diff --check passaram antes do checkpoint.

**Riscos/limites**

- Consumidores que invocam o gerador sem flags no início devem migrar para leitura e --check opcional; o contexto anterior pode ficar stale até esta publicação.

**Próximos passos**

- Executar inspeção read-only e regressões após publicar e revisar os quatro artefatos gerados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.github/copilot-instructions.md` | `c72d16e8330e` | `e330cf49a962` |
| modified | `.prime/agent/APPEND_SYSTEM.md` | `00651a431820` | `42fa8e1fbf01` |
| modified | `AGENTS.md` | `0c65e46ff94b` | `735bc4d248b8` |
| modified | `CLAUDE.md` | `277d35ab7a04` | `2eb0ae4ce37a` |
| modified | `GEMINI.md` | `e2cbfe965d39` | `058ce9fdb605` |
| modified | `PLANS.md` | `04b1bef26303` | `a11255b690d3` |
| modified | `control/test_ai_handoff.py` | `7eeb838fe65e` | `406f7e0298ef` |
| modified | `control/test_m11_commands.py` | `bccd8c0c2165` | `2d3fae206b85` |
| modified | `docs/architecture.md` | `a68d45758893` | `4b52226603de` |
| modified | `docs/decisions.md` | `550ec38b4882` | `96a76105f4e3` |
| modified | `scripts/ai_context.py` | `49f09af19c29` | `827ba6692584` |

### 2026-09-06T04:12:37Z — M13.2.1 encerra documentalmente a M13.2 após o merge do PR #5: corrige a evidência da regressão final de 473 para 474 testes e publica o checkpoint atual.

- Session ID: `session-893d2e53b9018274e0f2`
- Fingerprint final: `99e18d3743a22283e304aca2cc36576423144a99365d5201734d9bc0e7181a24`
- Git final: `de9253491876`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 14 modificados, 0 removidos

**Mudanças**

- PLANS.md e ADR-036 agora registram a contagem correta: 474 testes, 1 skip.
- O histórico e o contexto gerado são publicados somente neste checkpoint explícito posterior ao merge.

**Decisões**

- M13.2 permanece o último marco estrutural; M13.2.1 é uma correção de evidência e handoff, sem mudança funcional.

**Validações**

- python3 -m unittest -q control.test_ai_handoff control.test_m11_commands: 28 testes aprovados.
- git diff --check: aprovado antes da publicação dos artefatos gerados.

**Riscos/limites**

- Execução live, configuração de provedor e M14 continuam deliberadamente fora do escopo.

**Próximos passos**

- Antes de qualquer M14, obter autorização específica de escopo, provedor, orçamento e execução.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/adapters.py` | `0967056aa010` | `69abdcbb18f7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `1c2da4a593f4` | `0ef24de6bb89` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `c777f1e7d74f` | `2f89f04e9f5f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `88cb3a511c69` | `4a7859229859` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/store.py` | `847aa3bbf8e4` | `0f0e0177405c` |
| modified | `PLANS.md` | `a11255b690d3` | `fdc9f8d10d6c` |
| modified | `control/m13_fixture.py` | `da4d3cd326d8` | `d0bf339d2921` |
| modified | `control/test_m1251_dual_execution.py` | `4a4206f336c4` | `41cd66c9796e` |
| modified | `control/test_m2_durable_state.py` | `ec7af622272b` | `60f39319fab2` |
| modified | `control/test_m6_orchestration.py` | `c8a90dee0e45` | `0c698839b4ef` |
| modified | `control/test_m7_synthesis_gates.py` | `aedbad3eee58` | `8e3955770c4b` |
| modified | `control/test_m8_evaluation.py` | `dd6e1969557c` | `7217301cb474` |
| modified | `control/test_m9_diagnosis.py` | `0de4b64409e0` | `fc822010cc37` |
| modified | `docs/decisions.md` | `96a76105f4e3` | `31cb5575e735` |

### 2026-09-06T05:36:44Z — M14 entregue: Central de Controle local para observação e comandos canônicos, sem iniciar Prime Agent, inferência, modelos, provedores, pipeline científico ou rede externa.

- Session ID: `session-09c1da6074805018e076`
- Fingerprint final: `7065aca4e586ddb7d5b0f2e4183b641544d5af3733e3d2c8cb3ec2ff010cfc2e`
- Git final: `816634ea4cb3`; status relevante: 18 item(ns)
- Delta factual: 9 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Adicionado control plane Python em /api/v1 estritamente 127.0.0.1, com Host/Origin same-origin, POSTs confirmados/idempotentes e ledger de auditoria separado.
- Adicionada UI estática local e responsiva com SSE cursorizado, polling de contingência, topologia de 21 papéis, evidências cegas, orçamento read-only, configuração tipada e links de metadados allowlisted.
- Leitores canônicos receberam variantes read-only para store, logger e orçamento; controles M6 passaram hash esperado no lock canônico.

**Decisões**

- Aplicação de rascunho permanece bloqueada durante qualquer run não terminal porque snapshots legados não vinculam hash global de configuração.
- Links de artefato expõem somente metadados de hashes já presentes no journal; não há leitor HTTP de caminho ou conteúdo arbitrário.

**Validações**

- Suites focadas M14/M6/M2/M12/contratos: 167 testes aprovados em 33.904 s.
- Regressão integral: 495 testes aprovados em 414.383 s; avisos conhecidos apenas de fixtures HTTP/ZIP temporárias.
- bin/check.sh aprovou com live_ready=false, modelos/APIs pagas/routing/targets desabilitados; py_compile, node --check e git diff --check aprovados.

**Riscos/limites**

- Execução live continua fail-closed e requer futura autorização explícita de escopo, provedor, orçamento e run; a Central não fornece endpoint de start ou inferência.

**Próximos passos**

- Se houver autorização futura, iniciar a Central somente em 127.0.0.1 e realizar preflight local auditado antes de qualquer operação permitida.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/control_center.py` | `-` | `f62fe85c3f35` |
| added | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/app.js` | `-` | `b4a87c04ad50` |
| added | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/index.html` | `-` | `c0f9a056a206` |
| added | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/styles.css` | `-` | `65b8fdf75739` |
| added | `config/schemas/control-center-audit.schema.json` | `-` | `235dd80de607` |
| added | `config/schemas/control-center-draft.schema.json` | `-` | `61190b3c62b5` |
| added | `control/test_m14_control_center.py` | `-` | `d116fa2dc642` |
| added | `docs/control-center.md` | `-` | `784d05166c0c` |
| added | `state/control-center/.gitkeep` | `-` | `01ba4719c80b` |
| modified | `.gitignore` | `293dc90f4e63` | `35a6d1a41539` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `aec1d2b67a19` | `90b65b60309b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `1fa4c6dfc435` | `936a9a9e30ff` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `bb380abefcb5` | `6c4cb2259d89` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `4a7859229859` | `9c13c891f0d1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/store.py` | `0f0e0177405c` | `a23cf5cd9304` |
| modified | `PLANS.md` | `fdc9f8d10d6c` | `5d98c2fdd324` |
| modified | `control/test_contracts.py` | `aa3d80791b67` | `481cd98e5807` |
| modified | `docs/decisions.md` | `31cb5575e735` | `b870c9794a18` |

### 2026-09-06T06:07:24Z — M14 control-center hardening repaired the known concurrent configuration-apply and idempotency races, plus dynamic map defaults in the offline UI.

- Session ID: `session-19361425ab71b858f229`
- Fingerprint final: `39c79953b9385996475e7a13b0962243b16fbbe6c1ff15610f80ab0b90ad0b20`
- Git final: `816634ea4cb3`; status relevante: 18 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Mudanças**

- Serialized configuration apply with a dedicated interprocess lock across active-run check, hash revalidation, write, and draft state publication.
- Serialized control mutations with a dedicated interprocess idempotency lock from lookup through canonical operation and persisted response.
- Corrected dynamic map creation to initialize values from the resolved item schema.

**Decisões**

- Concurrent drafts with the same base hash must have one winner and all same-key requests must replay one persisted canonical result.

**Validações**

- Focused M14: 20 tests OK; full control regression: 497 tests OK in 431.752s; bin/check.sh, py_compile, node --check, and git diff --check OK.

**Riscos/limites**

- No model, Prime Agent, endpoint, provider, or live pipeline was run; no commit or push was made.

**Próximos passos**

- Review the uncommitted M14 control-center branch changes, then commit and open a PR only with explicit authorization.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center.py` | `f62fe85c3f35` | `a91cb370be06` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/app.js` | `b4a87c04ad50` | `f20913c8a3fa` |
| modified | `PLANS.md` | `5d98c2fdd324` | `d3355968a55e` |
| modified | `control/test_m14_control_center.py` | `d116fa2dc642` | `815a9e6023f4` |
| modified | `docs/decisions.md` | `b870c9794a18` | `387a596451a0` |

### 2026-09-06T07:01:49Z — Ajuste M14 concluído: a Central de Controle agora tem uma inicialização local oficial e verificável, sem tentar suportar file:// ou criar uma variante standalone.

- Session ID: `session-f5f4c080e2d7ea248fba`
- Fingerprint final: `b9ccf46018d73fd0c8c0c1b6aa226279dac15bf873432ee3e348dc630b67b19f`
- Git final: `fce6dfc0ed14`; status relevante: 7 item(ns)
- Delta factual: 1 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Adicionado bin/start-control-center.sh, que exige a raiz article-loop válida, aceita somente --port de 1024 a 65535 e executa exclusivamente o módulo article_loop.control_center em 127.0.0.1 com PYTHONPATH local.
- A interface declara discretamente que file:// não é suportado; docs/control-center.md documenta comando, URL, troca segura de porta e encerramento; PLANS.md e ADR-038 registram a decisão.
- Os testes M14 agora verificam HTML, CSS e JavaScript pelo LocalControlHTTPServer em porta efêmera, ausência de URLs externas, rejeição loopback e restrições estáticas do launcher.

**Decisões**

- Mantido um único caminho oficial de abertura: o LocalControlHTTPServer canônico. URLs absolutas /assets e /api/v1 permanecem intencionais e file:// é explicitamente não operacional.

**Validações**

- python3 -m unittest control.test_m14_control_center -v: 21 testes aprovados em 2.028 s, incluindo servidor loopback real em porta efêmera.
- python3 -m unittest discover -s control -q: 498 testes aprovados em 320.803 s; apenas avisos conhecidos de fixtures HTTP/ZIP temporárias.
- bash bin/check.sh aprovou com live_ready=false; bash -n do launcher, py_compile do módulo/teste, node --check do app.js, git diff --check e --help do launcher aprovaram.

**Riscos/limites**

- file:// continua deliberadamente não suportado porque não oferece a origem HTTP nem a API /api/v1; não há servidor alternativo, modelo, Prime Agent, inferência, rede externa ou pipeline científico.

**Próximos passos**

- Revisar o diff na branch local codex/control-center-launcher; commit, push e PR permanecem fora do escopo até autorização explícita.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `bin/start-control-center.sh` | `-` | `7a0e4871790b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/index.html` | `c0f9a056a206` | `2f775a29f11a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/styles.css` | `65b8fdf75739` | `bf08db5bcb11` |
| modified | `PLANS.md` | `d3355968a55e` | `32816308cbda` |
| modified | `control/test_m14_control_center.py` | `815a9e6023f4` | `2e0376925305` |
| modified | `docs/control-center.md` | `784d05166c0c` | `2eb9ab85bd98` |
| modified | `docs/decisions.md` | `387a596451a0` | `63ccee46aa6f` |

### 2026-09-06T07:29:57Z — README atualizado para apresentar o LOOP-PRIMER em portugues como sistema local, auditavel e fail-closed, com estado estrutural ate M14 e fronteiras explicitas contra execucao cientifica nao autorizada.

- Session ID: `session-5ac7252fb3aa584776cf`
- Fingerprint final: `79ef00da29c7fda60bd10d70f933e3b960af8a813e91402a0fb7eeb376ae59bd`
- Git final: `fce6dfc0ed14`; status relevante: 8 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Substituido o README desatualizado por uma apresentacao orientada a contratos, fluxo canônico, topologia de 21 papeis, conceitos de champion, challenger, gates, receipts, orcamento e fail-closed.
- Documentados somente os comandos locais verificados: bin/check.sh, a regressao unittest, a aceitacao M13 e o launcher bin/start-control-center.sh com URL loopback e porta padrao ou escolhida.

**Decisões**

- O README separa implementacao estrutural concluida de execucao cientifica real, que continua condicionada a autorizacao humana e pre-condicoes fail-closed.

**Validações**

- git diff --check aprovou; todos os links relativos do README foram verificados como existentes; bash bin/start-control-center.sh --help aprovou.
- bash bin/check.sh aprovou e reportou live_ready=false, model_execution_enabled=false e paid_apis_enabled=false.

**Riscos/limites**

- Nenhum modelo, Prime Agent, provedor remoto, API paga, pipeline cientifico ou servidor persistente foi iniciado; a suite integral nao foi reexecutada nesta tarefa documental.

**Próximos passos**

- Revisar o diff local; commit, push ou PR permanecem fora do escopo e exigem autorizacao explicita.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `bf2c1e350275` | `7d19d69de938` |

### 2026-09-06T07:55:00Z — Restored README.md exactly to the version before the rejected update and removed its unresolved merge-conflict markers.

- Session ID: `session-b6f24eee458186e7c9d9`
- Fingerprint final: `b9ccf46018d73fd0c8c0c1b6aa226279dac15bf873432ee3e348dc630b67b19f`
- Git final: `9faed3499bcf`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Replaced README.md with the exact parent revision blob 4df86adcba1d020b26314e365ac1e948eb47cad5.

**Decisões**

- Preserve the historical README bytes, including its pre-existing trailing whitespace, rather than silently reformatting the restored version.

**Validações**

- Working-tree README hash equals HEAD^:README.md; unresolved conflict markers were removed.

**Riscos/limites**

- The restored historical README still contains outdated claims and seven pre-existing trailing-whitespace warnings; no other project source was changed.

**Próximos passos**

- Review the restored README separately before any new documentation rewrite; commit this restoration only with explicit authorization.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `7d19d69de938` | `bf2c1e350275` |

### 2026-09-06T07:59:33Z — Updated the restored README in place while preserving its original badges, table of contents, diagrams, role matrix, quick-start, CLI, repository-tree and ADR-table structure.

- Session ID: `session-07dd42119cf2d761e4df`
- Fingerprint final: `13aad049b10453e81d5f97fc5f6291786ed7c79a9dca739d34d010426c4d0cb1`
- Git final: `9faed3499bcf`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Updated milestone, security, test, command, repository-layout and ADR references through M14 and the canonical local Control Center launcher.

**Decisões**

- Keep the legacy README presentation and links; correct claims in place instead of replacing it with a new document structure.

**Validações**

- Verified all documented local files and command entrypoints exist; git diff --check passed; no source or runtime behavior was changed.

**Riscos/limites**

- README documents structural readiness only; live models, Prime Agent, providers, paid APIs and scientific runs remain unauthorized and disabled by default.

**Próximos passos**

- Review the uncommitted documentation and checkpoint changes, then commit only with explicit authorization.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `bf2c1e350275` | `6b14a95fb275` |

### 2026-09-06T08:13:25Z — Restored the two README compatibility markers required by the AI handoff contract after the documentation refresh caused CI to fail.

- Session ID: `session-d74de28a5971446dc7ab`
- Fingerprint final: `d1725eef78664024039b83230a62dd4daba5bf09fe7a4d095d47df45c15d96d2`
- Git final: `ef39df85f67f`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Added the literal M10 Decision and operational CLI statements back to the README status block without changing its structure.

**Decisões**

- README compatibility markers asserted by control/test_ai_handoff remain stable wording contracts and must be preserved during documentation updates.

**Validações**

- python3 -m unittest control.test_ai_handoff -q: 12 tests OK; git diff --check OK.

**Riscos/limites**

- This is documentation-only; no model, Prime Agent, provider, API, or scientific pipeline was run.

**Próximos passos**

- Push the CI repair commit and wait for the refreshed PR checks.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `6b14a95fb275` | `9db883c90233` |

### 2026-09-07T00:34:13Z — Implementada a entrada local restrita para ciclo routed e executada uma única tentativa real autorizada.

- Session ID: `local-loopback-full-cycle-20260906`
- Fingerprint final: `301d487c0165b513b335f06e43448099fa7188c50281a3f256275ec167832fc0`
- Git final: `ba90b7847d13`; status relevante: 5 item(ns)
- Delta factual: 3 adicionados, 3 modificados, 0 removidos

**Mudanças**

- Adicionados scripts/local_loopback_full_cycle.py e control/test_local_loopback_full_cycle.py; a CLI cria tentativa isolada, valida loopback literal, configura dois modelos distintos e preserva estado canônico.
- Atualizados PLANS.md, ADR-039 e .gitignore para registrar configuração local isolada e o bloqueio factual da tentativa.

**Decisões**

- A falha de reconstrução LaTeX M3 permanece em INGESTED e bloqueia M6--M10; não houve retry, reparo de PDF, inferência ou atestação matemática.

**Validações**

- 503 testes control passaram em 371.356s; bin/check.sh, py_compile e git diff --check passaram. Após ajuste de status, os 5 testes da nova entrada passaram.
- Preflight local confirmou os dois modelos e endpoint loopback; a inspeção canônica confirmou PDF congelado e estado INGESTED.

**Riscos/limites**

- M3 falhou porque reconstructed.tex não compilou com segurança. A tentativa não alcançou SOURCE_READY; não há receipts, gates, júri, decisão ou custo externo.

**Próximos passos**

- Inspecionar ou corrigir a política de reconstrução M3 em trabalho autorizado separado antes de criar qualquer nova tentativa.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_local_loopback_full_cycle.py` | `-` | `b724647f293c` |
| added | `input/inbox/artigo.pdf` | `-` | `7a888ab15668` |
| added | `scripts/local_loopback_full_cycle.py` | `-` | `efce1c57e60b` |
| modified | `.gitignore` | `35a6d1a41539` | `61498d27e2e2` |
| modified | `PLANS.md` | `32816308cbda` | `7c8139dfdf11` |
| modified | `docs/decisions.md` | `63ccee46aa6f` | `6d0ebcacf4a0` |

### 2026-09-07T01:09:49Z — Correção estrutural M3 concluída sem retomar a tentativa congelada: a reconstrução auxiliar passou a ser ASCII-safe, limitada e diagnosticável offline.

- Session ID: `m3-reconstruction-hardening-20260907`
- Fingerprint final: `c84a15e353707886cacadfd20fcea2418e27040f55233fc5b9031d8ae762d109`
- Git final: `ba90b7847d13`; status relevante: 8 item(ns)
- Delta factual: 1 adicionados, 7 modificados, 0 removidos

**Mudanças**

- Endurecida a reconstrução LaTeX com escape de metacaracteres, marcadores ASCII determinísticos para Unicode e controles, segmentação de linhas e primitivas fixas que evitam avisos de caixa em massa.
- Adicionado scripts/m3_reconstruction_diagnostic.py, create-only e hash-bound, e status da entrada loopback agora expõe canonical_run_id derivado dos journals.
- Adicionada cobertura M3 para Unicode, controles, metacaracteres, linhas longas, falha limitada em INGESTED e diagnóstico; adicionada cobertura de status com outcome histórico sem run_id.

**Decisões**

- normalized.json preserva a transcrição exata; reconstructed.tex é somente representação auxiliar sem comandos derivados do PDF, shell-escape, pacotes ou leitura dinâmica.
- O diagnóstico registra somente identificador, hashes, retorno, duração, tamanho e hash da saída e classificação; nenhum texto extraído foi publicado.

**Validações**

- python3 -m unittest control.test_m3_ingestion control.test_local_loopback_full_cycle -v: 31 testes OK.
- python3 -m unittest discover -s control -p test_*.py: 507 testes OK em 348.030 s.
- bin/check.sh: status success; py_compile dos módulos alterados e git diff --check: OK.
- Diagnóstico único hash-bound do PDF allowlisted: diagnostic-8962e107-cdf5-4862-8f2e-d7202d9c239c, LATEX_OUTPUT_TOO_LARGE, retorno -9, 65536 bytes, sem conteúdo de artigo.

**Riscos/limites**

- A evidência congelada não foi alterada e o diagnóstico único anterior à supressão de avisos confirmou saturação da saída; uma nova tentativa M3 requer autorização explícita e não foi criada.

**Próximos passos**

- Com autorização explícita, criar nova tentativa isolada para validar o M3 endurecido contra o PDF preservado; nunca retomar ou reescrever a tentativa congelada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `scripts/m3_reconstruction_diagnostic.py` | `-` | `5861d2384b71` |
| modified | `.gitignore` | `61498d27e2e2` | `7e4121d14965` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/ingestion.py` | `e33ca846c9cc` | `55c34b3b03a2` |
| modified | `PLANS.md` | `7c8139dfdf11` | `8831f830600e` |
| modified | `control/test_local_loopback_full_cycle.py` | `b724647f293c` | `36dbf8b9a9a0` |
| modified | `control/test_m3_ingestion.py` | `bd9d67d994e4` | `5d9df83c5971` |
| modified | `docs/decisions.md` | `6d0ebcacf4a0` | `0978281b1043` |
| modified | `scripts/local_loopback_full_cycle.py` | `efce1c57e60b` | `2c661369433b` |

### 2026-09-07T01:21:13Z — Revisado, validado, versionado e publicado o conjunto da entrada local isolada e do endurecimento M3.

- Session ID: `commit-pr-m3-local-loopback-20260907`
- Fingerprint final: `c84a15e353707886cacadfd20fcea2418e27040f55233fc5b9031d8ae762d109`
- Git final: `edcba666eb1c`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Commit edcba66 criado na branch codex/local-loopback-full-cycle com a entrada local loopback-only, diagnóstico M3 e endurecimento da reconstrução.
- PR #9 aberto contra main; nenhum artefato da tentativa congelada foi versionado.

**Decisões**

- A tentativa attempt-55081d47-a57f-4d21-846c-54f0aaa5ef0e permanece evidência imutável em INGESTED; qualquer nova tentativa exige autorização explícita e identidade nova.

**Validações**

- 31 testes focados, regressão completa de 507 testes, bin/check.sh, py_compile e git diff --check passaram nesta sessão.

**Riscos/limites**

- O M3 endurecido ainda não foi aplicado ao PDF real em uma nova tentativa; diagnóstico histórico não deve ser confundido com execução.

**Próximos passos**

- Revisar e fazer merge do PR #9; depois, somente com autorização explícita, preparar nova tentativa isolada de M3.

### 2026-09-07T01:39:39Z — Corrigida a falha de CI da entrada local ao remover a dependência do PDF ignorado do checkout.

- Session ID: `ci-fixture-portability-20260907`
- Fingerprint final: `0c2ecddf458ea660521359c04d808331c3f053a87d0a47fd391548d3e0af81a6`
- Git final: `6ac799fac683`; status relevante: 3 item(ns)
- Delta factual: 0 adicionados, 3 modificados, 0 removidos

**Mudanças**

- A fixture de control/test_local_loopback_full_cycle.py agora cria bytes sintéticos locais em input/inbox/artigo.pdf.
- PLANS.md e ADR-039 registram que a aceitação de preparação é independente do PDF real.

**Decisões**

- Os testes de preparação validam somente regularidade, hash e isolamento; não devem consumir ou publicar a evidência PDF real.

**Validações**

- python3 -m unittest control.test_local_loopback_full_cycle -v: 6 testes OK; python3 -m unittest discover -s control -p test_*.py -q: 507 testes OK em 381.789s; git diff --check: OK.

**Riscos/limites**

- A CI não executa uma tentativa real ou M3 sobre o PDF real; isso permanece corretamente fora do escopo dos testes.

**Próximos passos**

- Aguardar a CI do PR #9 e revisar o merge; uma nova tentativa M3 só poderá ser criada com autorização explícita.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `8831f830600e` | `17f01d5969b0` |
| modified | `control/test_local_loopback_full_cycle.py` | `36dbf8b9a9a0` | `3497ecd554b8` |
| modified | `docs/decisions.md` | `0978281b1043` | `c68d840cb18e` |

### 2026-09-07T03:22:59Z — O contexto de entrada para agentes foi compactado sem descartar contratos, evidências ou fontes autoritativas.

- Session ID: `lean-agent-context-20260907`
- Fingerprint final: `d7cfbaf096f9c41db7d0741db0b8021a18213abc3313b8ac924e9649cb454406`
- Git final: `3ae6ab7a60d0`; status relevante: 14 item(ns)
- Delta factual: 1 adicionados, 11 modificados, 2 removidos

**Mudanças**

- AI_CONTEXT.md passou a ser gerado como roteador compacto com fingerprint de fontes e histórico, estado, limites, delta, três sessões materiais e fontes por escopo.
- AGENTS.md, a skill article-loop e os adaptadores Prime/Copilot foram reduzidos a regras transversais e encaminhamento; o contrato detalhado da skill foi preservado em references/api-contracts.md.
- CLAUDE.md e GEMINI.md foram removidos por não serem superfícies usadas; diretórios vazios .agents e .codex sem arquivos nem rastreamento foram removidos.

**Decisões**

- Contexto inicial é escalonado: dados detalhados continuam versionados e só são abertos quando o escopo requer, conforme ADR-040.

**Validações**

- 29 testes focados de handoff e M11 passaram; py_compile dos scripts alterados e article_loop_command.py check passaram; git diff --check e git diff --cached --check passaram.
- A regressão integral control foi executada localmente e concluída OK, conforme confirmação do operador; a repetição rastreável posterior foi interrompida deliberadamente e não é contada como validação.

**Riscos/limites**

- Nenhum modelo, Prime Agent, rede, API paga, PDF real ou ciclo científico foi iniciado; a qualidade futura depende de seguir o roteamento para módulos, schemas, testes e ADRs específicos.

**Próximos passos**

- Revisar o diff, decidir se deseja commit/PR e, em tarefa futura, abrir somente as fontes indicadas pelo contexto compacto.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/references/api-contracts.md` | `-` | `7177a152fcde` |
| modified | `.github/copilot-instructions.md` | `e330cf49a962` | `776217ed4380` |
| modified | `.prime/agent/APPEND_SYSTEM.md` | `42fa8e1fbf01` | `aec816192e5e` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `7177a152fcde` | `8f1e7d84bb88` |
| modified | `AGENTS.md` | `735bc4d248b8` | `bcce634f6952` |
| modified | `PLANS.md` | `17f01d5969b0` | `a835f54a4020` |
| modified | `control/test_ai_handoff.py` | `406f7e0298ef` | `aad996d05dc8` |
| modified | `control/test_m11_commands.py` | `2d3fae206b85` | `cebe422d7122` |
| modified | `docs/architecture.md` | `4b52226603de` | `ca96280f20f5` |
| modified | `docs/decisions.md` | `c68d840cb18e` | `e4da251c4de0` |
| modified | `scripts/ai_context.py` | `827ba6692584` | `f977db70f0ff` |
| modified | `scripts/article_loop_command.py` | `0699196206ee` | `f847bdc092e9` |
| deleted | `CLAUDE.md` | `2eb0ae4ce37a` | `-` |
| deleted | `GEMINI.md` | `058ce9fdb605` | `-` |

### 2026-09-07T04:41:44Z — Validação M3 real do PDF preservado alcançou SOURCE_READY em uma segunda raiz isolada após correção determinística do inventário autor--ano.

- Session ID: `m3-real-source-ready-20260907`
- Fingerprint final: `04d597be5f85d9712100d709a862e50a8ad94ad2b22e6843f3454553248ca301`
- Git final: `2ff020dfe869`; status relevante: 414 item(ns)
- Delta factual: 410 adicionados, 4 modificados, 0 removidos

**Mudanças**

- Criadas duas tentativas M3-only create-only e um diagnóstico hash-bound; a primeira preserva a falha reference_coverage em INGESTED e a segunda publicou os artefatos M3 e o baseline v0000 em SOURCE_READY.
- Corrigido o classificador M3 para inventariar referências autor--ano capitalizadas e restringir case-insensitive aos marcadores explícitos DOI/arXiv.
- Adicionada regressão que cobre autor--ano, rejeita falso candidato minúsculo e comprova SOURCE_READY no fluxo de ingestão.

**Decisões**

- Manter o limiar de referência em 0.80 e todos os controles fail-closed; corrigir a inconsistência interna entre candidato e inventário sem OCR, fallback semântico ou force.

**Validações**

- 32 testes M3/entrada local passaram; regressão integral passou fora do sandbox com 509 testes; py_compile, bin/check.sh e git diff --check passaram.
- PDF, original publicado e baseline têm SHA-256 7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d; journal válido NEW->INGESTED->SOURCE_READY e schemas event/snapshot/candidate-manifest aprovados.

**Riscos/limites**

- A validação comprova somente M3 local; M6+, modelos, backend, reservas, receipts, rede e custo não foram iniciados.

**Próximos passos**

- Revisar as mudanças e evidências; commit, push ou PR dependem de autorização explícita nova.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `-` | `8d3064e2d549` |
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/config/gates.yaml` | `-` | `2ee0a93dee8e` |
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/events/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.jsonl` | `-` | `31ec00c53e9f` |
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/locks/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/snapshots/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.json` | `-` | `df5c2209ad9a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/coordinates.html` | `-` | `f3dfb58dd0c2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `-` | `1597152b815f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/normalized.json` | `-` | `7ceba5b337e9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-01.png` | `-` | `5164607c0873` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-02.png` | `-` | `7f2ca5e57f40` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-03.png` | `-` | `48467c667d58` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-04.png` | `-` | `e74ced835f8d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-05.png` | `-` | `ecbc55b4e74b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-06.png` | `-` | `936ebc1f1a40` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-07.png` | `-` | `f0149c6908bc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-08.png` | `-` | `ced0ce2331de` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-09.png` | `-` | `3d17ee571b21` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-10.png` | `-` | `f3b3afe0cc5b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-11.png` | `-` | `1cc658f643c6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-12.png` | `-` | `aeb2541f8114` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-13.png` | `-` | `558e81573479` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-14.png` | `-` | `514cddd3db59` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-15.png` | `-` | `ab6b76289179` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-16.png` | `-` | `308c7290dcd3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-17.png` | `-` | `c23d6c61ce81` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-18.png` | `-` | `23d6afb8e50a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-19.png` | `-` | `c37e7719e531` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-20.png` | `-` | `a8bbd768185c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-21.png` | `-` | `219b429b7fb8` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-22.png` | `-` | `f284202648c5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-23.png` | `-` | `2dc67a648b31` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-24.png` | `-` | `048b8516c292` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-25.png` | `-` | `8e38a57b9a85` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-26.png` | `-` | `f18ad02a4e3f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-27.png` | `-` | `acc74f6e9807` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-28.png` | `-` | `272263eb07a2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-29.png` | `-` | `df1ac8703fda` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-30.png` | `-` | `eb9ca0cfb635` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-31.png` | `-` | `3cf40ca22df2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-32.png` | `-` | `debca3459201` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-33.png` | `-` | `aee15b1fe347` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-34.png` | `-` | `923254aaa20c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-35.png` | `-` | `1c48deb53f20` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-36.png` | `-` | `1ec36ea69760` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-37.png` | `-` | `0070a9703a57` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-38.png` | `-` | `d2a4b4466400` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-39.png` | `-` | `e2c02d228eb0` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-40.png` | `-` | `a59779f6410e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-41.png` | `-` | `787c0d3abba9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-42.png` | `-` | `0b6a12ae228f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-43.png` | `-` | `19120549029c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-44.png` | `-` | `48c9bdc545f8` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-45.png` | `-` | `7c4d8d1e888c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-46.png` | `-` | `b092692f2974` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-47.png` | `-` | `38b31cb00e9c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-48.png` | `-` | `dff92f18a3d5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-49.png` | `-` | `22e000d1dc90` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-50.png` | `-` | `8c725d21b21a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-51.png` | `-` | `4b38e01262a4` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-52.png` | `-` | `ebae884b77c5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-53.png` | `-` | `494938cb91c9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-54.png` | `-` | `7b36dadc22bf` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-55.png` | `-` | `c36ce667896c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-56.png` | `-` | `f17416d246b9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-57.png` | `-` | `9164976dfeae` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-58.png` | `-` | `10d5c501d061` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-59.png` | `-` | `dfcb9fd3eb6a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-60.png` | `-` | `1b3fa518e237` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-61.png` | `-` | `f966f211354e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-62.png` | `-` | `5c8064d7e7ea` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-63.png` | `-` | `f6cc6eec2c04` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-64.png` | `-` | `558c03485dce` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-65.png` | `-` | `d613cade3106` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-66.png` | `-` | `3edc69d16dca` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-67.png` | `-` | `f883b79e525c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-68.png` | `-` | `eeeebcfb20d1` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-69.png` | `-` | `4cab9aa8d996` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-70.png` | `-` | `184971bdba6b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-71.png` | `-` | `5abaf5270764` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-72.png` | `-` | `a4ec57f24c51` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-73.png` | `-` | `8892329413cc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-74.png` | `-` | `54e1b437c74f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-75.png` | `-` | `5adb10b0fb8f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-76.png` | `-` | `ce5d8af85376` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-77.png` | `-` | `92ca120e6645` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/reconstructed.tex` | `-` | `7be05a737bc9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/source_ready.json` | `-` | `9cba70684b67` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-1.txt` | `-` | `e0a4c94e6763` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-10.txt` | `-` | `f6f190e11565` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-11.txt` | `-` | `ad93e8fcf847` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-12.txt` | `-` | `44fea84eced7` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-13.txt` | `-` | `6dc3a8b6e6ce` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-14.txt` | `-` | `0dd221d7fe42` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-15.txt` | `-` | `05080687a263` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-16.txt` | `-` | `47470f482106` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-17.txt` | `-` | `1c76adaec0f6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-18.txt` | `-` | `8fbeef1db877` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-19.txt` | `-` | `473c6db146cf` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-2.txt` | `-` | `2ffaebc3222b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-20.txt` | `-` | `75f3002f9ec6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-21.txt` | `-` | `0a78e85a58e5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-22.txt` | `-` | `c5ee1e9f8883` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-23.txt` | `-` | `047cee02a21a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-24.txt` | `-` | `ced168acb9ec` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-25.txt` | `-` | `fe2a5885221d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-26.txt` | `-` | `a096227ca7a6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-27.txt` | `-` | `ec37f80d8a27` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-28.txt` | `-` | `0b292bfd3cac` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-29.txt` | `-` | `9817fe6f8089` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-3.txt` | `-` | `f0f674fad649` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-30.txt` | `-` | `6fee76cb5a4a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-31.txt` | `-` | `812f9cec95e3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-32.txt` | `-` | `1e0469003c4f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-33.txt` | `-` | `7ed43e2c3296` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-34.txt` | `-` | `5147fd4160c1` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-35.txt` | `-` | `c3e808b742a6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-36.txt` | `-` | `79015f2d7951` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-37.txt` | `-` | `0cac1a39aafc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-38.txt` | `-` | `df38257d6425` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-39.txt` | `-` | `0bc46900550b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-4.txt` | `-` | `26fbd9596e36` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-40.txt` | `-` | `fab97c611e12` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-41.txt` | `-` | `9bbd640966f6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-42.txt` | `-` | `eecf3a01541e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-43.txt` | `-` | `1de1f5e98b28` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-44.txt` | `-` | `7aa1d1ae8e83` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-45.txt` | `-` | `043bb47f672e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-46.txt` | `-` | `cb8764beaafe` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-47.txt` | `-` | `e9056da516d9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-48.txt` | `-` | `f15f3e0a1395` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-49.txt` | `-` | `afde326d5f0f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-5.txt` | `-` | `7d5c97c7d92c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-50.txt` | `-` | `45a12bd8c1f7` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-51.txt` | `-` | `806164829e9b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-52.txt` | `-` | `765e5c57dc63` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-53.txt` | `-` | `9e05cd4bac67` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-54.txt` | `-` | `31b85af43259` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-55.txt` | `-` | `145e109e2b95` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-56.txt` | `-` | `79013fa18602` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-57.txt` | `-` | `66d0f2c0aa1d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-58.txt` | `-` | `2c83ecb78570` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-59.txt` | `-` | `7ec883e5272a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-6.txt` | `-` | `28e634101375` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-60.txt` | `-` | `4512e64906ed` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-61.txt` | `-` | `d2987d34c3fc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-62.txt` | `-` | `28fdf1883361` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-63.txt` | `-` | `1d4ac6ce02a2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-64.txt` | `-` | `c6033665a8b3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-65.txt` | `-` | `8a44b2b80162` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-66.txt` | `-` | `b8583e033a3a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-67.txt` | `-` | `892d5da1b0d2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-68.txt` | `-` | `6c881d04085c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-69.txt` | `-` | `435714b6b269` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-7.txt` | `-` | `1b9a70b0e22c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-70.txt` | `-` | `b4917e26c0be` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-71.txt` | `-` | `c433b6d389a7` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-72.txt` | `-` | `42116507a396` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-73.txt` | `-` | `16be43e13a2b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-74.txt` | `-` | `a1f53e0af6d9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-75.txt` | `-` | `a8026361fb9d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-76.txt` | `-` | `578d7e769981` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-77.txt` | `-` | `7c168201fe02` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-8.txt` | `-` | `8db088f136ac` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-9.txt` | `-` | `f4dc4757dbae` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text.txt` | `-` | `cefcc209f1ac` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `-` | `8d3064e2d549` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `-` | `91d527f8f5a5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-01.png` | `-` | `5164607c0873` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-02.png` | `-` | `7f2ca5e57f40` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-03.png` | `-` | `48467c667d58` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-04.png` | `-` | `e74ced835f8d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-05.png` | `-` | `ecbc55b4e74b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-06.png` | `-` | `936ebc1f1a40` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-07.png` | `-` | `f0149c6908bc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-08.png` | `-` | `ced0ce2331de` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-09.png` | `-` | `3d17ee571b21` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-10.png` | `-` | `f3b3afe0cc5b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-11.png` | `-` | `1cc658f643c6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-12.png` | `-` | `aeb2541f8114` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-13.png` | `-` | `558e81573479` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-14.png` | `-` | `514cddd3db59` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-15.png` | `-` | `ab6b76289179` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-16.png` | `-` | `308c7290dcd3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-17.png` | `-` | `c23d6c61ce81` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-18.png` | `-` | `23d6afb8e50a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-19.png` | `-` | `c37e7719e531` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-20.png` | `-` | `a8bbd768185c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-21.png` | `-` | `219b429b7fb8` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-22.png` | `-` | `f284202648c5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-23.png` | `-` | `2dc67a648b31` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-24.png` | `-` | `048b8516c292` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-25.png` | `-` | `8e38a57b9a85` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-26.png` | `-` | `f18ad02a4e3f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-27.png` | `-` | `acc74f6e9807` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-28.png` | `-` | `272263eb07a2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-29.png` | `-` | `df1ac8703fda` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-30.png` | `-` | `eb9ca0cfb635` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-31.png` | `-` | `3cf40ca22df2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-32.png` | `-` | `debca3459201` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-33.png` | `-` | `aee15b1fe347` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-34.png` | `-` | `923254aaa20c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-35.png` | `-` | `1c48deb53f20` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-36.png` | `-` | `1ec36ea69760` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-37.png` | `-` | `0070a9703a57` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-38.png` | `-` | `d2a4b4466400` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-39.png` | `-` | `e2c02d228eb0` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-40.png` | `-` | `a59779f6410e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-41.png` | `-` | `787c0d3abba9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-42.png` | `-` | `0b6a12ae228f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-43.png` | `-` | `19120549029c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-44.png` | `-` | `48c9bdc545f8` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-45.png` | `-` | `7c4d8d1e888c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-46.png` | `-` | `b092692f2974` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-47.png` | `-` | `38b31cb00e9c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-48.png` | `-` | `dff92f18a3d5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-49.png` | `-` | `22e000d1dc90` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-50.png` | `-` | `8c725d21b21a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-51.png` | `-` | `4b38e01262a4` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-52.png` | `-` | `ebae884b77c5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-53.png` | `-` | `494938cb91c9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-54.png` | `-` | `7b36dadc22bf` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-55.png` | `-` | `c36ce667896c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-56.png` | `-` | `f17416d246b9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-57.png` | `-` | `9164976dfeae` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-58.png` | `-` | `10d5c501d061` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-59.png` | `-` | `dfcb9fd3eb6a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-60.png` | `-` | `1b3fa518e237` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-61.png` | `-` | `f966f211354e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-62.png` | `-` | `5c8064d7e7ea` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-63.png` | `-` | `f6cc6eec2c04` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-64.png` | `-` | `558c03485dce` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-65.png` | `-` | `d613cade3106` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-66.png` | `-` | `3edc69d16dca` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-67.png` | `-` | `f883b79e525c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-68.png` | `-` | `eeeebcfb20d1` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-69.png` | `-` | `4cab9aa8d996` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-70.png` | `-` | `184971bdba6b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-71.png` | `-` | `5abaf5270764` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-72.png` | `-` | `a4ec57f24c51` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-73.png` | `-` | `8892329413cc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-74.png` | `-` | `54e1b437c74f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-75.png` | `-` | `5adb10b0fb8f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-76.png` | `-` | `ce5d8af85376` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-77.png` | `-` | `92ca120e6645` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/config/gates.yaml` | `-` | `2ee0a93dee8e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/events/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.jsonl` | `-` | `c53b3edf94f4` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/locks/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/snapshots/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.json` | `-` | `c0aced74dc5b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/ingestion-manifest.json` | `-` | `6c3a09e76b94` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/manifest.json` | `-` | `3b8b62f1742a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/coordinates.html` | `-` | `f3dfb58dd0c2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/manifest.json` | `-` | `1597152b815f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/normalized.json` | `-` | `7ceba5b337e9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-01.png` | `-` | `5164607c0873` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-02.png` | `-` | `7f2ca5e57f40` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-03.png` | `-` | `48467c667d58` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-04.png` | `-` | `e74ced835f8d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-05.png` | `-` | `ecbc55b4e74b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-06.png` | `-` | `936ebc1f1a40` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-07.png` | `-` | `f0149c6908bc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-08.png` | `-` | `ced0ce2331de` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-09.png` | `-` | `3d17ee571b21` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-10.png` | `-` | `f3b3afe0cc5b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-11.png` | `-` | `1cc658f643c6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-12.png` | `-` | `aeb2541f8114` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-13.png` | `-` | `558e81573479` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-14.png` | `-` | `514cddd3db59` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-15.png` | `-` | `ab6b76289179` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-16.png` | `-` | `308c7290dcd3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-17.png` | `-` | `c23d6c61ce81` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-18.png` | `-` | `23d6afb8e50a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-19.png` | `-` | `c37e7719e531` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-20.png` | `-` | `a8bbd768185c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-21.png` | `-` | `219b429b7fb8` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-22.png` | `-` | `f284202648c5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-23.png` | `-` | `2dc67a648b31` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-24.png` | `-` | `048b8516c292` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-25.png` | `-` | `8e38a57b9a85` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-26.png` | `-` | `f18ad02a4e3f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-27.png` | `-` | `acc74f6e9807` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-28.png` | `-` | `272263eb07a2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-29.png` | `-` | `df1ac8703fda` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-30.png` | `-` | `eb9ca0cfb635` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-31.png` | `-` | `3cf40ca22df2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-32.png` | `-` | `debca3459201` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-33.png` | `-` | `aee15b1fe347` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-34.png` | `-` | `923254aaa20c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-35.png` | `-` | `1c48deb53f20` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-36.png` | `-` | `1ec36ea69760` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-37.png` | `-` | `0070a9703a57` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-38.png` | `-` | `d2a4b4466400` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-39.png` | `-` | `e2c02d228eb0` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-40.png` | `-` | `a59779f6410e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-41.png` | `-` | `787c0d3abba9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-42.png` | `-` | `0b6a12ae228f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-43.png` | `-` | `19120549029c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-44.png` | `-` | `48c9bdc545f8` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-45.png` | `-` | `7c4d8d1e888c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-46.png` | `-` | `b092692f2974` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-47.png` | `-` | `38b31cb00e9c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-48.png` | `-` | `dff92f18a3d5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-49.png` | `-` | `22e000d1dc90` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-50.png` | `-` | `8c725d21b21a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-51.png` | `-` | `4b38e01262a4` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-52.png` | `-` | `ebae884b77c5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-53.png` | `-` | `494938cb91c9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-54.png` | `-` | `7b36dadc22bf` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-55.png` | `-` | `c36ce667896c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-56.png` | `-` | `f17416d246b9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-57.png` | `-` | `9164976dfeae` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-58.png` | `-` | `10d5c501d061` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-59.png` | `-` | `dfcb9fd3eb6a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-60.png` | `-` | `1b3fa518e237` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-61.png` | `-` | `f966f211354e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-62.png` | `-` | `5c8064d7e7ea` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-63.png` | `-` | `f6cc6eec2c04` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-64.png` | `-` | `558c03485dce` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-65.png` | `-` | `d613cade3106` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-66.png` | `-` | `3edc69d16dca` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-67.png` | `-` | `f883b79e525c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-68.png` | `-` | `eeeebcfb20d1` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-69.png` | `-` | `4cab9aa8d996` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-70.png` | `-` | `184971bdba6b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-71.png` | `-` | `5abaf5270764` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-72.png` | `-` | `a4ec57f24c51` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-73.png` | `-` | `8892329413cc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-74.png` | `-` | `54e1b437c74f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-75.png` | `-` | `5adb10b0fb8f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-76.png` | `-` | `ce5d8af85376` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-77.png` | `-` | `92ca120e6645` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/reconstructed.tex` | `-` | `7be05a737bc9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/source_ready.json` | `-` | `9cba70684b67` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-1.txt` | `-` | `e0a4c94e6763` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-10.txt` | `-` | `f6f190e11565` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-11.txt` | `-` | `ad93e8fcf847` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-12.txt` | `-` | `44fea84eced7` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-13.txt` | `-` | `6dc3a8b6e6ce` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-14.txt` | `-` | `0dd221d7fe42` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-15.txt` | `-` | `05080687a263` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-16.txt` | `-` | `47470f482106` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-17.txt` | `-` | `1c76adaec0f6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-18.txt` | `-` | `8fbeef1db877` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-19.txt` | `-` | `473c6db146cf` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-2.txt` | `-` | `2ffaebc3222b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-20.txt` | `-` | `75f3002f9ec6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-21.txt` | `-` | `0a78e85a58e5` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-22.txt` | `-` | `c5ee1e9f8883` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-23.txt` | `-` | `047cee02a21a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-24.txt` | `-` | `ced168acb9ec` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-25.txt` | `-` | `fe2a5885221d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-26.txt` | `-` | `a096227ca7a6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-27.txt` | `-` | `ec37f80d8a27` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-28.txt` | `-` | `0b292bfd3cac` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-29.txt` | `-` | `9817fe6f8089` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-3.txt` | `-` | `f0f674fad649` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-30.txt` | `-` | `6fee76cb5a4a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-31.txt` | `-` | `812f9cec95e3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-32.txt` | `-` | `1e0469003c4f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-33.txt` | `-` | `7ed43e2c3296` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-34.txt` | `-` | `5147fd4160c1` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-35.txt` | `-` | `c3e808b742a6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-36.txt` | `-` | `79015f2d7951` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-37.txt` | `-` | `0cac1a39aafc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-38.txt` | `-` | `df38257d6425` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-39.txt` | `-` | `0bc46900550b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-4.txt` | `-` | `26fbd9596e36` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-40.txt` | `-` | `fab97c611e12` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-41.txt` | `-` | `9bbd640966f6` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-42.txt` | `-` | `eecf3a01541e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-43.txt` | `-` | `1de1f5e98b28` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-44.txt` | `-` | `7aa1d1ae8e83` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-45.txt` | `-` | `043bb47f672e` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-46.txt` | `-` | `cb8764beaafe` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-47.txt` | `-` | `e9056da516d9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-48.txt` | `-` | `f15f3e0a1395` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-49.txt` | `-` | `afde326d5f0f` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-5.txt` | `-` | `7d5c97c7d92c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-50.txt` | `-` | `45a12bd8c1f7` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-51.txt` | `-` | `806164829e9b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-52.txt` | `-` | `765e5c57dc63` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-53.txt` | `-` | `9e05cd4bac67` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-54.txt` | `-` | `31b85af43259` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-55.txt` | `-` | `145e109e2b95` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-56.txt` | `-` | `79013fa18602` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-57.txt` | `-` | `66d0f2c0aa1d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-58.txt` | `-` | `2c83ecb78570` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-59.txt` | `-` | `7ec883e5272a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-6.txt` | `-` | `28e634101375` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-60.txt` | `-` | `4512e64906ed` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-61.txt` | `-` | `d2987d34c3fc` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-62.txt` | `-` | `28fdf1883361` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-63.txt` | `-` | `1d4ac6ce02a2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-64.txt` | `-` | `c6033665a8b3` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-65.txt` | `-` | `8a44b2b80162` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-66.txt` | `-` | `b8583e033a3a` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-67.txt` | `-` | `892d5da1b0d2` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-68.txt` | `-` | `6c881d04085c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-69.txt` | `-` | `435714b6b269` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-7.txt` | `-` | `1b9a70b0e22c` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-70.txt` | `-` | `b4917e26c0be` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-71.txt` | `-` | `c433b6d389a7` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-72.txt` | `-` | `42116507a396` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-73.txt` | `-` | `16be43e13a2b` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-74.txt` | `-` | `a1f53e0af6d9` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-75.txt` | `-` | `a8026361fb9d` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-76.txt` | `-` | `578d7e769981` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-77.txt` | `-` | `7c168201fe02` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-8.txt` | `-` | `8db088f136ac` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-9.txt` | `-` | `f4dc4757dbae` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text.txt` | `-` | `cefcc209f1ac` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/ingestion.py` | `55c34b3b03a2` | `43df1a932fb3` |
| modified | `PLANS.md` | `a835f54a4020` | `abfc292512a8` |
| modified | `control/test_m3_ingestion.py` | `5d9df83c5971` | `b0874f8c8e3b` |
| modified | `docs/decisions.md` | `e4da251c4de0` | `094ae31b875a` |

### 2026-09-07T04:57:09Z — A fronteira de publicação da evidência M3 real foi corrigida sem mover, apagar ou reexecutar tentativas.

- Session ID: `m3-runtime-evidence-boundary-20260907`
- Fingerprint final: `07bd06008d6f89faf1b3b8e83ec95ad0f810430a390a47fd12380e4a539077c5`
- Git final: `2ff020dfe869`; status relevante: 7 item(ns)
- Delta factual: 5 adicionados, 415 modificados, 0 removidos

**Mudanças**

- runtime/m3-real-attempts/ passou a ser ignorado pelo Git para impedir inclusão acidental de PDF, texto extraído e imagens em commits ou PRs.
- O inventário de handoff agora classifica a raiz de tentativas M3 reais como runtime canônico e registra somente hash e tamanho.
- Adicionada regressão para o ignore e para a classificação metadata-only da evidência M3 real.

**Decisões**

- Evidência M3 real permanece create-only no checkout local; seu conteúdo não é fonte versionada, mas hashes e tamanhos continuam verificáveis no inventário local.

**Validações**

- 40 testes focados de handoff e M3 passaram; regressão integral passou com 510 testes; bin/check.sh, py_compile e git diff --check passaram.

**Riscos/limites**

- Não houve modelo, Prime Agent, backend, inferência, reserva, receipt, rede, API paga, nova tentativa M3 ou alteração dos artefatos existentes.

**Próximos passos**

- Revisar o diff completo M3 e a fronteira de evidência; commit, push e PR dependem de autorização explícita.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/document.pdf` | `-` | `7a888ab15668` |
| added | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/input/inbox/artigo.pdf` | `-` | `7a888ab15668` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/document.pdf` | `-` | `7a888ab15668` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/input/inbox/artigo.pdf` | `-` | `7a888ab15668` |
| added | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/baseline.pdf` | `-` | `7a888ab15668` |
| modified | `.gitignore` | `7e4121d14965` | `5a7c0798e825` |
| modified | `PLANS.md` | `abfc292512a8` | `7b349bcafaa7` |
| modified | `control/test_ai_handoff.py` | `aad996d05dc8` | `599a45af2739` |
| modified | `docs/decisions.md` | `094ae31b875a` | `03ca5c2a8a8c` |
| modified | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `8d3064e2d549` | `8d3064e2d549` |
| modified | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/config/gates.yaml` | `2ee0a93dee8e` | `2ee0a93dee8e` |
| modified | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/events/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.jsonl` | `31ec00c53e9f` | `31ec00c53e9f` |
| modified | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/locks/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.lock` | `e3b0c44298fc` | `e3b0c44298fc` |
| modified | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/snapshots/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.json` | `df5c2209ad9a` | `df5c2209ad9a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/coordinates.html` | `f3dfb58dd0c2` | `f3dfb58dd0c2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `1597152b815f` | `1597152b815f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/normalized.json` | `7ceba5b337e9` | `7ceba5b337e9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-01.png` | `5164607c0873` | `5164607c0873` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-02.png` | `7f2ca5e57f40` | `7f2ca5e57f40` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-03.png` | `48467c667d58` | `48467c667d58` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-04.png` | `e74ced835f8d` | `e74ced835f8d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-05.png` | `ecbc55b4e74b` | `ecbc55b4e74b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-06.png` | `936ebc1f1a40` | `936ebc1f1a40` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-07.png` | `f0149c6908bc` | `f0149c6908bc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-08.png` | `ced0ce2331de` | `ced0ce2331de` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-09.png` | `3d17ee571b21` | `3d17ee571b21` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-10.png` | `f3b3afe0cc5b` | `f3b3afe0cc5b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-11.png` | `1cc658f643c6` | `1cc658f643c6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-12.png` | `aeb2541f8114` | `aeb2541f8114` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-13.png` | `558e81573479` | `558e81573479` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-14.png` | `514cddd3db59` | `514cddd3db59` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-15.png` | `ab6b76289179` | `ab6b76289179` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-16.png` | `308c7290dcd3` | `308c7290dcd3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-17.png` | `c23d6c61ce81` | `c23d6c61ce81` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-18.png` | `23d6afb8e50a` | `23d6afb8e50a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-19.png` | `c37e7719e531` | `c37e7719e531` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-20.png` | `a8bbd768185c` | `a8bbd768185c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-21.png` | `219b429b7fb8` | `219b429b7fb8` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-22.png` | `f284202648c5` | `f284202648c5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-23.png` | `2dc67a648b31` | `2dc67a648b31` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-24.png` | `048b8516c292` | `048b8516c292` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-25.png` | `8e38a57b9a85` | `8e38a57b9a85` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-26.png` | `f18ad02a4e3f` | `f18ad02a4e3f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-27.png` | `acc74f6e9807` | `acc74f6e9807` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-28.png` | `272263eb07a2` | `272263eb07a2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-29.png` | `df1ac8703fda` | `df1ac8703fda` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-30.png` | `eb9ca0cfb635` | `eb9ca0cfb635` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-31.png` | `3cf40ca22df2` | `3cf40ca22df2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-32.png` | `debca3459201` | `debca3459201` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-33.png` | `aee15b1fe347` | `aee15b1fe347` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-34.png` | `923254aaa20c` | `923254aaa20c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-35.png` | `1c48deb53f20` | `1c48deb53f20` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-36.png` | `1ec36ea69760` | `1ec36ea69760` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-37.png` | `0070a9703a57` | `0070a9703a57` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-38.png` | `d2a4b4466400` | `d2a4b4466400` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-39.png` | `e2c02d228eb0` | `e2c02d228eb0` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-40.png` | `a59779f6410e` | `a59779f6410e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-41.png` | `787c0d3abba9` | `787c0d3abba9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-42.png` | `0b6a12ae228f` | `0b6a12ae228f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-43.png` | `19120549029c` | `19120549029c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-44.png` | `48c9bdc545f8` | `48c9bdc545f8` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-45.png` | `7c4d8d1e888c` | `7c4d8d1e888c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-46.png` | `b092692f2974` | `b092692f2974` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-47.png` | `38b31cb00e9c` | `38b31cb00e9c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-48.png` | `dff92f18a3d5` | `dff92f18a3d5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-49.png` | `22e000d1dc90` | `22e000d1dc90` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-50.png` | `8c725d21b21a` | `8c725d21b21a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-51.png` | `4b38e01262a4` | `4b38e01262a4` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-52.png` | `ebae884b77c5` | `ebae884b77c5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-53.png` | `494938cb91c9` | `494938cb91c9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-54.png` | `7b36dadc22bf` | `7b36dadc22bf` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-55.png` | `c36ce667896c` | `c36ce667896c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-56.png` | `f17416d246b9` | `f17416d246b9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-57.png` | `9164976dfeae` | `9164976dfeae` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-58.png` | `10d5c501d061` | `10d5c501d061` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-59.png` | `dfcb9fd3eb6a` | `dfcb9fd3eb6a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-60.png` | `1b3fa518e237` | `1b3fa518e237` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-61.png` | `f966f211354e` | `f966f211354e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-62.png` | `5c8064d7e7ea` | `5c8064d7e7ea` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-63.png` | `f6cc6eec2c04` | `f6cc6eec2c04` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-64.png` | `558c03485dce` | `558c03485dce` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-65.png` | `d613cade3106` | `d613cade3106` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-66.png` | `3edc69d16dca` | `3edc69d16dca` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-67.png` | `f883b79e525c` | `f883b79e525c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-68.png` | `eeeebcfb20d1` | `eeeebcfb20d1` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-69.png` | `4cab9aa8d996` | `4cab9aa8d996` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-70.png` | `184971bdba6b` | `184971bdba6b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-71.png` | `5abaf5270764` | `5abaf5270764` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-72.png` | `a4ec57f24c51` | `a4ec57f24c51` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-73.png` | `8892329413cc` | `8892329413cc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-74.png` | `54e1b437c74f` | `54e1b437c74f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-75.png` | `5adb10b0fb8f` | `5adb10b0fb8f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-76.png` | `ce5d8af85376` | `ce5d8af85376` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-77.png` | `92ca120e6645` | `92ca120e6645` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/reconstructed.tex` | `7be05a737bc9` | `7be05a737bc9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/source_ready.json` | `9cba70684b67` | `9cba70684b67` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-1.txt` | `e0a4c94e6763` | `e0a4c94e6763` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-10.txt` | `f6f190e11565` | `f6f190e11565` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-11.txt` | `ad93e8fcf847` | `ad93e8fcf847` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-12.txt` | `44fea84eced7` | `44fea84eced7` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-13.txt` | `6dc3a8b6e6ce` | `6dc3a8b6e6ce` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-14.txt` | `0dd221d7fe42` | `0dd221d7fe42` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-15.txt` | `05080687a263` | `05080687a263` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-16.txt` | `47470f482106` | `47470f482106` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-17.txt` | `1c76adaec0f6` | `1c76adaec0f6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-18.txt` | `8fbeef1db877` | `8fbeef1db877` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-19.txt` | `473c6db146cf` | `473c6db146cf` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-2.txt` | `2ffaebc3222b` | `2ffaebc3222b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-20.txt` | `75f3002f9ec6` | `75f3002f9ec6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-21.txt` | `0a78e85a58e5` | `0a78e85a58e5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-22.txt` | `c5ee1e9f8883` | `c5ee1e9f8883` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-23.txt` | `047cee02a21a` | `047cee02a21a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-24.txt` | `ced168acb9ec` | `ced168acb9ec` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-25.txt` | `fe2a5885221d` | `fe2a5885221d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-26.txt` | `a096227ca7a6` | `a096227ca7a6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-27.txt` | `ec37f80d8a27` | `ec37f80d8a27` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-28.txt` | `0b292bfd3cac` | `0b292bfd3cac` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-29.txt` | `9817fe6f8089` | `9817fe6f8089` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-3.txt` | `f0f674fad649` | `f0f674fad649` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-30.txt` | `6fee76cb5a4a` | `6fee76cb5a4a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-31.txt` | `812f9cec95e3` | `812f9cec95e3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-32.txt` | `1e0469003c4f` | `1e0469003c4f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-33.txt` | `7ed43e2c3296` | `7ed43e2c3296` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-34.txt` | `5147fd4160c1` | `5147fd4160c1` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-35.txt` | `c3e808b742a6` | `c3e808b742a6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-36.txt` | `79015f2d7951` | `79015f2d7951` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-37.txt` | `0cac1a39aafc` | `0cac1a39aafc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-38.txt` | `df38257d6425` | `df38257d6425` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-39.txt` | `0bc46900550b` | `0bc46900550b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-4.txt` | `26fbd9596e36` | `26fbd9596e36` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-40.txt` | `fab97c611e12` | `fab97c611e12` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-41.txt` | `9bbd640966f6` | `9bbd640966f6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-42.txt` | `eecf3a01541e` | `eecf3a01541e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-43.txt` | `1de1f5e98b28` | `1de1f5e98b28` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-44.txt` | `7aa1d1ae8e83` | `7aa1d1ae8e83` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-45.txt` | `043bb47f672e` | `043bb47f672e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-46.txt` | `cb8764beaafe` | `cb8764beaafe` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-47.txt` | `e9056da516d9` | `e9056da516d9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-48.txt` | `f15f3e0a1395` | `f15f3e0a1395` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-49.txt` | `afde326d5f0f` | `afde326d5f0f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-5.txt` | `7d5c97c7d92c` | `7d5c97c7d92c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-50.txt` | `45a12bd8c1f7` | `45a12bd8c1f7` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-51.txt` | `806164829e9b` | `806164829e9b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-52.txt` | `765e5c57dc63` | `765e5c57dc63` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-53.txt` | `9e05cd4bac67` | `9e05cd4bac67` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-54.txt` | `31b85af43259` | `31b85af43259` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-55.txt` | `145e109e2b95` | `145e109e2b95` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-56.txt` | `79013fa18602` | `79013fa18602` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-57.txt` | `66d0f2c0aa1d` | `66d0f2c0aa1d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-58.txt` | `2c83ecb78570` | `2c83ecb78570` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-59.txt` | `7ec883e5272a` | `7ec883e5272a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-6.txt` | `28e634101375` | `28e634101375` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-60.txt` | `4512e64906ed` | `4512e64906ed` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-61.txt` | `d2987d34c3fc` | `d2987d34c3fc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-62.txt` | `28fdf1883361` | `28fdf1883361` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-63.txt` | `1d4ac6ce02a2` | `1d4ac6ce02a2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-64.txt` | `c6033665a8b3` | `c6033665a8b3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-65.txt` | `8a44b2b80162` | `8a44b2b80162` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-66.txt` | `b8583e033a3a` | `b8583e033a3a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-67.txt` | `892d5da1b0d2` | `892d5da1b0d2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-68.txt` | `6c881d04085c` | `6c881d04085c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-69.txt` | `435714b6b269` | `435714b6b269` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-7.txt` | `1b9a70b0e22c` | `1b9a70b0e22c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-70.txt` | `b4917e26c0be` | `b4917e26c0be` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-71.txt` | `c433b6d389a7` | `c433b6d389a7` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-72.txt` | `42116507a396` | `42116507a396` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-73.txt` | `16be43e13a2b` | `16be43e13a2b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-74.txt` | `a1f53e0af6d9` | `a1f53e0af6d9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-75.txt` | `a8026361fb9d` | `a8026361fb9d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-76.txt` | `578d7e769981` | `578d7e769981` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-77.txt` | `7c168201fe02` | `7c168201fe02` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-8.txt` | `8db088f136ac` | `8db088f136ac` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-9.txt` | `f4dc4757dbae` | `f4dc4757dbae` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text.txt` | `cefcc209f1ac` | `cefcc209f1ac` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `8d3064e2d549` | `8d3064e2d549` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `91d527f8f5a5` | `91d527f8f5a5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-01.png` | `5164607c0873` | `5164607c0873` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-02.png` | `7f2ca5e57f40` | `7f2ca5e57f40` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-03.png` | `48467c667d58` | `48467c667d58` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-04.png` | `e74ced835f8d` | `e74ced835f8d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-05.png` | `ecbc55b4e74b` | `ecbc55b4e74b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-06.png` | `936ebc1f1a40` | `936ebc1f1a40` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-07.png` | `f0149c6908bc` | `f0149c6908bc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-08.png` | `ced0ce2331de` | `ced0ce2331de` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-09.png` | `3d17ee571b21` | `3d17ee571b21` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-10.png` | `f3b3afe0cc5b` | `f3b3afe0cc5b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-11.png` | `1cc658f643c6` | `1cc658f643c6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-12.png` | `aeb2541f8114` | `aeb2541f8114` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-13.png` | `558e81573479` | `558e81573479` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-14.png` | `514cddd3db59` | `514cddd3db59` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-15.png` | `ab6b76289179` | `ab6b76289179` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-16.png` | `308c7290dcd3` | `308c7290dcd3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-17.png` | `c23d6c61ce81` | `c23d6c61ce81` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-18.png` | `23d6afb8e50a` | `23d6afb8e50a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-19.png` | `c37e7719e531` | `c37e7719e531` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-20.png` | `a8bbd768185c` | `a8bbd768185c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-21.png` | `219b429b7fb8` | `219b429b7fb8` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-22.png` | `f284202648c5` | `f284202648c5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-23.png` | `2dc67a648b31` | `2dc67a648b31` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-24.png` | `048b8516c292` | `048b8516c292` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-25.png` | `8e38a57b9a85` | `8e38a57b9a85` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-26.png` | `f18ad02a4e3f` | `f18ad02a4e3f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-27.png` | `acc74f6e9807` | `acc74f6e9807` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-28.png` | `272263eb07a2` | `272263eb07a2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-29.png` | `df1ac8703fda` | `df1ac8703fda` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-30.png` | `eb9ca0cfb635` | `eb9ca0cfb635` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-31.png` | `3cf40ca22df2` | `3cf40ca22df2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-32.png` | `debca3459201` | `debca3459201` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-33.png` | `aee15b1fe347` | `aee15b1fe347` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-34.png` | `923254aaa20c` | `923254aaa20c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-35.png` | `1c48deb53f20` | `1c48deb53f20` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-36.png` | `1ec36ea69760` | `1ec36ea69760` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-37.png` | `0070a9703a57` | `0070a9703a57` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-38.png` | `d2a4b4466400` | `d2a4b4466400` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-39.png` | `e2c02d228eb0` | `e2c02d228eb0` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-40.png` | `a59779f6410e` | `a59779f6410e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-41.png` | `787c0d3abba9` | `787c0d3abba9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-42.png` | `0b6a12ae228f` | `0b6a12ae228f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-43.png` | `19120549029c` | `19120549029c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-44.png` | `48c9bdc545f8` | `48c9bdc545f8` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-45.png` | `7c4d8d1e888c` | `7c4d8d1e888c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-46.png` | `b092692f2974` | `b092692f2974` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-47.png` | `38b31cb00e9c` | `38b31cb00e9c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-48.png` | `dff92f18a3d5` | `dff92f18a3d5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-49.png` | `22e000d1dc90` | `22e000d1dc90` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-50.png` | `8c725d21b21a` | `8c725d21b21a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-51.png` | `4b38e01262a4` | `4b38e01262a4` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-52.png` | `ebae884b77c5` | `ebae884b77c5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-53.png` | `494938cb91c9` | `494938cb91c9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-54.png` | `7b36dadc22bf` | `7b36dadc22bf` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-55.png` | `c36ce667896c` | `c36ce667896c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-56.png` | `f17416d246b9` | `f17416d246b9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-57.png` | `9164976dfeae` | `9164976dfeae` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-58.png` | `10d5c501d061` | `10d5c501d061` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-59.png` | `dfcb9fd3eb6a` | `dfcb9fd3eb6a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-60.png` | `1b3fa518e237` | `1b3fa518e237` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-61.png` | `f966f211354e` | `f966f211354e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-62.png` | `5c8064d7e7ea` | `5c8064d7e7ea` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-63.png` | `f6cc6eec2c04` | `f6cc6eec2c04` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-64.png` | `558c03485dce` | `558c03485dce` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-65.png` | `d613cade3106` | `d613cade3106` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-66.png` | `3edc69d16dca` | `3edc69d16dca` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-67.png` | `f883b79e525c` | `f883b79e525c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-68.png` | `eeeebcfb20d1` | `eeeebcfb20d1` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-69.png` | `4cab9aa8d996` | `4cab9aa8d996` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-70.png` | `184971bdba6b` | `184971bdba6b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-71.png` | `5abaf5270764` | `5abaf5270764` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-72.png` | `a4ec57f24c51` | `a4ec57f24c51` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-73.png` | `8892329413cc` | `8892329413cc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-74.png` | `54e1b437c74f` | `54e1b437c74f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-75.png` | `5adb10b0fb8f` | `5adb10b0fb8f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-76.png` | `ce5d8af85376` | `ce5d8af85376` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-77.png` | `92ca120e6645` | `92ca120e6645` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/config/gates.yaml` | `2ee0a93dee8e` | `2ee0a93dee8e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/events/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.jsonl` | `c53b3edf94f4` | `c53b3edf94f4` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/locks/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.lock` | `e3b0c44298fc` | `e3b0c44298fc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/snapshots/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.json` | `c0aced74dc5b` | `c0aced74dc5b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/ingestion-manifest.json` | `6c3a09e76b94` | `6c3a09e76b94` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/manifest.json` | `3b8b62f1742a` | `3b8b62f1742a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/coordinates.html` | `f3dfb58dd0c2` | `f3dfb58dd0c2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/manifest.json` | `1597152b815f` | `1597152b815f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/normalized.json` | `7ceba5b337e9` | `7ceba5b337e9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-01.png` | `5164607c0873` | `5164607c0873` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-02.png` | `7f2ca5e57f40` | `7f2ca5e57f40` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-03.png` | `48467c667d58` | `48467c667d58` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-04.png` | `e74ced835f8d` | `e74ced835f8d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-05.png` | `ecbc55b4e74b` | `ecbc55b4e74b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-06.png` | `936ebc1f1a40` | `936ebc1f1a40` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-07.png` | `f0149c6908bc` | `f0149c6908bc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-08.png` | `ced0ce2331de` | `ced0ce2331de` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-09.png` | `3d17ee571b21` | `3d17ee571b21` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-10.png` | `f3b3afe0cc5b` | `f3b3afe0cc5b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-11.png` | `1cc658f643c6` | `1cc658f643c6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-12.png` | `aeb2541f8114` | `aeb2541f8114` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-13.png` | `558e81573479` | `558e81573479` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-14.png` | `514cddd3db59` | `514cddd3db59` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-15.png` | `ab6b76289179` | `ab6b76289179` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-16.png` | `308c7290dcd3` | `308c7290dcd3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-17.png` | `c23d6c61ce81` | `c23d6c61ce81` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-18.png` | `23d6afb8e50a` | `23d6afb8e50a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-19.png` | `c37e7719e531` | `c37e7719e531` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-20.png` | `a8bbd768185c` | `a8bbd768185c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-21.png` | `219b429b7fb8` | `219b429b7fb8` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-22.png` | `f284202648c5` | `f284202648c5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-23.png` | `2dc67a648b31` | `2dc67a648b31` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-24.png` | `048b8516c292` | `048b8516c292` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-25.png` | `8e38a57b9a85` | `8e38a57b9a85` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-26.png` | `f18ad02a4e3f` | `f18ad02a4e3f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-27.png` | `acc74f6e9807` | `acc74f6e9807` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-28.png` | `272263eb07a2` | `272263eb07a2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-29.png` | `df1ac8703fda` | `df1ac8703fda` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-30.png` | `eb9ca0cfb635` | `eb9ca0cfb635` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-31.png` | `3cf40ca22df2` | `3cf40ca22df2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-32.png` | `debca3459201` | `debca3459201` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-33.png` | `aee15b1fe347` | `aee15b1fe347` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-34.png` | `923254aaa20c` | `923254aaa20c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-35.png` | `1c48deb53f20` | `1c48deb53f20` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-36.png` | `1ec36ea69760` | `1ec36ea69760` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-37.png` | `0070a9703a57` | `0070a9703a57` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-38.png` | `d2a4b4466400` | `d2a4b4466400` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-39.png` | `e2c02d228eb0` | `e2c02d228eb0` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-40.png` | `a59779f6410e` | `a59779f6410e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-41.png` | `787c0d3abba9` | `787c0d3abba9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-42.png` | `0b6a12ae228f` | `0b6a12ae228f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-43.png` | `19120549029c` | `19120549029c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-44.png` | `48c9bdc545f8` | `48c9bdc545f8` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-45.png` | `7c4d8d1e888c` | `7c4d8d1e888c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-46.png` | `b092692f2974` | `b092692f2974` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-47.png` | `38b31cb00e9c` | `38b31cb00e9c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-48.png` | `dff92f18a3d5` | `dff92f18a3d5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-49.png` | `22e000d1dc90` | `22e000d1dc90` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-50.png` | `8c725d21b21a` | `8c725d21b21a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-51.png` | `4b38e01262a4` | `4b38e01262a4` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-52.png` | `ebae884b77c5` | `ebae884b77c5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-53.png` | `494938cb91c9` | `494938cb91c9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-54.png` | `7b36dadc22bf` | `7b36dadc22bf` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-55.png` | `c36ce667896c` | `c36ce667896c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-56.png` | `f17416d246b9` | `f17416d246b9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-57.png` | `9164976dfeae` | `9164976dfeae` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-58.png` | `10d5c501d061` | `10d5c501d061` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-59.png` | `dfcb9fd3eb6a` | `dfcb9fd3eb6a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-60.png` | `1b3fa518e237` | `1b3fa518e237` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-61.png` | `f966f211354e` | `f966f211354e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-62.png` | `5c8064d7e7ea` | `5c8064d7e7ea` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-63.png` | `f6cc6eec2c04` | `f6cc6eec2c04` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-64.png` | `558c03485dce` | `558c03485dce` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-65.png` | `d613cade3106` | `d613cade3106` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-66.png` | `3edc69d16dca` | `3edc69d16dca` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-67.png` | `f883b79e525c` | `f883b79e525c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-68.png` | `eeeebcfb20d1` | `eeeebcfb20d1` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-69.png` | `4cab9aa8d996` | `4cab9aa8d996` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-70.png` | `184971bdba6b` | `184971bdba6b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-71.png` | `5abaf5270764` | `5abaf5270764` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-72.png` | `a4ec57f24c51` | `a4ec57f24c51` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-73.png` | `8892329413cc` | `8892329413cc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-74.png` | `54e1b437c74f` | `54e1b437c74f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-75.png` | `5adb10b0fb8f` | `5adb10b0fb8f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-76.png` | `ce5d8af85376` | `ce5d8af85376` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-77.png` | `92ca120e6645` | `92ca120e6645` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/reconstructed.tex` | `7be05a737bc9` | `7be05a737bc9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/source_ready.json` | `9cba70684b67` | `9cba70684b67` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-1.txt` | `e0a4c94e6763` | `e0a4c94e6763` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-10.txt` | `f6f190e11565` | `f6f190e11565` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-11.txt` | `ad93e8fcf847` | `ad93e8fcf847` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-12.txt` | `44fea84eced7` | `44fea84eced7` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-13.txt` | `6dc3a8b6e6ce` | `6dc3a8b6e6ce` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-14.txt` | `0dd221d7fe42` | `0dd221d7fe42` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-15.txt` | `05080687a263` | `05080687a263` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-16.txt` | `47470f482106` | `47470f482106` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-17.txt` | `1c76adaec0f6` | `1c76adaec0f6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-18.txt` | `8fbeef1db877` | `8fbeef1db877` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-19.txt` | `473c6db146cf` | `473c6db146cf` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-2.txt` | `2ffaebc3222b` | `2ffaebc3222b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-20.txt` | `75f3002f9ec6` | `75f3002f9ec6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-21.txt` | `0a78e85a58e5` | `0a78e85a58e5` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-22.txt` | `c5ee1e9f8883` | `c5ee1e9f8883` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-23.txt` | `047cee02a21a` | `047cee02a21a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-24.txt` | `ced168acb9ec` | `ced168acb9ec` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-25.txt` | `fe2a5885221d` | `fe2a5885221d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-26.txt` | `a096227ca7a6` | `a096227ca7a6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-27.txt` | `ec37f80d8a27` | `ec37f80d8a27` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-28.txt` | `0b292bfd3cac` | `0b292bfd3cac` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-29.txt` | `9817fe6f8089` | `9817fe6f8089` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-3.txt` | `f0f674fad649` | `f0f674fad649` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-30.txt` | `6fee76cb5a4a` | `6fee76cb5a4a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-31.txt` | `812f9cec95e3` | `812f9cec95e3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-32.txt` | `1e0469003c4f` | `1e0469003c4f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-33.txt` | `7ed43e2c3296` | `7ed43e2c3296` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-34.txt` | `5147fd4160c1` | `5147fd4160c1` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-35.txt` | `c3e808b742a6` | `c3e808b742a6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-36.txt` | `79015f2d7951` | `79015f2d7951` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-37.txt` | `0cac1a39aafc` | `0cac1a39aafc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-38.txt` | `df38257d6425` | `df38257d6425` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-39.txt` | `0bc46900550b` | `0bc46900550b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-4.txt` | `26fbd9596e36` | `26fbd9596e36` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-40.txt` | `fab97c611e12` | `fab97c611e12` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-41.txt` | `9bbd640966f6` | `9bbd640966f6` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-42.txt` | `eecf3a01541e` | `eecf3a01541e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-43.txt` | `1de1f5e98b28` | `1de1f5e98b28` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-44.txt` | `7aa1d1ae8e83` | `7aa1d1ae8e83` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-45.txt` | `043bb47f672e` | `043bb47f672e` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-46.txt` | `cb8764beaafe` | `cb8764beaafe` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-47.txt` | `e9056da516d9` | `e9056da516d9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-48.txt` | `f15f3e0a1395` | `f15f3e0a1395` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-49.txt` | `afde326d5f0f` | `afde326d5f0f` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-5.txt` | `7d5c97c7d92c` | `7d5c97c7d92c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-50.txt` | `45a12bd8c1f7` | `45a12bd8c1f7` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-51.txt` | `806164829e9b` | `806164829e9b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-52.txt` | `765e5c57dc63` | `765e5c57dc63` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-53.txt` | `9e05cd4bac67` | `9e05cd4bac67` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-54.txt` | `31b85af43259` | `31b85af43259` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-55.txt` | `145e109e2b95` | `145e109e2b95` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-56.txt` | `79013fa18602` | `79013fa18602` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-57.txt` | `66d0f2c0aa1d` | `66d0f2c0aa1d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-58.txt` | `2c83ecb78570` | `2c83ecb78570` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-59.txt` | `7ec883e5272a` | `7ec883e5272a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-6.txt` | `28e634101375` | `28e634101375` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-60.txt` | `4512e64906ed` | `4512e64906ed` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-61.txt` | `d2987d34c3fc` | `d2987d34c3fc` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-62.txt` | `28fdf1883361` | `28fdf1883361` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-63.txt` | `1d4ac6ce02a2` | `1d4ac6ce02a2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-64.txt` | `c6033665a8b3` | `c6033665a8b3` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-65.txt` | `8a44b2b80162` | `8a44b2b80162` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-66.txt` | `b8583e033a3a` | `b8583e033a3a` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-67.txt` | `892d5da1b0d2` | `892d5da1b0d2` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-68.txt` | `6c881d04085c` | `6c881d04085c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-69.txt` | `435714b6b269` | `435714b6b269` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-7.txt` | `1b9a70b0e22c` | `1b9a70b0e22c` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-70.txt` | `b4917e26c0be` | `b4917e26c0be` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-71.txt` | `c433b6d389a7` | `c433b6d389a7` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-72.txt` | `42116507a396` | `42116507a396` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-73.txt` | `16be43e13a2b` | `16be43e13a2b` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-74.txt` | `a1f53e0af6d9` | `a1f53e0af6d9` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-75.txt` | `a8026361fb9d` | `a8026361fb9d` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-76.txt` | `578d7e769981` | `578d7e769981` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-77.txt` | `7c168201fe02` | `7c168201fe02` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-8.txt` | `8db088f136ac` | `8db088f136ac` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-9.txt` | `f4dc4757dbae` | `f4dc4757dbae` |
| modified | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text.txt` | `cefcc209f1ac` | `cefcc209f1ac` |
| modified | `scripts/ai_handoff_common.py` | `36c5f8907375` | `383b2f011d5c` |

### 2026-09-07T06:54:09Z — Endurecimento M12/M12.5 concluído localmente antes do primeiro smoke routed.

- Session ID: `m12-execution-hardening-20260907`
- Fingerprint final: `203bbab4913ad613b0e125b61d978254fc8500ac1200b352111fff5d3ef8764a`
- Git final: `58a2202cd324`; status relevante: 8 item(ns)
- Delta factual: 0 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Bloqueio absoluto de novas rotas e reservas enquanto existir UNCERTAIN; cada inferência routed reserva uma unidade concorrente.
- Deadline UTC absoluto passou a ser obrigatório para reserva live, persistido no ledger e limitado pelo timeout reservado.
- Materialização de contexto agora limita bytes antes da leitura e reduz pacotes M3 a membros fixos; readiness separa configuração estática de autorização por run.

**Decisões**

- Manter defaults inertes e adiar seleção de excertos M3 e o entrypoint M6 de uma tarefa para uma fase posterior.

**Validações**

- 85 testes focados M12/M12.5/M12.5.1 e regressão integral 514 testes aprovados; bin/check.sh, py_compile e git diff --check aprovados.

**Riscos/limites**

- Nenhuma execução real foi autorizada; permanece necessário criar a continuação M3/M6 create-only e um entrypoint de smoke de uma tarefa.

**Próximos passos**

- Projetar a continuação M3/M6 create-only e o smoke routed de uma AgentTask, com autorização nova e sem M7.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `936a9a9e30ff` | `6d7166c3d594` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `2f89f04e9f5f` | `b9617ecac651` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `7eb77ab24667` | `e010645e0f9c` |
| modified | `PLANS.md` | `7b349bcafaa7` | `12c192b3d5f1` |
| modified | `control/test_m1251_dual_execution.py` | `41cd66c9796e` | `b6f73ce0cded` |
| modified | `control/test_m125_inference_routing.py` | `d8430f7f3acf` | `623838c2edb0` |
| modified | `control/test_m12_budget_observability.py` | `4c18cab99ae3` | `4c49c8587939` |
| modified | `docs/decisions.md` | `03ca5c2a8a8c` | `91fd9313e492` |

### 2026-09-07T06:55:09Z — Correção documental da numeração do ADR de endurecimento M12/M12.5.

- Session ID: `m12-execution-hardening-adr-number-fix-20260907`
- Fingerprint final: `7f5d99af47fdf9586606a14eb0397d872775508cce61231d6a89c8c0bb2d7b73`
- Git final: `58a2202cd324`; status relevante: 8 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Renumerado o ADR novo de 040 para 041 para preservar a identidade do ADR-040 já existente sobre contexto de agentes.

**Decisões**

- Nenhum contrato de código, configuração, execução ou evidência foi alterado por esta correção documental.

**Validações**

- git diff --check e py_compile dos módulos já alterados permanecem aprovados; a regressão integral anterior de 514 testes continua aplicável porque não houve alteração de código.

**Riscos/limites**

- Execução real continua desautorizada; seleção de excertos M3 e smoke M6 permanecem pendentes.

**Próximos passos**

- Projetar continuação M3/M6 create-only e entrypoint de smoke de uma tarefa, com autorização nova e sem M7.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/decisions.md` | `91fd9313e492` | `cca89ada3960` |

### 2026-09-07T07:58:08Z — Smoke oficial M6 de uma tarefa routed implementado e validado offline

- Session ID: `m6-official-single-task-smoke-20260907`
- Fingerprint final: `2158f79d9b7bcf5d27114c3d85590e9dfe8fc02fa1ea27f3ae22da88ed601e19`
- Git final: `2db94e5a0b91`; status relevante: 11 item(ns)
- Delta factual: 4 adicionados, 7 modificados, 0 removidos

**Mudanças**

- Entrada create-only para exatamente uma AgentTask S10 ou W11, com defaults inertes e sem M7 ou continuação automática.
- Validação M3 somente leitura reusa eventos, manifests, hashes e champion canônicos em duas fronteiras anteriores ao backend.
- Estado routed, task, view, prompt, autorização, receipts, reconciliação, STOP e outcome ficam isolados na nova tentativa.

**Decisões**

- Impor uma chamada, uma unidade concorrente, zero retries, um ciclo, custo zero, deny_remote e endpoint HTTP literal 127.0.0.1 sem fallback.
- Exigir --execute e --human-authorized em cada invocação live; doubles permanecem autorizáveis somente pela API de teste.

**Validações**

- 11 testes novos e 68 testes focados finais aprovaram; a regressão integral aprovou 525 testes fora do sandbox para sockets loopback M14.
- bin/check.sh, py_compile de todos os módulos Python alterados e git diff --check aprovaram.

**Riscos/limites**

- Nenhuma execução real ocorreu; modelo local, endpoint loopback e deadline futura ainda exigem decisão e autorização humana novas.

**Próximos passos**

- Revisar o diff sem commit, push ou PR; uma futura execução real depende de autorização operacional separada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `-` | `4a4d6c46c063` |
| added | `control/test_m6_official_smoke.py` | `-` | `502f5b283c44` |
| added | `docs/m6-official-smoke.md` | `-` | `4beffef7fd2d` |
| added | `scripts/m6_official_smoke.py` | `-` | `4a329d5f6baf` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `90b65b60309b` | `15b85bdf22f1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `b9617ecac651` | `d875e151b4e9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `e010645e0f9c` | `f2edeccd833c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/ingestion.py` | `43df1a932fb3` | `ff3679b5ded9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `9c13c891f0d1` | `1d541d68a101` |
| modified | `PLANS.md` | `12c192b3d5f1` | `f456b3b4b827` |
| modified | `docs/decisions.md` | `cca89ada3960` | `aa72535c1b61` |

### 2026-09-07T23:05:44Z — Smoke oficial M6 de uma tarefa routed finalizado e validado offline.

- Session ID: `m6-official-single-task-smoke-final-20260907`
- Fingerprint final: `fc0203acbbc0d0eeb4b817d07b61f207a6f03def995a9fd790a7fb54acb9b815`
- Git final: `2db94e5a0b91`; status relevante: 11 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Implementada entrada create-only para uma AgentTask S10 ou W11 com vínculo M3 SOURCE_READY revalidado, limites fixos e STOP terminal.

**Decisões**

- Manter a superfície inerte por padrão, sem M7, retry, fallback ou execução externa implícita.

**Validações**

- 525 testes completos, 11 testes específicos, bin/check.sh e checagens de whitespace aprovados; CLI apenas no modo DISABLED.

**Riscos/limites**

- Modelo local, endpoint loopback, deadline e autorização humana continuam necessários para qualquer execução futura.

**Próximos passos**

- Revisar e autorizar separadamente uma execução M6 real de uma tarefa.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `f456b3b4b827` | `b5911541afda` |

### 2026-09-08T00:27:11Z — Endurecimento M6: seleção estrutural M3 hash-bound e admissão completa agora bloqueiam overflow antes da criação da tentativa; 533 testes offline aprovados e evidência real permaneceu inalterada.

- Session ID: `session-640b5fd098dcc8978999`
- Fingerprint final: `3b97fc7a74d36432ca61ba870a090575549077828eee0d757ee7885bfc314e05`
- Git final: `1a0e34a2b43d`; status relevante: 10 item(ns)
- Delta factual: 2 adicionados, 8 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `config/schemas/m6-context-selection.schema.json` | `-` | `39f44979c89c` |
| added | `scripts/m6_context_selection.py` | `-` | `56d89d39eefc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `15b85bdf22f1` | `3ef7ad262fc4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `4a4d6c46c063` | `260443e5c543` |
| modified | `PLANS.md` | `b5911541afda` | `e6a4caad1dc4` |
| modified | `control/test_contracts.py` | `481cd98e5807` | `9fdba0f111b2` |
| modified | `control/test_m6_official_smoke.py` | `502f5b283c44` | `72b2c5771409` |
| modified | `docs/decisions.md` | `aa72535c1b61` | `d8475f18204d` |
| modified | `docs/m6-official-smoke.md` | `4beffef7fd2d` | `bce0444cf63f` |
| modified | `scripts/m6_official_smoke.py` | `4a329d5f6baf` | `3d49a6eee838` |

### 2026-09-08T01:09:49Z — Admissão de contexto do smoke M6 endurecida para selecionar blocos M3 explícitos e bloquear overflow antes de criar tentativa.

- Session ID: `m6-context-admission-hardening-final-20260907`
- Fingerprint final: `1af38b5a540d0a29fa0d94beac1884d13a8b3e62ea43ae09e5059ed6e00bea2e`
- Git final: `1a0e34a2b43d`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Adicionada seleção hash-bound de blocos integrais de normalized.json, preflight read-only e persistência write-once da seleção usada.

**Decisões**

- Não enviar text.txt integral nem aumentar contexto por padrão; exigir seleção explícita e admissão total antes da raiz attempt.

**Validações**

- 533 testes completos, testes focados, bin/check.sh, py_compile e checagens de whitespace aprovados offline.

**Riscos/limites**

- Uma futura chamada real ainda depende de escolha humana dos blocos, manifesto create-only, endpoint, modelo, deadline e autorização nova.

**Próximos passos**

- Revisar e mesclar a correção; depois gerar e revisar uma seleção M3 limitada antes do preflight M6.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `260443e5c543` | `9cf3df4c07ef` |

### 2026-09-08T01:16:15Z — Seleção explícita das páginas M3 1 e 3 criada e aprovada no preflight M6 sem execução externa.

- Session ID: `m6-selection-pages-1-3-preflight-20260908`
- Fingerprint final: `88d289a846f04e1a906a37e7dffc93977f6d0a38d8a1e8350cd229f7c9531970`
- Git final: `4a137bd836ee`; status relevante: 1 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Manifesto create-only hash-bound derivado de normalized.json para os blocos integrais das páginas 1 e 3.

**Decisões**

- Usar as páginas 1 e 3 como contexto inicial W11, sujeito à autorização live futura.

**Validações**

- Preflight M6 READY: 4.950 tokens estimados de entrada, 512 reservados de saída, 512 de overhead, total 5.974 de 8.192; zero chamadas e tentativa inexistente.

**Riscos/limites**

- A seleção não autoriza inferência; modelo local, endpoint, deadline atual e autorização humana nova continuam obrigatórios.

**Próximos passos**

- Se autorizada, repetir preflight com a deadline operacional atual e executar exatamente uma chamada W11.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `runtime/m6-context-selections/selection-4ab9e211-0819-4eb0-9269-243ae4630359.json` | `-` | `385345c09ba5` |

### 2026-09-08T01:32:53Z — Primeira smoke M6 W11 autorizada foi bloqueada antes da reserva por erro de relógio na autorização do ledger.

- Session ID: `m6-w11-budget-clock-pre-admission-20260908`
- Fingerprint final: `b3aff3c433fa6a288eda593ddd8113dc7c3a06c15e151624126bf3d03b22bcbb`
- Git final: `4a137bd836ee`; status relevante: 16 item(ns)
- Delta factual: 15 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nenhuma alteração de código nesta sessão; preservada tentativa create-only m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67 e manifesto de seleção M3.

**Decisões**

- Não repetir a execução nem contornar a autorização; corrigir a fronteira temporal do BudgetLedger em uma nova branch antes de nova autorização.

**Validações**

- Preflight READY com 5.974 de 8.192 tokens; execução retornou FAILED_CLOSED com zero chamadas, zero receipts, zero reservas e sem inferência externa.

**Riscos/limites**

- A rota foi persistida antes da reserva; a tentativa permanece congelada como evidência. A causa reproduzida offline é authorization timestamp is in the future por relógio default capturado antes da autorização.

**Próximos passos**

- Implementar e testar correção de relógio/autorizações M6 sem executar modelo; uma nova run exigirá autorização humana nova.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/authorization.json` | `-` | `ca957e812d24` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/context-selection.json` | `-` | `385345c09ba5` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/prompt-manifest.json` | `-` | `5ebdde5e14ba` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/prompt.txt` | `-` | `58964652ff38` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/task.json` | `-` | `2c256a92fa13` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/view.json` | `-` | `1c4ec88cef55` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/logs/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.jsonl` | `-` | `71a75bf40d65` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/outcome.json` | `-` | `1b3984c63b92` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/smoke-config.json` | `-` | `011f1c867fb9` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/source-binding.json` | `-` | `4f993e1edceb` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/budgets/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.jsonl` | `-` | `72e2bf8d4737` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/inference/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/routes/e2a841e4dc3461cbc48f3426e35f222346292f…` | `-` | `9bb9bafabcfc` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/locks/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.budget.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/locks/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.inference.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/locks/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.observability.lock` | `-` | `e3b0c44298fc` |

### 2026-09-08T01:59:56Z — Corrigido o falso timestamp futuro da autorização M6 vinculando approved_at ao relógio canônico do BudgetLedger; testes offline preservam recusas reais e a tentativa congelada sem backend ou custo.

- Session ID: `session-ea39b4514e8b99554053`
- Fingerprint final: `063e320c8267312c207b7586560c47c334c6f289509048cef6a75de37ce5bc53`
- Git final: `4a137bd836ee`; status relevante: 21 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `9cf3df4c07ef` | `8d68c9bd09a8` |
| modified | `PLANS.md` | `e6a4caad1dc4` | `f16b82df531c` |
| modified | `control/test_m12_budget_observability.py` | `4c49c8587939` | `e58cc66f415a` |
| modified | `control/test_m6_official_smoke.py` | `72b2c5771409` | `b1d4446c2efa` |
| modified | `docs/decisions.md` | `d8475f18204d` | `010b2ab8ac4b` |

### 2026-09-08T02:35:13Z — A smoke W11 local autorizada alcançou receipt e reconcile, mas terminou FAILED_OUTPUT porque a unica resposta do modelo nao satisfez o schema cientifico.

- Session ID: `m6-w11-live-output-schema-failure-20260908`
- Fingerprint final: `99bd58161f57200c24161cd4f9d8f9b85767d2b6affbcf66e4489ed004962995`
- Git final: `af1187aa3308`; status relevante: 32 item(ns)
- Delta factual: 16 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Criada tentativa isolada attempt-ac648a70-42b6-4560-a01b-58402edcdb4d com uma chamada local ao modelo deepscaler-m14-context:latest e contexto M3 das paginas 1 e 3.

**Decisões**

- Nao repetir, retomar ou alterar a tentativa: receipt schema_invalid e evidencia duravel permanecem congelados.

**Validações**

- Preflight READY: 5974 de 8192 tokens; receipt com 7198 tokens de entrada, 512 de saida, custo zero e 37 segundos; budget registrou AUTHORIZATION, RESERVED, ADMITTED, RECONCILED e STOPPED.

**Riscos/limites**

- A saida invalida nao foi publicada e output_sha256 e nulo; a causa especifica dentro da resposta nao pode ser inferida sem criar contrato fragil. Nova tentativa exige autorizacao humana nova.

**Próximos passos**

- Diagnosticar offline o contrato de prompt e schema para tornar uma futura smoke mais capaz de produzir JSON valido, sem repetir esta tentativa.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/authorization.json` | `-` | `9255406b8db6` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/context-selection.json` | `-` | `385345c09ba5` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/prompt-manifest.json` | `-` | `0c138c28c6ef` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/prompt.txt` | `-` | `aa480c515b6f` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/task.json` | `-` | `5cede03339e8` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/view.json` | `-` | `5e7cbff59032` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/logs/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.jsonl` | `-` | `d2ee2a339188` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/outcome.json` | `-` | `3fcc71dcd60f` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/smoke-config.json` | `-` | `21b111d9e92e` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/source-binding.json` | `-` | `4f993e1edceb` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/budgets/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.jsonl` | `-` | `72a84a3c5ba6` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/inference/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d/receipts/ic-9676bade4caff0cd06b1db16cfb96e249…` | `-` | `39602b95935f` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/inference/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d/routes/a3cb6ea7b4f679fa5ba5827554e067e79642f2…` | `-` | `d4f06016e09d` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/locks/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.budget.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/locks/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.inference.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/locks/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.observability.lock` | `-` | `e3b0c44298fc` |

### 2026-09-08T03:48:36Z — Endurecida offline a admissão e o contrato de saída da smoke oficial M6 W11 após a tentativa congelada FAILED_OUTPUT.

- Session ID: `m6-structured-output-admission-hardening-20260908`
- Fingerprint final: `11fcd61ba770693d84729f5fc17bfefd56d15b99177ef5988c7e1bfdf467340d`
- Git final: `af1187aa3308`; status relevante: 42 item(ns)
- Delta factual: 0 adicionados, 10 modificados, 0 removidos

**Mudanças**

- Criada construção pura e compartilhada do corpo OpenAI-compatible JSON Schema, com hashes e tamanhos persistidos em request-manifest write-once.
- Admissão passou a considerar o corpo estruturado real com multiplicador conservador 2, saída reservada e margem fixa de 512 tokens antes da tentativa.
- W11 exige mínimo e recomendação de 2048 tokens; prompt routed expõe somente o schema científico e proíbe texto extra e campos de protocolo.

**Decisões**

- Adotado apenas o dialeto openai_chat_completions_json_schema no path exato /v1/chat/completions, sem API nativa ou fallback.
- O perfil Ollama 0.33.2 fica vinculado ao SHA-256 e a marcadores estáticos auditados offline; divergência bloqueia antes de efeitos.

**Validações**

- 114 testes focados e 543 testes integrais passaram; py_compile, bin/check.sh e git diff --check passaram.
- Preflight read-only das páginas 1 e 3 bloqueou antes da tentativa: 12010 + 2048 + 512 = 14570 > 8192.
- As tentativas congeladas ac648 e ae383 permaneceram byte a byte idênticas, com 16 e 15 arquivos.

**Riscos/limites**

- A prova offline cobre o envelope suportado pelo binário, não garante obediência do modelo; resposta inválida continua FAILED_OUTPUT após uma única chamada.
- A seleção atual das páginas 1 e 3 não cabe com W11 em 2048 e o contexto operacional permanece 8192.

**Próximos passos**

- Se houver nova autorização humana, o operador deverá criar uma nova seleção M3 create-only mais compacta antes de qualquer smoke.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `a538afb419e9` | `332948b6f203` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `8d68c9bd09a8` | `8fa30b5628a8` |
| modified | `PLANS.md` | `f16b82df531c` | `afcef552f124` |
| modified | `control/test_m1251_dual_execution.py` | `b6f73ce0cded` | `f9bcf67e74d2` |
| modified | `control/test_m125_inference_routing.py` | `623838c2edb0` | `6edfde6c9e84` |
| modified | `control/test_m6_official_smoke.py` | `b1d4446c2efa` | `f44b964f7e06` |
| modified | `docs/decisions.md` | `010b2ab8ac4b` | `74030603a023` |
| modified | `docs/m6-official-smoke.md` | `bce0444cf63f` | `053d2061aafe` |
| modified | `scripts/local_loopback_full_cycle.py` | `2c661369433b` | `95bc5a336e32` |
| modified | `scripts/m6_official_smoke.py` | `3d49a6eee838` | `22afe3ff0e66` |

### 2026-09-08T04:30:31Z — Ajustado o Git para preservar localmente, sem exibir como alteracao, os manifestos de selecao M6 e as evidencias create-only de smokes.

- Session ID: `gitignore-m6-runtime-evidence-20260908`
- Fingerprint final: `d61df35bb698360b32237fcafd5a3830619e519126c155ffba7f57981cfd50cc`
- Git final: `9757786bb608`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 32 removidos

**Mudanças**

- Adicionadas regras .gitignore para runtime/m6-context-selections e runtime/m6-official-smokes; nenhum artefato existente foi movido, removido ou reescrito.

**Decisões**

- Evidencia operacional M6 permanece local e nao versionada, mas deixa de tornar a arvore Git visualmente suja.

**Validações**

- git check-ignore confirmou as duas tentativas congeladas e o manifesto; git diff --check aprovou.

**Riscos/limites**

- Os artefatos ignorados permanecem dependentes do disco local e nao sao backup ou publicacao Git.

**Próximos passos**

- Revisar e, se desejado, publicar esta regra Git isolada em commit e PR.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.gitignore` | `5a7c0798e825` | `015270132dca` |
| deleted | `runtime/m6-context-selections/selection-4ab9e211-0819-4eb0-9269-243ae4630359.json` | `385345c09ba5` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/authorization.json` | `9255406b8db6` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/context-selection.json` | `385345c09ba5` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/prompt-manifest.json` | `0c138c28c6ef` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/prompt.txt` | `aa480c515b6f` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/task.json` | `5cede03339e8` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/inputs/view.json` | `5e7cbff59032` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/logs/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.jsonl` | `d2ee2a339188` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/outcome.json` | `3fcc71dcd60f` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/smoke-config.json` | `21b111d9e92e` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/source-binding.json` | `4f993e1edceb` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/budgets/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.jsonl` | `72a84a3c5ba6` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/inference/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d/receipts/ic-9676bade4caff0cd06b1db16cfb96e249…` | `39602b95935f` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/inference/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d/routes/a3cb6ea7b4f679fa5ba5827554e067e79642f2…` | `d4f06016e09d` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/locks/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.budget.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/locks/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.inference.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d/state/locks/m6-smoke-ac648a70-42b6-4560-a01b-58402edcdb4d.observability.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/authorization.json` | `ca957e812d24` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/context-selection.json` | `385345c09ba5` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/prompt-manifest.json` | `5ebdde5e14ba` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/prompt.txt` | `58964652ff38` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/task.json` | `2c256a92fa13` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/inputs/view.json` | `1c4ec88cef55` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/logs/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.jsonl` | `71a75bf40d65` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/outcome.json` | `1b3984c63b92` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/smoke-config.json` | `011f1c867fb9` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/source-binding.json` | `4f993e1edceb` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/budgets/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.jsonl` | `72e2bf8d4737` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/inference/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/routes/e2a841e4dc3461cbc48f3426e35f222346292f…` | `9bb9bafabcfc` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/locks/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.budget.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/locks/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.inference.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67/state/locks/m6-smoke-ae3833b6-2e37-4e8a-86d1-e4f288f56d67.observability.lock` | `e3b0c44298fc` | `-` |

### 2026-09-08T06:34:55Z — Selecao M6 por segmentos canonicos de linhas implementada offline

- Session ID: `session-8247cc84d3866873df82`
- Fingerprint final: `b4b16e26ba7716b9813aea34c350262b826a84f53a4040943b531a8b1313eda5`
- Git final: `bc0aaa753958`; status relevante: 8 item(ns)
- Delta factual: 0 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Adicionado manifesto 2.0.0 create-only com segmentos inclusivos vinculados ao normalized.json, hashes por unidade e agregado, preservando leitura do manifesto 1.0.0 de pagina inteira.
- Preflight e execucao compartilham a mesma preparacao, materializacao e corpo HTTP; a inspecao sanitizada inclui limites, hashes, tamanhos, admissao e headroom.

**Decisões**

- ADR-043 preserva 1.0.0 sem migracao e adota 2.0.0 apenas para segmentos numericos explicitos, ordenados e nao sobrepostos.

**Validações**

- 103 testes focados M6/M3 e 549 testes integrais aprovaram; bin/check.sh, py_compile, JSON schema e git diff --check aprovaram.

**Riscos/limites**

- Segmentos nao escolhem relevancia cientifica e nenhuma execucao live foi autorizada; runtime e evidencias existentes permaneceram inalterados.

**Próximos passos**

- Revisao humana do diff local antes de qualquer commit ou futura selecao/runtime autorizados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `8fa30b5628a8` | `d9b544589c55` |
| modified | `PLANS.md` | `afcef552f124` | `32ac068d198b` |
| modified | `README.md` | `9db883c90233` | `ebfacfb31d6d` |
| modified | `config/schemas/m6-context-selection.schema.json` | `39f44979c89c` | `4c36824267da` |
| modified | `control/test_m6_official_smoke.py` | `f44b964f7e06` | `ab18520d5e8f` |
| modified | `docs/decisions.md` | `74030603a023` | `61e12cf9ba2e` |
| modified | `docs/m6-official-smoke.md` | `053d2061aafe` | `01732e99e8f3` |
| modified | `scripts/m6_context_selection.py` | `56d89d39eefc` | `df289d1edbe9` |
| modified | `scripts/m6_official_smoke.py` | `22afe3ff0e66` | `dc8887c1d0e2` |

### 2026-09-19T12:23:07Z — Auditoria multiagente do código, saneamento de partes mortas e unificação do runtime Python concluídos offline.

- Session ID: `session-00fbbe2e74f802a4fd2d`
- Fingerprint final: `070df633e5aee8e486c23c0d7a4698de06f2158cb65a12e608d7f1afc362a9e4`
- Git final: `f8dd27e95789`; status relevante: 56 item(ns)
- Delta factual: 10 adicionados, 46 modificados, 0 removidos

**Mudanças**

- Criada equipe project-local maint-* efêmera com coordenador, escritor único e verificador read-only.
- Unificados launchers e bootstrap em CPython 3.14 na .venv; CI passou a provar 3.11–3.14.
- Atualizados contratos Prime 0.9.5, dependências runtime, validação RFC3339 estrita e limpeza de código morto de alta confiança.

**Decisões**

- Preservado o texto histórico do ADR-038 e adicionada emenda atual vinculada ao ADR-044.

**Validações**

- Suíte integral: 564 testes OK em Python 3.14.4.
- Bootstrap, skill editable 0.7.0, pip check, bin/check.sh, py_compile, bash/dash, node --check e git diff --check OK.

**Riscos/limites**

- Prime live, modelos, endpoints, ciclo científico e CI remota não foram iniciados.

**Próximos passos**

- Revisão humana do diff e commit separado, se autorizado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/schema_validation.py` | `-` | `176c0d9fabac` |
| added | `.prime/agent/skills/repo-maintenance/SKILL.md` | `-` | `482085ce1bea` |
| added | `.prime/agent/skills/repo-maintenance/references/roles.md` | `-` | `4c37431c6276` |
| added | `.python-version` | `-` | `a876e0b10411` |
| added | `bin/python-runtime.sh` | `-` | `a330e4310da8` |
| added | `control/test_maintenance_agents.py` | `-` | `ed18ee050f11` |
| added | `control/test_package_metadata.py` | `-` | `4cf8ca4a54b6` |
| added | `control/test_python_runtime_policy.py` | `-` | `a883555bdc7a` |
| added | `control/test_schema_validation.py` | `-` | `13c002ff269e` |
| added | `docs/maintenance-agents.md` | `-` | `2bbcd661ec61` |
| modified | `.github/ISSUE_TEMPLATE/bug_report.md` | `6e7f0c070911` | `faf6da294c2a` |
| modified | `.github/pull_request_template.md` | `42ee22ace252` | `2fc55c8d5cb5` |
| modified | `.github/workflows/ci.yml` | `bf1d737ea098` | `92d8ddd87080` |
| modified | `.gitignore` | `015270132dca` | `91b4eb29e647` |
| modified | `.prime/agent/skills/article-loop/pyproject.toml` | `3a6e28296b26` | `c9f0c8af81ec` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/adapters.py` | `69abdcbb18f7` | `862ef378f775` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `6d7166c3d594` | `8a8194b61366` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center.py` | `a91cb370be06` | `7ebedf881948` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center_static/app.js` | `f20913c8a3fa` | `9930b3715d9c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/diagnosis.py` | `fcb74adb4501` | `96d778ea9eef` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `0ef24de6bb89` | `084f48f0117d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `d875e151b4e9` | `42beddda0185` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/finalization.py` | `0a7f109e9e2e` | `0e5329b5b9fb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `0f7376d992db` | `2f1cbe646934` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `f2edeccd833c` | `e02d46402e3d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/ingestion.py` | `ff3679b5ded9` | `e4ab281984e4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `d9b544589c55` | `7827618cf902` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `6c4cb2259d89` | `ff382175ad86` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `1d541d68a101` | `4ca630cb1ec4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `cda534151c1c` | `cb343fa46700` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/prompts.py` | `716d1ff983a6` | `0d85ee1f2224` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `6e0534886bc9` | `8bb82cc39ff6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `f03b64696c4a` | `f2e403089cbf` |
| modified | `CONTRIBUTING.md` | `88dd6a0e2eb0` | `459a825b6efc` |
| modified | `PLANS.md` | `32ac068d198b` | `1b2357ca7dd1` |
| modified | `README.md` | `ebfacfb31d6d` | `04f0394b0764` |
| modified | `bin/bootstrap-deps.sh` | `663e5a0a596c` | `2773b3ed1dab` |
| modified | `bin/check.sh` | `275ae836c32f` | `59fdd57c7cd5` |
| modified | `bin/preflight.sh` | `b2d8b23273e2` | `0c564e26f845` |
| modified | `bin/start-control-center.sh` | `7a0e4871790b` | `3c908a28b361` |
| modified | `bin/start-prime.sh` | `5805e1b6f491` | `c0bf8ecbd3a0` |
| modified | `control/test_local_loopback_full_cycle.py` | `3497ecd554b8` | `dc97d8e663a9` |
| modified | `control/test_m11_commands.py` | `cebe422d7122` | `5eb6ceeefe28` |
| modified | `control/test_m125_inference_routing.py` | `6edfde6c9e84` | `6b881bb1c0f6` |
| modified | `control/test_m14_control_center.py` | `2e0376925305` | `75dc180b8961` |
| modified | `control/test_m4_prompts.py` | `096ee680589e` | `f993d6bfed35` |
| modified | `control/test_m6_orchestration.py` | `0c698839b4ef` | `f97275a91230` |
| modified | `docs/architecture.md` | `ca96280f20f5` | `5235cb304135` |
| modified | `docs/compatibility.md` | `be929550d830` | `18325183dffd` |
| modified | `docs/decisions.md` | `61e12cf9ba2e` | `4bfd317caf67` |
| modified | `docs/m13-system-acceptance.md` | `da913ee40db2` | `6dc149bb49b9` |
| modified | `docs/m6-official-smoke.md` | `01732e99e8f3` | `50c6f73e8cd6` |
| modified | `docs/runbook.md` | `36e8d856a1aa` | `8cfde4456864` |
| modified | `requirements-dev.txt` | `30ee56beb67d` | `d44cfe42c1ae` |
| modified | `scripts/ai_context.py` | `f977db70f0ff` | `59bd80d4a6d6` |
| modified | `scripts/local_loopback_full_cycle.py` | `95bc5a336e32` | `9b577fb2e1d5` |

### 2026-11-17T20:04:28Z — Auditoria offline da entrega com júri roteado M13.1

- Session ID: `session-8b0199e57358540f8397`
- Fingerprint final: `976dfac5bb0d4cd8c49a1231ccfd79daf932d9b23d26676cc54e8cffc7659115`
- Git final: `0cfb03218b80`; status relevante: 7 item(ns)
- Delta factual: 4 adicionados, 8 modificados, 416 removidos

**Mudanças**

- O auditor verifica os receipts de avaliador contra os vereditos M8, vinculando ator, ciclo, schema, hash da saída, rota e reserva reconciliada.

**Decisões**

- Reusar a evidência M8 revalidada e preservar os contratos de receipts M6 e de artefatos legados, conforme ADR-035.

**Validações**

- Teste de aceitação reproduziu routed role coverage differs antes da correção e passou depois, inclusive em processo separado, com 10 receipts.
- A auditoria rejeitou receipt ausente, saída adulterada e veredito de outra comparação. Passaram os 25 testes M13 e 99 testes adjacentes, bin/check.sh e git diff --check.

**Riscos/limites**

- Validação sintética offline. A composição na CLI do ciclo local e a execução com modelos reais seguem pendentes.

**Próximos passos**

- Compor M7 a M10 na CLI local e usar verify_delivery na aceitação da entrega.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.github/dependabot.yml` | `-` | `8b4f3c4a10d0` |
| added | `.github/workflows/codeql.yml` | `-` | `cb82b3ecdf76` |
| added | `.github/workflows/scorecard.yml` | `-` | `31bdc0f6044d` |
| added | `requirements-ci.txt` | `-` | `c98e7cda0aa1` |
| modified | `.github/workflows/ci.yml` | `92d8ddd87080` | `81d62271b26a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `a02991dcb9ea` | `5fbcd2e368de` |
| modified | `CONTRIBUTING.md` | `459a825b6efc` | `71217c5730ab` |
| modified | `PLANS.md` | `1b2357ca7dd1` | `25491ce6adc2` |
| modified | `README.md` | `04f0394b0764` | `5da1d304c819` |
| modified | `control/test_m131_routed_evaluation.py` | `3cf7058ec230` | `ff69b3ee0b23` |
| modified | `docs/compatibility.md` | `18325183dffd` | `274cedb969d4` |
| modified | `docs/decisions.md` | `4bfd317caf67` | `c1a4aa374e65` |
| deleted | `input/inbox/artigo.pdf` | `7a888ab15668` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/document.pdf` | `7a888ab15668` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `8d3064e2d549` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/config/gates.yaml` | `2ee0a93dee8e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/input/inbox/artigo.pdf` | `7a888ab15668` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/events/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.jsonl` | `31ec00c53e9f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/locks/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74/state/snapshots/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.json` | `df5c2209ad9a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/coordinates.html` | `f3dfb58dd0c2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `1597152b815f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/normalized.json` | `7ceba5b337e9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-01.png` | `5164607c0873` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-02.png` | `7f2ca5e57f40` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-03.png` | `48467c667d58` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-04.png` | `e74ced835f8d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-05.png` | `ecbc55b4e74b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-06.png` | `936ebc1f1a40` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-07.png` | `f0149c6908bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-08.png` | `ced0ce2331de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-09.png` | `3d17ee571b21` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-10.png` | `f3b3afe0cc5b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-11.png` | `1cc658f643c6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-12.png` | `aeb2541f8114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-13.png` | `558e81573479` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-14.png` | `514cddd3db59` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-15.png` | `ab6b76289179` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-16.png` | `308c7290dcd3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-17.png` | `c23d6c61ce81` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-18.png` | `23d6afb8e50a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-19.png` | `c37e7719e531` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-20.png` | `a8bbd768185c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-21.png` | `219b429b7fb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-22.png` | `f284202648c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-23.png` | `2dc67a648b31` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-24.png` | `048b8516c292` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-25.png` | `8e38a57b9a85` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-26.png` | `f18ad02a4e3f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-27.png` | `acc74f6e9807` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-28.png` | `272263eb07a2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-29.png` | `df1ac8703fda` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-30.png` | `eb9ca0cfb635` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-31.png` | `3cf40ca22df2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-32.png` | `debca3459201` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-33.png` | `aee15b1fe347` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-34.png` | `923254aaa20c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-35.png` | `1c48deb53f20` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-36.png` | `1ec36ea69760` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-37.png` | `0070a9703a57` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-38.png` | `d2a4b4466400` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-39.png` | `e2c02d228eb0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-40.png` | `a59779f6410e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-41.png` | `787c0d3abba9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-42.png` | `0b6a12ae228f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-43.png` | `19120549029c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-44.png` | `48c9bdc545f8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-45.png` | `7c4d8d1e888c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-46.png` | `b092692f2974` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-47.png` | `38b31cb00e9c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-48.png` | `dff92f18a3d5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-49.png` | `22e000d1dc90` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-50.png` | `8c725d21b21a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-51.png` | `4b38e01262a4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-52.png` | `ebae884b77c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-53.png` | `494938cb91c9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-54.png` | `7b36dadc22bf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-55.png` | `c36ce667896c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-56.png` | `f17416d246b9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-57.png` | `9164976dfeae` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-58.png` | `10d5c501d061` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-59.png` | `dfcb9fd3eb6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-60.png` | `1b3fa518e237` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-61.png` | `f966f211354e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-62.png` | `5c8064d7e7ea` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-63.png` | `f6cc6eec2c04` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-64.png` | `558c03485dce` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-65.png` | `d613cade3106` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-66.png` | `3edc69d16dca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-67.png` | `f883b79e525c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-68.png` | `eeeebcfb20d1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-69.png` | `4cab9aa8d996` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-70.png` | `184971bdba6b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-71.png` | `5abaf5270764` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-72.png` | `a4ec57f24c51` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-73.png` | `8892329413cc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-74.png` | `54e1b437c74f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-75.png` | `5adb10b0fb8f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-76.png` | `ce5d8af85376` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-77.png` | `92ca120e6645` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/reconstructed.tex` | `7be05a737bc9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/source_ready.json` | `9cba70684b67` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-1.txt` | `e0a4c94e6763` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-10.txt` | `f6f190e11565` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-11.txt` | `ad93e8fcf847` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-12.txt` | `44fea84eced7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-13.txt` | `6dc3a8b6e6ce` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-14.txt` | `0dd221d7fe42` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-15.txt` | `05080687a263` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-16.txt` | `47470f482106` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-17.txt` | `1c76adaec0f6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-18.txt` | `8fbeef1db877` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-19.txt` | `473c6db146cf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-2.txt` | `2ffaebc3222b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-20.txt` | `75f3002f9ec6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-21.txt` | `0a78e85a58e5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-22.txt` | `c5ee1e9f8883` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-23.txt` | `047cee02a21a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-24.txt` | `ced168acb9ec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-25.txt` | `fe2a5885221d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-26.txt` | `a096227ca7a6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-27.txt` | `ec37f80d8a27` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-28.txt` | `0b292bfd3cac` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-29.txt` | `9817fe6f8089` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-3.txt` | `f0f674fad649` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-30.txt` | `6fee76cb5a4a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-31.txt` | `812f9cec95e3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-32.txt` | `1e0469003c4f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-33.txt` | `7ed43e2c3296` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-34.txt` | `5147fd4160c1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-35.txt` | `c3e808b742a6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-36.txt` | `79015f2d7951` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-37.txt` | `0cac1a39aafc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-38.txt` | `df38257d6425` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-39.txt` | `0bc46900550b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-4.txt` | `26fbd9596e36` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-40.txt` | `fab97c611e12` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-41.txt` | `9bbd640966f6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-42.txt` | `eecf3a01541e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-43.txt` | `1de1f5e98b28` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-44.txt` | `7aa1d1ae8e83` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-45.txt` | `043bb47f672e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-46.txt` | `cb8764beaafe` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-47.txt` | `e9056da516d9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-48.txt` | `f15f3e0a1395` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-49.txt` | `afde326d5f0f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-5.txt` | `7d5c97c7d92c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-50.txt` | `45a12bd8c1f7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-51.txt` | `806164829e9b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-52.txt` | `765e5c57dc63` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-53.txt` | `9e05cd4bac67` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-54.txt` | `31b85af43259` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-55.txt` | `145e109e2b95` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-56.txt` | `79013fa18602` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-57.txt` | `66d0f2c0aa1d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-58.txt` | `2c83ecb78570` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-59.txt` | `7ec883e5272a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-6.txt` | `28e634101375` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-60.txt` | `4512e64906ed` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-61.txt` | `d2987d34c3fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-62.txt` | `28fdf1883361` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-63.txt` | `1d4ac6ce02a2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-64.txt` | `c6033665a8b3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-65.txt` | `8a44b2b80162` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-66.txt` | `b8583e033a3a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-67.txt` | `892d5da1b0d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-68.txt` | `6c881d04085c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-69.txt` | `435714b6b269` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-7.txt` | `1b9a70b0e22c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-70.txt` | `b4917e26c0be` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-71.txt` | `c433b6d389a7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-72.txt` | `42116507a396` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-73.txt` | `16be43e13a2b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-74.txt` | `a1f53e0af6d9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-75.txt` | `a8026361fb9d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-76.txt` | `578d7e769981` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-77.txt` | `7c168201fe02` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-8.txt` | `8db088f136ac` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text-page-9.txt` | `f4dc4757dbae` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/extracted/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/text.txt` | `cefcc209f1ac` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/document.pdf` | `7a888ab15668` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/original/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `8d3064e2d549` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/manifest.json` | `91d527f8f5a5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-01.png` | `5164607c0873` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-02.png` | `7f2ca5e57f40` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-03.png` | `48467c667d58` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-04.png` | `e74ced835f8d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-05.png` | `ecbc55b4e74b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-06.png` | `936ebc1f1a40` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-07.png` | `f0149c6908bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-08.png` | `ced0ce2331de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-09.png` | `3d17ee571b21` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-10.png` | `f3b3afe0cc5b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-11.png` | `1cc658f643c6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-12.png` | `aeb2541f8114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-13.png` | `558e81573479` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-14.png` | `514cddd3db59` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-15.png` | `ab6b76289179` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-16.png` | `308c7290dcd3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-17.png` | `c23d6c61ce81` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-18.png` | `23d6afb8e50a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-19.png` | `c37e7719e531` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-20.png` | `a8bbd768185c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-21.png` | `219b429b7fb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-22.png` | `f284202648c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-23.png` | `2dc67a648b31` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-24.png` | `048b8516c292` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-25.png` | `8e38a57b9a85` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-26.png` | `f18ad02a4e3f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-27.png` | `acc74f6e9807` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-28.png` | `272263eb07a2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-29.png` | `df1ac8703fda` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-30.png` | `eb9ca0cfb635` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-31.png` | `3cf40ca22df2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-32.png` | `debca3459201` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-33.png` | `aee15b1fe347` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-34.png` | `923254aaa20c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-35.png` | `1c48deb53f20` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-36.png` | `1ec36ea69760` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-37.png` | `0070a9703a57` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-38.png` | `d2a4b4466400` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-39.png` | `e2c02d228eb0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-40.png` | `a59779f6410e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-41.png` | `787c0d3abba9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-42.png` | `0b6a12ae228f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-43.png` | `19120549029c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-44.png` | `48c9bdc545f8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-45.png` | `7c4d8d1e888c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-46.png` | `b092692f2974` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-47.png` | `38b31cb00e9c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-48.png` | `dff92f18a3d5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-49.png` | `22e000d1dc90` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-50.png` | `8c725d21b21a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-51.png` | `4b38e01262a4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-52.png` | `ebae884b77c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-53.png` | `494938cb91c9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-54.png` | `7b36dadc22bf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-55.png` | `c36ce667896c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-56.png` | `f17416d246b9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-57.png` | `9164976dfeae` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-58.png` | `10d5c501d061` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-59.png` | `dfcb9fd3eb6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-60.png` | `1b3fa518e237` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-61.png` | `f966f211354e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-62.png` | `5c8064d7e7ea` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-63.png` | `f6cc6eec2c04` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-64.png` | `558c03485dce` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-65.png` | `d613cade3106` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-66.png` | `3edc69d16dca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-67.png` | `f883b79e525c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-68.png` | `eeeebcfb20d1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-69.png` | `4cab9aa8d996` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-70.png` | `184971bdba6b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-71.png` | `5abaf5270764` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-72.png` | `a4ec57f24c51` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-73.png` | `8892329413cc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-74.png` | `54e1b437c74f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-75.png` | `5adb10b0fb8f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-76.png` | `ce5d8af85376` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/artifacts/rendered/7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d/pages/page-77.png` | `92ca120e6645` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/config/gates.yaml` | `2ee0a93dee8e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/input/inbox/artigo.pdf` | `7a888ab15668` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/events/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.jsonl` | `c53b3edf94f4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/locks/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/state/snapshots/ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d.json` | `c0aced74dc5b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/baseline.pdf` | `7a888ab15668` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/ingestion-manifest.json` | `6c3a09e76b94` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/manifest.json` | `3b8b62f1742a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/coordinates.html` | `f3dfb58dd0c2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/manifest.json` | `1597152b815f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/normalized.json` | `7ceba5b337e9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-01.png` | `5164607c0873` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-02.png` | `7f2ca5e57f40` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-03.png` | `48467c667d58` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-04.png` | `e74ced835f8d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-05.png` | `ecbc55b4e74b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-06.png` | `936ebc1f1a40` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-07.png` | `f0149c6908bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-08.png` | `ced0ce2331de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-09.png` | `3d17ee571b21` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-10.png` | `f3b3afe0cc5b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-11.png` | `1cc658f643c6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-12.png` | `aeb2541f8114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-13.png` | `558e81573479` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-14.png` | `514cddd3db59` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-15.png` | `ab6b76289179` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-16.png` | `308c7290dcd3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-17.png` | `c23d6c61ce81` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-18.png` | `23d6afb8e50a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-19.png` | `c37e7719e531` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-20.png` | `a8bbd768185c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-21.png` | `219b429b7fb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-22.png` | `f284202648c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-23.png` | `2dc67a648b31` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-24.png` | `048b8516c292` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-25.png` | `8e38a57b9a85` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-26.png` | `f18ad02a4e3f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-27.png` | `acc74f6e9807` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-28.png` | `272263eb07a2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-29.png` | `df1ac8703fda` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-30.png` | `eb9ca0cfb635` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-31.png` | `3cf40ca22df2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-32.png` | `debca3459201` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-33.png` | `aee15b1fe347` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-34.png` | `923254aaa20c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-35.png` | `1c48deb53f20` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-36.png` | `1ec36ea69760` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-37.png` | `0070a9703a57` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-38.png` | `d2a4b4466400` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-39.png` | `e2c02d228eb0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-40.png` | `a59779f6410e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-41.png` | `787c0d3abba9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-42.png` | `0b6a12ae228f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-43.png` | `19120549029c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-44.png` | `48c9bdc545f8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-45.png` | `7c4d8d1e888c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-46.png` | `b092692f2974` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-47.png` | `38b31cb00e9c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-48.png` | `dff92f18a3d5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-49.png` | `22e000d1dc90` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-50.png` | `8c725d21b21a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-51.png` | `4b38e01262a4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-52.png` | `ebae884b77c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-53.png` | `494938cb91c9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-54.png` | `7b36dadc22bf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-55.png` | `c36ce667896c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-56.png` | `f17416d246b9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-57.png` | `9164976dfeae` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-58.png` | `10d5c501d061` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-59.png` | `dfcb9fd3eb6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-60.png` | `1b3fa518e237` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-61.png` | `f966f211354e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-62.png` | `5c8064d7e7ea` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-63.png` | `f6cc6eec2c04` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-64.png` | `558c03485dce` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-65.png` | `d613cade3106` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-66.png` | `3edc69d16dca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-67.png` | `f883b79e525c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-68.png` | `eeeebcfb20d1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-69.png` | `4cab9aa8d996` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-70.png` | `184971bdba6b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-71.png` | `5abaf5270764` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-72.png` | `a4ec57f24c51` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-73.png` | `8892329413cc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-74.png` | `54e1b437c74f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-75.png` | `5adb10b0fb8f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-76.png` | `ce5d8af85376` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/pages/page-77.png` | `92ca120e6645` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/reconstructed.tex` | `7be05a737bc9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/source_ready.json` | `9cba70684b67` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-1.txt` | `e0a4c94e6763` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-10.txt` | `f6f190e11565` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-11.txt` | `ad93e8fcf847` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-12.txt` | `44fea84eced7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-13.txt` | `6dc3a8b6e6ce` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-14.txt` | `0dd221d7fe42` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-15.txt` | `05080687a263` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-16.txt` | `47470f482106` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-17.txt` | `1c76adaec0f6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-18.txt` | `8fbeef1db877` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-19.txt` | `473c6db146cf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-2.txt` | `2ffaebc3222b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-20.txt` | `75f3002f9ec6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-21.txt` | `0a78e85a58e5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-22.txt` | `c5ee1e9f8883` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-23.txt` | `047cee02a21a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-24.txt` | `ced168acb9ec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-25.txt` | `fe2a5885221d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-26.txt` | `a096227ca7a6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-27.txt` | `ec37f80d8a27` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-28.txt` | `0b292bfd3cac` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-29.txt` | `9817fe6f8089` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-3.txt` | `f0f674fad649` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-30.txt` | `6fee76cb5a4a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-31.txt` | `812f9cec95e3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-32.txt` | `1e0469003c4f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-33.txt` | `7ed43e2c3296` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-34.txt` | `5147fd4160c1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-35.txt` | `c3e808b742a6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-36.txt` | `79015f2d7951` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-37.txt` | `0cac1a39aafc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-38.txt` | `df38257d6425` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-39.txt` | `0bc46900550b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-4.txt` | `26fbd9596e36` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-40.txt` | `fab97c611e12` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-41.txt` | `9bbd640966f6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-42.txt` | `eecf3a01541e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-43.txt` | `1de1f5e98b28` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-44.txt` | `7aa1d1ae8e83` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-45.txt` | `043bb47f672e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-46.txt` | `cb8764beaafe` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-47.txt` | `e9056da516d9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-48.txt` | `f15f3e0a1395` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-49.txt` | `afde326d5f0f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-5.txt` | `7d5c97c7d92c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-50.txt` | `45a12bd8c1f7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-51.txt` | `806164829e9b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-52.txt` | `765e5c57dc63` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-53.txt` | `9e05cd4bac67` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-54.txt` | `31b85af43259` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-55.txt` | `145e109e2b95` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-56.txt` | `79013fa18602` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-57.txt` | `66d0f2c0aa1d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-58.txt` | `2c83ecb78570` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-59.txt` | `7ec883e5272a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-6.txt` | `28e634101375` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-60.txt` | `4512e64906ed` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-61.txt` | `d2987d34c3fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-62.txt` | `28fdf1883361` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-63.txt` | `1d4ac6ce02a2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-64.txt` | `c6033665a8b3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-65.txt` | `8a44b2b80162` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-66.txt` | `b8583e033a3a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-67.txt` | `892d5da1b0d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-68.txt` | `6c881d04085c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-69.txt` | `435714b6b269` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-7.txt` | `1b9a70b0e22c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-70.txt` | `b4917e26c0be` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-71.txt` | `c433b6d389a7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-72.txt` | `42116507a396` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-73.txt` | `16be43e13a2b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-74.txt` | `a1f53e0af6d9` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-75.txt` | `a8026361fb9d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-76.txt` | `578d7e769981` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-77.txt` | `7c168201fe02` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-8.txt` | `8db088f136ac` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text-page-9.txt` | `f4dc4757dbae` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211/versions/champion/v0000/source/text.txt` | `cefcc209f1ac` | `-` |

### 2026-11-17T20:13:28Z — Continuação local do ciclo M8–M10 integrada e validada offline

- Session ID: `session-1920f8a21d2f38af12f4`
- Fingerprint final: `3c2b471ef66dcc6bc399c5a9e1a0e7a1a6a32970c111e8c861194b9a2feec4b4`
- Git final: `0cfb03218b80`; status relevante: 9 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Mudanças**

- A CLI copia PDF e ZIP opcional com identidade verificada e compõe avaliação routed, diagnóstico, decisão, finalizador e auditoria após gates aprovados.

**Decisões**

- A execução exige autorização explícita por tentativa e prazo UTC no ledger, com verificações de parada antes das fronteiras de inferência.

**Validações**

- Nove testes da CLI passaram; o conjunto anterior de 24 testes M13.1 e CLI passou; dois testes da continuação e parada passaram após as últimas mudanças; bin/check.sh e git diff --check passaram.

**Riscos/limites**

- A fixture testa a continuação a partir de GATES_PASSED. Ainda falta integrar evidência matemática independente e comprovar o ciclo inteiro pela CLI com IA local.

**Próximos passos**

- Integrar verificação matemática independente do caso sintético e validar a execução completa pela CLI.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `25491ce6adc2` | `055f642a0324` |
| modified | `control/test_local_loopback_full_cycle.py` | `dc97d8e663a9` | `e29bfc5f6ace` |
| modified | `control/test_m131_routed_evaluation.py` | `ff69b3ee0b23` | `eb3bc913a5b7` |
| modified | `docs/decisions.md` | `c1a4aa374e65` | `0ceb6eb64b80` |
| modified | `scripts/local_loopback_full_cycle.py` | `9b577fb2e1d5` | `e284d4e0ef7e` |

### 2026-11-17T20:23:21Z — Artigo sintético e verificação matemática independente para o ciclo local

- Session ID: `session-0b27ed792dd9021d26a8`
- Fingerprint final: `54967979c54b80e80f0afdfccc26963708ef3db1026b2a45ce884d5cc61e8f65`
- Git final: `0cfb03218b80`; status relevante: 13 item(ns)
- Delta factual: 2 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Criados fonte, PDF e ZIP de uma página, verificador restrito à afirmação aritmética e ligação explícita à CLI antes dos gates.

**Decisões**

- A evidência exige correspondência integral das fontes fixas, pedido W22, claim canônico e recálculo da igualdade. O escopo é somente a fixture.

**Validações**

- A suíte M13, M13.1 e CLI passou com 52 testes, incluindo rejeição de prova alterada. Dez testes atuais da CLI, bin/check.sh e git diff --check passaram.

**Riscos/limites**

- O percurso completo da CLI com modelo local ainda não foi executado. PDF e ZIP são ignorados pelo Git e permanecem locais.

**Próximos passos**

- Validar a compatibilidade do modelo e executar o ciclo completo em tentativa nova com os limites e a autorização correspondentes.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/fixtures/artigo-sintetico.tex` | `-` | `7e34784969c0` |
| added | `scripts/synthetic_article.py` | `-` | `1c8162e16a71` |
| modified | `PLANS.md` | `055f642a0324` | `38bf93ef65f3` |
| modified | `control/m13_fixture.py` | `d0bf339d2921` | `b4b79f440e59` |
| modified | `control/test_local_loopback_full_cycle.py` | `e29bfc5f6ace` | `f4441d2d0d30` |
| modified | `control/test_m13_system_delivery.py` | `4da13c01f8dd` | `bc742e161350` |
| modified | `docs/decisions.md` | `0ceb6eb64b80` | `12730e4a39a5` |
| modified | `scripts/local_loopback_full_cycle.py` | `e284d4e0ef7e` | `0ec7e0d190f7` |

### 2026-11-17T21:53:09Z — Teste local W11, janela de 16.384 tokens e primeira execução sintética dos workers

- Session ID: `session-184ee0e4172a4709cb0f`
- Fingerprint final: `3ab6921243c8dcce88876d1ad39d907865c2286f9eeeb4aa0bfc0613eb94e625`
- Git final: `0cfb03218b80`; status relevante: 16 item(ns)
- Delta factual: 85 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Adicionado perfil auditado do Ollama 0.40.2. A CLI fixa o contexto de worker no LaTeX, rubrica e afirmação, usa o base_hash do bootstrap, valida o contexto de cada requisição e limita o ciclo a doze chamadas sequenciais.
- Criados aliases locais loop-primer-producer:16k e loop-primer-juror:16k e confirmado num_ctx=16384 para ambos.

**Decisões**

- A revisão sintética conhecida pode omitir apenas a quebra de linha final. A checagem atualizada aceitou as cinco propostas reais em modo somente leitura. A regressão offline do ciclo completo, com a mesma variante, alcançou CYCLE_COMPLETE auditado.

**Validações**

- Smoke oficial W11 concluiu uma chamada reconciliada. A tentativa 8bf6db79 concluiu cinco chamadas dos workers com recibos reconciliados e parou antes do merge por quebra de linha final ausente em W11.

**Riscos/limites**

- A avaliação e a auditoria com chamadas reais continuam pendentes. A tentativa encerrada foi preservada.

**Próximos passos**

- A nova raiz attempt-b4fce040-6051-4390-bcbd-896cf78e7d25 aguarda autorização para um novo ciclo de até doze chamadas.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `164af122f0a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `26c4895a9558` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `-` | `dc93a24029f2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `-` | `461def203733` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `-` | `2ee0a93dee8e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `-` | `ea31c2793102` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `-` | `8c36e3ea25e5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `-` | `c678a7e34e9e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `-` | `66f5d6d2a6ab` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `-` | `854934a64ae0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `-` | `3c48da76c4a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `-` | `0588bfa650a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `-` | `cf8dce421cb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `-` | `9b8c02d0dfa5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `-` | `4d3d7071c99f` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `-` | `4d355a126e38` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `-` | `162ed11152ba` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `-` | `49379aa93856` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `-` | `efff22dd1810` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `-` | `f9228cea7abf` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `-` | `850af2b8d765` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `-` | `87166f6e2a6a` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `-` | `e64d84746070` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `-` | `6d1a822daad4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `-` | `ec5a1ebcd7ca` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `-` | `d4ac4aa981de` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `-` | `be7af3ac8ff1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `-` | `972929226bb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `-` | `902377791bc4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `-` | `50a2c40ab3ad` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `-` | `a96174c2d8fe` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `-` | `235dd80de607` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `-` | `61190b3c62b5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `-` | `285c0e47f450` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `-` | `636d3ce4d7a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `-` | `9a58a0e027f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `-` | `6a2d9ccb1f2c` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `-` | `cd70b4553114` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `-` | `033e24d66a53` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `-` | `379ed1074542` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `-` | `ede3c466919b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `-` | `dd19b7227a10` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `-` | `deee358a793d` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `-` | `c71be17e4ef0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `-` | `04326435eee4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `-` | `6eec116240c5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `-` | `4c36824267da` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `-` | `6a0701a384f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `-` | `a49f1362bbf6` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `-` | `e7ed4dd8ef86` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `-` | `8f5f4388e9ef` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `-` | `e4d1ac474059` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `-` | `9ec2d4eedc73` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `-` | `9e12eaa7a653` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `-` | `b4b31330300e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `-` | `4a2decdb7ff3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `-` | `57a0b96e15b7` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `-` | `95c70e79a10b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `-` | `4c6526c99553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `-` | `7e34784969c0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `-` | `c6a2db8a48bc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `-` | `cb946f2c6569` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `7827618cf902` | `ad4b7c9f4a8d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `8bb82cc39ff6` | `47dd5f103e2e` |
| modified | `PLANS.md` | `38bf93ef65f3` | `85b92caa2c73` |
| modified | `control/test_local_loopback_full_cycle.py` | `f4441d2d0d30` | `8156623da0e5` |
| modified | `control/test_m6_official_smoke.py` | `ab18520d5e8f` | `d41c33840b9b` |
| modified | `docs/decisions.md` | `12730e4a39a5` | `0e8e88630b3a` |
| modified | `scripts/local_loopback_full_cycle.py` | `0ec7e0d190f7` | `fb47d2467a34` |
| modified | `scripts/synthetic_article.py` | `1c8162e16a71` | `c7104c2f1dad` |

### 2026-11-17T22:05:21Z — Execução autorizada do ciclo sintético local chegou a GATES_PASSED; o primeiro veredito M8 falhou com schema_invalid no limite de saída do adaptador.

- Session ID: `session-cfddc77cf2bfc00749ca`
- Fingerprint final: `f28d6c7143e3e81c65677dbf723edba87cddd0a207cf9836f69d11c2cddebb14`
- Git final: `0cfb03218b80`; status relevante: 16 item(ns)
- Delta factual: 0 adicionados, 4 modificados, 0 removidos

**Mudanças**

- A CLI agora passa max_output_tokens do target juror aos adaptadores routed M8.
- A regressão do ciclo sintético confirma a herança do teto de 2.048 tokens pelo pedido de avaliação.
- PLANS.md e ADR-039 registram a execução real e a causa observada.

**Decisões**

- Manter o contexto de 16.384 tokens e usar o limite de saída configurado no target; o recibo mostra 1.554 tokens de entrada e 1.000 de saída, portanto o bloqueio foi por teto de saída, não por janela de contexto.
- Preservar a tentativa bloqueada e exigir raiz e autorização novas para qualquer inferência adicional.

**Validações**

- A tentativa registrou seis recibos reconciliados: cinco respostas stop dos workers e uma resposta schema_invalid do jurado; total de 17.087 tokens de entrada e 1.799 de saída.
- A revisão M7 chegou a GATES_PASSED antes do bloqueio do júri.
- O teste offline test_synthetic_cycle_reaches_audited_completion_with_bounded_context passou.
- git diff --check passou.

**Riscos/limites**

- Esta tentativa não completou M8–M10, não aplicou disposição e não produziu auditoria final.
- O modelo de contexto 1M não foi necessário; o problema observado foi o teto de 1.000 tokens do adaptador M8.

**Próximos passos**

- Solicitar autorização para uma tentativa nova, com até 12 chamadas locais sequenciais, prazo de uma hora, custo externo zero, sem retries nem fallback remoto ou pago; usar a raiz nova e os targets com teto de 2.048 tokens.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `85b92caa2c73` | `b8cdee1d64dc` |
| modified | `control/test_local_loopback_full_cycle.py` | `8156623da0e5` | `78cc68aa5c35` |
| modified | `docs/decisions.md` | `0e8e88630b3a` | `5beb4f0d5f5e` |
| modified | `scripts/local_loopback_full_cycle.py` | `fb47d2467a34` | `66413b9b4d3a` |

### 2026-11-17T22:06:38Z — Diagnóstico do plano do MVP alinhado ao resultado da tentativa local e à correção do teto de saída M8.

- Session ID: `session-fabfaae3237a4e288c29`
- Fingerprint final: `e3faa70608a61f9a413b4a73e7499d6cff8389b0860c2b03885682c8870fadd8`
- Git final: `0cfb03218b80`; status relevante: 16 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- PLANS.md agora registra a correção de 2.048 tokens como concluída e remove a descrição desatualizada do limite de 1.024 tokens do runner.

**Decisões**

- Separar a correção de código já validada da execução live que ainda depende de autorização nova.

**Validações**

- A regressão offline do ciclo sintético e a validação final do código passaram; git diff --check passou após a correção documental.

**Riscos/limites**

- A primeira tentativa permanece bloqueada em M8 e não tem disposição nem auditoria final.

**Próximos passos**

- Solicitar autorização específica para uma tentativa nova com os limites locais já descritos no plano.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `b8cdee1d64dc` | `83c0ce9681dd` |

### 2026-11-17T22:29:33Z — A segunda tentativa autorizada chegou a GATES_PASSED e o primeiro veredito M8 falhou em schema_invalid após consumir 2.048 tokens; o modelo local 0db039dbedea foi identificado e preparado como alias do júri.

- Session ID: `session-f945c30e8309d4daf50f`
- Fingerprint final: `5eafefcea86dd425c64e424f320bafbd96e7ec85a49cd6ee662fad8000de5266`
- Git final: `0cfb03218b80`; status relevante: 16 item(ns)
- Delta factual: 0 adicionados, 4 modificados, 0 removidos

**Mudanças**

- O target do júri passa a admitir 4.096 tokens de saída; o produtor permanece em 2.048.
- O limite de duração do plano local foi reduzido para 3.600 segundos, alinhado ao prazo autorizado de uma hora.
- Criado localmente loop-primer-juror-spark:16k a partir de materion/spark-x2.5-heretic:4b-q6_K com num_ctx=16384; nenhum prompt foi enviado nesse processo.
- PLANS.md e ADR-039 registram os dois bloqueios M8 e os parâmetros propostos para uma nova tentativa.

**Decisões**

- Usar o alias Spark como júri na próxima tentativa, com janela operacional de 16.384 tokens e limite de saída de 4.096; a janela nativa de 1.048.576 não é necessária para o contexto de 1.555 tokens observado.
- Preservar as duas raízes bloqueadas e solicitar autorização específica antes de abrir outra tentativa com inferência.

**Validações**

- A tentativa attempt-e1993f6b-0b9f-4ff2-a776-5bdfe7949778 registrou seis recibos reconciliados: cinco workers stop e um veredito schema_invalid no teto de 2.048; total de 17.146 tokens de entrada e 2.851 de saída.
- O estado canônico chegou a GATES_PASSED antes do bloqueio M8.
- Dois testes offline direcionados passaram, incluindo a conclusão simulada do ciclo e a verificação dos limites de plano e target.
- Ollama /api/show confirmou Spark X2.5 com contexto declarado de 1.048.576 e alias num_ctx=16384; /api/ps confirmou que nenhum modelo ficou carregado após a inspeção.
- git diff --check passou.

**Riscos/limites**

- O ciclo permanece incompleto: não há veredito M8 válido, disposição, auditoria final ou confirmação do limite de saída de 4.096 com inferência real.
- O receipt marca schema_invalid no teto exato, mas a resposta bruta não é persistida; truncamento não foi confirmado.
- A nova configuração usa um modelo de 4,1B e poderá levar mais tempo e memória que o jurado anterior.

**Próximos passos**

- Solicitar autorização para uma tentativa nova com até 12 chamadas locais sequenciais, prazo UTC de uma hora, custo externo zero, zero retries, zero fallback remoto/pago, produtor loop-primer-producer:16k e júri loop-primer-juror-spark:16k, ambos com contexto operacional 16.384; teto de saída do júri 4.096.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `83c0ce9681dd` | `226d0fde4fb5` |
| modified | `control/test_local_loopback_full_cycle.py` | `78cc68aa5c35` | `c50f80272e44` |
| modified | `docs/decisions.md` | `5beb4f0d5f5e` | `f65d92688d6f` |
| modified | `scripts/local_loopback_full_cycle.py` | `66413b9b4d3a` | `8625689a81bc` |

### 2026-11-18T01:07:57Z — Correção autorizada do ciclo local: cinco saídas M8 schema_invalid foram seguidas por uma chamada nativa Ollama que expirou após 600 segundos; a reserva ficou UNCERTAIN e a tentativa foi mantida congelada.

- Session ID: `session-20261118-af7d-timeout-recovery`
- Fingerprint final: `43b0cffc1d30979e97380ea356e6ce1fa9f09f89b7362520ed96e1e9733ed76c`
- Git final: `0cfb03218b80`; status relevante: 25 item(ns)
- Delta factual: 0 adicionados, 16 modificados, 0 removidos

**Mudanças**

- PLANS.md registra o resultado da v6, o estado GATES_PASSED e o próximo passo seguro.
- ADR-040 documenta o timeout sem receipt e reafirma que UNCERTAIN não permite nova chamada na mesma tentativa.

**Decisões**

- Não repetir nem retomar a tentativa sem evidência verificável de não consumo; eventual execução futura usa identidade e raiz novas após resolver o timeout.

**Validações**

- Suíte focada M12, M12.5, M13.1 e ciclo local: 104 testes, 1 skip, aprovados; git diff --check após as atualizações documentais passou.

**Riscos/limites**

- A tentativa não tem veredito M8, disposição ou auditoria final; a reserva mais recente permanece UNCERTAIN sem receipt.

**Próximos passos**

- Preservar a evidência. Só retomar progresso se surgir prova verificável de não consumo ou após autorização explícita para nova execução com nova raiz e identidade.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `8a8194b61366` | `164d426e9c12` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `5fbcd2e368de` | `957effbcf6da` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `e02d46402e3d` | `e675ab05dcc8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `332948b6f203` | `1d59879bdc18` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `ff382175ad86` | `ac76c249a7c2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `47dd5f103e2e` | `dc1ac68256b7` |
| modified | `AGENTS.md` | `bcce634f6952` | `b76b5777c5e2` |
| modified | `PLANS.md` | `226d0fde4fb5` | `dbaab8d23a10` |
| modified | `config/schemas/budget-event.schema.json` | `50a2c40ab3ad` | `64cbfaa9b29d` |
| modified | `control/test_local_loopback_full_cycle.py` | `c50f80272e44` | `576789e5bbea` |
| modified | `control/test_m1251_dual_execution.py` | `f9bcf67e74d2` | `d6115fd9ff41` |
| modified | `control/test_m125_inference_routing.py` | `6b881bb1c0f6` | `2de7b9ce224b` |
| modified | `control/test_m12_budget_observability.py` | `e58cc66f415a` | `28892bf937b3` |
| modified | `control/test_m131_routed_evaluation.py` | `eb3bc913a5b7` | `cf2e5633dca9` |
| modified | `docs/decisions.md` | `f65d92688d6f` | `812c8e12ab83` |
| modified | `scripts/local_loopback_full_cycle.py` | `8625689a81bc` | `241b9bae4cb7` |

### 2026-11-18T01:11:23Z — Após confirmar cinco chamadas M8 entre 553–590 segundos e um timeout UNCERTAIN aos 600 segundos, aumentei o timeout de targets de júri em planos novos para 900 segundos; a tentativa congelada não foi alterada nem repetida.

- Session ID: `session-20261118-jury-timeout-headroom`
- Fingerprint final: `0490cc6590068f038d1b7fcbd3db62de59b733e379aa7792284baa3ed03c0b6f`
- Git final: `0cfb03218b80`; status relevante: 25 item(ns)
- Delta factual: 0 adicionados, 3 modificados, 0 removidos

**Mudanças**

- O builder de target agora aplica 900 segundos aos júris e mantém 600 segundos aos produtores.
- PLANS.md e ADR-040 registram a base observada e que a mudança só vale para novas tentativas.

**Decisões**

- Preservar a reserva UNCERTAIN da tentativa atual; futuras tentativas exigem identidade, raiz e autorização próprias.

**Validações**

- py_compile de scripts/local_loopback_full_cycle.py passou; git diff --check passou. A suíte focada anterior segue em 104 testes aprovados com 1 skip.

**Riscos/limites**

- Tentativa atual segue em GATES_PASSED sem receipt M8 válido, disposição ou auditoria; nenhuma chamada pode ser refeita com a reserva ambígua.

**Próximos passos**

- Preservar a evidência e só iniciar nova tentativa após autorização explícita; o novo plano de júri já terá timeout de 900 segundos.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `dbaab8d23a10` | `4f49d9b5fe8a` |
| modified | `docs/decisions.md` | `812c8e12ab83` | `86c3ced2cdff` |
| modified | `scripts/local_loopback_full_cycle.py` | `241b9bae4cb7` | `0396b7185965` |

### 2026-11-18T01:33:28Z — Qwen2.5 1.5B Instruct instalado no Ollama e vinculado ao júri e à meta-revisão da próxima tentativa sintética.

- Session ID: `session-a73eeaf3ea5f9565cdcd`
- Fingerprint final: `34f72e8a7afcad7549c05ccb5cafbfe56b27a89f360a3cabcc73b792750f6463`
- Git final: `0cfb03218b80`; status relevante: 25 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- Aliases loop-primer-juror-qwen25:16k e loop-primer-juror-qwen25:32k compartilham o peso Q4_K_M do manifesto público 65ec06548149.

**Decisões**

- Trocar o Spark pelo Qwen no plano isolado attempt-a4a07eb4-c74f-4b19-b7d8-94a3e14df238. As janelas de 16.384 e 32.768 preservam o roteamento por tamanho. O produtor e os hashes do artigo foram preservados.

**Validações**

- Ollama confirmou 1.543.714.304 parâmetros, context_length=32768, num_ctx de cada alias e capacidades completion/tools. Preflight local aprovou as quatro rotas; git diff --check passou.

**Riscos/limites**

- A tentativa está preparada. A qualidade dos pareceres JSON e a conclusão de M8–M10 ainda não foram verificadas com o novo modelo.

**Próximos passos**

- Quando solicitada a execução nova, usar o plano preparado e o modo --synthetic-article, com autorização e prazo UTC vinculados à tentativa.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `4f49d9b5fe8a` | `7a6edf7e395e` |
| modified | `docs/decisions.md` | `86c3ced2cdff` | `0a576fc855bf` |

### 2026-11-18T01:42:52Z — Primeira run real com o Qwen chegou aos seis pareceres válidos e parou na meta-revisão por schema_invalid.

- Session ID: `session-c2e7be4b160e5e30233e`
- Fingerprint final: `dc3f832286ede4719b16f601c5137608d17a286172d204af4f9384931f7a873f`
- Git final: `0cfb03218b80`; status relevante: 25 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Mudanças**

- Prompt próprio para a meta-revisão com booleans, nulidade, veto e referências aos resumos. O log registra uma categoria fixa para rejeições sem persistir a resposta inválida.

**Decisões**

- Manter os doze recibos reconciliados da tentativa a4a07eb4 e preparar o plano isolado attempt-1a666fd5-443d-4d9c-9ddc-898e40f25c7b para validar a correção.

**Validações**

- Dois testes antes da run passaram. Run real: cinco propostas válidas, 13 gates aprovados, seis pareceres válidos, meta em schema_invalid com 536 tokens de entrada e 87 de saída. Doze chamadas reconciliadas e nenhuma UNCERTAIN. Após mudanças, passaram 18 testes focados, diff check e preflight do plano novo.

**Riscos/limites**

- A resposta bruta rejeitada não foi persistida. A regra específica não pode ser identificada pelo recibo existente. Sem meta-veredito, decisão aplicada nem auditoria real.

**Próximos passos**

- Validar o prompt específico da meta-revisão no plano preparado, após autorização para a nova execução local.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `e675ab05dcc8` | `8a81c00d7052` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `dc1ac68256b7` | `6fc46d26d11a` |
| modified | `PLANS.md` | `7a6edf7e395e` | `75167f2e0e87` |
| modified | `control/test_m131_routed_evaluation.py` | `cf2e5633dca9` | `b1096c815423` |
| modified | `docs/decisions.md` | `0a576fc855bf` | `0d4a612f9deb` |

### 2026-11-18T02:02:29Z — Preparação do PR do MVP local com evidência da execução real do júri Qwen.

- Session ID: `session-8fc7ec68b3fd37d10ace`
- Fingerprint final: `d97ed743ef8283ebcf0dac917d206278bdd30e34a078633901512a06a5d4128f`
- Git final: `0cfb03218b80`; status relevante: 26 item(ns)
- Delta factual: 1 adicionados, 2 modificados, 0 removidos

**Mudanças**

- docs/local-qwen-mvp-run.md registra os 13 gates, seis pareceres válidos, a falha da meta-revisão e os hashes dos artefatos locais.
- O teste de rejeição de saídas inválidas verifica o motivo de validação e cobre JSON malformado.

**Validações**

- Compile dos 17 Python alterados, meta-validação do schema de orçamento e diff check passaram.
- Descoberta completa em CPython 3.14: 579 entradas, 574 aprovadas, 3 bloqueadas pelo sandbox em sockets e 2 puladas. As três de M14 e os três testes de backend loopback passaram em repetição isolada com sockets locais habilitados.

**Riscos/limites**

- A execução real não atingiu CYCLE_COMPLETE. A correção do prompt da meta-revisão foi verificada offline e ainda precisa de inferência real.

**Próximos passos**

- Revisar o PR e validar a meta-revisão com o plano de execução preparado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/local-qwen-mvp-run.md` | `-` | `6a3fcc22ff06` |
| modified | `PLANS.md` | `75167f2e0e87` | `767e53204d16` |
| modified | `control/test_m125_inference_routing.py` | `2de7b9ce224b` | `28eeb8369f64` |

### 2026-11-18T02:29:01Z — Demonstração real do MVP chegou a CYCLE_COMPLETE com REJECT e auditoria M13 aprovada.

- Session ID: `session-f7719085e359fc5f588a`
- Fingerprint final: `5ba6c275a5924c7b4212e1b95c377789b9b35c03e5d76bf2aa7ce1520eb76025`
- Git final: `0cfb03218b80`; status relevante: 28 item(ns)
- Delta factual: 1 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Meta-revisão v8 gera três campos simples e recompõe o meta-parecer canônico. O júri v9 reforça o uso de IDs neutros e avaliação da prova.
- Auditoria separada verificou o registro de pedido de parecer extra da tentativa anterior. docs/demo-mvp-local.md liga a execução real ao artigo, à decisão e ao comando de auditoria.

**Decisões**

- Preservar o critério de inversão e a política de disposição. A tentativa d45eb426 rejeitou o candidato porque o critério matemático do júri ficou falso, apesar dos gates aprovados.

**Validações**

- 13 gates aprovados, seis pareceres e meta-revisão válidos, 12 chamadas contabilizadas e nenhum UNCERTAIN; 28.360 tokens, custo externo zero, 152 segundos. Auditoria independente igual ao resultado salvo. Testes focados de composição, rejeição de adulteração, entrega e recuperação passaram.

**Riscos/limites**

- A demonstração usa um artigo sintético e o mesmo Qwen 1.5B nos papéis de júri; novas inferências podem chegar a outra decisão.

**Próximos passos**

- Usar docs/demo-mvp-local.md para apresentar a run e reproduzir a auditoria.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/demo-mvp-local.md` | `-` | `f090e5797922` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `957effbcf6da` | `d69fce9d4124` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `8a81c00d7052` | `793058c9cc7f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `6fc46d26d11a` | `e04c23b91d86` |
| modified | `PLANS.md` | `767e53204d16` | `26ea12f07a8c` |
| modified | `control/test_m131_routed_evaluation.py` | `b1096c815423` | `01f034c4e4b3` |
| modified | `control/test_m13_system_delivery.py` | `bc742e161350` | `c6804e9bd2ce` |
| modified | `docs/decisions.md` | `0d4a612f9deb` | `101461c3964d` |
| modified | `docs/local-qwen-mvp-run.md` | `6a3fcc22ff06` | `71ca8bc7bbc0` |
| modified | `scripts/m13_system_check.py` | `5522dba9bbd4` | `59c49a738334` |

### 2026-11-18T02:47:28Z — Publicação do resultado do primeiro ciclo real do MVP com auditoria aprovada.

- Session ID: `session-bb53f1d81db9005ba681`
- Fingerprint final: `83276f9fa2cb8ba5361ddb535075f707e8f72445bfe069de583b83fa79d1bc1f`
- Git final: `0cfb03218b80`; status relevante: 43 item(ns)
- Delta factual: 14 adicionados, 3 modificados, 0 removidos

**Mudanças**

- O README destaca CYCLE_COMPLETE, 12 chamadas locais reais, 13 gates, REJECT e auditoria M13. Roteiro e evidências públicas incluem o artigo, a edição, a avaliação e a decisão.
- docs/evidence/local-qwen-mvp contém o pacote documental de 295 entradas de quatro tentativas, com checksums e um resumo por tentativa. Arquivos vinculados a caminhos locais são identificados por hash.

**Validações**

- 60 testes das suítes do ciclo local, M13 e M13.1 passaram. Compilação de seis arquivos Python, diff check, links do README, integridade do ZIP e paridade do audit.json passaram.

**Riscos/limites**

- O pacote público documenta a execução. O replay completo da auditoria de entrega depende da raiz original por causa dos caminhos vinculados aos recibos M6.

**Próximos passos**

- Usar o README, o roteiro e o pacote para demonstrar o ciclo e verificar as evidências.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/evidence/local-qwen-mvp/README.md` | `-` | `6c578865856e` |
| added | `docs/evidence/local-qwen-mvp/SHA256SUMS` | `-` | `b68d21907919` |
| added | `docs/evidence/local-qwen-mvp/artigo-original.pdf` | `-` | `4d07d27bcd2e` |
| added | `docs/evidence/local-qwen-mvp/audit.json` | `-` | `c14bd86671ef` |
| added | `docs/evidence/local-qwen-mvp/decision.json` | `-` | `7ad43e9b2d17` |
| added | `docs/evidence/local-qwen-mvp/evaluation.json` | `-` | `fe2587795770` |
| added | `docs/evidence/local-qwen-mvp/finalization-receipt.json` | `-` | `08f5b6b377b3` |
| added | `docs/evidence/local-qwen-mvp/gate-summary.json` | `-` | `797009dff0bf` |
| added | `docs/evidence/local-qwen-mvp/original.tex` | `-` | `7e34784969c0` |
| added | `docs/evidence/local-qwen-mvp/outcome.json` | `-` | `cee4c077232a` |
| added | `docs/evidence/local-qwen-mvp/registros-qwen.zip` | `-` | `59b9ce5925ec` |
| added | `docs/evidence/local-qwen-mvp/rejection-reference.json` | `-` | `2d28bd009ecd` |
| added | `docs/evidence/local-qwen-mvp/revisado.tex` | `-` | `b5e31fa3b0ac` |
| added | `docs/evidence/local-qwen-mvp/timeline.json` | `-` | `64d00b2623ba` |
| modified | `.gitignore` | `91b4eb29e647` | `b509a1fe78d1` |
| modified | `README.md` | `5da1d304c819` | `2a7bb68aa2cf` |
| modified | `docs/demo-mvp-local.md` | `f090e5797922` | `42cc7be72caf` |

### 2026-11-18T03:40:20Z — Auditoria de segurança e privacidade do LOOP-PRIMER

- Session ID: `session-e356abbcda663aaa59c6`
- Fingerprint final: `ae4e6ac143f888ab2d7a55e38f71c6b34b8c8a88b229871649298b53f222a47e`
- Git final: `87a358b93f32`; status relevante: 16 item(ns)
- Delta factual: 0 adicionados, 16 modificados, 85 removidos

**Mudanças**

- Generalizado o contato e os caminhos pessoais na documentação. Credenciais e estado local passaram a ter exclusões mais abrangentes no Git.
- Endurecidas as fronteiras HTTP da Central e de inferência. Verificadores M7 passaram a limitar subprocessos e a omitir sua saída dos relatórios.

**Decisões**

- Aplicar o ADR-046 e usar relatos privados de vulnerabilidade do GitHub. Preservar a atribuição da licença e os registros duráveis existentes.

**Validações**

- Regressão de 588 testes com um skip e contraprova de 74 testes focados nos ajustes posteriores. bin/check.sh, verificações de sintaxe e git diff --check concluídos.
- Varredura por padrões de credenciais no Git e no ZIP versionado sem detecções. Nenhuma versão fixada no lock acionou alerta na consulta ao GitHub Advisory Database.

**Riscos/limites**

- Dados pessoais de commits anteriores continuam acessíveis no histórico Git.

**Próximos passos**

- Revisão das correções no pull request de segurança.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.github/workflows/scorecard.yml` | `31bdc0f6044d` | `42af1f520052` |
| modified | `.gitignore` | `b509a1fe78d1` | `6e345bb6636e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center.py` | `7ebedf881948` | `0b59d010d2b4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `2f1cbe646934` | `368c8cdd6d1c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `793058c9cc7f` | `ea251085a2e3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `1d59879bdc18` | `23cf6b534c26` |
| modified | `PLANS.md` | `26ea12f07a8c` | `a91c647570a1` |
| modified | `README.md` | `2a7bb68aa2cf` | `60ee98549a0a` |
| modified | `SECURITY.md` | `1adf19468e39` | `59f7a15c5cd8` |
| modified | `control/test_m125_inference_routing.py` | `28eeb8369f64` | `c197715c8dae` |
| modified | `control/test_m14_control_center.py` | `75dc180b8961` | `66c2f1b24139` |
| modified | `control/test_m7_synthesis_gates.py` | `8e3955770c4b` | `3a18bde4b801` |
| modified | `docs/compatibility.md` | `274cedb969d4` | `d1f60b0beb8e` |
| modified | `docs/control-center.md` | `2eb9ab85bd98` | `85693c62cb44` |
| modified | `docs/decisions.md` | `101461c3964d` | `aa6107701cf9` |
| modified | `docs/m1251-phase-a-audit.md` | `81596d449460` | `62472b1e646e` |
| deleted | `input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `164af122f0a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `26c4895a9558` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `dc93a24029f2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `461def203733` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `2ee0a93dee8e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `ea31c2793102` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `8c36e3ea25e5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `c678a7e34e9e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `66f5d6d2a6ab` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `854934a64ae0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `3c48da76c4a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `0588bfa650a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `cf8dce421cb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `9b8c02d0dfa5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `4d3d7071c99f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `4d355a126e38` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `162ed11152ba` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `49379aa93856` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `efff22dd1810` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `f9228cea7abf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `850af2b8d765` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `87166f6e2a6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `e64d84746070` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `6d1a822daad4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `ec5a1ebcd7ca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `d4ac4aa981de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `be7af3ac8ff1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `972929226bb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `902377791bc4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `50a2c40ab3ad` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `a96174c2d8fe` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `235dd80de607` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `61190b3c62b5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `285c0e47f450` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `636d3ce4d7a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `9a58a0e027f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `6a2d9ccb1f2c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `cd70b4553114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `033e24d66a53` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `379ed1074542` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `ede3c466919b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `dd19b7227a10` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `deee358a793d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `c71be17e4ef0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `04326435eee4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `6eec116240c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `4c36824267da` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `6a0701a384f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `a49f1362bbf6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `e7ed4dd8ef86` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `8f5f4388e9ef` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `e4d1ac474059` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `9ec2d4eedc73` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `9e12eaa7a653` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `b4b31330300e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `4a2decdb7ff3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `57a0b96e15b7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `95c70e79a10b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `4c6526c99553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `7e34784969c0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `c6a2db8a48bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `cb946f2c6569` | `-` |

### 2026-12-08T02:53:46Z — Núcleo AMKL validado offline na branch feature/amkl

- Session ID: `session-f60f13039a42e8d8e857`
- Fingerprint final: `10da1da01f17027b285100abba4ed0d6abdaa0d68469faa787896536392ea3d3`
- Git final: `888ee911bf28`; status relevante: 1 item(ns)
- Delta factual: 96 adicionados, 4 modificados, 0 removidos

**Mudanças**

- Verificação Lean isolada, biblioteca transacional, recuperação, vínculo de recibos M6, planejamento por impacto e métricas.

**Decisões**

- Manter a integração operacional suspensa no contrato entre reservas M12 e recibos de inferência M13.

**Validações**

- Regressão: 594 aprovados, 1 skip histórico M6, 0 falhas. Integração Lean: 11 aprovados. Fixture REJECT preservou champion, eventos e auditoria M13.

**Riscos/limites**

- Despacho, orçamento compartilhado e coleta de ablação real pendentes.

**Próximos passos**

- Acordar o contrato de orçamento e auditoria para trabalho local antes da conexão com o ciclo operacional.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean` | `-` | `75bed0f2a004` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/__init__.py` | `-` | `4cd8f97145fd` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py` | `-` | `efae691b4764` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/library.py` | `-` | `841afa9a59bf` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/metrics.py` | `-` | `28d657e39d2e` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/search.py` | `-` | `f9d3d509431d` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `-` | `a93ffb99c3fa` |
| added | `control/amkl_lean_integration.py` | `-` | `14adfaaefd0b` |
| added | `control/test_amkl.py` | `-` | `f1a9077666d5` |
| added | `docs/relatorio-amkl.md` | `-` | `02cea4853e81` |
| added | `input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `164af122f0a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `26c4895a9558` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `-` | `dc93a24029f2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `-` | `461def203733` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `-` | `2ee0a93dee8e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `-` | `ea31c2793102` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `-` | `8c36e3ea25e5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `-` | `c678a7e34e9e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `-` | `66f5d6d2a6ab` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `-` | `854934a64ae0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `-` | `3c48da76c4a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `-` | `0588bfa650a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `-` | `cf8dce421cb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `-` | `9b8c02d0dfa5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `-` | `4d3d7071c99f` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `-` | `4d355a126e38` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `-` | `162ed11152ba` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `-` | `49379aa93856` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `-` | `efff22dd1810` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `-` | `f9228cea7abf` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `-` | `850af2b8d765` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `-` | `87166f6e2a6a` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `-` | `e64d84746070` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `-` | `6d1a822daad4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `-` | `ec5a1ebcd7ca` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `-` | `d4ac4aa981de` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `-` | `be7af3ac8ff1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `-` | `972929226bb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `-` | `902377791bc4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `-` | `50a2c40ab3ad` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `-` | `a96174c2d8fe` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `-` | `235dd80de607` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `-` | `61190b3c62b5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `-` | `285c0e47f450` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `-` | `636d3ce4d7a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `-` | `9a58a0e027f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `-` | `6a2d9ccb1f2c` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `-` | `cd70b4553114` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `-` | `033e24d66a53` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `-` | `379ed1074542` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `-` | `ede3c466919b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `-` | `dd19b7227a10` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `-` | `deee358a793d` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `-` | `c71be17e4ef0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `-` | `04326435eee4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `-` | `6eec116240c5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `-` | `4c36824267da` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `-` | `6a0701a384f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `-` | `a49f1362bbf6` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `-` | `e7ed4dd8ef86` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `-` | `8f5f4388e9ef` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `-` | `e4d1ac474059` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `-` | `9ec2d4eedc73` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `-` | `9e12eaa7a653` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `-` | `b4b31330300e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `-` | `4a2decdb7ff3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `-` | `57a0b96e15b7` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `-` | `95c70e79a10b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `-` | `4c6526c99553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `-` | `7e34784969c0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `-` | `c6a2db8a48bc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `-` | `cb946f2c6569` |
| added | `scripts/amkl.py` | `-` | `d5bf35d91e05` |
| modified | `.prime/agent/skills/article-loop/pyproject.toml` | `c9f0c8af81ec` | `a822176d6c80` |
| modified | `PLANS.md` | `a91c647570a1` | `96ca225451c0` |
| modified | `README.md` | `60ee98549a0a` | `21de0ee00cc2` |
| modified | `docs/decisions.md` | `aa6107701cf9` | `11bc9df833f9` |

### 2026-12-08T04:19:36Z — Integração operacional AMKL local com auditoria M12–M13; regressão com uma fixture M8 incompatível.

- Session ID: `session-33f55ee0aabfe9cc0f57`
- Fingerprint final: `913545f7cd9afae4f7b7138784245bf77490d22d2770281117b5c7e970abd2c3`
- Git final: `30f74dccbbcb`; status relevante: 1 item(ns)
- Delta factual: 6 adicionados, 20 modificados, 0 removidos

**Mudanças**

- Orçamento formal compartilhado, recibos Lean e ciclos roteados com modos configuráveis.

**Decisões**

- Manter verificação de hash de árvore de champions promovidos e preservar os testes existentes.

**Validações**

- 11 testes Lean e 5 testes operacionais aprovados; regressão com 602 aprovações, 1 erro e 1 exceção M6.

**Riscos/limites**

- Fixture M8 simula promoção por cópia de v0000 sem hash M10 válido; transferência entre execuções e métricas completas de ablação pendentes.

**Próximos passos**

- Reconstruir a fixture M8 com promoção real e novo ciclo, repetir a regressão e tratar as pendências experimentais antes da publicação ou execução.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.py` | `-` | `28ae6fb3f94d` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/formal_receipts.py` | `-` | `37a662f2243b` |
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `-` | `fda473870c12` |
| added | `config/schemas/formal-receipt.schema.json` | `-` | `e712f391ba57` |
| added | `control/amkl_operational_integration.py` | `-` | `a65222fc740e` |
| added | `control/test_amkl_formal_budget.py` | `-` | `d959853f94d2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py` | `efae691b4764` | `4953ea583e74` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `a93ffb99c3fa` | `edef2148b901` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `164d426e9c12` | `ac27270e1f2a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `d69fce9d4124` | `89fce6098590` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `084f48f0117d` | `3b3ee1455edb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `42beddda0185` | `b0eb64a6e93c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `368c8cdd6d1c` | `f4f96c9cba6d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `4ca630cb1ec4` | `1d37bdbb32dc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `f2e403089cbf` | `25c40c561aa6` |
| modified | `PLANS.md` | `96ca225451c0` | `eac2fa79e0c7` |
| modified | `config/schemas/budget-event.schema.json` | `64cbfaa9b29d` | `fbb6fa70af37` |
| modified | `control/m13_fixture.py` | `b4b79f440e59` | `703582cdb7f3` |
| modified | `control/test_amkl.py` | `f1a9077666d5` | `8a9b19eeb68e` |
| modified | `control/test_contracts.py` | `9fdba0f111b2` | `15038e71f783` |
| modified | `control/test_m131_routed_evaluation.py` | `01f034c4e4b3` | `5397a6395a7a` |
| modified | `control/test_m13_system_delivery.py` | `c6804e9bd2ce` | `b7f0893ae5b3` |
| modified | `control/test_m7_synthesis_gates.py` | `3a18bde4b801` | `d96ec9482999` |
| modified | `docs/decisions.md` | `11bc9df833f9` | `05e39754943d` |
| modified | `docs/relatorio-amkl.md` | `02cea4853e81` | `fa64e936d536` |
| modified | `scripts/local_loopback_full_cycle.py` | `0396b7185965` | `fc2b3f6e13c0` |

### 2026-12-08T04:40:50Z — Corrigida a regressão M8 e ampliada a validação offline da integração AMKL.

- Session ID: `session-7e3118c32edbccf8fdac`
- Fingerprint final: `7e1953d9af9b0fe8e91dbec7701e8eb05b54036912d35c7b64850523d9880ad7`
- Git final: `e1b2ac2a8ea8`; status relevante: 1 item(ns)
- Delta factual: 2 adicionados, 14 modificados, 0 removidos

**Mudanças**

- M6 fixa o champion de ciclos posteriores e recupera o espelho após interrupção.
- M13 audita certificação por alvo, custos reconciliados e transferência entre tentativas irmãs.

**Decisões**

- A vista de transferência fixa a origem M13 e preserva os recibos no caminho original.

**Validações**

- Regressão 603 aprovados, uma exceção M6 e zero falhas; 17 testes Lean e operacionais aprovados; exemplo Mathlib adicional aprovado.

**Riscos/limites**

- O fluxo genérico ainda precisa de verificação matemática independente do challenger e o protocolo ainda não mede integralmente o tempo local por fase.

**Próximos passos**

- Definir os casos reais e o caminho de verificação M7, completar a instrumentação experimental e obter autorização própria para publicação ou execução.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/transfer.py` | `-` | `3e13ece299c4` |
| added | `control/amkl_mathlib_example.py` | `-` | `a0be84cf49b5` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/library.py` | `841afa9a59bf` | `a412683a57d7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/metrics.py` | `28d657e39d2e` | `4d680096dabf` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `fda473870c12` | `2cd80cd6bcb6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `89fce6098590` | `65f74221bc1b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `1d37bdbb32dc` | `a97fb1de0060` |
| modified | `PLANS.md` | `eac2fa79e0c7` | `abd20f4b37f4` |
| modified | `control/amkl_operational_integration.py` | `a65222fc740e` | `0a5bea84ff21` |
| modified | `control/m13_fixture.py` | `703582cdb7f3` | `4856fa92132e` |
| modified | `control/test_m13_system_delivery.py` | `b7f0893ae5b3` | `cfc5ba659c5f` |
| modified | `control/test_m8_evaluation.py` | `7217301cb474` | `7af2e9b4f682` |
| modified | `docs/decisions.md` | `05e39754943d` | `5467fe1ad2f3` |
| modified | `docs/relatorio-amkl.md` | `fa64e936d536` | `2f220b8c5419` |
| modified | `scripts/amkl.py` | `d5bf35d91e05` | `a863fb1d286e` |
| modified | `scripts/local_loopback_full_cycle.py` | `fc2b3f6e13c0` | `c56636a09190` |

### 2026-12-08T05:02:45Z — Medição AMKL por fase validada e fronteira M7 do manuscrito genérico confirmada offline.

- Session ID: `session-eee83cc4b3dd0b5d2a9d`
- Fingerprint final: `5e58e57abbef803078864b5b44898c28f2387d73a381345b8880415419bc5603`
- Git final: `ee49374ecb98`; status relevante: 1 item(ns)
- Delta factual: 1 adicionados, 12 modificados, 0 removidos

**Mudanças**

- O comando local mede cinco fases exclusivas e preserva duração de ciclos encerrados por gate.
- As vistas AMKL versão 3 vinculam o histórico aos recibos anteriores do próprio trabalhador.

**Decisões**

- Preservar os limites de contexto e a aprovação matemática independente do challenger.

**Validações**

- 606 testes de regressão, 605 aprovados e uma exceção M6; 18 testes explícitos de Lean e integração e um teste Mathlib aprovados.

**Riscos/limites**

- A fonte disponível na caixa de entrada é sintética e o método de aprovação independente para o corpus real não está definido.

**Próximos passos**

- Selecionar manuscritos e alvos reais e definir o fluxo de aprovação M7 antes de preparar o experimento científico.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/timing.py` | `-` | `2521827e971e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/metrics.py` | `4d680096dabf` | `f6350ee7d7b3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `2cd80cd6bcb6` | `b55fb8d3f685` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `b0eb64a6e93c` | `c33d5ba4de40` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `a97fb1de0060` | `c09a3658a7a0` |
| modified | `PLANS.md` | `abd20f4b37f4` | `c3230c9d14e1` |
| modified | `control/amkl_operational_integration.py` | `0a5bea84ff21` | `af7f00c3cf00` |
| modified | `control/test_amkl.py` | `8a9b19eeb68e` | `15a8cbf82463` |
| modified | `control/test_m1251_dual_execution.py` | `d6115fd9ff41` | `192cb9928c89` |
| modified | `docs/decisions.md` | `5467fe1ad2f3` | `1a9dce805142` |
| modified | `docs/relatorio-amkl.md` | `2f220b8c5419` | `104457976b49` |
| modified | `scripts/amkl.py` | `a863fb1d286e` | `9264e780afae` |
| modified | `scripts/local_loopback_full_cycle.py` | `c56636a09190` | `fd6f9a8ebd83` |

### 2026-12-08T05:23:25Z — Auditada a publicação formal AMKL mesmo no encerramento por gate M7.

- Session ID: `session-3f6d784d12c3c544f5de`
- Fingerprint final: `1ee6c5710f305380e1299b2555cbe6df1714e4beaa492bee320598ae672e968c`
- Git final: `ed78e4f473f0`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 9 modificados, 0 removidos

**Mudanças**

- A CLI revalida evidência nesse checkpoint e as novas medições trazem subtotal até SYNTHESIS_READY.

**Decisões**

- Manter separadas certificação por alvo, tempo observado e disposição científica, com os mesmos verificadores M12–M13.

**Validações**

- 606 casos de regressão, 605 aprovados e uma exceção M6; 18 testes de integração e um teste Mathlib aprovados.

**Riscos/limites**

- Corpus real e aprovação matemática independente M7 permanecem sem definição. O backend local não vincula uma semente de amostragem.

**Próximos passos**

- Obter seleção do corpus e decisão sobre a verificação independente. Pré-registrar a regra de comparação antes de autorizar execução científica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/timing.py` | `2521827e971e` | `1eb8d37d653d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `65f74221bc1b` | `4ecd839237b7` |
| modified | `PLANS.md` | `c3230c9d14e1` | `8a5938bb3e44` |
| modified | `control/amkl_operational_integration.py` | `af7f00c3cf00` | `60c9d6999f02` |
| modified | `control/test_amkl.py` | `15a8cbf82463` | `8804aeb3be55` |
| modified | `docs/decisions.md` | `1a9dce805142` | `3b143af09c8c` |
| modified | `docs/relatorio-amkl.md` | `104457976b49` | `fa6d18c5740e` |
| modified | `scripts/amkl.py` | `9264e780afae` | `6ee5d33f5b14` |
| modified | `scripts/local_loopback_full_cycle.py` | `fd6f9a8ebd83` | `6f01bbc1eb58` |

### 2026-12-08T07:11:59Z — Prontidão experimental da AMKL preparada e validada offline e com Lean real: atestação M7 independente, revalidação de afirmações após promoção, catálogo fechado de provedores, corpus certificado de 13 problemas e planejamento isolado das condições A/B/C com métricas pareadas. Nenhuma chamada real a provedores, nenhuma run científica e nenhuma publicação.

- Session ID: `session-107dcbae9653216620cc`
- Fingerprint final: `68b3b492c970acd0db265928a0bb987b6b2a78089de90994d3667b7cae10d4a3`
- Git final: `6b3414b9e736`; status relevante: 0 item(ns)
- Delta factual: 24 adicionados, 10 modificados, 0 removidos

**Mudanças**

- M7: evidência atestada 1.1.0, política matemática por tentativa e recusa de modelos e papéis como verificadores (ADR-049).
- Revalidação de afirmações após PROMOTE com registro imutável e bloqueio de afirmações não aprovadas; o comando local revalida antes de cada ciclo AMKL (ADR-050).
- Catálogo fechado OpenRouter/Command Code/Ollama, credencial verificada antes da reserva, classificação HTTP e registro de modelo servido e custo informado (ADR-051).
- Corpus experiments/amkl-corpus-v1 com área pública, área reservada, manifesto e validação Lean; scripts/amkl_corpus.py.
- Protocolo experiments/amkl-protocol-v1, scripts/amkl_experiment.py e opções --math-policy e --source-dir no comando local (ADR-052).
- Relatório docs/relatorio-prontidao-experimental-amkl.md.

**Decisões**

- Verify.lean não foi alterado; as limitações do fragmento (omega, ←, ∃) ficam como pendência.
- Falhas após admissão continuam deixando a chamada incerta, inclusive 429 e 401.
- O comando local permanece restrito ao Ollama em loopback até a escolha do provedor.

**Validações**

- unittest discover -s control -p 'test_*.py': 652 testes, OK, 1 skip autorizado, 323,8 s.
- Integrações Lean: lean 11, operational 7, attestation 3, continuity 1, corpus 1, Mathlib 1; todas OK.
- amkl_corpus.py validate: 17 rotas certificadas; git diff --check e compileall sem ocorrências.

**Riscos/limites**

- Disponibilidade real dos provedores não verificada; nenhuma inferência real executada.
- O número real de chamadas por ciclo ainda não foi medido; as estimativas usam tetos.
- Os clientes não enviam seed e a ordem do júri é fixa; as sementes identificam réplicas.

**Próximos passos**

- Aguardar autorização explícita para publicação e para a run piloto.
- Escolher modelos, provedor e revisor humano de fidelidade; medir o custo por ciclo na run piloto.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.env.example` | `-` | `b2b434c0fc34` |
| added | `.prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py` | `-` | `d0d259137c2b` |
| added | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `-` | `a9cc5b7dd1a0` |
| added | `.prime/agent/skills/article-loop/src/article_loop/math_attestation.py` | `-` | `f2bdcdd02101` |
| added | `config/schemas/math-evidence-attested.schema.json` | `-` | `83d22ad2ff22` |
| added | `control/amkl_attestation_integration.py` | `-` | `f1464be35dea` |
| added | `control/amkl_continuity_integration.py` | `-` | `c71513a6f661` |
| added | `control/amkl_corpus_integration.py` | `-` | `6d6d644680d8` |
| added | `control/test_amkl_corpus.py` | `-` | `5bfcd8d8e1f4` |
| added | `control/test_amkl_experiment.py` | `-` | `9b2242953816` |
| added | `control/test_claim_revalidation.py` | `-` | `1fc40582863e` |
| added | `control/test_inference_providers.py` | `-` | `9aaa172ade78` |
| added | `control/test_m7_math_attestation.py` | `-` | `0bc433189566` |
| added | `docs/relatorio-prontidao-experimental-amkl.md` | `-` | `18ac5b1f85f8` |
| added | `experiments/amkl-corpus-v1/MANIFEST.json` | `-` | `288ead95fee0` |
| added | `experiments/amkl-corpus-v1/README.md` | `-` | `ef17c633c20c` |
| added | `experiments/amkl-corpus-v1/public/problems.json` | `-` | `6e19006dd258` |
| added | `experiments/amkl-corpus-v1/reserved/reference-solutions.json` | `-` | `525095311df3` |
| added | `experiments/amkl-corpus-v1/schemas/problems.schema.json` | `-` | `7a5c677a1625` |
| added | `experiments/amkl-corpus-v1/schemas/reference-solutions.schema.json` | `-` | `684e0969ff47` |
| added | `experiments/amkl-corpus-v1/validation/lean-core-v4.28.0.json` | `-` | `91f86442f54a` |
| added | `experiments/amkl-protocol-v1/protocol.json` | `-` | `493ec8e0b417` |
| added | `scripts/amkl_corpus.py` | `-` | `4aa4c51b5efe` |
| added | `scripts/amkl_experiment.py` | `-` | `022bb6caa6ae` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `ac27270e1f2a` | `229c64e4e3b9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `f4f96c9cba6d` | `10b99e11087b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `ea251085a2e3` | `325c06ca4fd3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `23cf6b534c26` | `3317dcf61f24` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `ac76c249a7c2` | `55ea849dc013` |
| modified | `PLANS.md` | `8a5938bb3e44` | `5d1b3041457d` |
| modified | `control/test_contracts.py` | `15038e71f783` | `e0df4ab91352` |
| modified | `control/test_local_loopback_full_cycle.py` | `576789e5bbea` | `abfef609c0e4` |
| modified | `docs/decisions.md` | `3b143af09c8c` | `12bda9a2dc89` |
| modified | `scripts/local_loopback_full_cycle.py` | `6f01bbc1eb58` | `a7080b7891d0` |

### 2026-12-08T08:18:30Z — Fase 1 da AMKL concluída: atestação de programas, expressividade Lean e continuidade semântica verificadas localmente.

- Session ID: `session-d67dcd2521c71f1a8c23`
- Fingerprint final: `539eca0213da33828fbf0252a3bfb89162d568239e16dfac8d1dd7ebcea75067`
- Git final: `e99d09b75e81`; status relevante: 1 item(ns)
- Delta factual: 4 adicionados, 23 modificados, 0 removidos

**Mudanças**

- M7 autentica recibos Ed25519 de programas, verifica a publicação Lean por alvo e vincula afirmações às fontes revisadas.
- O verificador Lean 4.28.0 passou nas sondas de omega, reescrita inversa, existenciais, módulo e divisibilidade. As 17 rotas foram recertificadas.
- M10 e o planejamento AMKL exigem linhagem verificada para reutilizar afirmações de um champion promovido.

**Decisões**

- Preservar a política exclusivamente Lean, os recibos históricos e o relatório de auditoria independente.

**Validações**

- 108 testes locais e 26 integrações com Lean real passaram. Corpus: 17 de 17 rotas certificadas.

**Riscos/limites**

- A correspondência informal depende de conferência humana e o executor detém a chave usada para assinar recibos de programa.

**Próximos passos**

- Aguardar instrução explícita para a próxima fase ou publicação.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/claim_source.py` | `-` | `63ae29de8406` |
| added | `docs/amkl-fase-01.md` | `-` | `d67753ca4e65` |
| added | `docs/auditoria-independente-amkl.md` | `-` | `1f588bc9ee13` |
| added | `experiments/amkl-corpus-v1/validation/lean-core-v4.28.0-phase-01.json` | `-` | `5f5f726be3e0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean` | `75bed0f2a004` | `9a4c04a10678` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `b55fb8d3f685` | `af52e5557c8b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py` | `d0d259137c2b` | `f9290edb7b67` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `10b99e11087b` | `d74e73770cb6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/math_attestation.py` | `f2bdcdd02101` | `7a063ddc118b` |
| modified | `PLANS.md` | `5d1b3041457d` | `3189d3a5b71a` |
| modified | `config/schemas/math-evidence-attested.schema.json` | `83d22ad2ff22` | `d00a9e01db3f` |
| modified | `control/amkl_attestation_integration.py` | `f1464be35dea` | `96bee00d283a` |
| modified | `control/amkl_continuity_integration.py` | `c71513a6f661` | `a657cef67a49` |
| modified | `control/amkl_lean_integration.py` | `14adfaaefd0b` | `87d0c4b2532a` |
| modified | `control/amkl_operational_integration.py` | `60c9d6999f02` | `c561ce1f419f` |
| modified | `control/m13_fixture.py` | `4856fa92132e` | `17c44619e227` |
| modified | `control/test_claim_revalidation.py` | `1fc40582863e` | `511fc6dc4f55` |
| modified | `control/test_m7_math_attestation.py` | `0bc433189566` | `56e2990609e5` |
| modified | `docs/decisions.md` | `12bda9a2dc89` | `9d10d2d84733` |
| modified | `experiments/amkl-corpus-v1/MANIFEST.json` | `288ead95fee0` | `c825c4d597a2` |
| modified | `experiments/amkl-corpus-v1/README.md` | `ef17c633c20c` | `ef47ee0e9dba` |
| modified | `experiments/amkl-corpus-v1/public/problems.json` | `6e19006dd258` | `b33b25466aa9` |
| modified | `experiments/amkl-protocol-v1/protocol.json` | `493ec8e0b417` | `d5b2e2bdaf8d` |
| modified | `scripts/amkl_corpus.py` | `4aa4c51b5efe` | `9f15a3ff3b72` |
| modified | `scripts/amkl_experiment.py` | `022bb6caa6ae` | `86c464dae188` |
| modified | `scripts/local_loopback_full_cycle.py` | `a7080b7891d0` | `6e754956f0b5` |
| modified | `scripts/synthetic_article.py` | `c7104c2f1dad` | `a64ae58ea0c7` |

### 2026-12-08T09:22:34Z — Fase 2 da AMKL concluída com validação pareada B e C e duas cadeias P01 → P02 → P03 com Lean real.

- Session ID: `session-88544305db892f00617f`
- Fingerprint final: `76f8b004a5fb5137e41a5536bc80ee2372f2e819b2a0127a85426aeaa0e1b32c`
- Git final: `bfbbf9c2568b`; status relevante: 1 item(ns)
- Delta factual: 3 adicionados, 13 modificados, 0 removidos

**Mudanças**

- O protocolo v2 implementa reativação adaptativa, transferência encadeada, memória auxiliar e recuperação por estágio.

**Decisões**

- As duas condições da integração usaram a semente 102 e dois ciclos por célula, com respostas de inferência determinísticas.

**Validações**

- Seis células e doze ciclos passaram no M13. P03 registrou 23 chamadas simuladas em cada condição e 4 operações Lean em B contra 8 em C.
- Passaram quatro sondas direcionadas, incluindo dependência ausente ou rejeitada, alocação sem antecipação, isolamento e reconciliação com Lean real.
- O teste de cadeia recusou condição ou semente distintas, raiz e evento adulterados e corrupção de recibo ancestral.

**Riscos/limites**

- Rotas adaptativas pré-registradas para P03 e P10. Eficácia com modelos permanece sem medição.

**Próximos passos**

- Aguardar instruções para a próxima fase.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/amkl_cumulative_integration.py` | `-` | `d98f2da9193b` |
| added | `docs/amkl-fase-02.md` | `-` | `34a51baa605e` |
| added | `experiments/amkl-protocol-v2/protocol.json` | `-` | `d81a4997f479` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/library.py` | `a412683a57d7` | `9bcc36cdf751` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `af52e5557c8b` | `59c09e551c33` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/search.py` | `f9d3d509431d` | `ff74af13f11e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/transfer.py` | `3e13ece299c4` | `d496af01584d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `edef2148b901` | `79253d95fbc1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `4ecd839237b7` | `f66e1aab03f1` |
| modified | `PLANS.md` | `3189d3a5b71a` | `59c168bb7a1d` |
| modified | `control/amkl_lean_integration.py` | `87d0c4b2532a` | `b90a42f80d65` |
| modified | `control/test_amkl.py` | `8804aeb3be55` | `98e320dcaa74` |
| modified | `control/test_amkl_formal_budget.py` | `d959853f94d2` | `48f638ad6a46` |
| modified | `docs/decisions.md` | `9d10d2d84733` | `533fd0d782b1` |
| modified | `scripts/amkl_experiment.py` | `86c464dae188` | `e114ebfa0dbe` |
| modified | `scripts/local_loopback_full_cycle.py` | `6e754956f0b5` | `0a7dced45555` |

### 2026-12-08T10:02:22Z — Fase 3 da AMKL concluída. P1-04 resolvido na validação de compatibilidade offline.

- Session ID: `session-80e6f8a84df41473df75`
- Fingerprint final: `3770835cec784fc59bd1d3e7ec46bc05c2ff25cd201887de323d30cd1f380992`
- Git final: `35353ab3a085`; status relevante: 1 item(ns)
- Delta factual: 5 adicionados, 12 modificados, 0 removidos

**Mudanças**

- O runner seleciona Ollama, OpenRouter e Command Code por papel nas modalidades local, remota e híbrida. M12 vincula a evidência do provedor ao ledger, e M13 a verifica.

**Decisões**

- A tentativa configurável tem um destino por papel e admissão de uso único. A reconciliação offline fecha chamadas comprovadas sem reabrir a execução científica.

**Validações**

- Seis células, 12 ciclos e 138 chamadas HTTP simuladas concluídas com Lean 4.28.0 real e M13. As cadeias B/C, a reativação e a reconciliação após interrupção passaram.
- As suítes direcionadas de modelos, autorização, orçamento, avaliação e M13 passaram. A sonda legada por socket foi pulada pelo sandbox externo.

**Riscos/limites**

- A disponibilidade real das rotas, o custo em fatura, a identidade dos pesos e o contrato estruturado do Command Code exigem validação em serviço autorizado.

**Próximos passos**

- Aguardar o escopo da fase seguinte. A inferência real permaneceu fora da fase 3.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_inference_configured.py` | `-` | `09c45da5c476` |
| added | `docs/amkl-fase-03.md` | `-` | `ab13edd37cc3` |
| added | `docs/examples/amkl-inference-hybrid.yaml` | `-` | `9995d455d3a7` |
| added | `docs/examples/amkl-inference-local.yaml` | `-` | `fe162fb6ebb0` |
| added | `docs/examples/amkl-inference-remote.yaml` | `-` | `ef4d53e444a8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `229c64e4e3b9` | `1388e957a7df` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `f66e1aab03f1` | `1a6b93f5056e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `325c06ca4fd3` | `930c4e42b0f7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `3317dcf61f24` | `5a6b98787917` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `a9cc5b7dd1a0` | `384f24d58872` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/ingestion.py` | `e4ab281984e4` | `fccf4779068a` |
| modified | `PLANS.md` | `59c168bb7a1d` | `4b1e772035e4` |
| modified | `config/schemas/budget-event.schema.json` | `fbb6fa70af37` | `558e82462d36` |
| modified | `config/schemas/inference-receipt.schema.json` | `04326435eee4` | `b99a7b3f8765` |
| modified | `control/amkl_cumulative_integration.py` | `d98f2da9193b` | `62695d01251e` |
| modified | `docs/decisions.md` | `533fd0d782b1` | `ae45d5087cc0` |
| modified | `scripts/local_loopback_full_cycle.py` | `0a7dced45555` | `5d7bd05506cc` |

### 2026-12-08T10:30:27Z — Fase 4 da AMKL validada offline para o protocolo material A/B/C.

- Session ID: `session-a2b10e508ea4ba2179f2`
- Fingerprint final: `e2c64f2d870a5889ebe19b7b17f0ee33afb92e19a8c0a0c9845406607835d3bd`
- Git final: `f7805638dcf8`; status relevante: 1 item(ns)
- Delta factual: 6 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Registro externo do censo, revalidação de fontes, configuração, toolchain, manifestos e blobs dos modelos e linhagem B/C.
- Métricas M12/M13 por fluxo, proveniência formal, adoção de composições verificadas, fases exclusivas e distinção entre zero e consumo desconhecido.

**Decisões**

- O corpus v1 permanece público e intacto. Seis pares enunciado/prova certificados ficam em custódia fora do Git, com sonda Bubblewrap da vista pública.

**Validações**

- 18 testes direcionados passaram, mais CLI positiva e adversarial, seis certificações e uma rejeição Lean e quatro alvos de leitura negada ao produtor isolado.

**Riscos/limites**

- Identidade do daemon e montagem em produção, calibração do holdout, intervenção adaptativa no corpus novo e uso efetivo de dependências livres continuam com os limites documentados.

**Próximos passos**

- Fase posterior depende de solicitação explícita. Nesta fase não houve execução de inferência, experimento científico, push ou merge.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_study.py` | `-` | `7685baa94a5d` |
| added | `docs/amkl-fase-04.md` | `-` | `d60674d45843` |
| added | `scripts/amkl_holdout_boundary.py` | `-` | `91fe410b8a4c` |
| added | `scripts/amkl_study.py` | `-` | `0434e503388e` |
| added | `scripts/amkl_study_inputs.py` | `-` | `8182090bc155` |
| added | `scripts/amkl_study_metrics.py` | `-` | `f00a6d8fee38` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `59c09e551c33` | `fa9130d12334` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/timing.py` | `1eb8d37d653d` | `37567e3b3203` |
| modified | `PLANS.md` | `4b1e772035e4` | `3f43f84e4266` |
| modified | `docs/decisions.md` | `ae45d5087cc0` | `7bdc134a4a65` |
| modified | `scripts/amkl_experiment.py` | `e114ebfa0dbe` | `b391914a36c2` |
| modified | `scripts/local_loopback_full_cycle.py` | `5d7bd05506cc` | `20160bf01622` |

### 2026-12-08T11:12:25Z — Fase 5 da AMKL revalidada no candidato 4bc488a, com regressão M10 delimitada e manifesto do piloto P02.

- Session ID: `session-ca478af0a99c8b8c42a0`
- Fingerprint final: `5f250d91243605b8616bc1a01b443fa94c2d86fd06c6c48d99e25476b4224d2f`
- Git final: `4bc488ae086a`; status relevante: 2 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- O relatório docs/amkl-fase-05.md registra a matriz dos onze achados, as sondas diferenciais, a reconciliação, os pareceres e o manifesto sem despacho.

**Decisões**

- Parecer CONDITIONAL GO para um piloto local em raiz fixa e NO-GO para uso remoto, híbrido e experimento científico A/B/C. O commit 4bc488ae086a67e96323ff41a56f6131f8814c85 é a proposta de congelamento.

**Validações**

- Regressão integral com 680 testes, 678 aprovados, o skip histórico M6 e um teste M10 com nove subcasos em falha após mudar a raiz da tentativa. A sonda em raiz fixa recuperou os nove pontos.
- Integrações Lean 4.28.0, corpus, Mathlib, atestação, continuidade, cadeias M13 e modalidades simuladas revalidadas. Três testes de socket loopback passaram em namespace sem rede externa.

**Riscos/limites**

- A revalidação M7 introduzida em 1852c8b impede recuperar uma árvore relocada com recibos absolutos. O teste oficial M10 continua falhando nesse caso.
- P1-06 e P2-05 seguem parciais. Viabilidade dinâmica dos modelos, confinamento do daemon, calibração e efeitos científicos permanecem sem medição.

**Próximos passos**

- Aguardar autorização explícita para publicação e eventual piloto local. Nenhum despacho real foi executado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/amkl-fase-05.md` | `-` | `1be5bc27ea4c` |

### 2026-12-08T12:09:07Z — Fase 5 da AMKL validada no candidato 5be7ea2 para publicação da branch e tag anotada.

- Session ID: `session-4fbcac898c65fac66590`
- Fingerprint final: `817f9d083b7a7059d58366b503f7e45811b25c1d1a3b04d5f40aeaa1e0639c49`
- Git final: `5be7ea28e922`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- O relatório da Fase 5 inclui a correção M10, a regressão final, os limites residuais e o manifesto P02. Os dois relatórios foram preparados para versionamento com as referências locais retiradas.

**Decisões**

- A publicação autorizada usa fast-forward de feature/amkl e a tag amkl-pilot-v1. CONDITIONAL GO somente para o piloto local em raiz fixa, sujeito a autorização específica.

**Validações**

- CPython 3.14.8 e Lean 4.28.0: 682 testes, 681 aprovados, uma exceção histórica M6, zero falhas. Os nove pontos M10, as integrações formais e as duas cadeias cumulativas passaram.

**Riscos/limites**

- A entrega M13 exige a raiz de gravação. Validação real de provedores, modalidade remota e híbrida e experimento científico A/B/C seguem pendentes.

**Próximos passos**

- Confirmar no GitHub o commit de documentação, a tag anotada e a preservação de main e amkl-experimental-base. O piloto depende do manifesto próprio autorizado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `d74e73770cb6` | `06205737cc66` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `25c40c561aa6` | `5963d9123cf4` |
| modified | `control/test_m7_math_attestation.py` | `56e2990609e5` | `bb6b5cd76246` |
| modified | `docs/amkl-fase-05.md` | `1be5bc27ea4c` | `895a3b30a7b7` |
| modified | `docs/auditoria-independente-amkl.md` | `1f588bc9ee13` | `9b9c6aecae9b` |
| modified | `docs/decisions.md` | `7bdc134a4a65` | `8abfb15a43b9` |

### 2026-12-08T12:45:41Z — Primeiro piloto operacional AMKL P02 executado uma única vez e bloqueado em W22 por saída incompleta; sem certificação.

- Session ID: `session-4730458183336c43957e`
- Fingerprint final: `817f9d083b7a7059d58366b503f7e45811b25c1d1a3b04d5f40aeaa1e0639c49`
- Git final: `3ee3636d9afd`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Somente evidência local em runtime/amkl-pilot-p02 e na tentativa attempt-36a6ea34-6ac8-5aa4-9ee8-45e63dfe911f; código, modelos, prompts versionados e protocolo inalterados no commit 3ee3636.

**Decisões**

- Infraestrutura local: sucesso no trecho exercitado, com Ollama dedicado sem saída de rede, digests, recibos e ledger reconciliado.
- Operação: bloqueada por PROVIDER_COMPLETION_INCOMPLETE em W22, 3 de 22 chamadas e 21768 tokens.
- Matemática: nenhuma certificação; nenhuma prova chegou ao kernel Lean e nenhum lema foi admitido.
- AMKL: não avaliável empiricamente nesta tentativa.

**Validações**

- Prompts de W31, W21 e W22 reconstruídos offline conferem com os prompt_hash dos recibos; índices EVIDENCE.sha256 e EVIDENCE-v2.sha256 verificados; M13 não passou por ciclo incompleto; suíte de testes não executada.

**Riscos/limites**

- Resposta rejeitada de W22 não foi persistida; causa do corte indeterminada. Prompts não são gravados pelo runner. Plano com 1 ciclo e 22 chamadas difere do protocolo v2. Evidências estão em runtime, fora do Git.
- docs/amkl-fase-05.md cita hashes dos manifestos legados do Ollama; o daemon informa os digests v2.

**Próximos passos**

- Nenhuma segunda tentativa nem nova inferência sem autorização explícita.

### 2026-12-08T13:39:33Z — ADRs 056 a 061 registrados como PROPOSTOS a partir do piloto P02 e dos diagnosticos local e remoto; nada implementado.

- Session ID: `session-461c959bbc67320e1aa1`
- Fingerprint final: `b1aac0edfcbe2d4007fd574bdcde48beb12ac4f844d4dbd8a35f93368a5c3359`
- Git final: `3ee3636d9afd`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- docs/decisions.md recebeu os ADRs 056-061 e o esclarecimento sobre a infraestrutura remota da fase 3; PLANS.md recebeu a secao correspondente.

**Decisões**

- Os seis ADRs ficam propostos; implementacao, novas inferencias e novo piloto dependem de autorizacao propria. Tag amkl-pilot-v1 preservada.

**Validações**

- control.test_ai_handoff executado; git diff --check limpo; indices de evidencia conferidos; nenhuma inferencia nesta etapa.

**Riscos/limites**

- Evidencias com uma amostra por celula, em runtime fora do Git. Limitacoes da rota remota do runner por leitura de codigo, sem execucao.
- Notas locais afirmando que o runner so aceita loopback estao incorretas; a correcao consta nos ADRs.

**Próximos passos**

- Aguardar autorizacao para implementar o ADR-058 primeiro.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `3f43f84e4266` | `0eb4011a9abd` |
| modified | `docs/decisions.md` | `8abfb15a43b9` | `5616bd8ad278` |

### 2026-12-08T15:23:22Z — ADRs 056-061 do AMKL implementados e validados somente offline; relatório em docs/amkl-pos-piloto.md

- Session ID: `session-1d28a21aa545bdafd059`
- Fingerprint final: `1ccf1b6213d31fff63f997029a2b19e2b5b625d3a8ac6a1b352d669a99c57489`
- Git final: `996a538aa071`; status relevante: 2 item(ns)
- Delta factual: 3 adicionados, 26 modificados, 0 removidos

**Mudanças**

- verifier_rules nas vistas, projeção de schema por dialeto, campo lean_proofs, revisão condicionada com no_op, limites e consumo conservador, rotas remotas gratuitas e privadas

**Decisões**

- O no_op local do W22 mantém o pedido de verificação matemática exigido pelo gate M9, sem aprovar nada

**Validações**

- Regressão integral: 704 testes, 2 falhas de fixtures M4 corrigidas e só o módulo reexecutado; integrações AMKL com Lean 4.28.0 real aprovadas; sem inferência, rede ou custo

**Riscos/limites**

- Nenhum efeito sobre modelos reais foi medido; schema novo não testado em provedor nem no Ollama

**Próximos passos**

- Ensaio avulso autorizado antes de qualquer segundo piloto, com novo protocolo e plano

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_contracts_postpilot.py` | `-` | `869daf3daf37` |
| added | `control/test_amkl_verifier_rules.py` | `-` | `88015e695c73` |
| added | `docs/amkl-pos-piloto.md` | `-` | `da979b7a2ba9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py` | `4953ea583e74` | `eac5275020ac` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `fa9130d12334` | `f07f6484a515` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `79253d95fbc1` | `14c0ecd84539` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `1a6b93f5056e` | `7e238ea2c20b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `c33d5ba4de40` | `2565554300fd` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `06205737cc66` | `c9578b12c084` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `930c4e42b0f7` | `57af5af9109d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `5a6b98787917` | `18ef3cab2ff9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `384f24d58872` | `d62c39d41b98` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `55ea849dc013` | `27b369e3e423` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `c09a3658a7a0` | `84d7f8b8667b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `5963d9123cf4` | `e73a96cbee60` |
| modified | `PLANS.md` | `0eb4011a9abd` | `13a1497fefc6` |
| modified | `config/schemas/agent-proposal.schema.json` | `972929226bb8` | `6f7c1d326c0a` |
| modified | `config/schemas/inference-receipt.schema.json` | `b99a7b3f8765` | `a42932d7ee37` |
| modified | `control/amkl_cumulative_integration.py` | `62695d01251e` | `cc38d6351a29` |
| modified | `control/amkl_operational_integration.py` | `c561ce1f419f` | `2d4940c8b99d` |
| modified | `control/fixtures/m4/agent_task.json` | `d72f49e6373f` | `29b4e1a642d3` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `2920d4de74ba` | `a39f01b56788` |
| modified | `control/test_amkl_inference_configured.py` | `09c45da5c476` | `2d0b8108630c` |
| modified | `control/test_amkl_study.py` | `7685baa94a5d` | `bc1b8e9869e2` |
| modified | `control/test_m125_inference_routing.py` | `c197715c8dae` | `2693c990c3be` |
| modified | `docs/decisions.md` | `5616bd8ad278` | `4994b1a17104` |
| modified | `docs/examples/amkl-inference-hybrid.yaml` | `9995d455d3a7` | `80589a224aa6` |
| modified | `docs/examples/amkl-inference-remote.yaml` | `ef4d53e444a8` | `ecd845cdf5b6` |
| modified | `scripts/local_loopback_full_cycle.py` | `20160bf01622` | `c8ff413bb6a9` |

### 2026-12-08T16:34:12Z — Retomada da parte 11 e preflight offline do ADR-062 concluídos com bloqueio de separação

- Session ID: `session-96cfe8d4d067c3c5c679`
- Fingerprint final: `982c32780af2d5d94b9b5c298b5c9be2f81a804284222ee79d34e6cb6ef38b2e`
- Git final: `4eb022940b74`; status relevante: 10 item(ns)
- Delta factual: 3 adicionados, 7 modificados, 0 removidos

**Mudanças**

- Relatório docs/amkl-adr-062.md registra o patch parcial encontrado e preservado, o estado Git e a ausência de evidência de sondagem no destino padrão.

**Decisões**

- Os dois IDs AGY pertencem a family:gemini segundo o OmniRoute 3.8.55. W21 e W22 pertencem ao conjunto de produção do ADR-055, incompatível com reuso de Neon High no júri e no meta-revisor.

**Validações**

- 49 testes de configuração e gateway simulado, 88 testes de contratos e 24 integrações com Lean 4.28.0 passaram. Ponte testada com gateway sintético em namespaces aninhados.

**Riscos/limites**

- A integração parcial ainda exige imposição de isolamento no runner e confirmação pré-despacho de ausência de fallback. Identidade servida, schema real e limites de assinatura seguem pendentes.

**Próximos passos**

- Selecionar uma distribuição compatível com o ADR-055 e com separação demonstrada. Nenhuma tentativa nova ou inferência nesta sessão.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_gateway.py` | `-` | `38a8425eed47` |
| added | `docs/amkl-adr-062.md` | `-` | `85523a2d5ac4` |
| added | `scripts/amkl_gateway_isolation.py` | `-` | `7ee5f150f55d` |
| modified | `.env.example` | `b2b434c0fc34` | `ff03d4767c50` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `57af5af9109d` | `578f9838da63` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `18ef3cab2ff9` | `f0f9f3f5fa76` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `d62c39d41b98` | `1d38aa9cd5a5` |
| modified | `PLANS.md` | `13a1497fefc6` | `778cbf59b75b` |
| modified | `control/test_inference_providers.py` | `9aaa172ade78` | `daa5100ec312` |
| modified | `docs/decisions.md` | `4994b1a17104` | `bb323bb73ddb` |

### 2026-12-08T16:44:03Z — ADR-062 restringe OmniRoute a AGY, exige isolamento Linux e bloqueia despacho sem política efetiva verificada

- Session ID: `session-042964d3e9165db1d2bf`
- Fingerprint final: `2a3c37308176ebead6c5ad28800f4dce67cff21b4c2dc553cc0c463b0298364a`
- Git final: `4eb022940b74`; status relevante: 13 item(ns)
- Delta factual: 2 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Seleção candidata atribui Hydrogen aos 15 Wxy e Sonnet aos três jurados e ao meta-revisor. A ponte remove capacidades e a admissão verifica namespace e estado da rede antes da reserva e do POST.

**Decisões**

- AGY é obrigatório para alvos OmniRoute. O backend mantém o bloqueio enquanto a política de destino efetivo do gateway e a disponibilidade na conta não forem demonstradas.

**Validações**

- Os 12 testes afetados e o ensaio da ponte em namespaces aninhados passaram. O código instalado classificou Hydrogen e Sonnet em family:gemini e family:claude e mostrou que a allowlist simples não veda toda remarcação.

**Riscos/limites**

- Disponibilidade na assinatura, upstream observado, schema servido e teto monetário seguem sem evidência. Nenhum HTTP ao gateway, inferência ou tentativa nova nesta sessão.

**Próximos passos**

- Obter a visão de catálogo e quotas da conta e uma verificação da política de destino efetivo do gateway ativo, com dados sanitizados e dentro do escopo autorizado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/gateway_isolation.py` | `-` | `991e4d8faaf0` |
| added | `docs/examples/amkl-inference-omniroute.yaml` | `-` | `c63f283c8327` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `578f9838da63` | `6b0482269900` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `f0f9f3f5fa76` | `6d2bde15b48f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `1d38aa9cd5a5` | `3bf7cb4a3fbf` |
| modified | `PLANS.md` | `778cbf59b75b` | `555c2e51a041` |
| modified | `control/test_amkl_gateway.py` | `38a8425eed47` | `2d2f21e4996d` |
| modified | `docs/amkl-adr-062.md` | `85523a2d5ac4` | `47ff5c745ba7` |
| modified | `docs/decisions.md` | `bb323bb73ddb` | `efa1b143e243` |
| modified | `scripts/amkl_gateway_isolation.py` | `7ee5f150f55d` | `2a59f1e725ce` |
| modified | `scripts/local_loopback_full_cycle.py` | `c8ff413bb6a9` | `41aff34da9dd` |

### 2026-12-08T16:47:34Z — ADR-062 mantém AGY na seleção desta execução e comprova disponibilidade dos dois IDs no catálogo sincronizado

- Session ID: `session-6d60cb599ee711ae0904`
- Fingerprint final: `fc57baf29cac7c4bf88e0c472debda2e9a794ff3027cb421c4d1b0acddae481e`
- Git final: `4eb022940b74`; status relevante: 13 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Mudanças**

- O registro volta a aceitar namespaces explícitos configuráveis do OmniRoute. O exemplo desta execução mantém Hydrogen e Sonnet sob AGY.

**Decisões**

- A conexão AGY ativa contém os dois IDs e quotas de Gemini e Claude registradas sem esgotamento no snapshot consultado.

**Validações**

- Seis testes diretamente afetados passaram. Consultas SQLite locais projetaram somente disponibilidade, quotas e contagens de política.

**Riscos/limites**

- Nenhuma associação ativa a grupo de acesso e nenhum override persistido de fallback de emergência. A identidade em resposta real, o teto monetário e a política efetiva de destino ainda não foram comprovados.

**Próximos passos**

- Preparar e verificar a política dedicada do runner no gateway com autorização de implantação, preservando as chaves de outros fluxos. Nenhuma chamada nova.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `6b0482269900` | `f833c190050f` |
| modified | `PLANS.md` | `555c2e51a041` | `366fb551eb7d` |
| modified | `control/test_amkl_gateway.py` | `2d2f21e4996d` | `c396ad081333` |
| modified | `docs/amkl-adr-062.md` | `47ff5c745ba7` | `51f4d6043b2b` |
| modified | `docs/decisions.md` | `efa1b143e243` | `f9437cc39be1` |

### 2026-12-08T16:49:30Z — ADR-062 identifica transformação do modelo após a política de grupos do gateway

- Session ID: `session-4f766ea024d87e664a0d`
- Fingerprint final: `e7f06cb99088c36e72a0cd06e54182cce76ffd1e5d573cb7f3f1ecf1165ab93d`
- Git final: `4eb022940b74`; status relevante: 13 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- O relatório registra a posição da verificação de grupo e da resolução do ID de rede no executor Antigravity do OmniRoute 3.8.55.

**Decisões**

- Um grupo dedicado por si só não comprova a identidade do envelope final. O bloqueio pré-despacho permanece.

**Validações**

- A função instalada de tier foi executada sem rede e converteu ambos os IDs low em high quando habilitada com esforço alto. Sem flag ou sem esforço os IDs permaneceram. Sem repetição de suítes.

**Riscos/limites**

- Zero aliases exatos ou overrides persistidos observados, sem comprovação da política em memória nem de guarda sobre o envelope final.

**Próximos passos**

- Validar uma política que alcance o envelope final em uma instância isolada do gateway, mediante autorização para preparar a variante, sem chamadas reais.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `51f4d6043b2b` | `b30237ccb6cb` |

### 2026-12-08T16:52:42Z — ADR-062 testa o destino final no transporte Antigravity e reproduz a troca de ID após 404

- Session ID: `session-a1320d51a69f4153cf4d`
- Fingerprint final: `82597df271ec398e4f4cdb9e5625b3990c057c5146d64d979ff93139678f2a8a`
- Git final: `4eb022940b74`; status relevante: 13 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- O relatório registra o ensaio de três funções do pacote instalado em processo sem rede e upstream simulado.

**Decisões**

- O retry após ressincronização refaz o envelope. A proteção deve cobrir o modelo serializado e tratar sua rejeição como terminal, incluindo mudanças de executor.

**Validações**

- A guarda experimental bloqueou trocas de ID e preservou os envios exatos nas fixtures de 404, 403 e créditos. Nenhuma suíte anterior repetida.

**Riscos/limites**

- A prova limita-se ao helper Antigravity instrumentado. O gateway ativo e o fallback interprovedor seguem sem verificação suficiente e o runner continua bloqueado.

**Próximos passos**

- Validar a proteção ponta a ponta em instância isolada do OmniRoute com upstream simulado e com rejeição propagada aos caminhos de fallback.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `b30237ccb6cb` | `d1fd5e96c3aa` |

### 2026-12-08T16:55:11Z — ADR-062 separa failover de provedor e fallback de emergência e testa rejeição no contexto da requisição

- Session ID: `session-4b961da521785f9a9d6d`
- Fingerprint final: `4108558ef96c4c02d704688508b150017a0f40fdb7d5d62aa6372fac0dbeae78`
- Git final: `4eb022940b74`; status relevante: 13 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- O relatório registra ensaio isolado dos caminhos de failover e fallback do OmniRoute 3.8.55, com executores e catálogo em fixtures.

**Decisões**

- O prefixo AGY impede o failover ordinário no dispatcher testado, mas o caminho de emergência pode trocar o executor após 402 ou texto de quota. A recusa deve valer no contexto original antes de qualquer despacho alternativo.

**Validações**

- O guard experimental bloqueou o executor alternativo no escopo protegido e preservou o comportamento fora dele. As marcas de resposta foram avaliadas e se perderam ao clonar.

**Riscos/limites**

- O gateway ativo não foi alterado e ainda não tem prova de política ponta a ponta. Nenhum modelo foi chamado e as suítes anteriores não foram repetidas.

**Próximos passos**

- Validar a política de escopo e a verificação do JSON final na instância que servirá o runner, sem usar o gateway compartilhado como bancada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `d1fd5e96c3aa` | `6cdffe1cefbf` |

### 2026-12-08T16:59:18Z — ADR-062 prepara e testa patch isolado que fixa o destino por requisição no OmniRoute

- Session ID: `session-0de35d660bc3eadf3f99`
- Fingerprint final: `7504c214161f4d38d4124bb54a4ff8c2d447a62c896b7af8ddb6321d771fc285`
- Git final: `4eb022940b74`; status relevante: 14 item(ns)
- Delta factual: 1 adicionados, 3 modificados, 0 removidos

**Mudanças**

- Adiciona patch revisável para OmniRoute 3.8.55 em docs/examples. O modo dedicado vincula o modelo original, recusa troca de executor, bloqueia fallback de emergência e verifica o JSON Antigravity antes do transporte.

**Decisões**

- A aplicação em cópia descartável e o ensaio com transporte simulado não habilitam o serviço real. O runner preserva o bloqueio de admissão.

**Validações**

- git apply --check e aplicação em cópia temporária passaram. Quatro módulos transpilados. Teste em namespace sem rede cobriu modo comum, modelos exatos em paralelo, troca de papel, tier e retry após 404.

**Riscos/limites**

- Faltam construção integral, validação ponta a ponta em instância isolada, prova da política instalada e evidência de identidade, schema e limites monetários.

**Próximos passos**

- Autorizar validação da instância isolada e ligar o preflight à política efetivamente aplicada. Nenhum despacho real, alteração do gateway ativo, commit ou publicação.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/omniroute-3.8.55-amkl-destination.patch` | `-` | `0c446512ba44` |
| modified | `PLANS.md` | `366fb551eb7d` | `27c8632ab92e` |
| modified | `docs/amkl-adr-062.md` | `6cdffe1cefbf` | `62a5ed87582c` |
| modified | `docs/decisions.md` | `f9437cc39be1` | `df8bd4979768` |

### 2026-12-08T17:01:19Z — ADR-062 identifica insumos de build ausentes na distribuição npm do OmniRoute 3.8.55

- Session ID: `session-c2a80ed2f1346edcea45`
- Fingerprint final: `a91c2f94eead907ab2a16f8c53906758c92bfae547942dd515c6e6ed72ba8247`
- Git final: `4eb022940b74`; status relevante: 14 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- O relatório registra que o pacote instalado e o cache têm servidor Next pré-compilado, mas as fontes da aplicação necessárias ao build não estão presentes.

**Decisões**

- O patch TypeScript local não altera o bundle em execução. A validação ponta a ponta depende das fontes oficiais completas ou de um checkout local fornecido pelo operador.

**Validações**

- Conferência local da instalação, cache e caminho do checkout anterior. Nenhuma suíte repetida, servidor iniciado, transferência externa ou chamada a modelo.

**Riscos/limites**

- Sem uma variante construída e validada, a política efetiva do gateway continua sem comprovação e o runner mantém o bloqueio.

**Próximos passos**

- Receber o checkout oficial local ou autorização limitada para obter as fontes do OmniRoute 3.8.55. Comparar os arquivos-alvo e construir o patch em cópia isolada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `62a5ed87582c` | `a3cc37fd8dee` |

### 2026-12-08T17:38:09Z — ADR-062 compila e valida em isolamento o backend standalone OmniRoute 3.8.55

- Session ID: `session-624c42d0b22478fb2b41`
- Fingerprint final: `836bf1e690906fc402cde23d3cea0ef75406084672792ac92257a0022a754844`
- Git final: `4eb022940b74`; status relevante: 14 item(ns)
- Delta factual: 0 adicionados, 4 modificados, 0 removidos

**Mudanças**

- Registro a instalação exata do lockfile, os diagnósticos dos builds e a evidência do bundle e da rota no relatório do ADR-062.

**Validações**

- npm ci com --ignore-scripts instalou 2411 pacotes; o teste da rota passou com upstream simulado e SQLite descartável.
- Build backend-only com Webpack e limite padrão de 8 GiB concluiu em sandbox sem rede; patch confirmado por git apply --reverse --check.
- Servidor do bundle isolado iniciou e devolveu 403 amkl_destination_denied nas duas POSTs protegidas; serviço ativo permanece no PID 339557.

**Riscos/limites**

- Addon opcional TPROXY ausente no bundle; admissão live do runner depende da verificação da instância que o atenderá.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `27c8632ab92e` | `551ac7a712e1` |
| modified | `docs/amkl-adr-062.md` | `a3cc37fd8dee` | `cf2e68015683` |
| modified | `docs/decisions.md` | `df8bd4979768` | `57cb77694b14` |
| modified | `docs/examples/omniroute-3.8.55-amkl-destination.patch` | `0c446512ba44` | `c7f0871a0564` |

### 2026-12-08T21:00:11Z — ADR-062 Fase 2.3 conclui validação sintética do standalone

- Session ID: `session-25eddc9c517c73fe8f0a`
- Fingerprint final: `f3c9be72098b4f8071137022b54b20f02a95aa479a24c2027751597b51c14c85`
- Git final: `4eb022940b74`; status relevante: 20 item(ns)
- Delta factual: 4 adicionados, 12 modificados, 0 removidos

**Mudanças**

- Encaminhamento OPTIONS dedicado, prova com validade assinada e cliente e dispatcher Undici da mesma versão com TLS.

**Decisões**

- Fase 2.3 aprovada em isolamento. Fase 3 segue NO-GO.

**Validações**

- 9 cenários HTTP, 22 despachos sintéticos, zero destinos alternativos, recibo reconciliado na mesma conexão TCP. Regressão 720 aprovados e um caso M6 omitido por falta de evidência. Integração Lean 4.28.0 6/6.

**Riscos/limites**

- Identidade no provedor real, compartilhamento de quota, limites monetários e deploy autorizado seguem pendentes.

**Próximos passos**

- Aguardar autorização explícita, sem alterar o gateway ativo nem usar a credencial real nesta fase.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `-` | `6c0e90351d99` |
| added | `control/test_amkl_gateway_policy.py` | `-` | `43e984f4e9a8` |
| added | `docs/examples/omniroute-3.8.55-amkl-identity.patch` | `-` | `f03ec0429fe0` |
| added | `docs/examples/omniroute-3.8.55-amkl-policy.patch` | `-` | `caf4630cd2f9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `f833c190050f` | `9e1c9e7d67f4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `6d2bde15b48f` | `0542019d73da` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `3bf7cb4a3fbf` | `3c9ce69936eb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `27b369e3e423` | `67081b135093` |
| modified | `PLANS.md` | `551ac7a712e1` | `6df520a9e4cc` |
| modified | `config/schemas/inference-receipt.schema.json` | `a42932d7ee37` | `53ea0c7ffaa1` |
| modified | `control/test_amkl_gateway.py` | `c396ad081333` | `9b83d735b2fe` |
| modified | `docs/amkl-adr-062.md` | `cf2e68015683` | `e597589bd023` |
| modified | `docs/decisions.md` | `57cb77694b14` | `9401945865b8` |
| modified | `docs/examples/amkl-inference-omniroute.yaml` | `c63f283c8327` | `18690ece2679` |
| modified | `scripts/amkl_gateway_isolation.py` | `2a59f1e725ce` | `d4b1fb8669ae` |
| modified | `scripts/local_loopback_full_cycle.py` | `41aff34da9dd` | `c0eb10b0c307` |

### 2026-12-08T21:08:05Z — ADR-062 Fase 2.4 audita instância real e mantém o NO-GO

- Session ID: `session-2d4a452463fccd238b41`
- Fingerprint final: `49db83a8ff3320eb4df32dbdc0c7e5c9270fa92e50eed089c3b8dc12e535a4b8`
- Git final: `4eb022940b74`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Documentada a projeção SQLite de identidades, quotas e custos do gateway e o preflight sem chat em namespace isolado.

**Decisões**

- Deploy definitivo não identificado. As condições oficiais do Google restringem OAuth Antigravity direto fora do runtime oficial e o uso como proxy bruto para runner externo.

**Validações**

- Integridade das evidências e dos 29.697 arquivos da Fase 2.3 conferida. Listener 20128 devolve 401 nas consultas sem chave e 204 ao desafio sem assinatura. Os dois alvos falham no preflight.

**Riscos/limites**

- Identidade de execução nível D, tetos e cobrança não comprovados. Nenhum despacho real ou alteração do listener ativo.

**Próximos passos**

- Aguardar autorização explícita para nova etapa em interface suportada e verificação de conta, antes de considerar uma sondagem.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `e597589bd023` | `954f3a024285` |

### 2026-12-08T21:33:25Z — ADR-062 Fase 2.4 confirma catálogo e quotas do Antigravity após login

- Session ID: `session-65a8a097fd16684d5126`
- Fingerprint final: `b7d51b25687d88826006c0e7c9beac291bc80da5e95d367054aa8ea04123eed5`
- Git final: `4eb022940b74`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Acrescento ao relatório da Fase 2.4 o catálogo autenticado, os saldos e as janelas de quota e a leitura local das preferências de créditos.

**Decisões**

- Mantenho o NO-GO da rota OmniRoute para a Fase 3. O FAQ do Google veda usar credenciais Antigravity fora do runtime oficial e usar o runtime como proxy de inferência bruta.

**Validações**

- CLI oficial 1.5.26 verificado pelo SHA-512 do fornecedor. A consulta /usage retornou os grupos Gemini e Claude/GPT com zero turnos de modelo. Os 29.697 hashes do standalone foram verificados.

**Riscos/limites**

- A identidade servida, os tetos absolutos e as condições de cobrança no gateway seguem sem evidência.

**Próximos passos**

- Aguardar autorização explícita e uma rota compatível com as condições do provedor antes da Fase 3.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `954f3a024285` | `362710c3c513` |

### 2026-12-08T21:48:50Z — ADR-062 Fase 2.5 verifica catálogo Medium e encerra o reteste com NO-GO

- Session ID: `session-c821b5e87ce2691cc757`
- Fingerprint final: `38d5db6f0fa9cf903fb68c61795802f2096a370b5bf94dce2d8cf109017808cf`
- Git final: `4eb022940b74`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Registro a configuração experimental isolada, a comparação com os diagnósticos Low e as projeções produzidas pelo runner.

**Decisões**

- Nenhum despacho real. A rota OAuth avaliada continua vedada pelas condições do provedor e o contrato atual fixa os IDs Low.

**Validações**

- Catálogos autenticado e sincronizado confirmam os dois IDs Medium. O compilador recusou o candidato antes do despacho. 21 testes locais passaram e 29.697 hashes do standalone foram conferidos.

**Riscos/limites**

- Identidade servida, schema aceito pelo provedor, consumo, latência e recibos reais dos Medium permanecem sem verificação.

**Próximos passos**

- Aguardar autorização e uma rota permitida que atenda ao contrato antes de qualquer preparação da Fase 3.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `362710c3c513` | `038b8d885eaa` |

### 2026-12-08T22:24:53Z — ADR-062 reconhece a seleção candidata dos dois Luna pelo OmniRoute

- Session ID: `session-2fa64ec8636b12aaf75d`
- Fingerprint final: `8d3b608ad3e0b7a48136d71a06f35ba167f33ef1d52a55e0f19faedc60aba10b`
- Git final: `4eb022940b74`; status relevante: 21 item(ns)
- Delta factual: 1 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Adiciono configuração v2 separada com GPT-6 Luna produtor e GPT-5.6 Luna Low revisor. O preflight identifica os bloqueios da dupla antes da rede.

**Decisões**

- A dupla Luna é configurável para inspeção. A política assinada e os recibos Antigravity continuam restritos ao contrato existente.

**Validações**

- 121 testes locais aprovados. O preflight offline recusou os alvos, inclusive com credencial, pinos e tetos declarados em fixture. Gateway e refs preservados.

**Riscos/limites**

- Sign in with ChatGPT não aplica teto de saída. Separação de quotas, política assinada e tetos monetários da dupla permanecem sem verificação.

**Próximos passos**

- Manter despacho bloqueado até existir transporte compatível com os limites e evidências exigidas.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/amkl-inference-omniroute-luna.yaml` | `-` | `bb7b8da6d8cb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `6c0e90351d99` | `9aa30eb619f0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `9e1c9e7d67f4` | `fce74a3f88d1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `0542019d73da` | `e7c4024704bd` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `3c9ce69936eb` | `dafd9457575d` |
| modified | `PLANS.md` | `6df520a9e4cc` | `933898d5f47c` |
| modified | `control/test_amkl_gateway.py` | `9b83d735b2fe` | `f280f2c4e50b` |
| modified | `docs/amkl-adr-062.md` | `038b8d885eaa` | `21e273e50890` |
| modified | `docs/decisions.md` | `9401945865b8` | `cae2f164d85e` |

### 2026-12-08T22:32:27Z — ADR-062 conclui diagnóstico real dos dois Luna pelo OmniRoute

- Session ID: `session-eba8a78f0ef09a9309cf`
- Fingerprint final: `421d17f8f79d5baee846510315a91b81e24b7033f87e0d7abe1b2e9b2e905d54`
- Git final: `4eb022940b74`; status relevante: 21 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Registro os dois HTTP 200 no endpoint local, respostas OK, tokens e latências, com hashes e correlação aos logs do gateway.

**Decisões**

- Diagnóstico simples aprovado. Mantido o NO-GO da Fase 3 porque a sondagem não faz parte do runner controlado.

**Validações**

- Dois POSTs sequenciais, sem retry do cliente. Ambos os resultados marcaram chatgpt e MISS e foram correlacionados a registros upstream do gateway.

**Riscos/limites**

- Nível low efetivo, grupos de quota independentes, teto de saída, schema real e política assinada não demonstrados.

**Próximos passos**

- Manter a execução científica bloqueada enquanto faltarem as evidências operacionais exigidas.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-adr-062.md` | `21e273e50890` | `6a40e44e6639` |

### 2026-12-08T22:50:33Z — ADR-062 Fase 2.6 valida contratos locais da dupla Luna e encerra com NO-GO

- Session ID: `session-87971287ec6090787aea`
- Fingerprint final: `421d17f8f79d5baee846510315a91b81e24b7033f87e0d7abe1b2e9b2e905d54`
- Git final: `4eb022940b74`; status relevante: 21 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Registro a configuração isolada, os sete casos bloqueados, a matriz W31 W21 W22 e a comparação com os diagnósticos anteriores em runtime/amkl-adr062-luna-phase26/RESULTS.md.

**Decisões**

- Preservo a admissão fail-closed do ADR-062. Zero despachos, reservas e recibos novos.

**Validações**

- Catálogo autenticado HTTP 200 e desafio HTTP 204 sem prova. Os 23 testes locais passaram. O Lean 4.28.0 aceitou AddZero sintético sem axiomas e rejeitou a fixture inválida. Foram verificados 29.697 hashes do standalone.

**Riscos/limites**

- Política sem assinatura para a dupla, identidade upstream e esforço Low sem comprovação, teto de saída sem aplicação e independência de quotas indeterminada.

**Próximos passos**

- Parar ao final da Fase 2.6 e aguardar autorização explícita.

### 2026-12-08T23:14:27Z — ADR-062 Fase 2.7: admissão e teto validados com upstream sintético. Luna permanece em NO-GO.

- Session ID: `session-a4d1c4fde5c54a73c1f1`
- Fingerprint final: `aae48ba274296eedaaa30178f86a781c69b3c43952f44efec15d064e882a0b36`
- Git final: `4eb022940b74`; status relevante: 22 item(ns)
- Delta factual: 1 adicionados, 7 modificados, 0 removidos

**Mudanças**

- Política Ed25519 v2 na mesma conexão TCP e recibo v3 vinculando teto e SHA-256 do corpo upstream.
- Patch incremental confere o teto após a tradução e recusa incompatibilidade antes da reserva.

**Decisões**

- Preservar bloqueio pré-despacho da dupla Luna, o gateway ativo e os artefatos históricos.

**Validações**

- 726 dos 727 testes da regressão passaram. Um caso histórico M6 bloqueado por falta de evidência local. Lean 4.28.0 e integração M5–M13 aprovados.
- 77 testes direcionados e 4 de transporte passaram. O standalone anterior preservou os 29.697 hashes.

**Riscos/limites**

- A rota da assinatura ChatGPT remove os limites de saída. Política implantada, identidade upstream e quotas Luna seguem sem evidência.

**Próximos passos**

- Aguardar autorização explícita após a Fase 2.7.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/omniroute-3.8.55-amkl-output-limit.patch` | `-` | `8a3bd57b29bb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `9aa30eb619f0` | `d2f376d591af` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `fce74a3f88d1` | `e8270363aca8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `e7c4024704bd` | `79e1091755b6` |
| modified | `PLANS.md` | `933898d5f47c` | `ea3da14c77da` |
| modified | `control/test_amkl_gateway_policy.py` | `43e984f4e9a8` | `e509fb920c1d` |
| modified | `docs/amkl-adr-062.md` | `6a40e44e6639` | `3144caaa251f` |
| modified | `docs/decisions.md` | `cae2f164d85e` | `1eb9e232c22a` |

### 2026-12-08T23:31:52Z — Plano de validação operacional AMKL para P02 com Ollama local.

- Session ID: `session-a4cd407de9521077a612`
- Fingerprint final: `38d4157df0c0979172e02bb8c294dd969f26e6db63ef1af84612d99dcf9a41f3`
- Git final: `4eb022940b74`; status relevante: 23 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Documento classifica garantias, distingue P1/P2/P3 e compara rotas locais e oficiais sem alterar contratos.

**Decisões**

- Recomendar um ciclo partial com Qwen Coder 3B produtor e Spark 4B no júri. Manter NO-GO de despacho até custódia bruta, preflight e autorização do plano.

**Validações**

- Dois manifestos e dez blobs conferidos. Catálogo v1, orçamento e preflight estático compilados sem rede. Tipo P02 conferido por SHA-256.

**Riscos/limites**

- Conformidade estruturada e duração em CPU ainda pendentes. Runner não conserva todos os corpos brutos recebidos.

**Próximos passos**

- Solicitar autorização somente para a extensão local de evidência e seus testes offline. Execução depende de autorização específica posterior.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/amkl-operational-validation-plan.md` | `-` | `f7f260cb7311` |

### 2026-12-08T23:44:16Z — Captura local de respostas do piloto P02 pronta para verificação offline.

- Session ID: `session-52a7bc0ac91eabbf680c`
- Fingerprint final: `85309e35b12819c487054125addd43cd4ef36ec68d97f49ad90efe358569ddcb`
- Git final: `4eb022940b74`; status relevante: 28 item(ns)
- Delta factual: 3 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Adiciona custódia opt-in do envelope Ollama com SHA-256, limites, permissões 0600 e vínculo lateral ao recibo M12.
- Congela a especificação P02, condição B partial, com dois modelos locais e custo externo zero.

**Decisões**

- Preservar contratos de inferência e matemática e manter execução P02 pendente de autorização específica.

**Validações**

- 56 testes direcionados e duas integrações M13 passaram. A integração com Lean 4.28.0 recusou a captura adulterada e verificou a fixture restaurada.

**Riscos/limites**

- Daemon e schemas reais não foram exercitados. O plano individual depende de fidelidade, fontes verificadas e identificação da tentativa.

**Próximos passos**

- Parar após os testes offline. A próxima autorização identifica a especificação congelada e o plano individual.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/raw_response.py` | `-` | `7429c821f992` |
| added | `control/test_amkl_raw_response.py` | `-` | `cbe6830fa517` |
| added | `docs/examples/amkl-p02-pilot-plan.json` | `-` | `1027bab5aead` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `7e238ea2c20b` | `4cfe3801480f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `e8270363aca8` | `dbb2ca941354` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `79e1091755b6` | `2cadb6cec7d9` |
| modified | `PLANS.md` | `ea3da14c77da` | `677417b1ffcc` |
| modified | `control/test_amkl_study.py` | `bc1b8e9869e2` | `e326e420fa09` |
| modified | `docs/amkl-operational-validation-plan.md` | `f7f260cb7311` | `fb2d1ede2ad8` |
| modified | `docs/decisions.md` | `1eb9e232c22a` | `076873ddc0dc` |
| modified | `scripts/local_loopback_full_cycle.py` | `c0eb10b0c307` | `516c43533ae3` |

### 2026-12-09T00:06:52Z — Ollama isolado validado e plano individual P02 preparado com preflight.

- Session ID: `session-1489b83d561ef8041fbc`
- Fingerprint final: `85309e35b12819c487054125addd43cd4ef36ec68d97f49ad90efe358569ddcb`
- Git final: `4eb022940b74`; status relevante: 28 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Registro quatro sondas reais sintéticas com os modelos locais fixados, captura e recibos, e uma tentativa P02 inédita com estado vazio.

**Decisões**

- Preservar enunciado e política matemática já revisados, com os mesmos bytes. Encerrar antes do despacho científico.

**Validações**

- Três formatos aceitos e teto de oito tokens comprovado. Quatro chamadas, zero reservas abertas. Preflight P02 pronto e SHA-256 do plano conferido.

**Riscos/limites**

- Daemon de sondagem encerrado. O caminho científico em P02 ainda não foi exercitado com o novo plano.

**Próximos passos**

- Aguardar autorização vinculada ao SHA-256 69cec4861c235338f8ffd6c2ed32e2408c15ff5b49ae0dad79eab626dad72ef8.

### 2026-12-09T00:19:32Z — Checkpoint pré-execução do piloto operacional P02

- Session ID: `session-b90a901a0d03c7c974f0`
- Fingerprint final: `6e2089db1492c8ea5e966d49ba83882807d38fda1c4ce2ae2bf414b7ff7349b5`
- Git final: `4eb022940b74`; status relevante: 28 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Preserva as implementações, configurações, testes, patches e decisões revisados, além da especificação P02 e do índice de custódia local.

**Decisões**

- Publicar por fast-forward somente feature/amkl e manter os arquivos de execução nas raízes locais ignoradas.

**Validações**

- bin/check.sh aprovado. Dos 131 testes offline direcionados, 128 passaram e 3 foram pulados. Os patches preservam as linhas de contexto originais.

**Riscos/limites**

- O plano individual estava com estado vazio. A autorização do despacho científico e seu prazo UTC são independentes da autorização de commit e push.

**Próximos passos**

- Confirmar o HEAD remoto e revalidar os hashes da especificação, do plano e das entradas. Aguardar a autorização científica vinculada aos hashes e ao prazo UTC.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-operational-validation-plan.md` | `fb2d1ede2ad8` | `c074ae7e859c` |

### 2026-12-09T00:32:46Z — Piloto P02 executado e auditado após bloqueio em W31

- Session ID: `session-57186deb90b6f7a1eb18`
- Fingerprint final: `c0e5bf7db12aef6569e03ef64b7b3ddef9fa58f110fc82fc4c01788a8f938658`
- Git final: `ea2623d000fa`; status relevante: 2 item(ns)
- Delta factual: 1 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Registra o desfecho do runner oficial, o resumo de auditoria e a custódia local com 214 arquivos conferidos.

**Decisões**

- Fechar a execução com o desfecho blocked e preservar a reserva UNCERTAIN sem reenvio.

**Validações**

- Hashes dos planos, do executável e dos modelos Ollama, namespace loopback e ambiente Lean 4.28.0 conferidos. Ledger, recibo Lean de inspeção de tipo e cadeia de eventos auditados offline.

**Riscos/limites**

- A primeira inferência expirou em 150 s, sem corpo HTTP ou recibo. Consumo efetivo desconhecido, 13.818 tokens reservados, nenhuma prova P02 certificada.

**Próximos passos**

- Publicar o checkpoint pós-execução na branch feature/amkl e confirmar o SHA remoto.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/evidence/amkl-p02-execution/terminal-audit.json` | `-` | `074f4474ae9c` |
| modified | `docs/amkl-operational-validation-plan.md` | `c074ae7e859c` | `f7cb4658f7d4` |

### 2026-12-09T01:10:59Z — Diagnóstico de prefill e benchmark CPU/CUDA após o bloqueio P02

- Session ID: `session-38f42447e7933296acf1`
- Fingerprint final: `10c1d25736ab8b1540f53e55538803ec5cdfc9a56ca10d0d1cd01d4bb687bd80`
- Git final: `b667ef3ae307`; status relevante: 2 item(ns)
- Delta factual: 1 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Documenta causa histórica, reconstrução hash-bound de W31, medições de quatro chamadas sintéticas e projeções de duração por papel.

**Decisões**

- Considerar o perfil CUDA q8_0 candidato para os especialistas e manter NO-GO para P02 integral até validar as saídas do júri.

**Validações**

- Os 214 arquivos da tentativa original e os 56 diagnósticos passaram nos checksums. O Qwen emitiu três payloads válidos. O Spark atingiu 2.048 tokens sem veredito. Quatro chamadas, 32.745 tokens e USD 0.

**Riscos/limites**

- O benchmark nativo isolado não certifica a rota produtiva nem a validade de saídas em P02. Prefill após reinício e aderência sob carga exigem orçamento e validação próprios.

**Próximos passos**

- Qualquer nova tentativa P02 depende de uma identidade nova e de autorização vinculada ao hash do plano.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/evidence/amkl-local-inference/diagnostic-summary.json` | `-` | `c2d21945470a` |
| modified | `docs/amkl-operational-validation-plan.md` | `f7cb4658f7d4` | `f1bdb1965ca7` |

### 2026-12-09T01:33:17Z — Controle de raciocínio local confirmado e avaliadores reprovados no júri

- Session ID: `session-91de092c1b7dd2bd40ad`
- Fingerprint final: `d0e87f2da6249b41c2bc858940adddebf3b33af4b9de362cbe73eb293d1b99cf`
- Git final: `1d56daae2d0d`; status relevante: 2 item(ns)
- Delta factual: 1 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Publica quatro ensaios sintéticos pelo transporte compatível OpenAI com vereditos, métricas de reserva e auditoria de captura bruta.

**Decisões**

- Manter P02 em NO-GO. Spark e Qwen3.5 2B entregaram JSON sem raciocínio visível, mas nenhum discriminou e escolheu consistentemente o argumento matematicamente válido.

**Validações**

- Quatro respostas canônicas e capturas verificadas, 29.664 tokens debitados, zero retries e custo externo. Os três manifestos locais passaram na conferência.

**Riscos/limites**

- O metaveredito negativo do Qwen3.5 foi correto. Isso não qualifica seus vereditos matemáticos nem resolve a independência preferida entre famílias.

**Próximos passos**

- Somente um avaliador que passe na validade estrutural e no julgamento matemático permite preparar novo P02 com autorização própria.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/evidence/amkl-local-evaluator/validation-summary.json` | `-` | `3be0dc5a70b4` |
| modified | `docs/amkl-operational-validation-plan.md` | `f1bdb1965ca7` | `c63bf5cd15e9` |

### 2026-12-09T01:57:01Z — Consolidação documental da AMKL para revisão de integração

- Session ID: `session-c136c9df208861c71e16`
- Fingerprint final: `69affc4ffa1207da98f70afe287e4c13d7a909799871407010a1de47c5cca54c`
- Git final: `1b35ad1eb5c8`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Atualiza o README com arquitetura cumulativa, estado, Lean, transferência, orçamento e limitações experimentais.

**Validações**

- bin/check.sh e 59 testes direcionados passaram; referências locais verificadas.

**Riscos/limites**

- Três ciclos remotos e superioridade científica ainda não foram validados; P02 local bloqueou e avaliadores falharam nos controles.

**Próximos passos**

- Publicar branch e abrir PR draft para revisão e CI.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `21de0ee00cc2` | `4c4409b55e0b` |

### 2026-12-09T02:41:31Z — Auditoria e orçamento de geração de até 50.000 tokens por chamada

- Session ID: `session-b272869d948d526b82d8`
- Fingerprint final: `9cc0c373ecbcb17301cc4d88031b868b755c625d56dd1404f07e41500d685ac0`
- Git final: `cc0bd2ae3e35`; status relevante: 0 item(ns)
- Delta factual: 3 adicionados, 15 modificados, 0 removidos

**Mudanças**

- Congela o contrato Markdown, aplica os tetos por run, papel, alvo e contexto e vincula o despacho e o consumo aos recibos M12/M13.

**Decisões**

- Mantém a configuração de geração opt-in e os orçamentos financeiros independentes. Conserva o NO-GO de ChatGPT Luna pelo OmniRoute.

**Validações**

- bin/check.sh, sintaxe e regressão integral com Lean local: 756 aprovações em 757 casos e um skip histórico M6. 17 testes direcionados, uma integração da nova geração com M13 e oito integrações operacionais aprovados. O teste cumulativo suplementar foi encerrado após os três problemas C auditados, antes do contraste B × C.

**Riscos/limites**

- Capacidade e aplicação do teto na rota ChatGPT da assinatura continuam indisponíveis. Nenhuma inferência real nesta rodada.

**Próximos passos**

- Uma futura execução científica requer backend com capacidade verificável e autorização específica vinculada ao plano.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_generation_budget.py` | `-` | `738bf0154282` |
| added | `docs/amkl-generation-budget-audit.md` | `-` | `27a36139569f` |
| added | `docs/contracts/model-generation-budget.md` | `-` | `c83c45767629` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `4cfe3801480f` | `9fb6a4ba57c0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `2565554300fd` | `8a83e5eb3ad0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `dbb2ca941354` | `b70df3296668` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `2cadb6cec7d9` | `fd3bff44470a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `dafd9457575d` | `475d25d77bfb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `e04c23b91d86` | `11f54185376b` |
| modified | `PLANS.md` | `677417b1ffcc` | `2812ddca2f20` |
| modified | `README.md` | `4c4409b55e0b` | `15df6957ec30` |
| modified | `config/schemas/inference-receipt.schema.json` | `53ea0c7ffaa1` | `5382400b76eb` |
| modified | `control/amkl_cumulative_integration.py` | `cc38d6351a29` | `20d2d4a723b8` |
| modified | `control/test_amkl_study.py` | `e326e420fa09` | `58972c515a8c` |
| modified | `docs/decisions.md` | `076873ddc0dc` | `f93790dd2528` |
| modified | `scripts/amkl_study.py` | `0434e503388e` | `fd4b208cbe3d` |
| modified | `scripts/amkl_study_inputs.py` | `8182090bc155` | `91bd218b6d06` |
| modified | `scripts/local_loopback_full_cycle.py` | `516c43533ae3` | `9222ee15ffa8` |

### 2026-12-09T02:52:31Z — Impedimento de geração remota pela assinatura e alternativa OpenRouter

- Session ID: `session-90d02ec81f9b7682bb00`
- Fingerprint final: `8cd0e8fe9c122cf3cc9d9692c78586f6dfb833debc4d5873b3d5feabfcdedd20`
- Git final: `c9c65ccecfd0`; status relevante: 0 item(ns)
- Delta factual: 2 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Documenta a validação estática, a matriz de admissibilidade e o orçamento de 66 chamadas; acrescenta proposta de patch sem aplicação.

**Decisões**

- NO-GO para preparar plano científico executável. Sign in with ChatGPT descarta o teto, e o preflight remoto de generation permanece fechado. OpenRouter direto é candidato para qualificação.

**Validações**

- bin/check.sh e 83 testes offline passaram; fixture isolada confirmou sanitização do executor; agenda sintética exigiu 5.453.376 tokens. Zero chamadas de inferência real.

**Riscos/limites**

- Identidade da implantação, autorização, teto efetivo, quotas e gasto precisam de evidência da rota candidata.

**Próximos passos**

- Qualificação remota depende de validação de capacidade e autorização específica do operador.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/amkl-validacao-transporte-remoto.md` | `-` | `2cf9f8042811` |
| added | `docs/examples/openrouter-generation-preflight-proposta.patch` | `-` | `219502a3a81d` |

### 2026-12-09T03:23:04Z — Seleção OmniRoute Luna na porta 2128 com admissão fechada

- Session ID: `session-f18874bfa73e374d53a7`
- Fingerprint final: `da0ba4121814e5be090de3c39b5e387677bbe6681bbfdbe646604cf71706d0c6`
- Git final: `52fe8611a615`; status relevante: 0 item(ns)
- Delta factual: 3 adicionados, 10 modificados, 85 removidos

**Mudanças**

- Adiciona a seleção v3 com IDs exatos, inspeção autenticada somente leitura e orçamento explícito de 66 chamadas; preserva o perfil v2.

**Decisões**

- NO-GO para plano científico executável enquanto Sign in with ChatGPT não oferecer teto upstream comprovável e a política, quota e custo não forem verificáveis.

**Validações**

- 162 testes direcionados, 10 testes do módulo Luna final, bin/check.sh e validação de sintaxe passaram. O endpoint 2128 recusou a conexão. Nenhuma inferência real.

**Riscos/limites**

- A chave exportada está no ambiente do operador. O catálogo real segue sem confirmação no endereço solicitado, sem listener observado.

**Próximos passos**

- Uma futura qualificação depende da disponibilidade da porta, catálogo autenticado e modalidade autorizada com teto e evidência de upstream.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_luna_2128.py` | `-` | `7e829d3863b4` |
| added | `docs/amkl-omniroute-luna-2128.md` | `-` | `b5ca31867909` |
| added | `docs/examples/amkl-inference-omniroute-luna-v2.yaml` | `-` | `bb7b8da6d8cb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `d2f376d591af` | `be95ce5fc4a3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `b70df3296668` | `a6ba3cb01ee8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `fd3bff44470a` | `911fcba9b3b9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `475d25d77bfb` | `40b613364ca8` |
| modified | `PLANS.md` | `2812ddca2f20` | `238e2597b5cd` |
| modified | `README.md` | `15df6957ec30` | `d7c699917def` |
| modified | `control/test_amkl_gateway.py` | `f280f2c4e50b` | `a42d6d068131` |
| modified | `docs/decisions.md` | `f93790dd2528` | `41f3444acdc9` |
| modified | `docs/examples/amkl-inference-omniroute-luna.yaml` | `bb7b8da6d8cb` | `6ab8e22d36ef` |
| modified | `scripts/local_loopback_full_cycle.py` | `9222ee15ffa8` | `06c177ddff68` |
| deleted | `input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `164af122f0a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `26c4895a9558` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `dc93a24029f2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `461def203733` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `2ee0a93dee8e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `ea31c2793102` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `8c36e3ea25e5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `c678a7e34e9e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `66f5d6d2a6ab` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `854934a64ae0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `3c48da76c4a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `0588bfa650a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `cf8dce421cb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `9b8c02d0dfa5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `4d3d7071c99f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `4d355a126e38` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `162ed11152ba` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `49379aa93856` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `efff22dd1810` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `f9228cea7abf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `850af2b8d765` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `87166f6e2a6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `e64d84746070` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `6d1a822daad4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `ec5a1ebcd7ca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `d4ac4aa981de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `be7af3ac8ff1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `972929226bb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `902377791bc4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `50a2c40ab3ad` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `a96174c2d8fe` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `235dd80de607` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `61190b3c62b5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `285c0e47f450` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `636d3ce4d7a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `9a58a0e027f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `6a2d9ccb1f2c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `cd70b4553114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `033e24d66a53` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `379ed1074542` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `ede3c466919b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `dd19b7227a10` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `deee358a793d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `c71be17e4ef0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `04326435eee4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `6eec116240c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `4c36824267da` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `6a0701a384f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `a49f1362bbf6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `e7ed4dd8ef86` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `8f5f4388e9ef` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `e4d1ac474059` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `9ec2d4eedc73` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `9e12eaa7a653` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `b4b31330300e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `4a2decdb7ff3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `57a0b96e15b7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `95c70e79a10b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `4c6526c99553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `7e34784969c0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `c6a2db8a48bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `cb946f2c6569` | `-` |

### 2026-12-09T03:25:24Z — Corrige porta OmniRoute Luna para 20128

- Session ID: `session-0d4ae1d81a43f3344f3e`
- Fingerprint final: `f76a40c87aadd93953d3ec2be0bf38bfde156a9a52308efa5b91e3a99329788c`
- Git final: `020c48b60909`; status relevante: 0 item(ns)
- Delta factual: 2 adicionados, 9 modificados, 2 removidos

**Mudanças**

- Corrige perfil fechado, preflight, catálogo, testes e documentação para localhost:20128.

**Decisões**

- Mantém NO-GO científico por falta de teto upstream na assinatura. Catálogo autenticado aguarda credencial no ambiente do processo.

**Validações**

- Gateway respondeu HTTP 401 em GET /v1/models sem chave e HTTP 204 em OPTIONS do chat. Passaram 33 testes e bin/check.sh.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_luna_20128.py` | `-` | `b1d9d5ed0aae` |
| added | `docs/amkl-omniroute-luna-20128.md` | `-` | `9755fc16c271` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `be95ce5fc4a3` | `8513cd21c4dc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `a6ba3cb01ee8` | `dc7be164aa32` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `911fcba9b3b9` | `f7ac2f336e3d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `40b613364ca8` | `73c5345733f9` |
| modified | `PLANS.md` | `238e2597b5cd` | `5f074651983c` |
| modified | `README.md` | `d7c699917def` | `18dfd05396c5` |
| modified | `docs/decisions.md` | `41f3444acdc9` | `47b02b96e43e` |
| modified | `docs/examples/amkl-inference-omniroute-luna.yaml` | `6ab8e22d36ef` | `514af1139ad1` |
| modified | `scripts/local_loopback_full_cycle.py` | `06c177ddff68` | `1441aa308a43` |
| deleted | `control/test_amkl_luna_2128.py` | `7e829d3863b4` | `-` |
| deleted | `docs/amkl-omniroute-luna-2128.md` | `b5ca31867909` | `-` |

### 2026-12-09T04:00:18Z — Registrar diagnóstico Luna informado pelo operador

- Session ID: `session-1a1f32d86346264d3291`
- Fingerprint final: `e52cfa669fbe90a09af7a1e421acf3931081534890a7af78c4ce10ca52632b97`
- Git final: `df902a3461f2`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Documenta catálogo autenticado e respostas curtas informadas para os dois modelos na porta 20128.

**Validações**

- Operador informou HTTP 200 e resposta OK para ambos; não é captura independente.

**Riscos/limites**

- Teto upstream e capacidade continuam sem comprovação; execução científica permanece NO-GO.

**Próximos passos**

- Qualificar modalidade autorizada com teto upstream verificável antes de executar ciência.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-omniroute-luna-20128.md` | `9755fc16c271` | `b3aabdc61c1b` |

### 2026-12-09T04:05:01Z — Confirmar catálogo autenticado Luna e revalidar testes offline

- Session ID: `session-a32e391f299ed6db1f80`
- Fingerprint final: `5032feb634b57814e0ade846aa7d4d7354fda63283aa7cdc5ead3be8775044a1`
- Git final: `93c66d2deeac`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Registra confirmação independente dos dois IDs no catálogo OmniRoute da porta 20128.

**Validações**

- 170 testes unittest passaram nos módulos Luna, geração, M12, M13 e roteamento.

**Riscos/limites**

- O catálogo e respostas curtas não comprovam teto upstream nem capacidade de 50000 tokens.

**Próximos passos**

- Qualificar modalidade autorizada com teto upstream verificável antes da execução científica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-omniroute-luna-20128.md` | `b3aabdc61c1b` | `67dead5c68dd` |

### 2026-12-09T04:07:56Z — Registrar operação e diagnóstico real dos dois modelos Luna

- Session ID: `session-b8f3a03db28ead200faa`
- Fingerprint final: `7986463cd4f05cf5954ee4c6abde9ab8367f0c0fb01e14990fb967a93aa53ff8`
- Git final: `6e86368a51be`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Documenta no contexto gerado o caminho local, a variável, o endpoint, os papéis e o fluxo de ciclo.

**Validações**

- Uma chamada curta por modelo retornou HTTP 200, OK, término normal e 12 tokens de entrada e 5 de saída.

**Riscos/limites**

- A rota de assinatura permanece sem teto upstream verificável para a execução científica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `scripts/ai_context.py` | `59bd80d4a6d6` | `6e551d4559aa` |

### 2026-12-09T04:39:04Z — Implementar perfil experimental Luna com aceitação local

- Session ID: `session-29c9d2122eb53d54008e`
- Fingerprint final: `6f5d31999c39f36e0f0c7149f4527cc193045981d5b25a9021309ace2c5b0f45`
- Git final: `7c380295cc93`; status relevante: 0 item(ns)
- Delta factual: 4 adicionados, 12 modificados, 0 removidos

**Mudanças**

- Adiciona seleção v4 para os dois modelos Luna na porta 20128, contrato Markdown e recibos M12/M13 para uso observado sem teto upstream.
- Reaproveita as reservas v3 para três ciclos da Condição C e vincula o despacho ao teto incremental USD 0 e à política efetiva assinada do gateway.

**Decisões**

- Aceita ausência de teto upstream e registra janela e independência de quotas como não verificadas. Exige namespace, política assinada, identidade, autorização por papel e zero fallback ou retry.

**Validações**

- Passaram 114 testes de transporte, geração e orçamento, 27 testes M13, a bateria M13.1, bin/check.sh e git diff --check. Validado o Lean 4.28.0 no sandbox com uma proposição sintética.
- A ponte isolada passou. O OPTIONS com desafio na porta 20128 respondeu HTTP 204 com zero bytes; PDF e LaTeX foram preservados e conferidos localmente.

**Riscos/limites**

- A implantação disponível não comprova a política de rota nem a cobrança incremental zero. Nenhuma inferência real ou congelamento de plano científico foi realizado.

**Próximos passos**

- Disponibilizar a política efetiva assinada da assinatura base sem créditos adicionais nem cobrança por uso e repetir o preflight para então submeter o hash do plano à autorização humana.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_luna_local.py` | `-` | `9f3ad00d760c` |
| added | `docs/amkl-omniroute-luna-local.md` | `-` | `3afa0137bbf5` |
| added | `docs/contracts/luna-local-generation.md` | `-` | `f8bcc3b486bb` |
| added | `docs/examples/amkl-inference-omniroute-luna-local.yaml` | `-` | `ac5b06c2af65` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `9fb6a4ba57c0` | `5f25fcef63f5` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `8513cd21c4dc` | `0533d045054b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `dc7be164aa32` | `ed4759e4e94f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `f7ac2f336e3d` | `3bcb83743c52` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `73c5345733f9` | `54e130767689` |
| modified | `PLANS.md` | `5f074651983c` | `d8c93dc07578` |
| modified | `README.md` | `18dfd05396c5` | `dcf8c5a7f854` |
| modified | `config/schemas/inference-receipt.schema.json` | `5382400b76eb` | `1c07aaa133c0` |
| modified | `docs/amkl-omniroute-luna-20128.md` | `67dead5c68dd` | `8101e5a76347` |
| modified | `docs/decisions.md` | `47b02b96e43e` | `36c798cb820c` |
| modified | `scripts/ai_context.py` | `6e551d4559aa` | `26b097d0c09d` |
| modified | `scripts/local_loopback_full_cycle.py` | `1441aa308a43` | `231f4cef820f` |

### 2026-12-09T04:50:27Z — Revisar o orçamento financeiro do perfil Luna v4

- Session ID: `session-a9b551d75ed8124c21cb`
- Fingerprint final: `93e013f3d32551d8b1478718033f50b89bedf22dadc31d896a5451e0210b80f2`
- Git final: `94fdb1bb6cf6`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 12 modificados, 0 removidos

**Mudanças**

- Aumenta o limite autorizado para USD 10, vincula a reserva M12 ao teto efetivo assinado por chamada e valida o teto projetado antes de congelar o plano.

**Validações**

- Passaram 118 testes direcionados de Luna, M12, gateway e geração, incluindo verificação de recibo M13 com débito positivo, e bin/check.sh.
- O namespace isolado passou. A projeção de 66 chamadas reserva 9.999.990 de 10.000.000 microunidades. O desafio OPTIONS retornou 204 e nenhum byte de prova.

**Riscos/limites**

- A implantação disponível não comprovou o destino nem um teto financeiro efetivo. A credencial não estava disponível no ambiente da inspeção. Nenhum despacho ou plano congelado.

**Próximos passos**

- Fornecer a política efetiva assinada e a credencial no ambiente autorizado para repetir o preflight.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `0533d045054b` | `72f9141ca970` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `ed4759e4e94f` | `4f103752d523` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `3bcb83743c52` | `43ccbd093a5d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `54e130767689` | `8c1848aedaf7` |
| modified | `PLANS.md` | `d8c93dc07578` | `a66293515f37` |
| modified | `README.md` | `dcf8c5a7f854` | `22f86c300c9c` |
| modified | `control/test_amkl_luna_local.py` | `9f3ad00d760c` | `88184bfe5f9c` |
| modified | `docs/amkl-omniroute-luna-local.md` | `3afa0137bbf5` | `70ca45466215` |
| modified | `docs/decisions.md` | `36c798cb820c` | `173d95f9155e` |
| modified | `docs/examples/amkl-inference-omniroute-luna-local.yaml` | `ac5b06c2af65` | `eaa8f4b0821d` |
| modified | `scripts/ai_context.py` | `26b097d0c09d` | `b305f0e58195` |
| modified | `scripts/local_loopback_full_cycle.py` | `231f4cef820f` | `d73a328cd314` |

### 2026-12-09T05:50:20Z — Padronizar o transporte OmniRoute Luna v4

- Session ID: `session-705b99b508f2a494b54e`
- Fingerprint final: `7d5413c9927c4c59ed592f3c22128342f37dc7c4dc713389bc23b2cdad34c90e`
- Git final: `c5f0bd350e43`; status relevante: 11 item(ns)
- Delta factual: 4 adicionados, 7 modificados, 0 removidos

**Mudanças**

- Um corpo Chat Completions canônico para os 19 papéis roteados, com o JSON Schema do papel, sem temperature ou teto upstream no JSON.
- Contrato e launcher para exportação protegida do .env operacional, com quatro diagnósticos manuais que somam 154 tokens reportados.

**Decisões**

- Preservados o ADR-065, o orçamento de USD 10, STOP e a verificação assinada M12/M13. Ausência de fallback e retries automáticos.

**Validações**

- 42 testes direcionados e bin/check.sh passaram. Na suíte de 796 casos, 784 passaram e sete foram pulados. Os cinco casos M11/M14 bloqueados pelo sandbox passaram na repetição local isolada.
- O launcher confirmou presença da variável e isolamento para os dois alvos. A inspeção do perfil de referência não consultou o catálogo nem fez inferência.

**Riscos/limites**

- O preflight bloqueia a preparação científica enquanto a política assinada da rota e o teto financeiro por chamada não forem comprovados.

**Próximos passos**

- Fornecer atestação efetiva da implantação e revalidar o preflight antes de submeter um novo plano à autorização.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `bin/run-omniroute-luna.sh` | `-` | `14243f149a9c` |
| added | `control/fixtures/omniroute-luna-diagnostics.json` | `-` | `318cf779a9da` |
| added | `control/test_omniroute_luna_launcher.py` | `-` | `207514d8ef6c` |
| added | `docs/contracts/omniroute-luna-transport.md` | `-` | `b9f4305b7ad0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `43ccbd093a5d` | `41380738fc6b` |
| modified | `PLANS.md` | `a66293515f37` | `6d3eb38445ab` |
| modified | `control/test_amkl_luna_20128.py` | `b1d9d5ed0aae` | `9fdb40091ff3` |
| modified | `control/test_amkl_luna_local.py` | `88184bfe5f9c` | `aa03fc8e3de6` |
| modified | `docs/amkl-omniroute-luna-local.md` | `70ca45466215` | `d719b3a071da` |
| modified | `docs/decisions.md` | `173d95f9155e` | `c8d8c4f2ca37` |
| modified | `scripts/ai_context.py` | `b305f0e58195` | `542e716e3aed` |

### 2026-12-09T05:55:59Z — Documentar o diagnóstico Luna com o tutorial do operador

- Session ID: `session-929cbf084e034afe8c8a`
- Fingerprint final: `d83c08179e8bb25288ee62c4b9e2847c04404876e4d4d57f4c6b7568c6a041ed`
- Git final: `7ef55a42c862`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- Transforma o registro do operador em um tutorial para carregar a variável uma vez, diagnosticar texto e JSON Schema nos dois modelos e inspecionar o runner isolado.

**Validações**

- Quatro blocos Bash passaram na verificação de sintaxe. Quatro POSTs de exemplo passaram com curl contra servidor fictício em loopback privado, sem contato com OmniRoute e com credencial fictícia. bin/check.sh passou.

**Riscos/limites**

- Diagnósticos manuais verificam conectividade e formato curto. A execução científica segue condicionada à política assinada e ao teto financeiro efetivo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/amkl-omniroute-luna-local.md` | `d719b3a071da` | `0e1ac4812dc3` |
| modified | `docs/contracts/omniroute-luna-transport.md` | `b9f4305b7ad0` | `6aded976cb22` |

### 2026-12-09T06:25:13Z — Implementa o perfil exploratório Luna (ADR-066), opt-in, sem política nem recibos assinados

- Session ID: `session-53526d00fdb67aac819a`
- Fingerprint final: `ce3451508981dfa1209fd20bcc053d00c4afd30283646906e26f4f3a7929332d`
- Git final: `d40cde05c5d5`; status relevante: 10 item(ns)
- Delta factual: 2 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Seleção version 5 com generation_control luna_exploratory_unattested; admissão sem OPTIONS assinado; identidade somente reportada; custo observado null; declaração financeira do operador vinculada ao hash do plano; schema de recibo e exemplo YAML.

**Decisões**

- ADR-065 e o perfil v4 permanecem intactos. A reserva M12 e os USD 10 são contabilidade e autorização do operador, não limite imposto pelo provedor.

**Validações**

- 812 testes de regressão OK (6 skipped, pré-existentes), 13 novos testes do perfil exploratório e bin/check.sh OK. Nenhuma inferência real.

**Riscos/limites**

- Sem atestação, o gateway pode servir outro modelo sem prova; a declaração financeira do operador não é verificável pelo LOOP e ainda está nula no exemplo, o que bloqueia o preflight.

**Próximos passos**

- O operador preenche operator_financial_declaration conforme a conta; então prepare --amkl-cycles 3, preflight e autorização por hash.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_amkl_luna_exploratory.py` | `-` | `93eb56c45471` |
| added | `docs/examples/amkl-inference-omniroute-luna-exploratory.yaml` | `-` | `9bdbabce985e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `72f9141ca970` | `f3660ac829f3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `4f103752d523` | `00fa098493eb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `41380738fc6b` | `0e542a641df5` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `8c1848aedaf7` | `e4970ef2f789` |
| modified | `PLANS.md` | `6d3eb38445ab` | `69436d128a5c` |
| modified | `config/schemas/inference-receipt.schema.json` | `1c07aaa133c0` | `53088aa4c0fe` |
| modified | `docs/decisions.md` | `c8d8c4f2ca37` | `2429c23524d1` |
| modified | `scripts/local_loopback_full_cycle.py` | `d73a328cd314` | `f8163fb864e5` |

### 2026-12-09T06:29:44Z — Restringe a identidade reportada do perfil exploratório às duas correspondências observadas

- Session ID: `session-91885950982936dc0278`
- Fingerprint final: `2d4edd9c01594bdc01cf9925f20508e28854f83b0f577f65dc716f2c9a412bde`
- Git final: `d40cde05c5d5`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- O perfil v5 aceita apenas gpt-6-luna e gpt-5.6-luna nativos para os respectivos alvos, sem prefixo, caixa, sufixo ou troca entre alvos; matriz de testes.

**Validações**

- 117 testes dos módulos Luna, M12.5 e provedores OK; a regressão completa de 812 testes precede este ajuste, que só afeta o perfil exploratório.

**Riscos/limites**

- A declaração financeira do operador continua nula e bloqueia o preflight.

**Próximos passos**

- Aguardar a declaração e então preparar o plano de três ciclos.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `00fa098493eb` | `0bf78ba251c3` |
| modified | `control/test_amkl_luna_exploratory.py` | `93eb56c45471` | `4013527243df` |

### 2026-12-09T06:34:05Z — Registra a declaração financeira do operador e prepara a entrada dos triângulos; prepare bloqueado pela política matemática atestada

- Session ID: `session-464bb0d61d5ac7848f0a`
- Fingerprint final: `96c2ea694f01a8e0142692ed2e5b846bc055d795d49e3de9c841268aaa57a78e`
- Git final: `d40cde05c5d5`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- operator_financial_declaration preenchida no YAML exploratório conforme autorização expressa do operador em 2026-12-09; PDF, TeX e source.zip preparados fora do repositório com hashes.

**Validações**

- Texto do PDF coincide com o do TeX recompilado; inspect-luna pelo launcher só exibia a declaração como bloqueio antes do preenchimento. Nenhuma inferência real.

**Riscos/limites**

- prepare exige math-policy atestada com formalização Lean revisada por humano identificado e hashes de fonte; não há como registrá-la sem enunciar o resultado nem fabricar o revisor.

**Próximos passos**

- Decisão do operador sobre a política matemática antes de prepare --amkl-cycles 3.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `docs/examples/amkl-inference-omniroute-luna-exploratory.yaml` | `9bdbabce985e` | `669ee2ce022f` |

### 2026-12-09T06:50:29Z — Prepara o plano de três ciclos da Condição C com a política matemática atestada e executa o preflight

- Session ID: `session-9ca4d9a25f415d9ea5b1`
- Fingerprint final: `6f41fea558a234810c1d47c413bb8271cbad94c1cd48fa46f29a521eff144d6a`
- Git final: `d40cde05c5d5`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- math-policy.json com formalização de especificação aprovada pelo revisor human:victor-de-oliveira; amkl.json mode complete, Lean 4.28.0; tentativa attempt-9dcdf875-e673-4f1f-949c-89e68c4a6d1d com plano b66c62e300a596aec119724ceb64c996f20700041c5b9da12cf2962242e41fc3; declaração YAML aceita como data não citada.

**Validações**

- 814 testes OK (6 skipped), prepare e preflight pelo launcher com configuration_ready true e sem bloqueios. Nenhuma inferência real.

**Riscos/limites**

- Sem atestação criptográfica; custo observado desconhecido; a certificação da formalização existencial não prova a solução; execução depende da autorização do hash.

**Próximos passos**

- Autorização do hash e do prazo UTC, então run pelo launcher.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `e4970ef2f789` | `12108de0c698` |
| modified | `control/test_amkl_luna_exploratory.py` | `4013527243df` | `bec945d8d6c6` |

### 2026-12-09T06:57:47Z — Execução real autorizada do plano dos triângulos: bloqueada no ciclo 0 após 4 chamadas

- Session ID: `session-fd32cbf55747986a2757`
- Fingerprint final: `6f41fea558a234810c1d47c413bb8271cbad94c1cd48fa46f29a521eff144d6a`
- Git final: `d40cde05c5d5`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Run pelo launcher canônico com o hash autorizado e prazo 14:53:35Z; 4 chamadas de produção, SynthesisError ao construir o candidato (alvo de replace em linguagem natural). Relatório parcial fora do repositório.

**Validações**

- Ledger com 4 reservas reconciliadas e nenhuma aberta; STOP não acionado; nenhuma credencial nos artefatos.

**Riscos/limites**

- Tentativa não recuperável e não retomável; os agentes trataram o manuscrito como edição editorial e não atacaram a classificação; sem atestação criptográfica.

**Próximos passos**

- Decisão do operador sobre nova tentativa com identidade nova, após tratar a validação de alvos de proposta.

### 2026-12-09T07:26:07Z — ADR-067: triagem de propostas antes da admissão na síntese; nova tentativa preparada

- Session ID: `session-479151ed28736a7fe2f9`
- Fingerprint final: `46f4545c20296cd216ad996b119b7a683930d3d216b7e1523b85689b954cecce`
- Git final: `d40cde05c5d5`; status relevante: 12 item(ns)
- Delta factual: 1 adicionados, 4 modificados, 0 removidos

**Mudanças**

- screen_proposals/rejections em M7Pipeline, build repete a triagem, runner usa a triagem; fixture W41 sanitizada; ADR-067 e PLANS

**Validações**

- 821 testes OK (6 skipped), bin/check.sh success, preflight da nova tentativa sem bloqueios

**Riscos/limites**

- annotate ainda grava o valor no arquivo-alvo existente; prompts não informam o formato de target; nenhuma inferência executada

**Próximos passos**

- Autorização humana do novo hash antes de qualquer execução

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr067_proposal_screening.py` | `-` | `1d3d1f803305` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `e73a96cbee60` | `506090240d7a` |
| modified | `PLANS.md` | `69436d128a5c` | `50426ef4ae81` |
| modified | `docs/decisions.md` | `2429c23524d1` | `658592ddb382` |
| modified | `scripts/local_loopback_full_cycle.py` | `f8163fb864e5` | `77c8e55829df` |

### 2026-12-09T07:42:08Z — ADR-068: objetivo científico, contrato de target e annotate não destrutivo; nova tentativa preparada

- Session ID: `session-ef90b143746f36a22931`
- Fingerprint final: `21056730985fdacbd417d4936d1fbdd32ea9934d6619926d01eb4692cb70c578`
- Git final: `d40cde05c5d5`; status relevante: 15 item(ns)
- Delta factual: 2 adicionados, 5 modificados, 0 removidos

**Mudanças**

- scientific_brief.py no prompt roteado; ativação de W31-W33/W21/W22 desde o ciclo 0; candidate_edit_scope compartilhado com a triagem; annotate vai para evidence/annotations; ADR-068 e PLANS

**Validações**

- 832 testes OK (6 skipped), bin/check.sh success, preflight sem bloqueios; plano anterior bloqueado por control/STOP sem apagar registros

**Riscos/limites**

- gate correctness_math fail-closed: sem certificação Lean do claim o ciclo termina gates_failed; nenhuma inferência executada

**Próximos passos**

- Autorização humana do novo hash antes de qualquer execução

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `-` | `dcd23240a584` |
| added | `control/test_adr068_scientific_alignment.py` | `-` | `81727a40bc8e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `8a83e5eb3ad0` | `fff3e48b1fdb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `506090240d7a` | `520649e33af6` |
| modified | `PLANS.md` | `50426ef4ae81` | `adbafcd2db62` |
| modified | `docs/decisions.md` | `658592ddb382` | `1618d30fd3e5` |
| modified | `scripts/local_loopback_full_cycle.py` | `77c8e55829df` | `f131c0da408d` |

### 2026-12-09T07:49:18Z — Execução real do plano a2606fba: bloqueada no ciclo 0 após 2 chamadas (W32 schema_invalid)

- Session ID: `session-31bb7438090cb3f135e9`
- Fingerprint final: `21056730985fdacbd417d4936d1fbdd32ea9934d6619926d01eb4692cb70c578`
- Git final: `d40cde05c5d5`; status relevante: 15 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Run autorizada pelo launcher canônico; W31 válido sem lean_proofs; W32 emitiu requested_validations acima do limite do schema; InferenceOutputError não recuperável; registros preservados

**Validações**

- Ledger: 3 reservas reconciliadas (2 inferências + 1 inspeção Lean), nenhuma aberta; STOP não acionado

**Riscos/limites**

- Contrato de requested_validations (maxLength) não declarado no brief; tentativa não retomável; nenhuma certificação Lean

**Próximos passos**

- Decisão do operador sobre nova tentativa

### 2026-12-09T08:12:14Z — ADR-069: contrato derivado do schema, contenção de falha individual e responsabilidade de produção formal; nova tentativa preparada

- Session ID: `session-f389906e665d7ea1f2de`
- Fingerprint final: `7156f276f0fb9a40a454608416ec11056854a7f520da985587138d26efd82d01`
- Git final: `d40cde05c5d5`; status relevante: 19 item(ns)
- Delta factual: 2 adicionados, 7 modificados, 0 removidos

**Mudanças**

- schema_contract.py; InferenceSchemaRejected; mark_failed no executor roteado; consolidação e revisão AMKL liquidam papéis FAILED; brief de produtores formais

**Validações**

- 843 testes OK (6 skipped), bin/check.sh success, preflight sem bloqueios

**Riscos/limites**

- gate correctness_math fail-closed inalterado; nenhuma inferência executada

**Próximos passos**

- Autorização humana do novo hash

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/schema_contract.py` | `-` | `92094735cecd` |
| added | `control/test_adr069_failure_containment.py` | `-` | `9c030f4c6fba` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `f07f6484a515` | `7ef42396e98b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `fff3e48b1fdb` | `7e125dd78557` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `0bf78ba251c3` | `a10f8b1ea0d5` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `84d7f8b8667b` | `489a9a2f8023` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `dcd23240a584` | `c5259258e17c` |
| modified | `PLANS.md` | `adbafcd2db62` | `27b23a9408d4` |
| modified | `docs/decisions.md` | `1618d30fd3e5` | `5f4c04d2bada` |

### 2026-12-09T08:17:15Z — Execução real do plano 9d7a2809: gates_failed no ciclo 0 após 6 chamadas

- Session ID: `session-4b5e0fb3270a3741457f`
- Fingerprint final: `7156f276f0fb9a40a454608416ec11056854a7f520da985587138d26efd82d01`
- Git final: `d40cde05c5d5`; status relevante: 19 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- W11 schema_invalid contido (ADR-069); W31-W33 propuseram 3 lean_proofs inelegíveis (locator fora de evidence_locators); gates técnicos reprovam por entrypoint LaTeX inexistente (latex-source/paper.tex); correctness_math reprovado

**Validações**

- Ledger sem reservas abertas; STOP não acionado; 6 recibos

**Riscos/limites**

- Entrada usa latex-source/triangulos_inteiros_artigo_base.tex, que nenhum entrypoint de gates aceita; acoplamento locator/claim não comunicado ao modelo; nenhuma certificação

**Próximos passos**

- Decisão do operador

### 2026-12-09T10:53:17Z — ADR-070: entrada normalizada (paper.tex), restrições relacionais de lean_proofs, vinculação da certificação, orçamento de entrada do W31 e ensaio operacional integral offline; nova tentativa preparada sem inferência

- Session ID: `session-a8fc3b6e37e50a90aad2`
- Fingerprint final: `726dee4614b88a0ccb5cdff9658a74b1b158594117ada678e0f0ea12d41531b9`
- Git final: `d40cde05c5d5`; status relevante: 27 item(ns)
- Delta factual: 2 adicionados, 12 modificados, 0 removidos

**Mudanças**

- scientific_brief/schema_contract/claim_source/amkl.evidence; control/test_adr070_input.py e test_adr070_rehearsal.py; fixtures de integração Lean alinhadas a ADR-067/068

**Validações**

- regressão 850 OK com Lean; integrações Lean (6 módulos) OK; bin/check.sh success; preflight sem bloqueios

**Riscos/limites**

- edições de arquivo tornam o candidato incertificável (correctness_math fail-closed); estimativa de entrada do W31 com folga de ~500 bytes; matemática do alvo não demonstrada

**Próximos passos**

- Autorização humana do novo hash

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr070_input.py` | `-` | `8ef2b049da03` |
| added | `control/test_adr070_rehearsal.py` | `-` | `48dd788d6239` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py` | `eac5275020ac` | `e89b23c088f7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/claim_source.py` | `63ae29de8406` | `09ad64b1c3a4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/schema_contract.py` | `92094735cecd` | `b56c55ee1932` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `c5259258e17c` | `8f31844bbe99` |
| modified | `PLANS.md` | `27b23a9408d4` | `60b6015a7053` |
| modified | `control/amkl_continuity_integration.py` | `a657cef67a49` | `d37caadf3122` |
| modified | `control/amkl_cumulative_integration.py` | `20d2d4a723b8` | `13613cdbfd3a` |
| modified | `control/amkl_operational_integration.py` | `2d4940c8b99d` | `f1d0fecd59c4` |
| modified | `control/test_adr068_scientific_alignment.py` | `81727a40bc8e` | `44db3c6d35a2` |
| modified | `control/test_adr069_failure_containment.py` | `9c030f4c6fba` | `56798297e8ed` |
| modified | `control/test_amkl_study.py` | `58972c515a8c` | `898005e7078f` |
| modified | `docs/decisions.md` | `5f4c04d2bada` | `839fb8d450b4` |

### 2026-12-09T12:49:19Z — ADR-071: remove do prompt de geração gerenciada o schema-envelope duplicado (3.219 bytes/papel); auditoria do orçamento de entrada; 854 testes OK; plano 6b69e048 inalterado; elevar max_input_tokens pendente de decisão

- Session ID: `session-955f9397d6ad06cc4811`
- Fingerprint final: `56755fee566c3de8c17315cca555a2b8070780ea7f82f82d8a50f0be36c69e64`
- Git final: `d40cde05c5d5`; status relevante: 28 item(ns)
- Delta factual: 1 adicionados, 3 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr071_input_budget.py` | `-` | `9e43d69fe113` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `7e125dd78557` | `8d6e203862a9` |
| modified | `PLANS.md` | `60b6015a7053` | `d382e7b47d3e` |
| modified | `docs/decisions.md` | `839fb8d450b4` | `e9c2652bcd01` |

### 2026-12-09T13:48:56Z — ADR-071: max_input_tokens 49152, reservas recalculadas, plano vincula implementation_sha256; nova tentativa 9ecf26db preparada, preflight sem bloqueios; regressao OK

- Session ID: `session-7fdcd72549cefce30e82`
- Fingerprint final: `24cfa7248c08f5404091e7c68904210807f85d1630960ac1b68f17cfc6eba320`
- Git final: `d40cde05c5d5`; status relevante: 28 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `PLANS.md` | `d382e7b47d3e` | `3d1a9a5178ac` |
| modified | `control/test_adr071_input_budget.py` | `9e43d69fe113` | `5323894d4ad6` |
| modified | `docs/decisions.md` | `e9c2652bcd01` | `ec123867c08c` |
| modified | `docs/examples/amkl-inference-omniroute-luna-exploratory.yaml` | `669ee2ce022f` | `fd62e6778111` |
| modified | `scripts/local_loopback_full_cycle.py` | `f131c0da408d` | `fbb171002dd2` |

### 2026-12-09T14:35:25Z — Execucao real attempt-9ecf26db (plano c8c72f3a): bloqueada na 1a chamada (W31, ciclo 0) por InferenceBackendError 'local backend closed the connection' 57 ms apos ADMITTED; reserva r-e876cddf UNCERTAIN, sem recibo, sem resposta; sem listener em 20128 apos o bloqueio; nao retomada

- Session ID: `session-bed33a88dae2a4f03c87`
- Fingerprint final: `97000660b78b28ca1e0f0ae282193a07057af987540a1f443fed1f037a966912`
- Git final: `d40cde05c5d5`; status relevante: 28 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `control/test_amkl_study.py` | `898005e7078f` | `b528d3e4d0ac` |

### 2026-12-09T15:21:25Z — ADR-072: verificacao autenticada do catalogo OmniRoute no preflight e antes de cada reserva (gateway_unavailable, sem reserva/despacho/retry); regressao OK; nova tentativa 9efcad9c hash 52c25357 preparada; preflight nao pronto: gateway indisponivel (timeout)

- Session ID: `session-9fcb8376c04c78abf377`
- Fingerprint final: `7892004fcdda4e64b53e5b489dddd5815775a31fccafb2433bc374ba9ad6e60a`
- Git final: `d40cde05c5d5`; status relevante: 31 item(ns)
- Delta factual: 1 adicionados, 8 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr072_gateway_availability.py` | `-` | `f10397cc98d8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `a10f8b1ea0d5` | `c6b090218751` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `0e542a641df5` | `4ad35bf03108` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `67081b135093` | `73a3f4a4da92` |
| modified | `PLANS.md` | `3d1a9a5178ac` | `bc5bd5d8d56d` |
| modified | `control/test_amkl_luna_exploratory.py` | `bec945d8d6c6` | `f60c0fac1260` |
| modified | `control/test_amkl_luna_local.py` | `aa03fc8e3de6` | `5d20a7e82577` |
| modified | `docs/decisions.md` | `ec123867c08c` | `e03d2b219947` |
| modified | `scripts/local_loopback_full_cycle.py` | `fbb171002dd2` | `1dfbb9697df3` |

### 2026-12-09T15:26:14Z — Execucao real attempt-9efcad9c (plano 52c25357): 8 chamadas Luna (W31,W32,W33,W21,W22,W11,W41,W51) todas stop, 0 rejeitadas, ledger sem reserva aberta; bloqueada em SynthesisError 'blocked department cannot synthesize': pacotes S20 (W22) e S30 (W33) blocked pela regra M6 de dependency_review para propostas tecnicas (annotate com technical_effect_possible=true); W31/W32 propuseram 1 lema limite cada, 0 admitidos, extratos nao revisados em duplicidade; alvo existencial nao tentado; nao retomada

- Session ID: `session-3c8b3662b76a9081f517`
- Fingerprint final: `7892004fcdda4e64b53e5b489dddd5815775a31fccafb2433bc374ba9ad6e60a`
- Git final: `d40cde05c5d5`; status relevante: 31 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

### 2026-12-09T16:50:49Z — ADR-073: schema do modelo restrito a no_op para W11,W21,W22,W33,W41,W51 sob politica matematica congelada (causa do bloqueio M6 em 9efcad9c); brief no_op; fixtures de integracao ajustadas; regressao 885 OK, integracoes Lean OK; nova tentativa attempt-28c72eb5 plano 73474f79, preflight passou, sem inferencia

- Session ID: `session-e0f80dd6b96a442de8b5`
- Fingerprint final: `22a718679e49911157de7275fe5894e6b4b698735339fb2732f9aacaa863746d`
- Git final: `d40cde05c5d5`; status relevante: 33 item(ns)
- Delta factual: 1 adicionados, 9 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr073_editorial_no_op.py` | `-` | `97f0cb3c645d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `c6b090218751` | `f515862b0231` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `8f31844bbe99` | `9dd5a1631a63` |
| modified | `PLANS.md` | `bc5bd5d8d56d` | `9f51a2371c61` |
| modified | `control/amkl_attestation_integration.py` | `96bee00d283a` | `06e89082feaf` |
| modified | `control/amkl_cumulative_integration.py` | `13613cdbfd3a` | `4e95b69a16ff` |
| modified | `control/amkl_operational_integration.py` | `f1d0fecd59c4` | `305b4a13f109` |
| modified | `control/test_adr070_rehearsal.py` | `48dd788d6239` | `79d7ef562dd2` |
| modified | `control/test_amkl_study.py` | `b528d3e4d0ac` | `10453f0895b1` |
| modified | `docs/decisions.md` | `e03d2b219947` | `11c2f1ab5218` |

### 2026-12-09T16:57:03Z — Execucao real attempt-28c72eb5 (plano 73474f79): 8 chamadas, ledger reconciliado, bloqueada em SynthesisError: S30 blocked porque W32 propos operations (add) com technical_effect_possible=true sem dependency_review do S20; W31 produziu AMKL.FirstLegBound (a<=839, omega) mas extrato nao revisado (W21/W22 sem decisao de escopo); 0 lemas admitidos; editoriais no_op conforme ADR-073; nao retomada

- Session ID: `session-bf674667e3815655c25b`
- Fingerprint final: `22a718679e49911157de7275fe5894e6b4b698735339fb2732f9aacaa863746d`
- Git final: `d40cde05c5d5`; status relevante: 33 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

### 2026-12-09T18:05:21Z — ADR-074: W31,W32,W33 restritos a no_op para arquivos (lean_proofs preservado); tentativa 28c72eb5 bloqueada por W32 operations em S30; regressao 890 OK, integracoes Lean OK, check.sh ok; nova tentativa attempt-d3a6e3fe-d48e-425b-85f5-d87f49efd009 preparada, preflight ok, sem inferencia

- Session ID: `session-e4810ffb4ee7cc2e744a`
- Fingerprint final: `4262156702a776e6f5926802c6de017a5f1815bd8bb57b584023e75db4318759`
- Git final: `d40cde05c5d5`; status relevante: 34 item(ns)
- Delta factual: 1 adicionados, 7 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr074_producer_no_op.py` | `-` | `2218cf14e034` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `f515862b0231` | `491a4ab5f547` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `9dd5a1631a63` | `b7f6e3921931` |
| modified | `PLANS.md` | `9f51a2371c61` | `c550152884e1` |
| modified | `control/amkl_attestation_integration.py` | `06e89082feaf` | `2513973f1738` |
| modified | `control/amkl_operational_integration.py` | `305b4a13f109` | `75a0b97c1b0e` |
| modified | `control/test_adr073_editorial_no_op.py` | `97f0cb3c645d` | `faabf0903333` |
| modified | `docs/decisions.md` | `11c2f1ab5218` | `bf899bdc74cf` |

### 2026-12-09T18:10:36Z — Execucao real attempt-d3a6e3fe (plano ba40d6e1): 8 chamadas, todos os departamentos complete, todos os trabalhadores no_op; bloqueada em SynthesisError 'proposal dependency is absent' porque W11 declarou dependencies=['S20'] (nome de departamento, nao id de proposta); W31/W32 produziram 1 prova cada; nao retomada

- Session ID: `session-052adb88c191aab553e1`
- Fingerprint final: `4262156702a776e6f5926802c6de017a5f1815bd8bb57b584023e75db4318759`
- Git final: `d40cde05c5d5`; status relevante: 34 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

### 2026-12-09T20:02:04Z — ADR-075: dependencies/requested_validations/affected_claims de revisores pelo protocolo; W21/W22 respondem em scope_reviews (approve/reject/abstain); regressao 900 OK, integracoes Lean OK, check.sh ok; nova tentativa attempt-ac333fd6-ec8b-4cf4-b41f-7d002e87818b preparada, preflight ok, sem inferencia

- Session ID: `session-709c4dd7f107f0319236`
- Fingerprint final: `8c4293fb2fdfade880c2d940d547f7fa013755d1edead8e50278e09b3e7aa5d3`
- Git final: `d40cde05c5d5`; status relevante: 38 item(ns)
- Delta factual: 1 adicionados, 15 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr075_review_contract.py` | `-` | `a761604c5789` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py` | `e89b23c088f7` | `4609da960c14` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `7ef42396e98b` | `7088e9462451` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `491a4ab5f547` | `b1ff39b07aa9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `b7f6e3921931` | `4b286e7329d4` |
| modified | `PLANS.md` | `c550152884e1` | `eba0fae463da` |
| modified | `config/schemas/agent-proposal.schema.json` | `6f7c1d326c0a` | `58e4da72ebbf` |
| modified | `control/amkl_cumulative_integration.py` | `4e95b69a16ff` | `c187a515ac71` |
| modified | `control/amkl_operational_integration.py` | `75a0b97c1b0e` | `6ada5b6d3562` |
| modified | `control/fixtures/m4/agent_task.json` | `29b4e1a642d3` | `d8332b699469` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `a39f01b56788` | `1b5f79ab63f1` |
| modified | `control/test_adr070_rehearsal.py` | `79d7ef562dd2` | `2bca2a133bfc` |
| modified | `control/test_adr073_editorial_no_op.py` | `faabf0903333` | `d858a857ec42` |
| modified | `control/test_adr074_producer_no_op.py` | `2218cf14e034` | `7de471b34f85` |
| modified | `control/test_amkl_study.py` | `10453f0895b1` | `848453e51814` |
| modified | `docs/decisions.md` | `bf899bdc74cf` | `14a4b28ee4b5` |

### 2026-12-10T01:45:04Z — Consolidação local com leitores seguros de journals e orçamento de geração reconciliado

- Session ID: `session-298643701ecaf19ca47b`
- Fingerprint final: `2ae24d4c91228bb8924fb4f60f0fd7a34bce468753111d1ba2d9473bf0576baf`
- Git final: `95eb43eb56c5`; status relevante: 0 item(ns)
- Delta factual: 3 adicionados, 11 modificados, 0 removidos

**Mudanças**

- ADR-076 recupera validação de journals e leitura em fluxo do PR 55.
- ADR-077 vincula limites efetivos e prazo sem ampliar autorização.

**Decisões**

- O checkout consolidado tem Git próprio. Evidência experimental permanece local e vinculada à origem.

**Validações**

- 66 testes locais direcionados passaram. Os bytes do guia reservado e os vínculos do plano preservado foram verificados.

**Riscos/limites**

- A identidade do código corrigido difere da identidade congelada no plano preservado. O preflight bloqueia esse plano antes do backend.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/journal_io.py` | `-` | `f0eb1ad3e673` |
| added | `control/test_journal_readers.py` | `-` | `56a9c3555a4d` |
| added | `docs/OMNIROUTE_INFERENCE_GUIDE.md` | `-` | `e3b0c44298fc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `1388e957a7df` | `e9d30afb47b6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `12108de0c698` | `61f2e52aa63d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `73a3f4a4da92` | `94a4080349da` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `489a9a2f8023` | `f571883d0f1e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/store.py` | `a23cf5cd9304` | `00e06f1174ef` |
| modified | `PLANS.md` | `eba0fae463da` | `bf616e050c29` |
| modified | `README.md` | `22f86c300c9c` | `079557ce89d1` |
| modified | `SECURITY.md` | `59f7a15c5cd8` | `ed3d0468be15` |
| modified | `control/test_amkl_luna_20128.py` | `9fdb40091ff3` | `410bb931fb39` |
| modified | `docs/decisions.md` | `14a4b28ee4b5` | `24134aa452fd` |
| modified | `scripts/local_loopback_full_cycle.py` | `1dfbb9697df3` | `a0362f4d218b` |

### 2026-12-10T04:57:20Z — ADR-075: correções direcionadas na validação de claims e na precedência da revisão estruturada

- Session ID: `session-6152aad9d6a4fd43a172`
- Fingerprint final: `5ab0ffba37c6911d85fa35741027f8f46bc6b804bd6886dc9331d55fa3384691`
- Git final: `c7fb59d8699f`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Validação canônica de affected_claims antes da comparação com os claims autorizados pelo harness.
- scope_reviews presente tem autoridade na coleta e no vínculo de evidência; leitura legada somente na ausência do campo.

**Validações**

- 34 testes locais direcionados em ADR-069, ADR-075 e contratos AMKL passaram. Os casos de rejeição confirmaram receipt reconciliado e isolamento entre papéis.

**Riscos/limites**

- A validação se restringe aos caminhos afetados e usa backend simulado. A execução científica depende de autorização própria.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py` | `4609da960c14` | `1fb588fa3903` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `7088e9462451` | `501760ded1d0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `b1ff39b07aa9` | `7d6fd027d030` |
| modified | `control/test_adr069_failure_containment.py` | `56798297e8ed` | `87c1e7bdac63` |
| modified | `control/test_adr075_review_contract.py` | `a761604c5789` | `49b77987e5c0` |
| modified | `control/test_amkl_contracts_postpilot.py` | `869daf3daf37` | `55a018fab115` |

### 2026-12-10T13:24:28Z — ADR-078: adaptação local do conteúdo de inferência aos arquivos de cada etapa

- Session ID: `session-fa17ba72d9f56ea7d39a`
- Fingerprint final: `b3fc811a9609f9528a182f151b1219e850d58f093c9bea12221dbf6633a62236`
- Git final: `a4ae47921fdb`; status relevante: 15 item(ns)
- Delta factual: 86 adicionados, 15 modificados, 0 removidos

**Mudanças**

- O runtime decodifica um objeto JSON direto ou em um único bloco JSON e usa os compositores canônicos de proposta, pacote e parecer.
- O smoke S10 compõe DepartmentPacket a partir da tarefa validada; handoffs M6 e M8 conferem receipt e schema antes de usar o documento.

**Validações**

- 151 testes selecionados offline: 150 passaram e 1 foi pulado. bin/check.sh, git diff --check e referências locais passaram.

**Riscos/limites**

- A validação usou respostas simuladas e não incluiu nova chamada live ao OmniRoute.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/templates-entrada.md` | `-` | `06f1adb780dd` |
| added | `input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `164af122f0a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `26c4895a9558` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `-` | `dc93a24029f2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `-` | `461def203733` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `-` | `2ee0a93dee8e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `-` | `ea31c2793102` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `-` | `8c36e3ea25e5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `-` | `c678a7e34e9e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `-` | `66f5d6d2a6ab` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `-` | `854934a64ae0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `-` | `3c48da76c4a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `-` | `0588bfa650a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `-` | `cf8dce421cb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `-` | `9b8c02d0dfa5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `-` | `4d3d7071c99f` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `-` | `4d355a126e38` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `-` | `162ed11152ba` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `-` | `49379aa93856` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `-` | `efff22dd1810` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `-` | `f9228cea7abf` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `-` | `850af2b8d765` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `-` | `87166f6e2a6a` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `-` | `e64d84746070` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `-` | `6d1a822daad4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `-` | `ec5a1ebcd7ca` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `-` | `d4ac4aa981de` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `-` | `be7af3ac8ff1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `-` | `972929226bb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `-` | `902377791bc4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `-` | `50a2c40ab3ad` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `-` | `a96174c2d8fe` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `-` | `235dd80de607` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `-` | `61190b3c62b5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `-` | `285c0e47f450` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `-` | `636d3ce4d7a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `-` | `9a58a0e027f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `-` | `6a2d9ccb1f2c` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `-` | `cd70b4553114` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `-` | `033e24d66a53` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `-` | `379ed1074542` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `-` | `ede3c466919b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `-` | `dd19b7227a10` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `-` | `deee358a793d` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `-` | `c71be17e4ef0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `-` | `04326435eee4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `-` | `6eec116240c5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `-` | `4c36824267da` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `-` | `6a0701a384f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `-` | `a49f1362bbf6` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `-` | `e7ed4dd8ef86` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `-` | `8f5f4388e9ef` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `-` | `e4d1ac474059` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `-` | `9ec2d4eedc73` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `-` | `9e12eaa7a653` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `-` | `b4b31330300e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `-` | `4a2decdb7ff3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `-` | `57a0b96e15b7` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `-` | `95c70e79a10b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `-` | `4c6526c99553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `-` | `7e34784969c0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `-` | `c6a2db8a48bc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `-` | `cb946f2c6569` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `8d6e203862a9` | `3ac79c404b5e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `7d6fd027d030` | `bc250c92c833` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `ad4b7c9f4a8d` | `f57b9af98c1a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `11f54185376b` | `e08a7a88e50a` |
| modified | `PLANS.md` | `bf616e050c29` | `f8a26bdcb1e0` |
| modified | `README.md` | `079557ce89d1` | `d21ec85613b5` |
| modified | `control/test_adr075_review_contract.py` | `49b77987e5c0` | `be2786b044fe` |
| modified | `control/test_m1251_dual_execution.py` | `192cb9928c89` | `1d702e076da3` |
| modified | `control/test_m125_inference_routing.py` | `2693c990c3be` | `b7f794b00d86` |
| modified | `control/test_m131_routed_evaluation.py` | `5397a6395a7a` | `91c14adf9b72` |
| modified | `control/test_m6_official_smoke.py` | `d41c33840b9b` | `5e1c4b4f0dec` |
| modified | `docs/OMNIROUTE_INFERENCE_GUIDE.md` | `e3b0c44298fc` | `fa0a33d97b3b` |
| modified | `docs/contracts/omniroute-luna-transport.md` | `6aded976cb22` | `18d66d42b196` |
| modified | `docs/decisions.md` | `24134aa452fd` | `a12cfa1c1576` |
| modified | `docs/m6-official-smoke.md` | `50c6f73e8cd6` | `a3426207f4a4` |

### 2026-12-10T13:55:11Z — ADR-079: início direto, contabilização sem teto e separação dos modelos Luna

- Session ID: `session-73765b0ddfaac64c4b43`
- Fingerprint final: `77051ad51525758656fb0343c00140466d61383b94585b50df62595156a41099`
- Git final: `a4ae47921fdb`; status relevante: 40 item(ns)
- Delta factual: 1 adicionados, 34 modificados, 0 removidos

**Mudanças**

- Novas tentativas de qualquer provedor não exigem política assinada, teto financeiro ou aprovação adicional. O comando de execução vincula a tentativa ao plano congelado.
- Workers usam chatgpt/gpt-6-luna. Jurados cegos e meta-revisor usam chatgpt/gpt-5.6-luna em grupo distinto, sem fallback para o modelo de produção.

**Validações**

- 325 testes offline aprovados e 5 pulados. bin/check.sh, bash -n bin/start-prime.sh e git diff --check aprovados.

**Riscos/limites**

- Nenhuma inferência real foi despachada nesta alteração.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/amkl-inference-omniroute-luna-direct.yaml` | `-` | `6006fcad3583` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `e9d30afb47b6` | `65302caaaf21` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `5f25fcef63f5` | `adf76adb4bde` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `3ac79c404b5e` | `f665871e04fb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `bc250c92c833` | `1d6c338454ba` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `4ad35bf03108` | `5e2060db69ff` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `61f2e52aa63d` | `719c6ff8564b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/m6_smoke.py` | `f57b9af98c1a` | `536861f33a4c` |
| modified | `AGENTS.md` | `b76b5777c5e2` | `f18399a8c3bc` |
| modified | `PLANS.md` | `f8a26bdcb1e0` | `91a99d1f7d81` |
| modified | `README.md` | `d21ec85613b5` | `b89a38df0a26` |
| modified | `bin/start-prime.sh` | `c0bf8ecbd3a0` | `2c72ed92e408` |
| modified | `config/budgets.yaml` | `dc93a24029f2` | `0dfb7d457e20` |
| modified | `config/schemas/inference-receipt.schema.json` | `53088aa4c0fe` | `3e85c6b77dd9` |
| modified | `control/test_amkl_luna_exploratory.py` | `f60c0fac1260` | `59361ccde33e` |
| modified | `control/test_amkl_luna_local.py` | `5d20a7e82577` | `703403a2cde7` |
| modified | `control/test_local_loopback_full_cycle.py` | `abfef609c0e4` | `36cac8859420` |
| modified | `control/test_m11_commands.py` | `5eb6ceeefe28` | `a871f3c19b6c` |
| modified | `control/test_m1251_dual_execution.py` | `1d702e076da3` | `eb6b1447f599` |
| modified | `docs/OMNIROUTE_INFERENCE_GUIDE.md` | `fa0a33d97b3b` | `3c2d31f365d7` |
| modified | `docs/amkl-omniroute-luna-local.md` | `0e1ac4812dc3` | `787dd31378cb` |
| modified | `docs/contracts/omniroute-luna-transport.md` | `18d66d42b196` | `85f569608f94` |
| modified | `docs/decisions.md` | `a12cfa1c1576` | `5602062c222a` |
| modified | `docs/examples/amkl-inference-hybrid.yaml` | `80589a224aa6` | `08e3f11d0611` |
| modified | `docs/examples/amkl-inference-local.yaml` | `fe162fb6ebb0` | `6c110710a05e` |
| modified | `docs/examples/amkl-inference-remote.yaml` | `ecd845cdf5b6` | `177c202fe3a0` |
| modified | `docs/m6-official-smoke.md` | `a3426207f4a4` | `a9d580bc30be` |
| modified | `docs/runbook.md` | `8cfde4456864` | `a39e052024e8` |
| modified | `docs/templates-entrada.md` | `06f1adb780dd` | `0dd5ee637ee1` |
| modified | `scripts/ai_context.py` | `542e716e3aed` | `c935343de2b5` |
| modified | `scripts/amkl_study.py` | `fd4b208cbe3d` | `f5e4eb2b222a` |
| modified | `scripts/amkl_study_metrics.py` | `f00a6d8fee38` | `87e7b530136d` |
| modified | `scripts/article_loop_command.py` | `f847bdc092e9` | `68b75cc91b47` |
| modified | `scripts/local_loopback_full_cycle.py` | `a0362f4d218b` | `a47225490dff` |
| modified | `scripts/m6_official_smoke.py` | `dc8887c1d0e2` | `c1eb5f1c50bb` |

### 2026-12-10T14:08:19Z — Primeira execução real OmniRoute Luna do P2520 interrompida no gate matemático

- Session ID: `session-bda89a16146213979496`
- Fingerprint final: `77051ad51525758656fb0343c00140466d61383b94585b50df62595156a41099`
- Git final: `c57726e94b4b`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Base c57726e congelada na branch de inventário; execução na branch codex/primeira-execucao-verdadeira.

**Validações**

- Tentativa attempt-ce05d04b-6823-4cc7-b02a-9f04f29e8633: 8 chamadas reais GPT-6 Luna, 56100 tokens de entrada e 5023 de saída reportados; 12 operações totais no ledger, todas reconciliadas.
- PDF e ZIP conferidos por SHA-256. Ingestão, conversão de propostas, revisão de escopo, síntese, compilação e render concluídas. Lean verificou três lemas parciais.

**Riscos/limites**

- O gate correctness_math não encontrou certificação para o alvo registrado. Resultado gates_failed, estado CANDIDATE_BUILT; o júri Luna 5.6 não foi chamado. Tentativa encerrada e preservada.

### 2026-12-10T14:31:58Z — ADR-080: esforço formal explícito e parada antecipada sem submissão do alvo

- Session ID: `session-b7165998eceef0ca5113`
- Fingerprint final: `e4e919aa9e91a5379b66490924f5355b9eb718e71bae8789d5039d54462644a9`
- Git final: `c57726e94b4b`; status relevante: 11 item(ns)
- Delta factual: 0 adicionados, 11 modificados, 0 removidos

**Mudanças**

- W31–W33 recebem instruções de persistência, uso do histórico e registro do subobjetivo pendente. O runner AMKL avulso sem teto exige uma submissão elegível do alvo antes de S20.

**Validações**

- 78 casos aprovados em grupos offline. Os dois novos ensaios com Lean real e respostas simuladas confirmaram a parada com lemas parciais e a passagem de um enunciado equivalente. bin/check.sh e git diff --check aprovados.

**Riscos/limites**

- A checagem de submissão precede a certificação matemática. A tentativa real anterior foi preservada e não houve novo despacho de inferência.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `501760ded1d0` | `9c1315d75eec` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `4b286e7329d4` | `b0a107623790` |
| modified | `PLANS.md` | `91a99d1f7d81` | `f0c05f8ae768` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `1b5f79ab63f1` | `236a1ce6593c` |
| modified | `control/test_adr070_rehearsal.py` | `2bca2a133bfc` | `982b2928e4a5` |
| modified | `docs/decisions.md` | `5602062c222a` | `6a890eaa68c2` |
| modified | `prompts/immutable/W31.md` | `58fd5f6b892c` | `f896d54f9269` |
| modified | `prompts/immutable/W32.md` | `923a69dfe78f` | `aa17c2159056` |
| modified | `prompts/immutable/W33.md` | `21c984351d37` | `4cc8057e8f1a` |
| modified | `prompts/registry.json` | `48410b599a81` | `7aa00e22c51e` |
| modified | `scripts/local_loopback_full_cycle.py` | `a47225490dff` | `e96b6a4642dc` |

### 2026-12-10T14:46:35Z — ADR-081: reprodução offline P2520 validou a rota OmniRoute do W51 à entrega

- Session ID: `session-0f9c9dff7dd83e845f49`
- Fingerprint final: `bf7d261a2616ad1f2a7af843063b915e25c66cb3dfcdb29a5dda981d109fe33d`
- Git final: `c57726e94b4b`; status relevante: 11 item(ns)
- Delta factual: 0 adicionados, 4 modificados, 0 removidos

**Mudanças**

- A revisão de escopo recebe enunciado e proveniência; IDs continuam vinculados aos extratos integrais usados pelo Lean.

**Validações**

- Tentativa isolada attempt-e7072d17-f496-4db2-97bc-ce151cf30910. W51 idêntico byte a byte. Prova do alvo certificada por Lean real, 15 chamadas HTTP simuladas, 5 operações Lean, 20 reservas reconciliadas e M13 passou em CYCLE_COMPLETE.
- 81 testes de regressão aprovados. bin/check.sh e git diff --check aprovados.

**Riscos/limites**

- Júri e meta-revisão controlados. Nenhuma solicitação externa foi enviada e a execução real permaneceu congelada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `9c1315d75eec` | `b918f5cf6103` |
| modified | `PLANS.md` | `f0c05f8ae768` | `2449103ca6f1` |
| modified | `control/test_adr070_rehearsal.py` | `982b2928e4a5` | `b31ddfb2c60c` |
| modified | `docs/decisions.md` | `6a890eaa68c2` | `7d3eb0a6583c` |

### 2026-12-10T14:58:45Z — Execução real P2520 após ADR-081 parada na ausência de prova do W31

- Session ID: `session-fed58aeede53f9d8d7aa`
- Fingerprint final: `bf7d261a2616ad1f2a7af843063b915e25c66cb3dfcdb29a5dda981d109fe33d`
- Git final: `c57726e94b4b`; status relevante: 11 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- Tentativa attempt-29ee51ab-04f9-4760-8936-848585f356a7. Os dois modelos apareceram no catálogo. W31, W32 e W33 tiveram respostas reais GPT-6 Luna pelo OmniRoute. Três chamadas e uma operação Lean totalmente reconciliadas.

**Riscos/limites**

- W31 entregou lean_proofs vazio. O gate do ADR-080 bloqueou antes de S20; a projeção do ADR-081, o júri e a meta-revisão não foram exercitados em live nessa tentativa.

### 2026-12-10T15:12:37Z — ADR-082: revisões formais verificadas; P2520 real bloqueado após duas devolutivas

- Session ID: `session-cd47a01fbb9b1ba26940`
- Fingerprint final: `51007c141eaa136650f687aa9defb84b37bfb529d8c636ebcd9951fa64d49169`
- Git final: `c57726e94b4b`; status relevante: 13 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- W31–W33 usam checagem Lean antes de publicar entregas no M6 quando o plano Luna avulso ativa revisões limitadas. M13 audita a cadeia dos rascunhos reconciliados e o vínculo com a entrega final.

**Validações**

- 45 testes offline aprovados, mais ensaios de ciclo completo com uma devolutiva e de esgotamento sem publicação M6. Reprodução completa em attempt-6377e698-c3f3-44ec-8810-d5c19c4fb189.
- Tentativa real attempt-023935f3-4dce-49d6-83bb-f840617d1091. Três respostas reais do W31 pelo GPT-6 Luna. Dois lemas auxiliares verificados, uma resposta com lista vazia e nenhuma prova do alvo. Seis operações reconciliadas, sem reserva pendente.

**Riscos/limites**

- A tentativa real encerrou antes de W32, W33, revisão de escopo, júri e meta-revisão. Rascunhos e recibos preservados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `b918f5cf6103` | `c445102acd90` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `adf76adb4bde` | `82178feaef63` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `f665871e04fb` | `0d19b33dd538` |
| modified | `PLANS.md` | `2449103ca6f1` | `8fb3a3de65f1` |
| modified | `docs/decisions.md` | `7d3eb0a6583c` | `dc8feb561748` |
| modified | `scripts/local_loopback_full_cycle.py` | `e96b6a4642dc` | `331a9b87c5e5` |

### 2026-12-10T15:25:30Z — ADR-083: cooperação W32/W33/W31 verificada offline; P2520 real bloqueado em W32

- Session ID: `session-043d6eb81918a909123d`
- Fingerprint final: `659cc6c2fc9c102410bb083b6ec23af2c0bffb971e9e25f94813ddfa683e1e4d`
- Git final: `c57726e94b4b`; status relevante: 14 item(ns)
- Delta factual: 1 adicionados, 7 modificados, 0 removidos

**Mudanças**

- W32 e W33 recebem obrigações distintas. W31 só recebe os dois resultados se forem verificados, com dependências obrigatórias no Lean e conferência M13.

**Validações**

- 49 testes de regressão aprovados. Reprodução attempt-7006b080-0ed8-4a59-85d3-8bc01ccd15a0 chegou a CYCLE_COMPLETE e M13 pass, com as duas dependências de W31 certificadas.
- Tentativa real attempt-d5576121-f2ca-4fd8-b087-6732e2f3abfc usou três chamadas GPT-6 Luna em W32. Dois lemas de limites verificados, uma entrega vazia; nenhuma enumeração exaustiva. Seis operações reconciliadas.

**Riscos/limites**

- W32 esgotou as duas revisões. W33, W31 e GPT-5.6 Luna não foram chamados. Tentativa e recibos preservados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/amkl-p2520-proof-obligations.json` | `-` | `24f4a264dabe` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `c445102acd90` | `280562cf6600` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `82178feaef63` | `a0ddd9b18f4f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `0d19b33dd538` | `78843aa05343` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `b0a107623790` | `d4d95ea8e4c8` |
| modified | `PLANS.md` | `8fb3a3de65f1` | `931c5c127a4b` |
| modified | `docs/decisions.md` | `dc8feb561748` | `42b7a799f1fc` |
| modified | `scripts/local_loopback_full_cycle.py` | `331a9b87c5e5` | `a1daa8c85b1a` |

### 2026-12-10T15:42:17Z — ADR-084: enumeração W32 certificada em execução real; P2520 avançou até W33

- Session ID: `session-a5f72060a14c9b588693`
- Fingerprint final: `b03a830ecab60991b8c7c5c071927bf763d3262c06a09bef2a411e777a95920f`
- Git final: `c57726e94b4b`; status relevante: 16 item(ns)
- Delta factual: 1 adicionados, 6 modificados, 0 removidos

**Mudanças**

- W32 usa apoio congelado com o lema de limites recuperado dos recibos e um lema de construção da lista finita. O compositor junta os termos locais à aplicação do modelo.

**Validações**

- Lean verificou isoladamente os dois termos e a aplicação. Reprodução attempt-fc4e1666-111a-4037-b64e-8247fbcf77e7 concluiu com M13 aprovado. 49 regressões offline e checagem de adulteração do apoio aprovadas.
- Tentativa real attempt-17db6236-56f3-44da-9396-6625a1062a4a. W32 entregou a enumeração certificada na primeira chamada GPT-6 Luna. W33 respondeu três vezes; um lema de lista unitária foi rejeitado e duas entregas ficaram sem prova. Sete operações reconciliadas.

**Riscos/limites**

- W33 esgotou as revisões e W31 e o júri não foram chamados. Nenhuma tentativa anterior foi retomada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/w32_support.py` | `-` | `107fb3e79310` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `280562cf6600` | `54ccac3b0b02` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `a0ddd9b18f4f` | `6a34a91e19ca` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `1d6c338454ba` | `17ca141e17e8` |
| modified | `PLANS.md` | `931c5c127a4b` | `26fb3de22a01` |
| modified | `docs/decisions.md` | `42b7a799f1fc` | `bb5e7303656a` |
| modified | `scripts/local_loopback_full_cycle.py` | `a1daa8c85b1a` | `0e323b5012ce` |

### 2026-12-10T15:52:21Z — ADR-085: W33 compôs máximo e empates no P2520 real e entregou resultado certificado ao W31

- Session ID: `session-abd56fb816d2d62d519e`
- Fingerprint final: `42f78425d3c65ef7034bc3e91694415e170b122d44e6c831552fe7ff1d3cd376`
- Git final: `c57726e94b4b`; status relevante: 16 item(ns)
- Delta factual: 1 adicionados, 6 modificados, 1 removidos

**Mudanças**

- Generalizado o apoio por papel e congelados no plano os lemas amklMaximum e amklTies do W33, com verificação integral antes da entrega cooperativa.

**Validações**

- Lean verificou os dois lemas e o enunciado W33 completo. bin/check.sh e 49 testes passaram. O replay attempt-108431df-6808-41b3-b41a-ccb1b4acd598 com inferência simulada e Lean real concluiu o ciclo.
- Na tentativa OmniRoute attempt-a0aa9eff-b5dd-4825-b4bc-6baed40eb2fd o GPT-6 Luna entregou W32 e W33, ambos certificados pelo Lean e encaminhados ao W31. Cinco chamadas externas reconciliadas: uma de W32, uma de W33 e três de W31.

**Riscos/limites**

- A tentativa real terminou em AMKLTargetSubmissionMissing no W31 antes do júri. Reprodução local isolada mostrou identificador adm fora de escopo, sintaxe de tupla proibida pelo verificador e erro de sintaxe no terceiro termo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/proof_support.py` | `-` | `6d58684f57e0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `54ccac3b0b02` | `07b1b89babbc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `6a34a91e19ca` | `6c06a6f1a126` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `17ca141e17e8` | `1d0a25247f13` |
| modified | `PLANS.md` | `26fb3de22a01` | `7ce85cebc030` |
| modified | `docs/decisions.md` | `bb5e7303656a` | `3b53569e28e6` |
| modified | `scripts/local_loopback_full_cycle.py` | `0e323b5012ce` | `be45089604c5` |
| deleted | `.prime/agent/skills/article-loop/src/article_loop/amkl/w32_support.py` | `107fb3e79310` | `-` |

### 2026-12-10T16:07:39Z — ADR-086: W31 certificado no P2520 real, com júri e meta-revisão pelo GPT-5.6 Luna

- Session ID: `session-ed19336029e8b49264d2`
- Fingerprint final: `2e3e7a37dcaef3a34a7f8984e9090bc565510b4659bd2ddcf4954067abd43864`
- Git final: `c57726e94b4b`; status relevante: 17 item(ns)
- Delta factual: 1 adicionados, 6 modificados, 0 removidos

**Mudanças**

- W31 agora pode congelar a prova de não vacuidade e o termo de composição. O prompt referencia nomes e IDs certificados na tentativa corrente. O verificador e M13 exigem as dependências de W32 e W33.

**Validações**

- Lean verificou amklNonempty, amklAssemble e o alvo integral com as duas dependências. bin/check.sh e 51 regressões passaram, e a adulteração do apoio congelado foi rejeitada. O replay attempt-3ff45d9a-1df5-4b9a-9969-89aa8467074d concluiu com Lean real e inferência simulada.
- Na tentativa OmniRoute attempt-7c970663-a7f4-4ec4-b8a6-f8acbc55406b, o W31 obteve certificado no primeiro envio. Houve oito respostas do GPT-6 Luna e sete do GPT-5.6 Luna, seis para o júri e uma para a meta-revisão. CYCLE_COMPLETE e M13 pass.

**Riscos/limites**

- A decisão foi REJECT/GATE_FAILED, pois a avaliação do júri marcou correctness_math_pass=false e a meta-revisão não confirmou. O gate local de matemática passou e a prova integral de W31 permanece certificada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/amkl-p2520-w31-support.json` | `-` | `8acc831604ad` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `07b1b89babbc` | `54169f39998f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/proof_support.py` | `6d58684f57e0` | `c5f3a7cd7a51` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `1d0a25247f13` | `1ac2c1f5db4f` |
| modified | `PLANS.md` | `7ce85cebc030` | `bb5674667d5b` |
| modified | `docs/decisions.md` | `3b53569e28e6` | `9ec3c20ada81` |
| modified | `scripts/local_loopback_full_cycle.py` | `be45089604c5` | `46aec1913cc3` |

### 2026-12-10T16:56:43Z — ADR-087: solução explícita do P2520 certificada, avaliada às cegas e promovida ao final da tentativa real

- Session ID: `session-803953f39c3e8eb4c996`
- Fingerprint final: `d0ef90ed4d28104ef48e9319deef41afb898ec711756263d89ea71be2e89e82a`
- Git final: `c57726e94b4b`; status relevante: 23 item(ns)
- Delta factual: 1 adicionados, 11 modificados, 0 removidos

**Mudanças**

- O W31 une a composição W32/W33 à classificação explícita de 12 triplos, área máxima 272160 em (720,756,1044), e carrega a revisão LaTeX congelada para o merge canônico.
- A avaliação cega vincula o texto, as declarações Lean e a projeção do recibo ao mesmo conteúdo neutro. O perfil isolado registra os limites técnicos para os pacotes com prova.

**Validações**

- Lean certificou o alvo explícito e a composição. A enumeração independente corresponde à tabela do manuscrito, o LaTeX compilou, 21 testes passaram e opções nativas da tática decide foram rejeitadas.
- Replay offline attempt-d436de74-37e8-48e2-91f7-576bbeab9f59 completou as duas ordens e a meta-revisão com Lean real e respostas simuladas.
- OmniRoute attempt-9fd9a435-41d1-45ed-8c77-401076fa7fee entregou W31 na primeira resposta e seis pareceres do GPT-5.6 Luna com [false,true]. Os hashes reconstruídos dos seis pacotes cegos e da meta-revisão correspondem aos recibos. Meta-revisão confirmou; CYCLE_COMPLETE, M13 pass e PROMOTE local para v0001.

**Riscos/limites**

- O jurado de contribuição teve divergência de pontuação entre ordens, preservada no relatório. O resultado proposto foi confirmado e promovido pela política canônica.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/amkl-p2520-material-w31-support.json` | `-` | `1bad0db8e637` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean` | `9a4c04a10678` | `ea7d03b973e7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `54169f39998f` | `26bfae1a401b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/proof_support.py` | `c5f3a7cd7a51` | `e4ff75aeb614` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `14c0ecd84539` | `9e4b0993e29a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `1ac2c1f5db4f` | `af768866073a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/math_attestation.py` | `7a063ddc118b` | `9341c437d13e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `e08a7a88e50a` | `fe8906cee3eb` |
| modified | `PLANS.md` | `bb5674667d5b` | `649b8d6bb6b0` |
| modified | `control/test_m131_routed_evaluation.py` | `91c14adf9b72` | `8c7a1d4aa67d` |
| modified | `docs/decisions.md` | `9ec3c20ada81` | `09baa3ef887d` |
| modified | `scripts/local_loopback_full_cycle.py` | `46aec1913cc3` | `e1f05d51d762` |

### 2026-12-10T17:09:56Z — P2520: seis repetições isoladas do jurado de contribuição científica nas duas ordens cegas

- Session ID: `session-b4338f543111110a2cfc`
- Fingerprint final: `d0ef90ed4d28104ef48e9319deef41afb898ec711756263d89ea71be2e89e82a`
- Git final: `c57726e94b4b`; status relevante: 23 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- p2520-contrib-Kq8K0u executou três A/B e três B/A pelo GPT-5.6 Luna. Recibos reconciliados e hashes de prompt, contexto e schema coincidem com os despachos históricos por ordem. Manuscritos, prova, certificado e rubrica são os da tentativa ADR-087.
- A correção matemática de A foi 1,1,1 em A/B e 2,1,0 em B/A. A contribuição de B foi 4,5,4 em A/B e 5,5,4 em B/A. B venceu e passou em matemática nas seis respostas.

**Riscos/limites**

- A variação dentro da mesma ordem e a amostra pequena limitam a atribuição causal. O diagnóstico tem plano, recibos e resultado próprios em runtime/jury-order-probes.

### 2026-12-10T18:01:28Z — ADR-088: leitura editorial antes da produção formal na segunda rodada

- Session ID: `session-34aa80fda25dfe422172`
- Fingerprint final: `404af85931ac1daa1bbc89204e52c33c92fe8064928730bbc1856297b15e7a5b`
- Git final: `c57726e94b4b`; status relevante: 23 item(ns)
- Delta factual: 0 adicionados, 4 modificados, 0 removidos

**Mudanças**

- Opção editorial_first vinculada ao plano para executar S10, S40 e S50 antes de W32, W33 e W31. S20 recebe as entregas formais antes da síntese.

**Validações**

- Despacho exercitado offline com a projeção das leituras iniciais e as duas dependências de W31. Três tipos elaborados no verificador Lean real, PDF e ZIP de entrada conferidos e catálogo Luna listado pelo OmniRoute.

**Riscos/limites**

- A proteção vigente exige aprovação integral de fonte e só admite no_op dos produtores de prova. Uma ampliação não predeterminada aguarda decisão sobre a forma de publicação. Nenhuma inferência despachada.

**Próximos passos**

- Definir a via de publicação da expansão antes de preparar o plano e iniciar a tentativa real com os modelos Luna.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `26bfae1a401b` | `06246344e850` |
| modified | `PLANS.md` | `649b8d6bb6b0` | `1d553b2049df` |
| modified | `docs/decisions.md` | `09baa3ef887d` | `dbbe834948df` |
| modified | `scripts/local_loopback_full_cycle.py` | `e1f05d51d762` | `39d995113b3b` |

### 2026-12-10T18:19:29Z — ADR-089: ciclo real de ampliação de uma proposição de divisibilidade concluído com ARCHIVE_PARETO

- Session ID: `session-f58dea1c50cc4643d25e`
- Fingerprint final: `0e0770a796e650b6eac5dc467924f661b2971c59577fa76c1129db4b8bf4a710`
- Git final: `c57726e94b4b`; status relevante: 26 item(ns)
- Delta factual: 1 adicionados, 8 modificados, 0 removidos

**Mudanças**

- M7 publica somente o apêndice reproduzível dos três termos certificados, anexado à fonte original vinculada. Proveniência e matemática recompõem a fonte, e S20 distingue prova de base de obrigação de extensão.

**Decisões**

- ARCHIVE_PARETO: o apêndice aumentou completude e reprodutibilidade, com queda em clareza e integridade de formato. O baseline v0000 permaneceu champion da tentativa.

**Validações**

- Tentativa final attempt-6b529028-cfbc-4f6e-834b-5684fd696f5f: S10/S40/S50 antes de W32/W33/W31, S20 depois. 13 gates, júri 3–0 favorável ao challenger, meta confirmada, M13 pass e CYCLE_COMPLETE. 36 testes passaram; alterações não reproduzíveis recusadas no ensaio offline.

**Riscos/limites**

- Duas tentativas anteriores foram preservadas: uma parou em proveniência e outra na revisão de escopo de W32. A tentativa final consumiu 16 chamadas e uma revisão formal automática; custo não informado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/certified_appendix.py` | `-` | `925b6a6fa109` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `06246344e850` | `2b62b797b0d7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `c9578b12c084` | `f421192a5bba` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/math_attestation.py` | `9341c437d13e` | `601a4b244b91` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `d4d95ea8e4c8` | `6edec7db4a7d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `520649e33af6` | `9e884575ce53` |
| modified | `PLANS.md` | `1d553b2049df` | `e9fbc561bad0` |
| modified | `docs/decisions.md` | `dbbe834948df` | `fad4d85e6bd9` |
| modified | `scripts/local_loopback_full_cycle.py` | `39d995113b3b` | `e069ab31d2c8` |

### 2026-12-10T18:41:08Z — ADR-090: ordem AMKL restaurada e agenda derivada do impacto M5

- Session ID: `session-4108e847978cf69ca98b`
- Fingerprint final: `80e44defede3f5fe717c1b121bfb8407c650be1c82530796c9fa394da6caa47b`
- Git final: `c57726e94b4b`; status relevante: 29 item(ns)
- Delta factual: 0 adicionados, 7 modificados, 0 removidos

**Mudanças**

- Removida a opção editorial_first em novas tentativas. M5 recebe o impacto do claim e as obrigações formais. M6 despacha o mapa congelado em S30, S20, S10, S40 e S50.
- README distingue a fronteira de uma chamada, os pacotes de M6 e o merge de M7. Apêndice do ADR-089 segue disponível na agenda canônica.

**Decisões**

- Conservar tentativas editorial_first legíveis no status como evidência histórica, com pré-voo recusando despacho nesse perfil.

**Validações**

- 83 testes de planejamento, M6, AMKL e runner local, e três integrações offline com Lean real passaram. Asserções cobrem ordem, revisão do produtor focal e pacote no_change sem filho para departamento congelado.

**Riscos/limites**

- Não houve execução live para a implementação atual.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `2b62b797b0d7` | `0a9c6ade8a6c` |
| modified | `PLANS.md` | `e9fbc561bad0` | `e1d8184dee24` |
| modified | `README.md` | `b89a38df0a26` | `1f60ae5201ca` |
| modified | `control/amkl_operational_integration.py` | `6ada5b6d3562` | `0c25c5e68696` |
| modified | `control/test_adr068_scientific_alignment.py` | `44db3c6d35a2` | `f244166365b5` |
| modified | `docs/decisions.md` | `fad4d85e6bd9` | `af1c553bc389` |
| modified | `scripts/local_loopback_full_cycle.py` | `e069ab31d2c8` | `2b78bc20b9fd` |

### 2026-12-10T19:11:28Z — Auditados contratos da main e corrigidos o encaminhamento cooperativo e a continuação do Champion no runner.

- Session ID: `session-6a92e5386bc0e74722a7`
- Fingerprint final: `a83f34c2b407f20c388b0506c670a602b2a860541bd622208425dc9265acfbf3`
- Git final: `c57726e94b4b`; status relevante: 32 item(ns)
- Delta factual: 1 adicionados, 9 modificados, 0 removidos

**Mudanças**

- Orientação cooperativa usa os alvos registrados. Instruções do P2520 dependem do apoio congelado do papel.
- AMKL registra e bloqueia entregas cooperativas excluídas antes de M7. M13 verifica o checkpoint de continuação e o Champion mantido.
- README, aceitação M13, plano, ADR-091 e relatório de divergências registram o fluxo validado.

**Decisões**

- A nova execução real fica no checkpoint solicitado. Preservar o corpus e as tentativas congeladas.

**Validações**

- Main remota confirmada em 4fc62e97f9173ea4dc8b6024cb7d86b05ca2699c. Vinte e um YAMLs e schemas de tarefa, proposta e pacote coincidem. 106 testes passaram, além de integrações dirigidas com Lean real e respostas simuladas.
- Bateria adicional com 34 aprovações e oito erros do ensaio ADR-070 antes do despacho por incompatibilidade do fingerprint Lean do corpus.

**Riscos/limites**

- O apêndice certificado permanece avulso. A expansão cumulativa exige um contrato para novos alvos e proveniência dos apêndices acumulados.

**Próximos passos**

- Aguardar revisão do usuário antes de preparar ou iniciar uma nova tentativa.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/auditoria-contratos-antes-da-run.md` | `-` | `3c00ff66a63f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `0a9c6ade8a6c` | `ee29e8959538` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `6c06a6f1a126` | `b54e9961182b` |
| modified | `PLANS.md` | `e1d8184dee24` | `56974d002bc1` |
| modified | `README.md` | `1f60ae5201ca` | `8e9f2bcc2646` |
| modified | `control/amkl_operational_integration.py` | `0c25c5e68696` | `ccaa570bc98d` |
| modified | `control/test_m13_system_delivery.py` | `cfc5ba659c5f` | `fca75bf09866` |
| modified | `docs/decisions.md` | `af1c553bc389` | `1b4d935399a7` |
| modified | `docs/m13-system-acceptance.md` | `6dc149bb49b9` | `c53c616d55e3` |
| modified | `scripts/local_loopback_full_cycle.py` | `2b78bc20b9fd` | `b46a0232da3a` |

### 2026-12-10T19:44:55Z — ADR-092: transporte Luna em duas mensagens e nova entrega formal após rejeição.

- Session ID: `session-8f1ddcf67fb99b505e57`
- Fingerprint final: `62913322c2e30807898062042043c78ace6ba7da728a3b850bf688043825dded`
- Git final: `c57726e94b4b`; status relevante: 38 item(ns)
- Delta factual: 0 adicionados, 17 modificados, 0 removidos

**Mudanças**

- M6 e M8 separam instruções da tarefa no perfil Luna direto. O runtime vincula os papéis e o conteúdo à identidade e à estimativa de entrada.
- Revisões do mesmo worker preservam recibos sem reenviar o rascunho anterior. Aviso Lean de simp redundante é tolerado após sucesso e resultado de kernel válido. O ambiente histórico correspondente mantém reprovação desse aviso.

**Decisões**

- SHA-256 continua sendo identidade da fonte imutável. Biblioteca AMKL e arquivo Pareto mantêm seus critérios de admissão. A tentativa científica anterior continua encerrada antes de M7.

**Validações**

- Passaram as baterias de transporte Luna, M6, M8, M10 e launcher, além dos testes dirigidos com Lean real e respostas simuladas. A reprodução local vinculou os dois diagnósticos de W32 aos hashes dos recibos históricos.
- Pré-voo aprovado para attempt-f97a90e2-016e-41ad-8b6a-98f146154d36 com ambiente fee68f086c95e99d1e9b54459115e02ad590c90b15ec438fd23379f0185764f8. O plano preliminar f746bedc ficou preservado e sem despacho.

**Próximos passos**

- Aguardar início explícito da nova tentativa já preparada. Confirmar a decisão canônica e comparar o Champion com v0000 antes do relatório de resultado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `ee29e8959538` | `8d3f30ec5f2b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `9e4b0993e29a` | `05a6cb36c39f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `78843aa05343` | `073fcb9674b2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `af768866073a` | `bee33c04d09b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `5e2060db69ff` | `05c0d9904a01` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `fe8906cee3eb` | `b9f7cce876cb` |
| modified | `PLANS.md` | `56974d002bc1` | `302268ee298a` |
| modified | `README.md` | `8e9f2bcc2646` | `e6eecc41f2d9` |
| modified | `control/amkl_lean_integration.py` | `b90a42f80d65` | `edcb7e3768af` |
| modified | `control/amkl_operational_integration.py` | `ccaa570bc98d` | `35c3d94ffecb` |
| modified | `control/test_amkl_luna_exploratory.py` | `59361ccde33e` | `fbb29264f5f2` |
| modified | `control/test_m1251_dual_execution.py` | `eb6b1447f599` | `5b6ebdd44c63` |
| modified | `control/test_m131_routed_evaluation.py` | `8c7a1d4aa67d` | `b58228fa386e` |
| modified | `docs/amkl-omniroute-luna-local.md` | `787dd31378cb` | `dfacee4a7653` |
| modified | `docs/contracts/omniroute-luna-transport.md` | `85f569608f94` | `f1f9617c67e3` |
| modified | `docs/decisions.md` | `1b4d935399a7` | `1ce528a67c1f` |
| modified | `scripts/local_loopback_full_cycle.py` | `b46a0232da3a` | `67c7eb9dd1df` |

### 2026-12-10T20:13:57Z — Ciclo real OmniRoute Luna chegou a PROMOTE em uma nota sobre divisores comuns.

- Session ID: `session-bf6e0fd0b3e97ff0861b`
- Fingerprint final: `b8a155571878d66d95620f276218f9ac48731e058603876033d5b49bb3ce148a`
- Git final: `c57726e94b4b`; status relevante: 38 item(ns)
- Delta factual: 0 adicionados, 4 modificados, 0 removidos

**Mudanças**

- Instruções do apêndice separam o trabalho de W32 e W33, mostram o enunciado atribuído a cada produtor e pedem o payload completo de revisão.

**Decisões**

- A tentativa attempt-a4b1832f-312c-4914-b708-df709a910396 promoveu v0001 e o trabalho parou no primeiro champion materialmente diferente.

**Validações**

- Gates gerais e matemático passaram, os três jurados favoreceram o challenger e a meta-revisão confirmou. A auditoria M13 foi recalculada e confirmou v0000 5f746b589d84f23b244a13207f5371bc7d08f6685374e7c65da064b1dd248c25 e v0001 cab76e83ee0f9af319d955eb6f793998ab53c3f54d3d43192ebfee2ecb693e03.
- Seis tentativas, 37 chamadas científicas reconciliadas, 274.909 tokens reportados. A tentativa promovida executou 17 chamadas e adicionou três declarações certificadas. PDF renderizado a partir do LaTeX promovido e relatório HTML conferidos.

**Riscos/limites**

- As cinco tentativas anteriores foram preservadas sem promoção. O provedor não informou custo monetário.

**Próximos passos**

- Resultado e relatório entregues. Não restam chamadas pendentes deste ensaio.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `8d3f30ec5f2b` | `5f8888eca2b3` |
| modified | `PLANS.md` | `302268ee298a` | `4d5d54b9f7a9` |
| modified | `control/amkl_operational_integration.py` | `35c3d94ffecb` | `28a55b3fa020` |
| modified | `docs/decisions.md` | `1ce528a67c1f` | `4b2db0121deb` |

### 2026-12-10T21:46:17Z — Transferidos os três commits da primeira execução para codex/segunda-execucao-verdadeira e revalidada a compatibilidade com o corpus histórico.

- Session ID: `session-2a71eb99b82d49044d30`
- Fingerprint final: `24aca9496558f31f704e7f3bc75575a8b27e0a486391034aa92632cd45c36ef6`
- Git final: `9941b84951f8`; status relevante: 10 item(ns)
- Delta factual: 1 adicionados, 9 modificados, 85 removidos

**Mudanças**

- Fast-forward de 4fc62e9 para 9941b84, preservando os 68 caminhos versionados alterados desde o PR 81.
- ADR-093 distribui o verificador Lean exato do PR 81, selecionado pelo fingerprint completo. Três testes foram alinhados aos contratos de agenda, prompt e configuração já transferidos.

**Decisões**

- O ZIP e seus 1.420 arquivos extraídos permanecem em runtime local, fora do Git. Nenhum recibo ou material científico foi regravado.

**Validações**

- Regressão local em 54 módulos em lotes, com 914 aprovados e 17 skips na configuração padrão. O módulo M11 foi repetido após instalar a .venv canônica offline e passou com 17 testes.
- 48 testes complementares com Lean real e inferência simulada, incluindo o corpus congelado, ensaios ADR-070, biblioteca, atestação e fluxo cooperativo. Três casos da entrada externa também passaram.
- Wheel inclui ambos os verificadores Lean; bin/check.sh passou. O ZIP iguala o original e a auditoria da tentativa restaurada reproduziu PROMOTE e o hash cab76e83ee0f9af319d955eb6f793998ab53c3f54d3d43192ebfee2ecb693e03.

**Riscos/limites**

- Um teste de preservação do M6 permaneceu em skip por ausência de duas tentativas históricas fora do Git. Os demais skips padrão foram cobertos nos ensaios complementares. Nenhuma inferência real nova foi despachada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/amkl/VerifyPR81.lean` | `-` | `9a4c04a10678` |
| modified | `.prime/agent/skills/article-loop/pyproject.toml` | `a822176d6c80` | `2238bd575e07` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `5f8888eca2b3` | `8369f8770df2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `05a6cb36c39f` | `fa915d6b8fcd` |
| modified | `PLANS.md` | `4d5d54b9f7a9` | `446e281d5000` |
| modified | `control/test_adr069_failure_containment.py` | `87c1e7bdac63` | `821d1959f0b9` |
| modified | `control/test_adr070_rehearsal.py` | `b31ddfb2c60c` | `c86a68fba208` |
| modified | `control/test_amkl_gateway.py` | `a42d6d068131` | `0629fd2f37b8` |
| modified | `docs/decisions.md` | `4b2db0121deb` | `6753855c210b` |
| modified | `scripts/amkl_corpus.py` | `9f15a3ff3b72` | `7f9c115d626a` |
| deleted | `input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `164af122f0a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `26c4895a9558` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `dc93a24029f2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `461def203733` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `2ee0a93dee8e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `ea31c2793102` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `8c36e3ea25e5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `c678a7e34e9e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `66f5d6d2a6ab` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `854934a64ae0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `3c48da76c4a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `0588bfa650a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `cf8dce421cb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `9b8c02d0dfa5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `4d3d7071c99f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `4d355a126e38` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `162ed11152ba` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `49379aa93856` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `efff22dd1810` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `f9228cea7abf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `850af2b8d765` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `87166f6e2a6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `e64d84746070` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `6d1a822daad4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `ec5a1ebcd7ca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `d4ac4aa981de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `be7af3ac8ff1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `972929226bb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `902377791bc4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `50a2c40ab3ad` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `a96174c2d8fe` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `235dd80de607` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `61190b3c62b5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `285c0e47f450` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `636d3ce4d7a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `9a58a0e027f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `6a2d9ccb1f2c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `cd70b4553114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `033e24d66a53` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `379ed1074542` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `ede3c466919b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `dd19b7227a10` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `deee358a793d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `c71be17e4ef0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `04326435eee4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `6eec116240c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `4c36824267da` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `6a0701a384f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `a49f1362bbf6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `e7ed4dd8ef86` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `8f5f4388e9ef` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `e4d1ac474059` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `9ec2d4eedc73` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `9e12eaa7a653` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `b4b31330300e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `4a2decdb7ff3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `57a0b96e15b7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `95c70e79a10b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `4c6526c99553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `7e34784969c0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `c6a2db8a48bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `cb946f2c6569` | `-` |

### 2026-12-10T22:01:05Z — Segunda execução real de divisibilidade via OmniRoute promoveu um champion diferente do PDF inicial.

- Session ID: `session-a043361c4b964def8b15`
- Fingerprint final: `24aca9496558f31f704e7f3bc75575a8b27e0a486391034aa92632cd45c36ef6`
- Git final: `724e59f1bcf5`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Duas tentativas novas e isoladas em codex/segunda-execucao-verdadeira, commit de execução 724e59f, com o PDF e o ZIP-fonte da primeira promoção conferidos por SHA-256.

**Decisões**

- A tentativa attempt-42d97939-1677-4716-8317-7f7e3977dd1a pediu julgamento adicional por inconsistência no parecer sobre a entrada. A tentativa attempt-6d84492f-b557-41d9-a448-d03fcd2e3d88 promoveu v0001. A execução parou na promoção.

**Validações**

- Auditoria M13 reconstruída e comparada com o resultado canônico. Três resultados Lean admitidos, 13 gates aprovados, os três jurados favoreceram o challenger nas duas ordens e a meta-revisão confirmou.
- Champion publicado com hash de conteúdo 6b23ded69bc7fc72a42f383e68e12a1708d5193b6da1016329cbbe730be4743d. PDF de duas páginas renderizado e inspecionado. Relatório e auditoria em runtime/segunda-execucao-divisibilidade.YE2Irc7O.

**Riscos/limites**

- Os provedores reportaram 206097 tokens em 33 chamadas, sem custo monetário confirmado. A identidade dos modelos é reportada pelo transporte.

### 2026-12-11T03:32:59Z — Versionado o resultado da segunda execução completa de divisibilidade e preservado o registro da primeira promoção.

- Session ID: `session-06fe0d6805e5d43a1ec5`
- Fingerprint final: `967a8dae683417496fab73d8e19ce6644d58a5e7f8f70f07c4654daeb005f6c9`
- Git final: `724e59f1bcf5`; status relevante: 2 item(ns)
- Delta factual: 2 adicionados, 0 modificados, 0 removidos

**Mudanças**

- O relato registra a origem da segunda branch na main do PR 81, as duas tentativas, os parâmetros OmniRoute e a contribuição histórica da primeira execução.
- A fonte LaTeX do segundo champion foi copiada sem alteração para docs/execucoes/divisibilidade.

**Decisões**

- Registrar apenas na branch da segunda execução. O ZIP da primeira campanha e os registros brutos das duas permanecem no runtime local.

**Validações**

- A auditoria M13 reproduziu PROMOTE e confirmou os hashes de conteúdo. Conferidos a fonte publicada, os hashes de entrada e dos planos, as 33 chamadas com 206097 tokens e os links do relato.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/execucoes/divisibilidade/README.md` | `-` | `ea0fecc13da6` |
| added | `docs/execucoes/divisibilidade/champion-v0001.tex` | `-` | `21997a83a0c0` |

### 2026-12-11T23:10:03Z — Implementado ADR-094 para eliminar o bloqueio cego de revisões formais em S30 com diagnósticos Lean estruturados, histórico sanitizado entre rodadas e regras de gramática explícitas.

- Session ID: `session-b67eaa9949cc35d9a7a9`
- Fingerprint final: `192020655e07e0332ce4d637f72463e177015fc7dc63b61ca244ae5ef59ffbe1`
- Git final: `1d0d9d40c46b`; status relevante: 14 item(ns)
- Delta factual: 86 adicionados, 13 modificados, 0 removidos

**Mudanças**

- Adicionado ADR-094 em PLANS.md e docs/decisions.md preservando Verify.lean e VerifyPR81.lean byte a byte.
- Extraídos diagnósticos estruturados, limitados e sanitizados em amkl/verification.py (ProofRejected.diagnostics) e amkl/library.py, sem ecoar termos brutos ou texto livre.
- Adicionado campo opcional diagnostics em config/schemas/formal-receipt.schema.json (restrito a outcome rejected em formal_receipts.py) com persistência e recuperação determinística em formal_execution.py.
- Atualizados _formal_feedback, _refine_producer, producer_context (W31-W33) e verifier_rules para propagar orientação específica, histórico estruturado de falhas entre rodadas e restrições da allowlist fechada.

**Decisões**

- Manter Verify.lean/VerifyPR81.lean intactos para preservar o fingerprint do ambiente e o corpus histórico, e nunca reecoar texto ou termo bruto de rascunhos rejeitados (higiene do ADR-092).

**Validações**

- AMKL unit/contract (92 OK), regressão AMKL (136 OK, 4 skipped), e suíte com Lean 4.28 real cobrindo diagnósticos, recibos, corpus histórico e revisões S30 (82 OK, 0 falhas).

**Riscos/limites**

- Nenhuma execução live de modelos ou nova tentativa foi disparada; os demais gargalos da auditoria (ARCHIVE_PARETO, REQUEST_EXTRA_JUDGMENT e cota HTTP 400) permanecem separados para avaliação posterior.

**Próximos passos**

- Quando o usuário autorizar nova tentativa live ou decidir atacar Pareto/júri, reavaliar os demais pontos da auditoria.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `auditoria dos erros/auditoria-das-interrupcoes.md` | `-` | `1fc842f0185c` |
| added | `input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `164af122f0a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `-` | `26c4895a9558` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `-` | `dc93a24029f2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `-` | `461def203733` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `-` | `2ee0a93dee8e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `-` | `ea31c2793102` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `-` | `8c36e3ea25e5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `-` | `c678a7e34e9e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `-` | `66f5d6d2a6ab` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `-` | `854934a64ae0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `-` | `3c48da76c4a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `-` | `0588bfa650a1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `-` | `cf8dce421cb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `-` | `9b8c02d0dfa5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `-` | `4d3d7071c99f` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `-` | `4d355a126e38` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `-` | `162ed11152ba` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `-` | `49379aa93856` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `-` | `efff22dd1810` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `-` | `f9228cea7abf` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `-` | `850af2b8d765` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `-` | `87166f6e2a6a` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `-` | `e64d84746070` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `-` | `6d1a822daad4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `-` | `ec5a1ebcd7ca` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `-` | `d4ac4aa981de` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `-` | `be7af3ac8ff1` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `-` | `972929226bb8` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `-` | `902377791bc4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `-` | `50a2c40ab3ad` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `-` | `a96174c2d8fe` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `-` | `235dd80de607` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `-` | `61190b3c62b5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `-` | `285c0e47f450` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `-` | `636d3ce4d7a3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `-` | `9a58a0e027f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `-` | `6a2d9ccb1f2c` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `-` | `cd70b4553114` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `-` | `033e24d66a53` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `-` | `379ed1074542` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `-` | `ede3c466919b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `-` | `dd19b7227a10` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `-` | `deee358a793d` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `-` | `c71be17e4ef0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `-` | `04326435eee4` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `-` | `6eec116240c5` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `-` | `4c36824267da` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `-` | `6a0701a384f0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `-` | `a49f1362bbf6` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `-` | `e7ed4dd8ef86` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `-` | `8f5f4388e9ef` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `-` | `e4d1ac474059` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `-` | `9ec2d4eedc73` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `-` | `9e12eaa7a653` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `-` | `b4b31330300e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `-` | `4a2decdb7ff3` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `-` | `57a0b96e15b7` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `-` | `e3b0c44298fc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `-` | `95c70e79a10b` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `-` | `4d07d27bcd2e` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `-` | `4c6526c99553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `-` | `7e34784969c0` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `-` | `c6a2db8a48bc` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `-` | `a44cde846345` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `-` | `f5797f233321` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `-` | `9306a4ee1407` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `-` | `671f568e8204` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `-` | `db8da49b31d2` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `-` | `223a581f4553` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `-` | `cb946f2c6569` |
| added | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `-` | `cb946f2c6569` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.py` | `28ae6fb3f94d` | `c0f984e7664c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/formal_receipts.py` | `37a662f2243b` | `a0241c153586` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/library.py` | `9bcc36cdf751` | `38d6370aa358` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `8369f8770df2` | `c7b5ea684cce` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/verification.py` | `fa915d6b8fcd` | `f16569175400` |
| modified | `PLANS.md` | `446e281d5000` | `78b6d2fe7d35` |
| modified | `config/schemas/formal-receipt.schema.json` | `e712f391ba57` | `885a8de5e078` |
| modified | `control/amkl_lean_integration.py` | `edcb7e3768af` | `fb535510acbc` |
| modified | `control/amkl_operational_integration.py` | `28a55b3fa020` | `b44d5b68347c` |
| modified | `control/test_amkl.py` | `98e320dcaa74` | `bc71d3c90dc7` |
| modified | `control/test_amkl_formal_budget.py` | `48f638ad6a46` | `005e3c64fea2` |
| modified | `control/test_amkl_verifier_rules.py` | `88015e695c73` | `aaf6c89afd05` |
| modified | `docs/decisions.md` | `6753855c210b` | `6362f2e6cfad` |

### 2026-12-11T23:31:50Z — Implementado ADR-095 para corrigir os bloqueios de ARCHIVE_PARETO por ruído de teto em apresentação e de REQUEST_EXTRA_JUDGMENT sem execução da rodada adicional.

- Session ID: `session-7aa4730219e792e904b3`
- Fingerprint final: `110eb2db7392a8b6d55f41cd582eeefd8d038ffac01ca215109d24b6d2ac93d0`
- Git final: `1d0d9d40c46b`; status relevante: 22 item(ns)
- Delta factual: 0 adicionados, 10 modificados, 0 removidos

**Mudanças**

- Adicionado ADR-095 em PLANS.md e docs/decisions.md.
- Adicionado campo opcional promotion_presentation_tolerance: 0.35 em config/decision-policy.yaml (padrão 0.0 para preservação histórica) e lógica de tolerância restrita a clarity/format_integrity com piso 4.0 e tolerância zero nas 6 dimensões técnicas em policy.py.
- Clarificados contratos de prompt de júri cego e meta-revisão em routed_evaluation.py (correção matemática absoluta por manuscrito, apêndice formal em format_integrity e quórum de confirmação) e adicionado suporte a extra_judgment ancorado.
- Adicionada execução limitada e recuperável de julgamento adicional em evaluation.py (c{cycle}-inconclusive-r{k} imutável + novo order_seed), revalidação 1:1 fail-closed em delivery.py e integração com guarda de orçamento e checkpoint em scripts/local_loopback_full_cycle.py.

**Decisões**

- Manter pareto_relation puro sobre versions/pareto/, manter tolerância 0.0 quando promotion_presentation_tolerance está ausente em tentativas históricas e bloquear fail-closed qualquer tentativa de arquivar rodada decisiva como inconclusiva.

**Validações**

- Suítes M8/M9/M10/M13/M13.1/contratos (227 OK), M10+M13.1 com novos testes ADR-095 (48 OK), test_local_loopback_full_cycle + contracts (68+ OK) e M14 Control Center (24 OK), todas offline sem modelos ou rede.

**Riscos/limites**

- Nenhuma execução live foi disparada; resta apenas o fator externo de cota HTTP 400 do OmniRoute/ChatGPT fora do código do ciclo.

**Próximos passos**

- Revisar o diff acumulado (ADR-094 e ADR-095), commitar se desejado e autorizar uma nova tentativa live isolada para validar em campo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `b54e9961182b` | `bf91e7e64d6b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `3b3ee1455edb` | `176069b71bd6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `cb343fa46700` | `d2dcca719019` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `b9f7cce876cb` | `7c79e0413737` |
| modified | `PLANS.md` | `78b6d2fe7d35` | `f3c526435a99` |
| modified | `config/decision-policy.yaml` | `461def203733` | `11adee7c8c16` |
| modified | `control/test_m10_policy_finalization.py` | `3084e0cf69b9` | `ff4916be05e1` |
| modified | `control/test_m131_routed_evaluation.py` | `b58228fa386e` | `ae8039495d3c` |
| modified | `docs/decisions.md` | `6362f2e6cfad` | `f7bbcb1f4efb` |
| modified | `scripts/local_loopback_full_cycle.py` | `67c7eb9dd1df` | `5aa2f886b6ed` |

### 2026-12-11T23:34:54Z — Publicado o relatório consolidado das correções dos ADR-094 e ADR-095 em docs/relatorio-correcoes-adr094-adr095.md antes do commit.

- Session ID: `session-2957483c5b8c6a14f81a`
- Fingerprint final: `cbff8dba92f056432348cb1013fbf2d59191d539719d7872f504894b65d544ee`
- Git final: `1d0d9d40c46b`; status relevante: 23 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Criado docs/relatorio-correcoes-adr094-adr095.md consolidando causas raiz, alterações por módulo, matriz de decisão Pareto, salvaguardas de julgamento adicional e validações offline.

**Decisões**

- Versionar o relatório sob docs/ com links relativos ao repositório, preservando a pasta local não versionada auditoria dos erros/ intacta.

**Validações**

- Checkpoint atualizado e conferido com scripts/ai_context.py --check antes do commit.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/relatorio-correcoes-adr094-adr095.md` | `-` | `347737c83bf7` |

### 2026-12-11T23:41:23Z — Execução real de congruências via OmniRoute certificou W32 e parou antes de W33 por catálogo inválido.

- Session ID: `session-03fbf85bae0bd827b708`
- Fingerprint final: `cbff8dba92f056432348cb1013fbf2d59191d539719d7872f504894b65d544ee`
- Git final: `b89d6b8cb5c2`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Nova tentativa isolada attempt-0917b623-dc6d-47bd-82de-0ef89f2d0c58, a partir de b89d6b8 com o PDF, o ZIP-fonte e a política formal preservados. Plano 9ba1797141bcac17a5bd4da68482c1c7c740e8b429250778ecaa1680ea7d7fff, um ciclo, até 22 chamadas e duas revisões formais por produtor.

**Decisões**

- O runner encerrou a tentativa como blocked e não recuperável. O evento gateway_unavailable identifica W33, sem reserva ou POST desse papel. A tentativa foi preservada.

**Validações**

- O primeiro termo de W32 foi rejeitado com looping_simp_theorem e max_recursion_depth. A primeira revisão certificou AMKL.mulAddMod_congruent. Duas chamadas Luna e três operações Lean reconciliadas. 17974 tokens reportados, custo monetário desconhecido e nenhuma reserva aberta ou UNCERTAIN.

**Riscos/limites**

- O catálogo autenticado passou antes do início e retornou invalid_catalog durante a execução e na conferência posterior. O motivo específico da resposta inválida não foi identificado. S30, challenger, júri e promoção do ciclo ficaram incompletos.

**Próximos passos**

- Uma futura execução exige nova tentativa isolada e catálogo Luna válido no preflight e no despacho.

### 2026-12-11T23:49:02Z — Nova tentativa real de congruências bloqueada pelo catálogo OmniRoute antes da primeira inferência.

- Session ID: `session-d0eb78aa2455a7445664`
- Fingerprint final: `cbff8dba92f056432348cb1013fbf2d59191d539719d7872f504894b65d544ee`
- Git final: `b89d6b8cb5c2`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Tentativa isolada attempt-88b68af0-d68c-4883-83d3-e260d3955fe3, a partir de b89d6b8 com as mesmas entradas, política formal e limites da tentativa anterior. Plano 05d7c280d07dd37f820a42f523024f0496dcacffba973961fd6d6d5d191d339b.

**Decisões**

- A tentativa preservada encerrou como blocked e recoverable: false. O catálogo inválido impediu a reserva e o POST de W32.

**Validações**

- O pré-voo autenticado listou os dois modelos Luna. A inspeção Lean foi reconciliada. Zero chamadas de modelo despachadas, zero reservas abertas ou UNCERTAIN.

**Riscos/limites**

- O catálogo retornou invalid_catalog antes do despacho de W32 e de novo na conferência posterior. A causa específica da resposta inválida não foi identificada.

**Próximos passos**

- A continuidade da campanha requer catálogo estável e uma nova tentativa isolada.

### 2026-12-11T23:59:50Z — Executada nova tentativa de congruências via POST direto ao Luna, com catálogo omitido por plano.

- Session ID: `session-2325966687a31d42e19a`
- Fingerprint final: `93a7c6ef4b2d69aa76dde61924292a44968af288716a48b4aad108f5c4e3f717`
- Git final: `b89d6b8cb5c2`; status relevante: 7 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- ADR-072 e PLANS registram --skip-luna-catalog. O runner grava a opção no plano, valida o perfil Luna de início direto e omite o GET no pré-voo e antes do despacho quando essa opção está presente.

**Decisões**

- Tentativa isolada attempt-40eb2a76-33a3-4670-acf3-918b18f49db2, plano b0b634ff13bd8c1ea60792f69368c73c41a71776dca8348de0a5cfe29747f848. Rota, entradas, limite de 22 chamadas e até duas revisões formais preservados. Sem fallback ou retry.

**Validações**

- 44 testes offline de catálogo e transporte Luna aprovados. Pré-voo indicou skipped_by_plan. Três POSTs de W32 ao chatgpt/gpt-6-luna tiveram recibo, 26356 tokens reportados e custo desconhecido. As sete reservas, incluindo as quatro operações Lean, foram reconciliadas.

**Riscos/limites**

- O Lean rejeitou o termo inicial e as duas revisões. Os recibos preservam dois objetivos em aberto, um diagnóstico de simplificação em ciclo e o limite de recursão. W33, challenger e júri não foram alcançados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `bee33c04d09b` | `8fea1edd2a3a` |
| modified | `PLANS.md` | `f3c526435a99` | `4ae3b217f7c0` |
| modified | `control/test_adr072_gateway_availability.py` | `f10397cc98d8` | `45e503409925` |
| modified | `control/test_amkl_luna_exploratory.py` | `fbb29264f5f2` | `ebb657a36db9` |
| modified | `docs/decisions.md` | `f7bbcb1f4efb` | `71b5a2bde1b9` |
| modified | `scripts/local_loopback_full_cycle.py` | `5aa2f886b6ed` | `4266a002ae9c` |

### 2026-12-12T00:23:37Z — Promovido o champion de congruências após um lote de três novas propostas do W32.

- Session ID: `session-62a70115606ac5e1e91f`
- Fingerprint final: `d6a5888c22d63385b82ab6fe2dd1e3d646d809371c9b6b2936ffc1542e313af6`
- Git final: `b89d6b8cb5c2`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- ADR-082, PLANS, S30, runner e M13 passaram a suportar o lote de três propostas no plano cooperativo. A cadeia versão 2 vincula a seleção aos recibos e conserva as cadeias históricas.

**Decisões**

- Tentativa isolada attempt-eecd6181-2a1a-4348-897e-f03d915c883f, plano f79a6150048954743833a6e65fa5e289a29f5d88096109b2dc91267f52e0686c. O lote do W32 terminou e o M6 recebeu a segunda das três novas propostas, primeira a ser certificada. Desfecho PROMOTE, CYCLE_COMPLETE e M13 pass, champion v0001 com hash 372699002508fd1888e073d621947d83e79ee60ed920825e84199611a01f85a6.

**Validações**

- Quatro integrações com Lean 4.28.0 e 54 testes de transporte, disponibilidade e M13 passaram. No ciclo real, 13 gates, três alvos formais, três jurados consistentes a favor do challenger e meta-revisão confirmada.
- Dezoito chamadas OmniRoute sem consulta ao catálogo e oito operações Lean, todas reconciliadas. 116156 tokens reportados, custo desconhecido e nenhuma reserva incerta.

**Riscos/limites**

- O código e o checkpoint permanecem locais. A versão promovida fica na raiz isolada da tentativa.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `c7b5ea684cce` | `29f924afc662` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `bf91e7e64d6b` | `365abc96ead4` |
| modified | `PLANS.md` | `4ae3b217f7c0` | `3c899507e902` |
| modified | `control/amkl_operational_integration.py` | `b44d5b68347c` | `b5fa7499d725` |
| modified | `docs/decisions.md` | `71b5a2bde1b9` | `e0b27375d710` |
| modified | `scripts/local_loopback_full_cycle.py` | `4266a002ae9c` | `846c56baa640` |

### 2026-12-12T00:41:57Z — Consolidados os relatórios das três promoções reais do LOOP-PRIMER.

- Session ID: `session-3fcc270eec20623fe16b`
- Fingerprint final: `d332c8814b0434776fe1169189c74ec033f8045164618b2970de668d034a85f4`
- Git final: `b89d6b8cb5c2`; status relevante: 11 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 2 removidos

**Mudanças**

- Criado docs/execucoes/relatorio-tres-promocoes.md com as três promoções, seus artefatos, resultados, histórico de bloqueios e resumo das correções.

**Decisões**

- Movidos para a lixeira a pasta auditoria dos erros e o relatório avulso docs/relatorio-correcoes-adr094-adr095.md. Os relatórios originais das execuções e as evidências de runtime foram preservados.

**Validações**

- Conferidos 25 links, os três desfechos PROMOTE com M13 pass e os totais de 53 chamadas e 339719 tokens. Código, testes, configuração, planos e ADRs preservados; nenhuma inferência ou regressão foi executada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/execucoes/relatorio-tres-promocoes.md` | `-` | `dec5bf6c2594` |
| deleted | `auditoria dos erros/auditoria-das-interrupcoes.md` | `1fc842f0185c` | `-` |
| deleted | `docs/relatorio-correcoes-adr094-adr095.md` | `347737c83bf7` | `-` |

### 2026-12-12T02:31:00Z — Organizado o acervo histórico do LOOP-PRIMER e verificada a execução offline.

- Session ID: `session-acda9f7b24fb74a40a42`
- Fingerprint final: `6e8f8967854512cf4e925fb4419dfaa6e555c821389c758b6f0194fff7d45d49`
- Git final: `6778e0d1b0a6`; status relevante: 48 item(ns)
- Delta factual: 19 adicionados, 12 modificados, 17 removidos

**Mudanças**

- Criado arquivo-historico/ com README, índice, 35 lotes locais e quatro grupos de evidências publicadas. Foram transferidos 3482 arquivos e atualizados os links documentais afetados.

**Decisões**

- Mantidas as raízes canônicas de 60 tentativas indexadas do runner e dos replays P2520, a custódia M3/M6 e três checkouts diagnósticos vinculados. A pasta arquivo-historico/local/ fica fora do Git. Código, contratos, entradas, fixtures e diretórios operacionais permanecem em seus caminhos.

**Validações**

- A aceitação M13 em namespace de rede isolado passou com 28 testes, zero falhas, erros ou skips. O ciclo sintético conservado no acervo chegou a PROMOTE e CYCLE_COMPLETE, e a auditoria independente reproduziu a entrega.
- A integração AMKL passou offline com Lean 4.28.0 e inferência simulada. A auditoria somente leitura do champion real de congruências confirmou PROMOTE e M13 pass na raiz original. Conferidos 1419 hashes do pacote da primeira promoção e os 12 hashes publicados do MVP Qwen.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `arquivo-historico/INDICE.md` | `-` | `8534f8b971f2` |
| added | `arquivo-historico/README.md` | `-` | `81e40cffa760` |
| added | `arquivo-historico/evidencias-versionadas/amkl-local-evaluator/validation-summary.json` | `-` | `3be0dc5a70b4` |
| added | `arquivo-historico/evidencias-versionadas/amkl-local-inference/diagnostic-summary.json` | `-` | `c2d21945470a` |
| added | `arquivo-historico/evidencias-versionadas/amkl-p02-execution/terminal-audit.json` | `-` | `074f4474ae9c` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/README.md` | `-` | `56f8d4d91f34` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/SHA256SUMS` | `-` | `b68d21907919` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/artigo-original.pdf` | `-` | `4d07d27bcd2e` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/audit.json` | `-` | `c14bd86671ef` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/decision.json` | `-` | `7ad43e9b2d17` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/evaluation.json` | `-` | `fe2587795770` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/finalization-receipt.json` | `-` | `08f5b6b377b3` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/gate-summary.json` | `-` | `797009dff0bf` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/original.tex` | `-` | `7e34784969c0` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/outcome.json` | `-` | `cee4c077232a` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/registros-qwen.zip` | `-` | `59b9ce5925ec` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/rejection-reference.json` | `-` | `2d28bd009ecd` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/revisado.tex` | `-` | `b5e31fa3b0ac` |
| added | `arquivo-historico/evidencias-versionadas/local-qwen-mvp/timeline.json` | `-` | `64d00b2623ba` |
| modified | `.gitignore` | `6e345bb6636e` | `0ad8756c9136` |
| modified | `PLANS.md` | `3c899507e902` | `4a3c0c8ba935` |
| modified | `README.md` | `e6eecc41f2d9` | `5d2db65056b0` |
| modified | `docs/amkl-adr-062.md` | `3144caaa251f` | `eb2a8b0d2f65` |
| modified | `docs/amkl-generation-budget-audit.md` | `27a36139569f` | `9f15fb5b9df2` |
| modified | `docs/amkl-operational-validation-plan.md` | `c63bf5cd15e9` | `6c2a4a913021` |
| modified | `docs/amkl-pos-piloto.md` | `da979b7a2ba9` | `0beb17b4dda6` |
| modified | `docs/decisions.md` | `e0b27375d710` | `decbae072825` |
| modified | `docs/demo-mvp-local.md` | `42cc7be72caf` | `e53c346f6e90` |
| modified | `docs/execucoes/divisibilidade/README.md` | `ea0fecc13da6` | `dffba781c69c` |
| modified | `docs/execucoes/relatorio-tres-promocoes.md` | `dec5bf6c2594` | `808465ab3d61` |
| modified | `docs/templates-entrada.md` | `0dd5ee637ee1` | `5e0f871e0643` |
| deleted | `docs/evidence/amkl-local-evaluator/validation-summary.json` | `3be0dc5a70b4` | `-` |
| deleted | `docs/evidence/amkl-local-inference/diagnostic-summary.json` | `c2d21945470a` | `-` |
| deleted | `docs/evidence/amkl-p02-execution/terminal-audit.json` | `074f4474ae9c` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/README.md` | `6c578865856e` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/SHA256SUMS` | `b68d21907919` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/artigo-original.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/audit.json` | `c14bd86671ef` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/decision.json` | `7ad43e9b2d17` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/evaluation.json` | `fe2587795770` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/finalization-receipt.json` | `08f5b6b377b3` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/gate-summary.json` | `797009dff0bf` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/original.tex` | `7e34784969c0` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/outcome.json` | `cee4c077232a` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/registros-qwen.zip` | `59b9ce5925ec` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/rejection-reference.json` | `2d28bd009ecd` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/revisado.tex` | `b5e31fa3b0ac` | `-` |
| deleted | `docs/evidence/local-qwen-mvp/timeline.json` | `64d00b2623ba` | `-` |

### 2026-12-12T03:13:25Z — ADR-098: documentação de operação independente do acervo e aceitação offline em cópia limpa

- Session ID: `session-1e8b465dac91799788dd`
- Fingerprint final: `c2ffc4b1861ab2c9bfd2e405262f4d13c5db1b23fdbd6b61953b453167b98f81`
- Git final: `6778e0d1b0a6`; status relevante: 116 item(ns)
- Delta factual: 27 adicionados, 22 modificados, 27 removidos

**Mudanças**

- Transferidos 29 arquivos de planejamento, checkpoint, handoffs e relatórios para arquivo-historico.
- Runbook e templates ativos cobrem configuração AMKL, início Luna, diagnóstico, STOP e auditoria independente.
- O check M11 e o launcher M14 usam somente superfícies ativas. Os geradores preservam o contexto e o inventário no novo destino.

**Decisões**

- Manter contratos, configurações, exemplos, guias de operação, histórico de sessões e raízes canônicas das tentativas nos caminhos operacionais.

**Validações**

- Cópia sem acervo, estado de runs anteriores ou credenciais: check e preflight passaram. M13 28/28, PROMOTE, CYCLE_COMPLETE e auditoria idêntica à entrega.
- 43 testes complementares passaram em cópia sem acervo, incluindo o runner, M11, M14 e Lean 4.28.0. O sandbox passou após descartar as capacidades herdadas do namespace.
- 14 testes de handoff passaram. Auditoria read-only do champion real de congruências permaneceu aprovada e links locais foram conferidos.

**Riscos/limites**

- Validação de execução com inferência simulada em namespace sem acesso externo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `arquivo-historico/handoffs/02_para_03.md` | `-` | `5c7e407c7e09` |
| added | `arquivo-historico/handoffs/03_para_04.md` | `-` | `5a0508527f7e` |
| added | `arquivo-historico/handoffs/04_para_05.md` | `-` | `b265fe9f375c` |
| added | `arquivo-historico/handoffs/05_para_06.md` | `-` | `a8d8bddb1090` |
| added | `arquivo-historico/handoffs/06_para_07.md` | `-` | `66f82269116f` |
| added | `arquivo-historico/handoffs/07_para_08.md` | `-` | `5f80e304bcb4` |
| added | `arquivo-historico/handoffs/08_para_09.md` | `-` | `f2baba5effc0` |
| added | `arquivo-historico/handoffs/09_para_10.md` | `-` | `38b6da49f120` |
| added | `arquivo-historico/handoffs/10_para_11.md` | `-` | `780be8a5c4d1` |
| added | `arquivo-historico/handoffs/11_para_12.md` | `-` | `3d11ea0dd239` |
| added | `arquivo-historico/handoffs/12_5_1_human_configuration.md` | `-` | `72b1a756244d` |
| added | `arquivo-historico/handoffs/12_5_para_13.md` | `-` | `87908f4d39d0` |
| added | `arquivo-historico/handoffs/12_para_13.md` | `-` | `6b6381b53320` |
| added | `arquivo-historico/handoffs/13_final.md` | `-` | `7f905635a87c` |
| added | `arquivo-historico/orientacao/PLANS.md` | `-` | `568daabff080` |
| added | `arquivo-historico/relatorios/amkl-adr-062.md` | `-` | `6608b4c6d15c` |
| added | `arquivo-historico/relatorios/amkl-fase-01.md` | `-` | `61958cf33ef6` |
| added | `arquivo-historico/relatorios/amkl-fase-02.md` | `-` | `191d9c1904e3` |
| added | `arquivo-historico/relatorios/amkl-fase-03.md` | `-` | `eb99edfe4034` |
| added | `arquivo-historico/relatorios/amkl-fase-05.md` | `-` | `3b255ab8e5bf` |
| added | `arquivo-historico/relatorios/amkl-omniroute-luna-20128.md` | `-` | `7a47af61b492` |
| added | `arquivo-historico/relatorios/amkl-operational-validation-plan.md` | `-` | `caea18c63797` |
| added | `arquivo-historico/relatorios/amkl-pos-piloto.md` | `-` | `ca970682d6c0` |
| added | `arquivo-historico/relatorios/auditoria-contratos-antes-da-run.md` | `-` | `69b7f1d7fab6` |
| added | `arquivo-historico/relatorios/auditoria-independente-amkl.md` | `-` | `9b9c6aecae9b` |
| added | `arquivo-historico/relatorios/local-qwen-mvp-run.md` | `-` | `0374c653fb43` |
| added | `arquivo-historico/relatorios/m1251-phase-a-audit.md` | `-` | `62472b1e646e` |
| modified | `.github/copilot-instructions.md` | `776217ed4380` | `74c92ec8735e` |
| modified | `.prime/agent/APPEND_SYSTEM.md` | `aec816192e5e` | `8c75bd7388ff` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `8f1e7d84bb88` | `55244b7db9d4` |
| modified | `AGENTS.md` | `f18399a8c3bc` | `cd6b92b21341` |
| modified | `CONTRIBUTING.md` | `71217c5730ab` | `1511fc624783` |
| modified | `README.md` | `5d2db65056b0` | `d252ef290d1e` |
| modified | `arquivo-historico/INDICE.md` | `8534f8b971f2` | `180508cc1be6` |
| modified | `arquivo-historico/README.md` | `81e40cffa760` | `8cc08a46336b` |
| modified | `bin/start-control-center.sh` | `3c908a28b361` | `9301c7cbe157` |
| modified | `control/test_ai_handoff.py` | `599a45af2739` | `615a7ed22911` |
| modified | `control/test_m11_commands.py` | `a871f3c19b6c` | `1afbd8467529` |
| modified | `docs/amkl-generation-budget-audit.md` | `9f15fb5b9df2` | `b187fe9fe351` |
| modified | `docs/amkl-omniroute-luna-local.md` | `dfacee4a7653` | `bf97f423d499` |
| modified | `docs/amkl-validacao-transporte-remoto.md` | `2cf9f8042811` | `e69231d6dccd` |
| modified | `docs/architecture.md` | `5235cb304135` | `5a9a800d7ddf` |
| modified | `docs/decisions.md` | `decbae072825` | `2378934331b6` |
| modified | `docs/runbook.md` | `a39e052024e8` | `f3a6ed39adff` |
| modified | `docs/templates-entrada.md` | `5e0f871e0643` | `91247cdf23db` |
| modified | `scripts/ai_context.py` | `c935343de2b5` | `e713e2884c97` |
| modified | `scripts/ai_handoff_common.py` | `383b2f011d5c` | `28852d322b61` |
| modified | `scripts/ai_history.py` | `3486b7e1f102` | `0e2a79f6ca99` |
| modified | `scripts/article_loop_command.py` | `68b75cc91b47` | `3a628f0c127e` |
| deleted | `.prime/handoffs/02_para_03.md` | `5c7e407c7e09` | `-` |
| deleted | `.prime/handoffs/03_para_04.md` | `5a0508527f7e` | `-` |
| deleted | `.prime/handoffs/04_para_05.md` | `b265fe9f375c` | `-` |
| deleted | `.prime/handoffs/05_para_06.md` | `a8d8bddb1090` | `-` |
| deleted | `.prime/handoffs/06_para_07.md` | `66f82269116f` | `-` |
| deleted | `.prime/handoffs/07_para_08.md` | `5f80e304bcb4` | `-` |
| deleted | `.prime/handoffs/08_para_09.md` | `f2baba5effc0` | `-` |
| deleted | `.prime/handoffs/09_para_10.md` | `38b6da49f120` | `-` |
| deleted | `.prime/handoffs/10_para_11.md` | `780be8a5c4d1` | `-` |
| deleted | `.prime/handoffs/11_para_12.md` | `3d11ea0dd239` | `-` |
| deleted | `.prime/handoffs/12_5_1_human_configuration.md` | `72b1a756244d` | `-` |
| deleted | `.prime/handoffs/12_5_para_13.md` | `87908f4d39d0` | `-` |
| deleted | `.prime/handoffs/12_para_13.md` | `6b6381b53320` | `-` |
| deleted | `.prime/handoffs/13_final.md` | `7f905635a87c` | `-` |
| deleted | `PLANS.md` | `4a3c0c8ba935` | `-` |
| deleted | `docs/amkl-adr-062.md` | `eb2a8b0d2f65` | `-` |
| deleted | `docs/amkl-fase-01.md` | `d67753ca4e65` | `-` |
| deleted | `docs/amkl-fase-02.md` | `34a51baa605e` | `-` |
| deleted | `docs/amkl-fase-03.md` | `ab13edd37cc3` | `-` |
| deleted | `docs/amkl-fase-05.md` | `895a3b30a7b7` | `-` |
| deleted | `docs/amkl-omniroute-luna-20128.md` | `8101e5a76347` | `-` |
| deleted | `docs/amkl-operational-validation-plan.md` | `6c2a4a913021` | `-` |
| deleted | `docs/amkl-pos-piloto.md` | `0beb17b4dda6` | `-` |
| deleted | `docs/auditoria-contratos-antes-da-run.md` | `3c00ff66a63f` | `-` |
| deleted | `docs/auditoria-independente-amkl.md` | `9b9c6aecae9b` | `-` |
| deleted | `docs/local-qwen-mvp-run.md` | `71ca8bc7bbc0` | `-` |
| deleted | `docs/m1251-phase-a-audit.md` | `62472b1e646e` | `-` |

### 2026-12-12T03:35:33Z — Aceitação pós-merge da versão operada por CLI

- Session ID: `session-b18b1f96dfdd146a8808`
- Fingerprint final: `c6429893605cd77d08be9bffbbb19fd9e22ce8e7700f3f5fdc12a9311c1cdbbd`
- Git final: `e38af36017cc`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Integrada a reorganização por fast-forward na main local e registrada a aceitação no README do acervo.

**Decisões**

- Validar o fluxo científico pela CLI, com o Centro de Controle fora da execução.

**Validações**

- No checkout e38af36 da main local, check e preflight passaram. M13 28/28, champion sintético v0001 promovido, estado CYCLE_COMPLETE e auditoria idêntica à entrega.
- Runner de ponta a ponta e AMKL com Lean 4.28.0 passaram em dois testes de integração.

**Riscos/limites**

- A nova aceitação executou offline com inferência simulada. Runs reais requerem gateway e modelos disponíveis, credencial do operador e entradas validadas.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `arquivo-historico/README.md` | `8cc08a46336b` | `2e0b2f764fe4` |

### 2026-12-12T05:03:15Z — Seleciona os 19 modelos Luna por papel em JSON e congela as rotas no preparo da tentativa.

- Session ID: `session-73a59ae1c7be11bef93f`
- Fingerprint final: `01d25ac4e09664ad4df3a9aeab76be6b22ef44a538262932c40861b53e8ec9ca`
- Git final: `feb3d4b6aa87`; status relevante: 19 item(ns)
- Delta factual: 1 adicionados, 18 modificados, 0 removidos

**Mudanças**

- Integra validate-luna-models e prepare --luna-models ao runner do ciclo completo.

**Decisões**

- ADR-099 aplica catálogo, identidade e independência à seleção congelada e conserva os limites do perfil Luna.

**Validações**

- 228 testes direcionados passaram. Passaram também a validação do JSON para três ciclos, o teste da rota de júri com múltiplos produtores e bin/check.sh.

**Riscos/limites**

- Disponibilidade de modelos e respostas no gateway real não verificadas. A validação do transporte usou fixtures offline.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/examples/luna-models.json` | `-` | `66283146842d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `f3660ac829f3` | `b1893a1557f0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `8fea1edd2a3a` | `19c578988e7a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `05c0d9904a01` | `44b523925aec` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `719c6ff8564b` | `b2cf2ee8fed5` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `7c79e0413737` | `8d811bb467c7` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `568daabff080` | `29ec40a555a4` |
| modified | `control/test_adr072_gateway_availability.py` | `45e503409925` | `4a1435f8a014` |
| modified | `control/test_amkl_gateway.py` | `0629fd2f37b8` | `e4b2c6362890` |
| modified | `control/test_amkl_luna_20128.py` | `410bb931fb39` | `bf1a26cbc948` |
| modified | `control/test_amkl_luna_exploratory.py` | `ebb657a36db9` | `1546c8da3b2c` |
| modified | `control/test_amkl_luna_local.py` | `703403a2cde7` | `ebeb72b17842` |
| modified | `control/test_local_loopback_full_cycle.py` | `36cac8859420` | `f0c2ec9a7a68` |
| modified | `docs/amkl-omniroute-luna-local.md` | `bf97f423d499` | `2eea744df550` |
| modified | `docs/decisions.md` | `2378934331b6` | `7b7141881016` |
| modified | `docs/runbook.md` | `f3a6ed39adff` | `0a0686ae4f2a` |
| modified | `docs/templates-entrada.md` | `91247cdf23db` | `5e4173b2ac4b` |
| modified | `scripts/ai_context.py` | `e713e2884c97` | `b872aed9b1b0` |
| modified | `scripts/local_loopback_full_cycle.py` | `846c56baa640` | `6380be45a89b` |

### 2026-12-12T05:59:39Z — Instala loop-primer como interface no terminal para preparar, iniciar explicitamente e acompanhar uma tentativa OmniRoute.

- Session ID: `session-dcb24f3b9f2557b3dbb3`
- Fingerprint final: `7db4913512258d8f14d10194ce5550e9c295b87d39f95762475a8de45c401406`
- Git final: `feb3d4b6aa87`; status relevante: 25 item(ns)
- Delta factual: 6 adicionados, 5 modificados, 0 removidos

**Mudanças**

- Adiciona seleção de modelos por papel, montagem de entradas e política de parada após finalização auditada.

**Decisões**

- ADR-100 vincula critérios e limites técnicos ao plano. Sem teto de contagem, a janela técnica permanece finita e não é renovada automaticamente.

**Validações**

- 82 testes direcionados passaram. bin/check.sh passou. O exercício em pseudoterminal verificou a navegação, a ocultação da chave sintética e o fluxo com runner simulado. O launcher instalado abriu a tela pelo PATH.

**Riscos/limites**

- Nenhuma tentativa real ou inferência externa foi iniciada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/cycle_progress.py` | `-` | `431b5079ccb9` |
| added | `bin/install-loop-primer.sh` | `-` | `1b12a6569e75` |
| added | `bin/loop-primer` | `-` | `518d1db78bcd` |
| added | `control/test_loop_primer_terminal.py` | `-` | `a44a4631f95d` |
| added | `docs/examples/omniroute-terminal-models.json` | `-` | `e016fded080d` |
| added | `scripts/loop_primer_terminal.py` | `-` | `b4fc6772c8a2` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `29ec40a555a4` | `2519b8dd483e` |
| modified | `control/test_local_loopback_full_cycle.py` | `f0c2ec9a7a68` | `e13b90f3672b` |
| modified | `docs/decisions.md` | `7b7141881016` | `fe8aa77d7f78` |
| modified | `docs/runbook.md` | `0a0686ae4f2a` | `1e7e3c27a771` |
| modified | `scripts/local_loopback_full_cycle.py` | `6380be45a89b` | `2bee3806a6cd` |

### 2026-12-12T06:11:34Z — Reutiliza a chave configurada no terminal, lembra o preset e permite corrigir recusas de chave ou modelo.

- Session ID: `session-b4922319b72e88f35478`
- Fingerprint final: `23d5743dce88f295d434bdfab3dcb8be0d6c1a8034a27c265f482ee067c28cb1`
- Git final: `feb3d4b6aa87`; status relevante: 25 item(ns)
- Delta factual: 0 adicionados, 10 modificados, 0 removidos

**Mudanças**

- O runner comunica o campo recusado por diagnóstico estruturado. O terminal mantém as entradas em sessão, prepara novo plano e exige nova confirmação.
- A projeção de progresso passa a aceitar atualização atômica no segundo ciclo e nos seguintes.

**Decisões**

- ADR-100 conserva a tentativa anterior e a contabilização UNCERTAIN após despacho. O preset não contém chave nem caminhos de entrada.

**Validações**

- 122 testes direcionados e bin/check.sh passaram. O launcher instalado manteve uma chave sintética oculta em pseudoterminal.

**Riscos/limites**

- As recusas do gateway foram simuladas offline, sem inferência real.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `19c578988e7a` | `f9acee12afd2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `44b523925aec` | `04bcc3613e5a` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `2519b8dd483e` | `14e71c9155fd` |
| modified | `control/test_amkl_luna_exploratory.py` | `1546c8da3b2c` | `cc8cad05d897` |
| modified | `control/test_local_loopback_full_cycle.py` | `e13b90f3672b` | `47e2faabeadc` |
| modified | `control/test_loop_primer_terminal.py` | `a44a4631f95d` | `9fd0a3de7243` |
| modified | `docs/decisions.md` | `fe8aa77d7f78` | `963192e15b8e` |
| modified | `docs/runbook.md` | `1e7e3c27a771` | `03443151c8ad` |
| modified | `scripts/local_loopback_full_cycle.py` | `2bee3806a6cd` | `68e5e43a80f4` |
| modified | `scripts/loop_primer_terminal.py` | `b4fc6772c8a2` | `3bddbfd82579` |

### 2026-12-12T08:33:42Z — Integração local do ALBERT ao gate matemático do LOOP-PRIMER

- Session ID: `session-231b6dba811f2bd90312`
- Fingerprint final: `7a5e2a77559f9f1b0a52f3a9b3e8933b9aeff212eeab3edcabb2278ba2c98026`
- Git final: `feb3d4b6aa87`; status relevante: 29 item(ns)
- Delta factual: 2 adicionados, 10 modificados, 0 removidos

**Mudanças**

- O terminal usa o modo ALBERT por padrão e o runner prepara AMKL baseline sem os dois JSONs manuais.
- A candidata é compilada e verificada a partir dos bytes exatos do TeX, com evidência ligada ao plano e revalidada no fluxo M7 e M10.

**Decisões**

- ADR-101 usa check e init do ALBERT e a certificação Leanify sem tradução Opus, com cobertura e axiomas conferidos localmente.

**Validações**

- bin/check.sh e 67 testes offline aprovados, incluindo promoção com resposta do kernel simulada.
- O ALBERT real gerou quatro fontes Lean de uma entrada mínima; cmp confirmou a cópia e Lean conferiu Compiled.lean com leanify.kernel.

**Riscos/limites**

- A preparação automática bloqueia antes do despacho enquanto a instalação local não tiver Leanify.Certify e as bibliotecas Mathlib compiladas; a compilação offline parcial não fechou as dependências.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `-` | `2d8a7743f3ac` |
| added | `control/test_albert.py` | `-` | `b77903db6746` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py` | `f9290edb7b67` | `b02b8c5939e5` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `f421192a5bba` | `1c0a283ee0fe` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `14e71c9155fd` | `2ae6dde566f7` |
| modified | `control/test_local_loopback_full_cycle.py` | `47e2faabeadc` | `352b7ca12435` |
| modified | `control/test_loop_primer_terminal.py` | `9fd0a3de7243` | `e8560f047e9a` |
| modified | `docs/decisions.md` | `963192e15b8e` | `9803307787d1` |
| modified | `docs/runbook.md` | `03443151c8ad` | `a3c4f0a538c7` |
| modified | `docs/templates-entrada.md` | `5e4173b2ac4b` | `457922b85ee5` |
| modified | `scripts/local_loopback_full_cycle.py` | `68e5e43a80f4` | `baee3af33702` |
| modified | `scripts/loop_primer_terminal.py` | `3bddbfd82579` | `a90152a15489` |

### 2026-12-12T09:53:49Z — Dependências do ALBERT compiladas e ciclo de certificação verificado com Lean real

- Session ID: `session-303a9c479ec46ecb29a7`
- Fingerprint final: `528b7c357cb6d87df3693165ace98919a3289acbb00c3d9f7db6759ded82644d`
- Git final: `feb3d4b6aa87`; status relevante: 30 item(ns)
- Delta factual: 0 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Corrigido o pedido local de W22 quando a revisão AMKL está sem extratos e removida a exigência de lean_proofs no esquema de saída dos autores quando ALBERT formaliza a candidata.
- O gate distingue falha de prova, memória e prazo, desativa core dumps e limita a memória anônima e compartilhada residente do grupo. O analisador semântico usa um teto interno próprio do Lean.

**Decisões**

- O teste de 05h04 do Demo acionou diretamente a auditoria kernel de Compiled.lean sem teto de memória. A amostra de 05h06 mostrou 6281560 KiB RSS e o journal registrou pressão de memória. Na reprodução isolada o erro ocorreu na auditoria kernel do Demo.

**Validações**

- Lake, 2846 jobs, pico de 3,1 GiB no grupo e zero swap. Leanify.Certify.olean e suas dependências instaladas localmente.
- Ciclo real de ALBERT e Lean no mesmo runner do terminal com transporte sintético, certificado ligado ao TeX exato, três jurados nos dois ordenamentos, meta-revisão e CYCLE_COMPLETE auditado. Pico de 541,5 MiB no grupo e zero swap.
- bin/check.sh, git diff --check e 22 testes offline da última revisão passaram.

**Riscos/limites**

- A auditoria adicional do compilador pode alcançar a memória ou o prazo com o vocabulário math que carrega todos os campos. O ensaio aprovado declarou vocab=core para a aritmética.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `2d8a7743f3ac` | `7916f5df52e9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `29f924afc662` | `cfa73c94830d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `f9acee12afd2` | `3e153f1e2c69` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `2ae6dde566f7` | `45f36156d1a4` |
| modified | `control/test_albert.py` | `b77903db6746` | `aa4fd22fb1b6` |
| modified | `control/test_local_loopback_full_cycle.py` | `352b7ca12435` | `43aaf4be680a` |
| modified | `docs/decisions.md` | `9803307787d1` | `925bba66a997` |
| modified | `docs/runbook.md` | `a3c4f0a538c7` | `fb7637f2cce5` |

### 2026-12-12T10:19:42Z — Execução de um ciclo de limites_matematica pelo terminal com OmniRoute e ALBERT

- Session ID: `session-a84dbf05c41a97ec495c`
- Fingerprint final: `528b7c357cb6d87df3693165ace98919a3289acbb00c3d9f7db6759ded82644d`
- Git final: `feb3d4b6aa87`; status relevante: 30 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Decisões**

- Uma nova tentativa usou o perfil de entrada de 49.152 pelo launcher do terminal, com as mesmas fontes, modelos e tetos de um ciclo, 22 chamadas e zero retries.

**Validações**

- Os arquivos PDF e TeX de Downloads foram preservados byte a byte. A tentativa attempt-4ae4eff4-56e3-45e2-bd1b-7199b64342ff parou em W31 com contexto acima de 32.768, antes de reserva ou chamada.
- A tentativa attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474 consolidou quatro chamadas reconciliadas, com 49.705 tokens reportados e custos indeterminados. S10 bloqueou a síntese por proposta técnica de W11 sem aprovação de S20.

**Riscos/limites**

- O TeX canônico estava no campeão base, mas não estava na visão de W11. A tentativa real terminou antes da publicação de candidata, do ALBERT e do júri. As duas tentativas foram preservadas.

### 2026-12-12T10:36:58Z — Relatório da execução de limites_matematica e checkpoint local da branch liberdade-de-modelos

- Session ID: `session-1dbcb68fe29e965abc91`
- Fingerprint final: `bfa23746442a8db52aa0a5d54daa2b95caea76d5577c02ddebb4aa378fab2e4e`
- Git final: `feb3d4b6aa87`; status relevante: 31 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Registra as duas tentativas, os hashes das fontes, o bloqueio de S10 e os quatro recibos conciliados em docs/execucoes/relatorio-limites-matematica-2026-12-12.md.

**Decisões**

- Versionar o relatório e o código atual, mantendo os planos, os manuscritos e os recibos nas raízes operacionais locais.

**Validações**

- Conferidos caminhos do relatório, SHA-256 do PDF e do TeX, identidade da implementação, datas, ordem dos recibos e totais de uso.
- bin/check.sh, git diff --check e 177 testes offline passaram.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/execucoes/relatorio-limites-matematica-2026-12-12.md` | `-` | `b7f299400ae4` |

### 2026-12-12T18:14:44Z — Conter a falta de parecer de S20 no nível da proposta em M6/M7.

- Session ID: `session-fe7d7a7e8f959b31c237`
- Fingerprint final: `160249691840d1198418e20b545a4393b4da1a1862b8f0f7560ccd4fcc7f48f6`
- Git final: `37f89b7993a0`; status relevante: 6 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Registrar no pacote os IDs técnicos sem aprovação e excluir esses IDs e suas dependências da aplicação, com recibos preservados.

**Decisões**

- Preservar a sequência canônica, a aprovação S20 e os demais gates. Pacotes bloqueados sem causa verificável continuam barrando a síntese.

**Validações**

- 246 testes offline de contratos, M6, M7, isolamento de falhas, inferência e entrega. A regressão exercitou W11 após a consolidação de S20 e chegou aos gates locais.

**Riscos/limites**

- A alteração não elimina outros bloqueios do ciclo. Nenhuma execução com modelo real ou com o ALBERT foi iniciada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `f571883d0f1e` | `4537afad7eb1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `9e884575ce53` | `ca5b39ba4b6d` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `45f36156d1a4` | `6428daf05574` |
| modified | `config/schemas/department-packet.schema.json` | `636d3ce4d7a3` | `3aac0cbb8ef8` |
| modified | `control/test_m7_synthesis_gates.py` | `d96ec9482999` | `ed8c320fc5ae` |
| modified | `docs/decisions.md` | `925bba66a997` | `a68e48cb443c` |

### 2026-12-12T19:18:31Z — Separar parecer técnico de S20 do fechamento coletivo dos departamentos no runner routed.

- Session ID: `session-26382e2b1ad8aff4a953`
- Fingerprint final: `4732dcea5a461b4eb4b22ede88375a380b2ee0836dac2089f01429779a1a0816`
- Git final: `37f89b7993a0`; status relevante: 21 item(ns)
- Delta factual: 1 adicionados, 20 modificados, 0 removidos

**Mudanças**

- Registrar a fase dos W no journal. Entregar os pareceres de W21 e W22 em lote imutável antes de liberar os cinco DepartmentPackets.

**Decisões**

- S30 e os demais produtores iniciam sem pacote S20. A síntese recusa só operações técnicas sem aprovação e suas dependentes, preservando os gates locais.

**Validações**

- 235 testes offline de contratos, prompts, revisão AMKL, runner, terminal, M6, M7 e auditoria M13. A regressão percorre propostas de todos os departamentos, publicações antecipadas recusadas, aprovações, abstenções e merge.

**Riscos/limites**

- O parecer técnico usa uma visão de até 8 KiB por lote. Não houve inferência real nem execução do ALBERT.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/technical_review.py` | `-` | `cd494d67d399` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `cfa73c94830d` | `9168f7132977` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `073fcb9674b2` | `23ce58a15ccb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `3e153f1e2c69` | `0c140f112ca1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `4537afad7eb1` | `d35adf0ff443` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `ca5b39ba4b6d` | `8a2f3f8a6f8a` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `6428daf05574` | `48f28de5d50e` |
| modified | `config/schemas/agent-proposal.schema.json` | `58e4da72ebbf` | `f6d1f7dadcf0` |
| modified | `config/schemas/department-packet.schema.json` | `3aac0cbb8ef8` | `2599236318e9` |
| modified | `control/fixtures/m4/agent_task.json` | `d8332b699469` | `5e98ba1b35e9` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `236a1ce6593c` | `0f22ad28a322` |
| modified | `control/test_adr069_failure_containment.py` | `821d1959f0b9` | `4d9c8f514775` |
| modified | `control/test_local_loopback_full_cycle.py` | `43aaf4be680a` | `5d3120e74e4e` |
| modified | `control/test_m7_synthesis_gates.py` | `ed8c320fc5ae` | `ec72f7eb6556` |
| modified | `docs/architecture.md` | `5a9a800d7ddf` | `4e54526111fe` |
| modified | `docs/decisions.md` | `a68e48cb443c` | `3bc28cbaddc4` |
| modified | `prompts/immutable/S20.md` | `8e93748a15db` | `536404a88513` |
| modified | `prompts/immutable/S30.md` | `c9cc07e1a5f2` | `d466ededa543` |
| modified | `prompts/immutable/S40.md` | `d5413f2b610b` | `b7f730f9e4b3` |
| modified | `prompts/registry.json` | `7aa00e22c51e` | `eb4d84e44cf1` |
| modified | `scripts/local_loopback_full_cycle.py` | `baee3af33702` | `30d1c85dddf1` |

### 2026-12-12T19:30:02Z — Ciclo real OmniRoute sem ALBERT com o novo fechamento coletivo de M6.

- Session ID: `session-7d61700a179a0eb96774`
- Fingerprint final: `4732dcea5a461b4eb4b22ede88375a380b2ee0836dac2089f01429779a1a0816`
- Git final: `37f89b7993a0`; status relevante: 21 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Decisões**

- Verificar separadamente os dois modelos e preparar despacho direto após o catálogo exceder o teto de 1 MiB. Preservar o plano anterior sem despacho.

**Validações**

- A tentativa 855456dd-dfae-4603-bbc5-7b88b1760931 completou e auditou um ciclo de Divisores comuns e a troca de uma parcela, com PROMOTE, 15 chamadas conciliadas, 93370 tokens reportados e três provas admitidas pelo Lean local.
- Último recibo W na sequência 50, WORKERS_SETTLED em 51 e pacotes S em 52 a 56. O lote de edição técnica ficou vazio.

### 2026-12-12T19:55:29Z — Dimensionar inferência pela janela de contexto no terminal e descartar resultados recusados por ciclo.

- Session ID: `session-f2707bb56e14674f9bc5`
- Fingerprint final: `cfa12ae9c1e2365a0b6becbb7db7e55269aa95bbd45095952482ae269dba5819`
- Git final: `37f89b7993a0`; status relevante: 27 item(ns)
- Delta factual: 0 adicionados, 14 modificados, 0 removidos

**Mudanças**

- Adicionar perfil context-only para novas tentativas, sem cotas agregadas de tokens, gasto, chamadas, tentativas ou tempo total, com contabilidade e gates preservados.

**Decisões**

- Uma resposta recusada conciliada é descartada. O W volta a ser elegível no ciclo seguinte. Reservas incertas mantêm bloqueio.

**Validações**

- 137 testes offline aprovados. Uma entrada serializada acima de 32768 passou no teste do contexto. A run baf84610-dcae-4ba0-a9e5-3b43f226cd40 completou um ciclo com PROMOTE, sem ALBERT, com 22 chamadas conciliadas e 126092 tokens reportados. O maior teto calculado foi 78740.

**Riscos/limites**

- O ciclo vivo não produziu worker recusado. A API de gateway registra o limite observado localmente e mantém seus próprios limites upstream.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `9168f7132977` | `c63efa9a2eea` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `65302caaaf21` | `58aa398dc852` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `365abc96ead4` | `f78bf5dc1c4f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `23ce58a15ccb` | `537f0b696e7b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `0c140f112ca1` | `5bd34dfeb0f3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `04bcc3613e5a` | `008caccba346` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `b2cf2ee8fed5` | `f8d7ad06e6e1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/technical_review.py` | `cd494d67d399` | `07dddada5e95` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `48f28de5d50e` | `bfd382013d73` |
| modified | `control/test_local_loopback_full_cycle.py` | `5d3120e74e4e` | `a4624afe605d` |
| modified | `docs/decisions.md` | `3bc28cbaddc4` | `7b70aafba98d` |
| modified | `docs/runbook.md` | `fb7637f2cce5` | `ccccb494c772` |
| modified | `scripts/local_loopback_full_cycle.py` | `30d1c85dddf1` | `73376dac9564` |
| modified | `scripts/loop_primer_terminal.py` | `a90152a15489` | `e091accd7930` |

### 2026-12-12T20:00:00Z — Registrar o relatório da execução real do perfil context-only com OmniRoute e Lean local, sem ALBERT.

- Session ID: `session-963ca2804bbec3376c44`
- Fingerprint final: `950b3318c850744da64c6fd528343d0c76eb787014367129784368221d3e0459`
- Git final: `37f89b7993a0`; status relevante: 28 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Adicionar docs/execucoes/relatorio-omniroute-sem-albert-2026-12-12.md com o plano, a ordem M6, duas rodadas do júri, consumo observado e auditoria da promoção.

**Validações**

- Conferidas 12 referências locais e os vínculos do plano, da correção matemática, das três provas admitidas e das 22 chamadas conciliadas com 126092 tokens reportados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/execucoes/relatorio-omniroute-sem-albert-2026-12-12.md` | `-` | `f193bdc2f74c` |

### 2026-12-12T20:06:13Z — Executar uma tentativa de um ciclo com OmniRoute e ALBERT sobre uma fonte aritmética compatível.

- Session ID: `session-6d5f794ad8c48ada21d8`
- Fingerprint final: `950b3318c850744da64c6fd528343d0c76eb787014367129784368221d3e0459`
- Git final: `9f2cab46169f`; status relevante: 0 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- Leanify com Lean 4.34.0 certificou os bytes da fonte no preflight local. A tentativa d4c68bc5-76a7-4e09-a51e-5d05ab942a86 conciliou 4 chamadas e 22067 tokens, e os cinco pacotes M6 ficaram complete após WORKERS_SETTLED.

**Riscos/limites**

- A síntese bloqueou antes da candidata e do gate ALBERT porque W11 declarou S20 no campo dependencies, que exige IDs de propostas. O runner registrou zero ciclos completos e preservou a tentativa como não recuperável.

### 2026-12-12T20:23:45Z — ADR-105 separa encaminhamento a S20 e dependências entre propostas

- Session ID: `session-757b65b8f51b71ff1c31`
- Fingerprint final: `0ec326dbceb4613fdccbfdc96b2ddc2ae2f099d29fa632102b42a895c2952e52`
- Git final: `9f2cab46169f`; status relevante: 28 item(ns)
- Delta factual: 0 adicionados, 28 modificados, 0 removidos

**Mudanças**

- O schema de inferência dos 15 workers passou a omitir dependencies. O LOOP preenche a lista vazia na proposta canônica e as instruções indicam risk.technical_effect_possible para encaminhar mudanças técnicas a S20.
- M7 exclui propostas com referências ausentes ou ciclos e suas dependentes. Recibos, hashes e motivos ficam congelados. Propostas independentes seguem para aplicação.

**Validações**

- 196 testes offline passaram, incluindo rejeição de S20 como ID, preservação de dependências válidas, replay e montagem da candidata.
- OmniRoute e ALBERT, tentativa attempt-6caa5f3f-e391-4322-abf2-b88e01fbdea7, com quatro chamadas conciliadas e 21316 tokens. W11 retornou proposta canônica com dependencies vazio. A síntese montou a candidata c-5c8a83146972de824794e96deffe93e4.
- A candidata parou no gate após W41 substituir paper.tex por texto sem begin{document}. A reprodução offline com os mesmos bytes confirmou a recusa de leanify check. O ALBERT certificou a fonte original como controle offline.

**Riscos/limites**

- A tentativa terminou em CANDIDATE_BUILT com gates_failed, sem ciclo completo ou promoção.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `5bd34dfeb0f3` | `25c9ec057e27` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `8a2f3f8a6f8a` | `5a4433f8e9ab` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `bfd382013d73` | `9b180b4f13c9` |
| modified | `control/fixtures/m4/agent_task.json` | `5e98ba1b35e9` | `be3a76ab27cd` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `0f22ad28a322` | `68eae4d51131` |
| modified | `control/test_adr067_proposal_screening.py` | `1d3d1f803305` | `06ecc655d0e8` |
| modified | `control/test_adr069_failure_containment.py` | `4d9c8f514775` | `83e5cd981edd` |
| modified | `control/test_adr075_review_contract.py` | `be2786b044fe` | `357c1a9ff929` |
| modified | `control/test_m125_inference_routing.py` | `b7f794b00d86` | `0ffb877eed34` |
| modified | `control/test_m4_prompts.py` | `f993d6bfed35` | `1167ae2c4ebd` |
| modified | `docs/decisions.md` | `7b70aafba98d` | `ebe71b5dcbc0` |
| modified | `prompts/immutable/W11.md` | `2ebd5db03463` | `252ff2b38e90` |
| modified | `prompts/immutable/W12.md` | `628d22963904` | `7ad53b93c7d3` |
| modified | `prompts/immutable/W13.md` | `304b43994e91` | `9280bfe8fc09` |
| modified | `prompts/immutable/W21.md` | `b72a2f204e3d` | `35fe7e68be33` |
| modified | `prompts/immutable/W22.md` | `6be0be1bea11` | `e57d8d21930d` |
| modified | `prompts/immutable/W23.md` | `07e43ac1939c` | `ec1489150fbf` |
| modified | `prompts/immutable/W31.md` | `f896d54f9269` | `eeba9c10717f` |
| modified | `prompts/immutable/W32.md` | `aa17c2159056` | `780c944e47f0` |
| modified | `prompts/immutable/W33.md` | `4cc8057e8f1a` | `64221c83ed9c` |
| modified | `prompts/immutable/W41.md` | `fe2d53f0c40b` | `8f14de9ab544` |
| modified | `prompts/immutable/W42.md` | `c8e1c9e92bf0` | `82dbac8182ae` |
| modified | `prompts/immutable/W43.md` | `f5b843c0d6c5` | `527ef9b74332` |
| modified | `prompts/immutable/W51.md` | `61b7b92e9eb5` | `9474a22def89` |
| modified | `prompts/immutable/W52.md` | `9c754e8c3e51` | `4cb53fc9ea64` |
| modified | `prompts/immutable/W53.md` | `62d26e4d6a87` | `640ef8382dc0` |
| modified | `prompts/immutable/global.md` | `5208c566bdda` | `205e5aa2ce35` |
| modified | `prompts/registry.json` | `eb4d84e44cf1` | `0fd06f81a699` |

### 2026-12-12T20:59:43Z — ADR-106 implementa devolução justificada antes do júri

- Session ID: `session-adb623b4b7122893a2eb`
- Fingerprint final: `b5d8d83c4e1fc0221057fa1f9bc4e4c1331b721b44e7e4af0979d3b8ea9e7721`
- Git final: `9f2cab46169f`; status relevante: 38 item(ns)
- Delta factual: 1 adicionados, 14 modificados, 0 removidos

**Mudanças**

- O worker pode devolver a tarefa com motivo e pergunta. A CLI apresenta o pedido ao operador e o despacho aguarda esclarecimento ou dispensa da contribuição.
- W21 e W22 devolvem rejeições de escopo e de operações ao worker autor e reavaliam após a réplica. A proposta original e os recibos permanecem vinculados. A auditoria verifica as respostas intermediárias.

**Decisões**

- M00 e departamentos continuam coordenadores locais no runner. O fluxo de devolução é anterior ao júri e conserva as guardas de origem, contexto e reconciliação.

**Validações**

- As duas baterias locais executaram 288 testes com sucesso. A regressão simulada confirmou espera do W11, réplica de W51 para W22, conclusão auditada do ciclo e rejeição de evidência adulterada.

**Riscos/limites**

- Nenhuma tentativa real com OmniRoute foi iniciada nesta alteração.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/prejury_feedback.py` | `-` | `9e06d1d9e432` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `f78bf5dc1c4f` | `b89f23cc9046` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `537f0b696e7b` | `0c92fd605afd` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `25c9ec057e27` | `06c7e3387f89` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `d35adf0ff443` | `a9c905fe915a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `6edec7db4a7d` | `4d974aa2c034` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `9b180b4f13c9` | `14cb893d7277` |
| modified | `config/schemas/agent-proposal.schema.json` | `f6d1f7dadcf0` | `f390eb32b7f1` |
| modified | `control/fixtures/m4/agent_task.json` | `be3a76ab27cd` | `9a2ac0609e44` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `68eae4d51131` | `39fbffef0c3d` |
| modified | `control/test_local_loopback_full_cycle.py` | `a4624afe605d` | `b8b56d4878a6` |
| modified | `docs/decisions.md` | `ebe71b5dcbc0` | `63fa7f810c45` |
| modified | `docs/runbook.md` | `ccccb494c772` | `0ba22e0264ff` |
| modified | `scripts/local_loopback_full_cycle.py` | `73376dac9564` | `04d3bef18b37` |
| modified | `scripts/loop_primer_terminal.py` | `e091accd7930` | `51bb4ed92e78` |

### 2026-12-12T21:27:57Z — ADR-107 adiciona agente Terra de manutenção para paradas registradas

- Session ID: `session-69bf8b8a240f3537b228`
- Fingerprint final: `9929f765c0dc53b8becfb03d287ad5f768e3e53823e33f5ae55a3cd20b47dc04`
- Git final: `338e58591cc6`; status relevante: 12 item(ns)
- Delta factual: 4 adicionados, 8 modificados, 0 removidos

**Mudanças**

- O runner registra uma janela móvel de cinco minutos. O plano do terminal pode autorizar um diagnóstico via OmniRoute isolado com chatgpt/gpt-6.1-terra. O incidente e a disposição são preservados em state/maintenance.
- A devolução vincula o recibo e a tarefa originais. Uma nova tentativa autorizada reapresenta a contribuição do mesmo worker ao gate usando a mesma fonte, o mesmo escopo e o mesmo verificador.

**Decisões**

- Usar a referência de monitoramento do ZIP. O agente opera sobre metadados estruturados, sem edição de código ou retomada da tentativa congelada.

**Validações**

- 66 testes offline passaram. No teste integrado, respostas de IA simuladas reproduziram a recusa real do ALBERT ao TeX de W41, reapresentação em tentativa nova e CYCLE_COMPLETE certificado. A primeira tentativa foi preservada.

**Riscos/limites**

- A atribuição automática está ligada à alteração estrutural comprovada do TeX principal. Término abrupto do processo sem registro não aciona o monitor. O transporte remoto não foi exercitado ao vivo.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/__init__.py` | `-` | `7ad7aecf52f8` |
| added | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/monitor.py` | `-` | `1dc1c576cf8e` |
| added | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/transport.py` | `-` | `ecbbf1cc91c1` |
| added | `control/test_maintenance_harness.py` | `-` | `1581e8c95900` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `0c92fd605afd` | `bcd1b774e918` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `14cb893d7277` | `2b22e1832fe9` |
| modified | `control/test_albert.py` | `aa4fd22fb1b6` | `e51d37df6221` |
| modified | `control/test_local_loopback_full_cycle.py` | `b8b56d4878a6` | `ce8ce9b2c96b` |
| modified | `docs/decisions.md` | `63fa7f810c45` | `e09d92e55c27` |
| modified | `docs/runbook.md` | `0ba22e0264ff` | `547a1f80cffc` |
| modified | `scripts/local_loopback_full_cycle.py` | `04d3bef18b37` | `71043d5d551f` |
| modified | `scripts/loop_primer_terminal.py` | `51bb4ed92e78` | `f729f820404a` |

### 2026-12-12T21:39:42Z — Execução real de limites_matematica com manutenção Terra e teto de dez ciclos

- Session ID: `session-505bda6eb9089e2760d1`
- Fingerprint final: `9929f765c0dc53b8becfb03d287ad5f768e3e53823e33f5ae55a3cd20b47dc04`
- Git final: `338e58591cc6`; status relevante: 12 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Decisões**

- Usar o PDF e o TeX de Downloads cujos hashes coincidem com o ensaio anterior. Usar OmniRoute com a seleção do repositório, ALBERT, manutenção habilitada e sem limite por sequência sem champion.

**Validações**

- Tentativa attempt-26f9411c-0064-4a3e-8104-76136b3bc8be. Catálogo autenticado confirmou GPT-6 Luna, GPT-5.6 Luna e GPT-6.1 Terra. Pré-verificação aprovada e PDF congelado conferido.
- Zero ciclos completos. W31 e W51 foram descartados por saída inválida. W21 e W22 excederam o contexto antes de chamar a API. W11 e W41 ficaram sem aprovação S20. A síntese vazia foi registrada e a construção falhou em source_proposal_ids e proposal_ids, que exigem pelo menos um item na candidata.
- Quatro chamadas científicas conciliadas, 49420 tokens reportados, zero reservas abertas. Uma chamada de manutenção Terra com 557 tokens reportados registrou diagnóstico inconclusivo. Nenhuma candidata, verificação ALBERT, júri ou PDF final foi produzido.

### 2026-12-12T22:11:05Z — ADR-108 usa LaTeX como fonte operacional com três cópias vinculadas

- Session ID: `session-21186ec477109f9ec78a`
- Fingerprint final: `60aa49b2f2adf37c8927a531e3d99ee3f5cfbdb1301ea49972ba29df2b4bfc24`
- Git final: `338e58591cc6`; status relevante: 43 item(ns)
- Delta factual: 2 adicionados, 37 modificados, 0 removidos

**Mudanças**

- A CLI e o runner operacionais recebem paper.tex. O plano e os eventos registram backup, contexto e base para edição com caminhos e SHA-256 próprios.
- M3 indexa o conteúdo do TeX. Os gates e a entrega vinculam o TeX da candidata ao destino da disposição.

**Decisões**

- O PDF permanece como derivado da verificação de apresentação. As tentativas históricas em PDF mantêm o contrato de auditoria original.

**Validações**

- 106 testes de regressão passaram. Dois ciclos com ALBERT e Lean reais e inferência simulada passaram, incluindo reapresentação pela manutenção.
- O backup em PDF de uma tentativa anterior foi verificado em leitura, e o teste da evidência final rejeitou alteração no TeX publicado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/latex_source.py` | `-` | `f441a20d8c0c` |
| added | `control/test_latex_source.py` | `-` | `f56e6f7e1f7e` |
| modified | `.prime/agent/prompts/article-bootstrap.md` | `e2c6a78b7ba5` | `1b46103551a0` |
| modified | `.prime/agent/skills/article-loop/SKILL.md` | `55244b7db9d4` | `42568954836d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/__init__.py` | `3ef7ad262fc4` | `e1e4437fede2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `b89f23cc9046` | `862714e7d4eb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `bcd1b774e918` | `6a8cfc62124f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `1c0a283ee0fe` | `69236e4b36be` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/ingestion.py` | `fccf4779068a` | `77ffeb8f9b09` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `a9c905fe915a` | `192c08dced52` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `d2dcca719019` | `e655e793d572` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `2b22e1832fe9` | `6ceda78beff4` |
| modified | `config/schemas/final-gate-report.schema.json` | `ede3c466919b` | `2bec8f45a66f` |
| modified | `config/schemas/final-report.schema.json` | `dd19b7227a10` | `15071d9abf1c` |
| modified | `control/amkl_cumulative_integration.py` | `c187a515ac71` | `06c95d2bf7d5` |
| modified | `control/amkl_operational_integration.py` | `b5fa7499d725` | `4081522c6f53` |
| modified | `control/m13_fixture.py` | `17c44619e227` | `547e993d4176` |
| modified | `control/test_adr070_input.py` | `8ef2b049da03` | `c8b5a411f062` |
| modified | `control/test_adr070_rehearsal.py` | `c86a68fba208` | `f344e56e3fdc` |
| modified | `control/test_albert.py` | `e51d37df6221` | `f6870237d495` |
| modified | `control/test_amkl_experiment.py` | `9b2242953816` | `f7b24efd93b6` |
| modified | `control/test_amkl_luna_local.py` | `ebeb72b17842` | `cf9f20ea9ffb` |
| modified | `control/test_amkl_study.py` | `848453e51814` | `59a128bd5cfa` |
| modified | `control/test_local_loopback_full_cycle.py` | `ce8ce9b2c96b` | `1e8c9b61d81a` |
| modified | `control/test_loop_primer_terminal.py` | `e8560f047e9a` | `6e1ab744e0f3` |
| modified | `control/test_m11_commands.py` | `1afbd8467529` | `308eb4863cfe` |
| modified | `control/test_m1251_dual_execution.py` | `5b6ebdd44c63` | `c45a0cf315ff` |
| modified | `control/test_m3_ingestion.py` | `b0874f8c8e3b` | `68d2f271d879` |
| modified | `control/test_m6_orchestration.py` | `f97275a91230` | `fd3e2fc7b923` |
| modified | `control/test_m7_synthesis_gates.py` | `ec72f7eb6556` | `0a3802952f14` |
| modified | `control/test_m8_evaluation.py` | `7af2e9b4f682` | `8782685f9923` |
| modified | `control/test_m9_diagnosis.py` | `fc822010cc37` | `3c2ba880144c` |
| modified | `docs/architecture.md` | `4e54526111fe` | `36ff405697a6` |
| modified | `docs/decisions.md` | `e09d92e55c27` | `7a9f20792912` |
| modified | `docs/runbook.md` | `547a1f80cffc` | `37b593122fd4` |
| modified | `docs/templates-entrada.md` | `457922b85ee5` | `93c7a40094df` |
| modified | `scripts/article_loop_command.py` | `3a628f0c127e` | `d1a414410548` |
| modified | `scripts/local_loopback_full_cycle.py` | `71043d5d551f` | `ffea729f6115` |
| modified | `scripts/loop_primer_terminal.py` | `f729f820404a` | `a84d2793c393` |

### 2026-12-13T02:10:53Z — Adaptação dos contratos imutáveis e edição localizada na branch arrumar-workers

- Session ID: `session-1d031cc828e84164177b`
- Fingerprint final: `84e2d10ec6bce0ab2449f17f5358500185ac43358306955f398ae66f05724f3b`
- Git final: `b4c9c0ebc9ff`; status relevante: 35 item(ns)
- Delta factual: 0 adicionados, 35 modificados, 0 removidos

**Mudanças**

- Prompts compactos com replace_text, correspondência literal única e proteção do TeX integral na admissão de modelos, mantendo compatibilidade com propostas históricas.

**Validações**

- Suíte offline de 989 casos: 972 aprovados, 16 pulados no perfil padrão e 1 divergência preexistente em teste de ownership, corrigida e revalidada com 33 casos M6. Dois ciclos de integração com ALBERT real e backends simulados passaram. bin/check.sh e git diff --check aprovados.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `06c7e3387f89` | `53f1c784940e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `4d974aa2c034` | `96d1c685eaf4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `5a4433f8e9ab` | `e28438546451` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `6ceda78beff4` | `1cf09ba28dd3` |
| modified | `config/schemas/agent-proposal.schema.json` | `f390eb32b7f1` | `ca18637be945` |
| modified | `control/fixtures/m4/agent_task.json` | `9a2ac0609e44` | `e7c413551baa` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `39fbffef0c3d` | `142268acfd00` |
| modified | `control/test_adr067_proposal_screening.py` | `06ecc655d0e8` | `91cb7a191d58` |
| modified | `control/test_albert.py` | `f6870237d495` | `e262bc0e1aa9` |
| modified | `control/test_m125_inference_routing.py` | `0ffb877eed34` | `5da292d36d61` |
| modified | `control/test_m6_official_smoke.py` | `5e1c4b4f0dec` | `374fe3f5c786` |
| modified | `docs/decisions.md` | `7a9f20792912` | `ef32c9b26fa6` |
| modified | `prompts/immutable/M00.md` | `1402a87066b6` | `261f38e28221` |
| modified | `prompts/immutable/S10.md` | `5340ef36bec7` | `d489fdc2d3a3` |
| modified | `prompts/immutable/S20.md` | `536404a88513` | `f006027f1d98` |
| modified | `prompts/immutable/S30.md` | `d466ededa543` | `266d27838c2e` |
| modified | `prompts/immutable/S40.md` | `b7f730f9e4b3` | `d9fcbab06027` |
| modified | `prompts/immutable/S50.md` | `c09d11197fbb` | `2176fbb52484` |
| modified | `prompts/immutable/W11.md` | `252ff2b38e90` | `530336093796` |
| modified | `prompts/immutable/W12.md` | `7ad53b93c7d3` | `2f017d5b31d8` |
| modified | `prompts/immutable/W13.md` | `9280bfe8fc09` | `e1c02e84271a` |
| modified | `prompts/immutable/W21.md` | `35fe7e68be33` | `070850475e7d` |
| modified | `prompts/immutable/W22.md` | `e57d8d21930d` | `8c858be11346` |
| modified | `prompts/immutable/W23.md` | `ec1489150fbf` | `5b8737cd3dd6` |
| modified | `prompts/immutable/W31.md` | `eeba9c10717f` | `63eec8333a7d` |
| modified | `prompts/immutable/W32.md` | `780c944e47f0` | `c0a8d1668aea` |
| modified | `prompts/immutable/W33.md` | `64221c83ed9c` | `9180c91c65fa` |
| modified | `prompts/immutable/W41.md` | `8f14de9ab544` | `551127d44cd1` |
| modified | `prompts/immutable/W42.md` | `82dbac8182ae` | `8de0fd36181e` |
| modified | `prompts/immutable/W43.md` | `527ef9b74332` | `63dc966474fb` |
| modified | `prompts/immutable/W51.md` | `9474a22def89` | `2f7c3abde377` |
| modified | `prompts/immutable/W52.md` | `4cb53fc9ea64` | `ed474c73ceb9` |
| modified | `prompts/immutable/W53.md` | `640ef8382dc0` | `d6aaa4748204` |
| modified | `prompts/immutable/global.md` | `205e5aa2ce35` | `99273a454090` |
| modified | `prompts/registry.json` | `0fd06f81a699` | `a122a7d1f9f6` |

### 2026-12-13T02:21:19Z — Substituição integral dos arquivos de prompts imutáveis pelos enviados pelo operador

- Session ID: `session-29cb046ca762ba616a8b`
- Fingerprint final: `cb6c414bfc6ad4d5835a11da28758f78d7c8aefb5db3f314c3d08fbd6daa0c36`
- Git final: `b4c9c0ebc9ff`; status relevante: 36 item(ns)
- Delta factual: 0 adicionados, 30 modificados, 0 removidos

**Mudanças**

- Copiados os 23 arquivos byte a byte, com atualização do registro e dos snapshots. Ajustada somente a janela do teste M6 e a expectativa de fallback dos testes de esclarecimento, preservando as políticas de produção.

**Validações**

- diff -qr sem diferenças nos 23 arquivos, 189 testes de contratos e integração com backends simulados no conjunto direcionado, incluindo ALBERT real, e bin/check.sh.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `arquivo-historico/orientacao/PLANS.md` | `1cf09ba28dd3` | `77e83e8ee29c` |
| modified | `control/fixtures/m4/agent_task.json` | `e7c413551baa` | `3d65d5d8052a` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `142268acfd00` | `c09c5cd231f6` |
| modified | `control/test_local_loopback_full_cycle.py` | `1e8c9b61d81a` | `c98463467aae` |
| modified | `control/test_m4_prompts.py` | `1167ae2c4ebd` | `7ccb9e54c409` |
| modified | `control/test_m6_official_smoke.py` | `374fe3f5c786` | `c9c4c9c8c572` |
| modified | `docs/decisions.md` | `ef32c9b26fa6` | `c48b030137f8` |
| modified | `prompts/immutable/M00.md` | `261f38e28221` | `cf8f55aed3f5` |
| modified | `prompts/immutable/S10.md` | `d489fdc2d3a3` | `da1b2efe2ec8` |
| modified | `prompts/immutable/S20.md` | `f006027f1d98` | `4a0cd71ef00f` |
| modified | `prompts/immutable/S30.md` | `266d27838c2e` | `b956c6509d23` |
| modified | `prompts/immutable/S40.md` | `d9fcbab06027` | `7072349d197e` |
| modified | `prompts/immutable/S50.md` | `2176fbb52484` | `755342a71653` |
| modified | `prompts/immutable/W11.md` | `530336093796` | `6d87137abbcf` |
| modified | `prompts/immutable/W12.md` | `2f017d5b31d8` | `793e36d67190` |
| modified | `prompts/immutable/W13.md` | `e1c02e84271a` | `a739d01951c8` |
| modified | `prompts/immutable/W21.md` | `070850475e7d` | `3b67d81254e6` |
| modified | `prompts/immutable/W22.md` | `8c858be11346` | `19a549c18ae9` |
| modified | `prompts/immutable/W23.md` | `5b8737cd3dd6` | `05c7a4f7169b` |
| modified | `prompts/immutable/W31.md` | `63eec8333a7d` | `ec4844794d20` |
| modified | `prompts/immutable/W32.md` | `c0a8d1668aea` | `7a4f00f05c2f` |
| modified | `prompts/immutable/W33.md` | `9180c91c65fa` | `1e58a21e66fc` |
| modified | `prompts/immutable/W41.md` | `551127d44cd1` | `f7276138af88` |
| modified | `prompts/immutable/W42.md` | `8de0fd36181e` | `0ffba2270f83` |
| modified | `prompts/immutable/W43.md` | `63dc966474fb` | `9f1226e98f33` |
| modified | `prompts/immutable/W51.md` | `2f7c3abde377` | `652d63f13ad1` |
| modified | `prompts/immutable/W52.md` | `ed474c73ceb9` | `062a044e8c30` |
| modified | `prompts/immutable/W53.md` | `d6aaa4748204` | `29394cc602e6` |
| modified | `prompts/immutable/global.md` | `99273a454090` | `205e5aa2ce35` |
| modified | `prompts/registry.json` | `a122a7d1f9f6` | `24aec69b6358` |

### 2026-12-13T02:21:30Z — Retificação da contagem de validação dos prompts integrais

- Session ID: `session-00bcce99bc055fd7e599`
- Fingerprint final: `cb6c414bfc6ad4d5835a11da28758f78d7c8aefb5db3f314c3d08fbd6daa0c36`
- Git final: `b4c9c0ebc9ff`; status relevante: 36 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- O resultado registrado na sessão anterior foi de 145 testes coletados, com 144 aprovados e 1 pulado, incluindo os dois testes com ALBERT real. A referência a 189 testes deve ser desconsiderada.

### 2026-12-13T03:14:20Z — Redução de contexto e de redundância nas chamadas OmniRoute

- Session ID: `session-33dfbec9942a637749db`
- Fingerprint final: `9bde8be683f2429bb41eb5af99f7f722796e8d02016e7d91ed26a8b4ef848e0e`
- Git final: `b4c9c0ebc9ff`; status relevante: 38 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- W41 recebe um trecho rotativo da fonte congelada, com linhas físicas e instrução de edição localizada. O briefing OmniRoute conserva as instruções semânticas e omite a reprodução em prosa do schema de transporte. Prompts imutáveis preservados integralmente.

**Validações**

- 43 testes direcionados aprovados, incluindo dois ciclos com ALBERT e Lean reais e respostas simuladas. Teste do recorte reexecutado após ajuste das fronteiras. bin/check.sh, git diff --check e comparação byte a byte dos imutáveis passaram.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `6a8cfc62124f` | `c6d379e72ad3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `96d1c685eaf4` | `2624e250d84b` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `77e83e8ee29c` | `c9bfdd7f6cc1` |
| modified | `control/test_albert.py` | `e262bc0e1aa9` | `305a66a14783` |
| modified | `control/test_m1251_dual_execution.py` | `c45a0cf315ff` | `613b836ca9d8` |
| modified | `docs/decisions.md` | `c48b030137f8` | `2814ab137034` |

### 2026-12-13T03:36:42Z — Teste real do contexto reduzido do W41 na arrumar-workers

- Session ID: `session-f1cdf9f08687389e35ce`
- Fingerprint final: `9bde8be683f2429bb41eb5af99f7f722796e8d02016e7d91ed26a8b4ef848e0e`
- Git final: `b4c9c0ebc9ff`; status relevante: 38 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Evidência em runtime/teste-workers-foco-XU9DbZ/relatorio.md e na tentativa attempt-97aee3d2-c9cc-40ab-a19a-50b2cb979268.

**Validações**

- Quatro respostas remotas rejeitadas no schema. W41 teve 3237 tokens de entrada contra 11859 na execução anterior. Cinco pacotes S publicados. Candidata equivalente à fonte. Reproduzidos o KeyError results do ALBERT e a resolução das referências na segunda passagem do pdflatex. Zero ciclos concluídos.

### 2026-12-13T04:14:47Z — Continuação auditável depois de uma candidata rejeitada

- Session ID: `session-cb12e33b01793d1a440f`
- Fingerprint final: `5169c4caecdf67d63763482f84ed2c6139bf5b82a6bfe16c62b65181012325f3`
- Git final: `b4c9c0ebc9ff`; status relevante: 54 item(ns)
- Delta factual: 0 adicionados, 23 modificados, 0 removidos

**Mudanças**

- ADR-111: novo fim de ciclo CYCLE_REJECTED, replanejamento a partir do champion com foco nos gates, segunda passagem de LaTeX, cobertura parcial do ALBERT preservada como incomplete_reading e diagnóstico de schema com regra e campo conhecidos.

**Validações**

- 100 testes de núcleo aprovados e 50 testes direcionados reexecutados. Três integrações com ALBERT/Lean reais e API simulada passaram, incluindo rejeição no ciclo 1 e finalização M13 no ciclo 2. No manuscrito integral, verificadas a resolução de referências e a leitura incompleta com 5 provas reconhecidas, nenhuma lida por completo. W43 estava FREEZE e não teve chamada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `7916f5df52e9` | `a40c34ae030b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `c63efa9a2eea` | `40e0f9bb1977` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py` | `b02b8c5939e5` | `f74258662529` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/cycle_progress.py` | `431b5079ccb9` | `e4787cbf7a22` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `862714e7d4eb` | `528219a13f55` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/diagnosis.py` | `96d778ea9eef` | `59036f5bb923` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `c6d379e72ad3` | `eb6af65bd7db` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `69236e4b36be` | `b533d543f444` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `53f1c784940e` | `9066487d8729` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `192c08dced52` | `e3b48913d128` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/state_machine.py` | `7f8ee90f7496` | `204a632c4441` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/store.py` | `00e06f1174ef` | `3c9d0a78524f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `e28438546451` | `dbc23f247582` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `c9bfdd7f6cc1` | `ca7041d43b4d` |
| modified | `config/schemas/event.schema.json` | `379ed1074542` | `683ee6770209` |
| modified | `control/test_albert.py` | `305a66a14783` | `2b7c6c846803` |
| modified | `control/test_loop_primer_terminal.py` | `6e1ab744e0f3` | `b0a3bb24d7b7` |
| modified | `control/test_m125_inference_routing.py` | `5da292d36d61` | `ba207b5e4ce2` |
| modified | `control/test_m2_durable_state.py` | `60f39319fab2` | `72e762373bd3` |
| modified | `docs/decisions.md` | `2814ab137034` | `f393183afdb1` |
| modified | `docs/runbook.md` | `37b593122fd4` | `6d0998d07aa0` |
| modified | `scripts/local_loopback_full_cycle.py` | `ffea729f6115` | `b1c1799aacba` |
| modified | `scripts/loop_primer_terminal.py` | `a84d2793c393` | `3712748a4dce` |

### 2026-12-13T04:29:40Z — Execução de 10 ciclos com OmniRoute e ALBERT

- Session ID: `session-0392784d0fe8fa2f3151`
- Fingerprint final: `5169c4caecdf67d63763482f84ed2c6139bf5b82a6bfe16c62b65181012325f3`
- Git final: `b4c9c0ebc9ff`; status relevante: 54 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Relatório por ciclo em runtime/teste-api-10-ciclos-LCu8QI/relatorio.md. A tentativa preservou o champion e encerrou no teto de 10 ciclos iniciados.

**Validações**

- Dez rejeições canônicas verificadas em M7, todas por leitura incompleta do ALBERT. Referências aprovadas em todos os ciclos, zero promoções e zero chamadas de júri. Das 21 chamadas, 18 rejeitaram patch_or_operations no schema. W31 foi chamado nos 10 ciclos e teve 10 rejeições de schema.

### 2026-12-13T04:37:25Z — Monitor local de logs e ciclos por tentativa

- Session ID: `session-3d496d33d8a9f1447d19`
- Fingerprint final: `341e36100909c51910cc4039ea759ee53e8561c24f271ead4fac824bd25cc71e`
- Git final: `b4c9c0ebc9ff`; status relevante: 56 item(ns)
- Delta factual: 2 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Adicionado scripts/watch_loop_cycles.py com modo de acompanhamento, inventário recursivo de artefatos, leitura do journal canônico e de logs rotacionados, classificação por ciclo e links de respostas rejeitadas preservadas.

**Validações**

- Teste de acompanhamento com lock e rotação passou. Replay da tentativa real de dez ciclos indexou 892 arquivos, 6 fontes de log, 128 eventos estruturados e 18 respostas rejeitadas privadas. bin/check.sh e git diff --check passaram.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_watch_loop_cycles.py` | `-` | `6bbefecac9c0` |
| added | `scripts/watch_loop_cycles.py` | `-` | `113270221af1` |
| modified | `docs/runbook.md` | `6d0998d07aa0` | `5a1379a3a4c6` |

### 2026-12-13T14:58:34Z — Execução OmniRoute acompanhada pelo monitor até o fim dos dez ciclos

- Session ID: `session-3462ec86d093803fb65c`
- Fingerprint final: `341e36100909c51910cc4039ea759ee53e8561c24f271ead4fac824bd25cc71e`
- Git final: `b4c9c0ebc9ff`; status relevante: 56 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Registros locais em runtime/teste-api-monitorado-UEU6h6/relatorio.md, diagnostico-schema.json e monitor.log.

**Validações**

- Dez rejeições auditadas por leitura incompleta do ALBERT, mesmo champion, referências aprovadas em todos e monitor encerrado normalmente. Das 26 chamadas, 18 enviaram operations vazia, cinco usaram replace de fragmento e uma enviou unified_diff vazio. W31 e W41 tiveram dez respostas rejeitadas cada.

### 2026-12-13T15:18:04Z — Schema dos workers com normalização e dez ciclos monitorados

- Session ID: `session-0a15186eb8b1a86c7beb`
- Fingerprint final: `cde2d087f0e8a97e2fe3f61bf7464bba9033de64adb184d9f14dcca368da6ca8`
- Git final: `b4c9c0ebc9ff`; status relevante: 56 item(ns)
- Delta factual: 0 adicionados, 11 modificados, 0 removidos

**Mudanças**

- ADR-112: normalização de lista vazia, replace_text para W31/W41 com ALBERT, feedback de leitura e briefing específico do W31.

**Validações**

- Vinte e quatro testes finais direcionados passaram. Três integrações ALBERT passaram antes da rodada real e uma integração real do ALBERT com API simulada passou após o ajuste final de briefing. A rodada pela API iniciou dez ciclos, 24 chamadas e seis normalizações verificadas. Nove recusas em requested_validations. Três replace_text de W31 chegaram à triagem, nenhum entrou na candidata; dois foram recusados pela revisão por ambiente theorem não declarado. Dez incomplete_reading no ALBERT, sem promoção.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `a40c34ae030b` | `5688d3f1b2d7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `eb6af65bd7db` | `9eaa8f13addc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `9066487d8729` | `493be74c889f` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `ca7041d43b4d` | `dea74f22c362` |
| modified | `config/schemas/agent-proposal.schema.json` | `ca18637be945` | `22bf71aec014` |
| modified | `control/fixtures/m4/agent_task.json` | `3d65d5d8052a` | `55f9a0877ac1` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `c09c5cd231f6` | `e51910ae6253` |
| modified | `control/test_albert.py` | `2b7c6c846803` | `f3d690b5703f` |
| modified | `control/test_m125_inference_routing.py` | `ba207b5e4ce2` | `097e2ab0e741` |
| modified | `docs/decisions.md` | `f393183afdb1` | `46d5aa85398f` |
| modified | `scripts/local_loopback_full_cycle.py` | `b1c1799aacba` | `3aa8e9e31443` |

### 2026-12-13T16:24:42Z — Validação do briefing atualizado de W31 pela API real

- Session ID: `session-a83c35512960f6057313`
- Fingerprint final: `cde2d087f0e8a97e2fe3f61bf7464bba9033de64adb184d9f14dcca368da6ca8`
- Git final: `b4c9c0ebc9ff`; status relevante: 56 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Evidência local em runtime/teste-api-brief-w31-Tn05jT/relatorio.md, com monitor ativo e esclarecimentos em escopo.

**Validações**

- Dez ciclos iniciados e rejeitados exclusivamente no gate matemático. 38 chamadas e zero respostas incompatíveis com o schema. Edições LaTeX nos ciclos 1 e 3, com nenhuma prova lida por completo pelo ALBERT. Sem júri ou promoção.

### 2026-12-13T17:03:26Z — W31 em inglês controlado com leitura ALBERT e dez ciclos reais auditados

- Session ID: `w31-ingles-albert-a09f6711`
- Fingerprint final: `d7e6fd032cf32c6fe34668a9a14096675524d20bd645f0998690167cd5880698`
- Git final: `b4c9c0ebc9ff`; status relevante: 56 item(ns)
- Delta factual: 0 adicionados, 5 modificados, 0 removidos

**Mudanças**

- Vincula o pedido W31 ao LaTeX do champion e exige inglês controlado na substituição com preservação matemática.

**Decisões**

- ADR-113 mantém a autoridade do merge e dos gates sobre mudanças sugeridas pelo W31.

**Validações**

- ALBERT e Lean certificaram exemplo isolado. Leanify leu toda a prova afim do manuscrito e a mesma obrigação foi verificada separadamente em Lean. Três testes AlbertFullCycleTests e bin/check.sh passaram.
- Tentativa a09f6711-1b1a-4551-86e2-f783ec1b3cf6 atingiu dez ciclos iniciados. Sessenta chamadas registradas, dez rejeições por leitura incompleta, nenhuma promoção.

**Riscos/limites**

- No ciclo 2 o LaTeX falhou pela falta de declaração de theorem, e a inclusão da declaração em cópia diagnóstica não resolveu a leitura da prova. Cinco de sete propostas de edição do W31 não tiveram aprovação compatível de S20.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `9eaa8f13addc` | `310426082342` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `e3b48913d128` | `2efc12baf254` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `dea74f22c362` | `e9b8ae04fea9` |
| modified | `control/test_albert.py` | `f3d690b5703f` | `73a376dbbd38` |
| modified | `docs/decisions.md` | `46d5aa85398f` | `a5c76c9ad6bc` |

### 2026-12-13T17:43:01Z — Relatório dos dez ciclos OmniRoute com ALBERT versionado junto das correções de workers

- Session ID: `relatorio-w31-versionado-a09f6711`
- Fingerprint final: `8efecb642e903947a0fa0420a7a965f9ff4315694bc733165b4e48bb447250c8`
- Git final: `b4c9c0ebc9ff`; status relevante: 57 item(ns)
- Delta factual: 1 adicionados, 0 modificados, 0 removidos

**Mudanças**

- Adiciona docs/execucoes/relatorio-w31-albert-2026-12-13.md com os resultados por ciclo, o diagnóstico do Leanify e os locators das evidências locais.

**Validações**

- Conferidos vinte links locais, dez ciclos rejeitados, sessenta chamadas, dezessete respostas incompatíveis e zero promoções. bin/check.sh e 25 testes de monitoramento, triagem e prompts passaram.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/execucoes/relatorio-w31-albert-2026-12-13.md` | `-` | `994eeb08395a` |

### 2026-12-13T18:16:43Z — ADR-114: operações replace_text disjuntas, testemunhos ALBERT e diagnóstico estruturado de W31

- Session ID: `session-ab2f87089ac102159fb3`
- Fingerprint final: `b23005a59084df2b26e76cea14c826310e119ff68b3623bb7053e12496e5d97a`
- Git final: `1ebef5049897`; status relevante: 8 item(ns)
- Delta factual: 0 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Permite múltiplas operações replace_text disjuntas no mesmo arquivo dentro de uma mesma proposta em synthesis.py (triagem e aplicação simultânea), mantendo bloqueio contra sobreposição entre propostas distintas.
- Amplia _fill_standard_tactics em albert.py para metas satisfiableK de múltiplas variáveis e projeta categorias estruturadas em reading_feedback (incluindo open_or_rejected_proof) sem copiar prosa bruta.
- Atualiza briefing de W31 no perfil ALBERT em execution.py e scientific_brief.py para operações disjuntas (preâmbulo + todos os blocos não lidos) e regras concretas do Leanify; adiciona lembrete curto de requested_validations para todos os workers no perfil Luna.

**Decisões**

- ADR-114 registrado em docs/decisions.md e arquivo-historico/orientacao/PLANS.md preservando fail-closed, isolamento entre propostas e verificação integral pelo kernel Lean.

**Validações**

- affine-v2.tex certificado como verified pelo ALBERT e kernel Lean; 13/13 testes de test_adr067_proposal_screening, 10/10 AlbertVerificationTests, 3/3 AlbertFullCycleTests reais, suítes M12.5/M12.5.1 (86/86) e bin/check.sh passaram.

**Riscos/limites**

- A execução live de 10 ciclos com OmniRoute ficou bloqueada neste ambiente sandbox porque unshare falha ao gravar /proc/self/uid_map (Operação não permitida), impedindo scripts/amkl_gateway_isolation.py e acionando gateway_namespace_required no runner.

**Próximos passos**

- Executar prepare/preflight/run com scripts/amkl_gateway_isolation.py em um terminal local do host onde unshare --user seja permitido.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `5688d3f1b2d7` | `18e9146f7d7e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `310426082342` | `6ec9e3596a07` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `2624e250d84b` | `c7abc3866905` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `dbc23f247582` | `f8f237d2e136` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `e9b8ae04fea9` | `29b5e0688c17` |
| modified | `control/test_adr067_proposal_screening.py` | `91cb7a191d58` | `70c700c2293e` |
| modified | `control/test_albert.py` | `73a376dbbd38` | `fd40c3da7821` |
| modified | `docs/decisions.md` | `a5c76c9ad6bc` | `2f8fe91cdf6f` |

### 2026-12-13T19:21:22Z — ADR-115 corrige despacho de W31 e revisão S20, com dez ciclos reais auditados

- Session ID: `adr115-w31-s20-a7901779`
- Fingerprint final: `6c0478b41ed4989f72b04ed6437a64b4507a764afdf3b24b7414958206bb2706`
- Git final: `51a0ab08e5a0`; status relevante: 6 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Reduz W31 a blocos completos, orienta geração de até 6.000 tokens, corrige lote replace_text e apresenta ao S20 prévia LaTeX vinculada à proposta exata.
- Impede que pedidos de correctness_math de outros papéis invalidem o pedido canônico de W22 no modo ALBERT.

**Validações**

- Check do projeto, 38 testes de gates e triagem no desenvolvimento e 25 testes direcionados na versão final, com ALBERT real e respostas sintéticas para a integração.
- Tentativa a7901779-c937-4968-b78a-16ec5a67a360: dez ciclos iniciados e rejeitados por leitura incompleta, 51 chamadas conciliadas, zero incertas, zero promoções. S20 aprovou nos ciclos 4 e 8.

**Riscos/limites**

- Sete propostas chegaram à prévia com ambiente theorem indefinido. Uma ficou inelegível porque match não ocorria exatamente uma vez. A tentativa anterior com timeout foi preservada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `6ec9e3596a07` | `c6fda2f19cef` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `493be74c889f` | `7c49166217c1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/technical_review.py` | `07dddada5e95` | `f68f9d382ab9` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `29b5e0688c17` | `2538f5d019a9` |
| modified | `control/test_albert.py` | `fd40c3da7821` | `f5bc4f2e0126` |
| modified | `docs/decisions.md` | `2f8fe91cdf6f` | `e450d21e0dc7` |

### 2026-12-13T19:41:18Z — ADR-116 traduz a prosa LaTeX para inglês com Luna 6 antes de M3

- Session ID: `adr116-tradutor-luna-tex`
- Fingerprint final: `bd73912e4ad88bd1ed57a07264bc91a9b733f63724cbdd1e0434b80dc791fbd9`
- Git final: `51a0ab08e5a0`; status relevante: 15 item(ns)
- Delta factual: 1 adicionados, 12 modificados, 0 removidos

**Mudanças**

- Congela o contrato de tradutor no plano Luna context-only com ALBERT. Preserva bytes matemáticos e sintaxe protegida. Registra a chamada, o recibo e o derivado inglês, e mantém o original com identidade própria.
- M3 entrega o derivado a todos os papéis. W31 preserva o inglês e ALBERT só usa Leanify e Lean na candidata exata. A manutenção reutiliza a tradução anterior pelo recibo.

**Validações**

- 49 testes selecionados passaram, incluindo três integrações com ALBERT e Lean locais e respostas de modelo simuladas. Uma nova execução do teste de ciclo completo e bin/check.sh passaram. Verificada a projeção e remontagem byte a byte do manuscrito integral sem acesso à API.

**Riscos/limites**

- A interpretação de prosa matemática em inglês depende da saída do tradutor e da leitura integral do Leanify. Não houve despacho pela API real nesta implementação.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/latex_translation.py` | `-` | `3bcfffad2553` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `18e9146f7d7e` | `a61d7297bdf0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `c6fda2f19cef` | `f37c0f1c5002` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/latex_source.py` | `f441a20d8c0c` | `dbcd1b07a0d8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `2efc12baf254` | `582c9a2fe199` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `2538f5d019a9` | `a5c6bd933bc0` |
| modified | `control/test_albert.py` | `f5bc4f2e0126` | `4a0132110334` |
| modified | `docs/architecture.md` | `36ff405697a6` | `fb037c9527f4` |
| modified | `docs/decisions.md` | `e450d21e0dc7` | `a8570be1582f` |
| modified | `docs/runbook.md` | `5a1379a3a4c6` | `b65eba686696` |
| modified | `scripts/local_loopback_full_cycle.py` | `3aa8e9e31443` | `36b11da76c58` |
| modified | `scripts/loop_primer_terminal.py` | `3712748a4dce` | `9b2387120a20` |
| modified | `scripts/watch_loop_cycles.py` | `113270221af1` | `2ac8072ff88d` |

### 2026-12-13T19:59:44Z — Teste real do ADR-116 com tradução Luna 6 e dez ciclos auditados

- Session ID: `traducao-luna-real-74ec66ca`
- Fingerprint final: `bd73912e4ad88bd1ed57a07264bc91a9b733f63724cbdd1e0434b80dc791fbd9`
- Git final: `51a0ab08e5a0`; status relevante: 15 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- Na tentativa 74ec66ca-cf6c-4026-b179-07ecc6181a66, uma chamada de tradução do manuscrito integral validada, seguida de 32 chamadas dos ciclos. Dez rejeições por leitura incompleta no ALBERT, nenhuma prova lida integralmente e zero promoções.

**Riscos/limites**

- A tradução inglesa ainda contém construções fora da gramática Leanify. A leitura inicial obteve uma frase de enunciado e um passo de prova.

### 2026-12-13T20:27:07Z — Implementa ADR-117 (Opção 2): diagnóstico técnico sanitizado do ALBERT, leitura inicial no ciclo 1 e cola de gramática Leanify para W31.

- Session ID: `session-e75d4e8ac94446859acf`
- Fingerprint final: `b96a9f44975a818062fd3f679e80be958808863448bd61ee95fbdb61585198f6`
- Git final: `6eb3647c99fa`; status relevante: 7 item(ns)
- Delta factual: 1 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Enriquece albert.reading_feedback com contagem por ambiente, intervalos de provas incompletas e tokens técnicos filtrados por allowlist sem copiar prosa bruta.
- Adiciona albert.baseline_reading_feedback (check-only, certify=False) e conecta ao início da execução ALBERT em scripts/local_loopback_full_cycle.py.
- Adiciona LEANIFY_GRAMMAR_GUIDE/SHA256 em albert.py e integra ao briefing do W31 em execution.py, removendo instrução conflitante de edição de bloco único.
- Registra ADR-117 em docs/decisions.md, atualiza PLANS.md e publica relatório em docs/execucoes/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md.

**Decisões**

- ADR-117: manter gate integral do ALBERT, tradutor ADR-116 e prompts imutáveis inalterados; evoluir apenas feedback técnico sanitizado e cola de gramática Leanify.

**Validações**

- python3 -m unittest control/test_albert.py control/test_local_loopback_full_cycle.py control/test_m1251_dual_execution.py control/test_m4_prompts.py -> 77 testes (74 OK, 3 skipped).
- LOOP_PRIMER_TEST_ALBERT_ROOT=/home/victor/Projetos/ALBERT python3 -m unittest control/test_albert.py -> 18/18 OK (165.35s) com Leanify e kernel Lean reais.

**Riscos/limites**

- Com o gate integral mantido (sem acúmulo entre ciclos), manuscritos extensos com muitos blocos não lidos ainda exigem correção completa em uma única proposta.

**Próximos passos**

- Executar nova tentativa autorizada para observar o efeito do diagnóstico estruturado e da cola de gramática no W31.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `docs/execucoes/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md` | `-` | `f3df4035edee` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `a61d7297bdf0` | `777679319101` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `f37c0f1c5002` | `e9a580837146` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `a5c6bd933bc0` | `01fd0c961bc6` |
| modified | `control/test_albert.py` | `4a0132110334` | `97828c038659` |
| modified | `docs/decisions.md` | `a8570be1582f` | `e59af9a9c9f6` |
| modified | `scripts/local_loopback_full_cycle.py` | `36b11da76c58` | `3fe1cfba16de` |

### 2026-12-13T20:40:33Z — Revisão do ADR-117 e remoção das cotas de saída por worker no Luna direto

- Session ID: `adr118-revisa-feedback-e-cotas`
- Fingerprint final: `5b1451cb8d416776fdc8f7882de2cf82b0a4bb3bb6ba8efd98176783169fa644`
- Git final: `6eb3647c99fa`; status relevante: 9 item(ns)
- Delta factual: 0 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Retira teto de 6.000 do W31 e cotas individuais dos 15 workers. Redimensiona reservas do perfil direto com orçamento para o mesmo número de chamadas.
- Restringe substantivos do feedback a uma lista de termos técnicos, usa somente Leanify check na leitura inicial e mantém falha fechada para divergências de integridade.

**Validações**

- 18 testes com ALBERT e Lean locais, 59 testes de runner e prompts após recalibrar o preflight. Reproduzido o diagnóstico inicial no TeX inglês integral. bin/check.sh e git diff --check passaram. Sem chamadas à API.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `777679319101` | `d13827c9bf55` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `e9a580837146` | `3687167377ba` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `01fd0c961bc6` | `5a65dc0b16b6` |
| modified | `control/test_albert.py` | `97828c038659` | `8d5e79dc8be3` |
| modified | `docs/decisions.md` | `e59af9a9c9f6` | `91b6483c3169` |
| modified | `docs/examples/amkl-inference-omniroute-luna-direct.yaml` | `6006fcad3583` | `b3849c1dc860` |
| modified | `docs/execucoes/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md` | `f3df4035edee` | `225b5a1e7905` |
| modified | `docs/runbook.md` | `b65eba686696` | `9bed67481315` |

### 2026-12-13T21:09:59Z — Execução real após ADR-118 bloqueada na primeira revisão técnica

- Session ID: `adr118-real-3dfebefb`
- Fingerprint final: `5b1451cb8d416776fdc8f7882de2cf82b0a4bb3bb6ba8efd98176783169fa644`
- Git final: `6eb3647c99fa`; status relevante: 9 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- GPT-6 Luna traduziu o TeX integral e W31 entregou 11 operações com prévia LaTeX válida. W21 e W22 ficaram sem despacho por contexto excedido. A tentativa encerrou no ciclo 1 sem pedido formal do W22.
- Na proposta exata em cópia local, Leanify leu 15 frases de enunciado e 11 passos, com 0 de 5 provas completas e sem certificado.

### 2026-12-13T21:50:09Z — ADR-119 serializa inferência por modelo e remove duplicação do manuscrito na revisão técnica

- Session ID: `adr119-model-queue-e-contexto`
- Fingerprint final: `aa12df78516342cf43275018b928b30704bfb79b757c8fe3041802b1ed597875`
- Git final: `6eb3647c99fa`; status relevante: 17 item(ns)
- Delta factual: 1 adicionados, 12 modificados, 0 removidos

**Mudanças**

- Acrescenta espera antes da admissão no runner, compartilhada entre tentativas do mesmo checkout e usada também por tradução e manutenção. Registra os números de contexto no bloqueio da compilação.
- W21 e W22 recebem os bytes de contexto uma vez quando o campo before já contém o mesmo TeX. Outros materiais de revisão são preservados.

**Validações**

- Replay da tentativa congelada reproduziu 85695 e 85073 para janela 82768. Com deduplicação o mesmo replay compilou em 65711 e 65089. Testes entre processos, de deduplicação, de runner e integração ALBERT/Lean locais.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/model_dispatch.py` | `-` | `034fb5ab433b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `3687167377ba` | `f4ef9ede99fc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `7c49166217c1` | `3b1c12bd471d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/monitor.py` | `1dc1c576cf8e` | `97bfe0fd67f8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `94a4080349da` | `4fb8ab66af9f` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `5a65dc0b16b6` | `c565345b6cf3` |
| modified | `config/schemas/observability-event.schema.json` | `e4d1ac474059` | `83b665ebd07f` |
| modified | `control/test_m1251_dual_execution.py` | `613b836ca9d8` | `72da4e7f6aec` |
| modified | `control/test_watch_loop_cycles.py` | `6bbefecac9c0` | `38af106831f9` |
| modified | `docs/decisions.md` | `91b6483c3169` | `1af01b37268c` |
| modified | `docs/runbook.md` | `9bed67481315` | `569ff7bc6bfe` |
| modified | `scripts/local_loopback_full_cycle.py` | `3fe1cfba16de` | `2af44e1f7f81` |
| modified | `scripts/watch_loop_cycles.py` | `2ac8072ff88d` | `8726d40264a3` |

### 2026-12-13T22:08:36Z — ADR-120 reduz redundância na revisão e percorre um ciclo real

- Session ID: `adr120-compactacao-e-um-ciclo`
- Fingerprint final: `f3daa6ff5579e261352314dc8f3fd36d60f17b152374a65cd15514ff019e7fc0`
- Git final: `6eb3647c99fa`; status relevante: 18 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Vistas canônicas W21/W22 são enviadas como objetos. Bases idênticas são compartilhadas e placeholders vazios saem do prompt. Operações, instruções, rubrica e base integral são preservadas.

**Validações**

- 45 testes passaram, incluindo ALBERT e Lean locais. A reprodução do contexto de W21/W22 caiu para 58579 e 57957.
- Tentativa real 16446ce3-8625-4793-940d-d7fa9c84b291 fechou um ciclo como CYCLE_REJECTED no ALBERT. Tradução integral publicada, W31 no_op, W21/W22 locais por ausência de propostas técnicas, zero de cinco provas completas.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `f4ef9ede99fc` | `690f5806529d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/technical_review.py` | `f68f9d382ab9` | `ac4575aab912` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `c565345b6cf3` | `b6b90dd148f4` |
| modified | `control/test_albert.py` | `8d5e79dc8be3` | `904e18ee86c3` |
| modified | `control/test_m1251_dual_execution.py` | `72da4e7f6aec` | `c863c156cba6` |
| modified | `docs/decisions.md` | `1af01b37268c` | `207083d1e267` |

### 2026-12-13T22:53:25Z — ADR-121 implementado na branch arrumar-workers. Leitura incompleta do ALBERT é encaminhada à Luna 6 e o ciclo seguinte pode reapresentar a correção pela revisão normal.

- Session ID: `session-a8264dba937c9fa88472`
- Fingerprint final: `f24088fa8ce5e2f1f003d66259f7dd5c41fb54b4c63573d29854a7bfcbc2d852`
- Git final: `6eb3647c99fa`; status relevante: 21 item(ns)
- Delta factual: 0 adicionados, 10 modificados, 0 removidos

**Mudanças**

- Leanify registra a leitura incompleta antes da inicialização Lean e informa linhas, ambientes e categorias de falha.
- A correção Luna usa o TeX protegido, a fila por modelo e recibos por origem. W31 recebe uma prévia e pode propor reparos parciais completos.

**Decisões**

- O champion é preservado e a certificação exige a candidata canônica inteiramente lida. O plano limita a correção a uma chamada inicial e uma por candidata incompleta.

**Validações**

- 21 testes do ALBERT aprovados com Leanify e Lean locais, incluindo recuperação e certificação no segundo ciclo com Luna simulada. 77 testes adicionais e check local aprovados.

**Riscos/limites**

- A integração com a API real de correção Luna permanece sem execução nesta alteração.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/albert.py` | `d13827c9bf55` | `e885832ceea4` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/timing.py` | `37567e3b3203` | `05e71dea578a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `690f5806529d` | `071875248b4d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/latex_translation.py` | `3bcfffad2553` | `97e7704641f8` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `b6b90dd148f4` | `72f1e22c8e68` |
| modified | `control/test_albert.py` | `904e18ee86c3` | `9a5fb322f65a` |
| modified | `docs/decisions.md` | `207083d1e267` | `13d6f73318ef` |
| modified | `docs/runbook.md` | `569ff7bc6bfe` | `ccee8cc9c016` |
| modified | `scripts/local_loopback_full_cycle.py` | `2af44e1f7f81` | `fcbcf7b2037f` |
| modified | `scripts/loop_primer_terminal.py` | `9b2387120a20` | `c5c4fe5cb1e6` |

### 2026-12-13T23:05:25Z — Teste real do ADR-121 com um ciclo e o manuscrito integral na tentativa attempt-f94824d7-5d98-4771-8847-6b45a8d727e0.

- Session ID: `session-09cd2de00b07f31615ff`
- Fingerprint final: `f24088fa8ce5e2f1f003d66259f7dd5c41fb54b4c63573d29854a7bfcbc2d852`
- Git final: `6eb3647c99fa`; status relevante: 21 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- A tradução inicial da GPT-6 Luna foi verificada. As duas chamadas corretivas reais, para a base e para a candidata, foram reconciliadas como invalid_protected_tex e não publicaram TeX corrigido.

**Decisões**

- A tentativa encerrou pelo limite de um ciclo iniciado, em reading_repair_pending. Tradução, journal, gate e desfecho auditados. O monitor encerrou com código 0.

**Validações**

- W31 entregou quatro replace_text, todas aprovadas por W21 e W22 e presentes na candidata. ALBERT passou de 1 para 8 enunciados lidos e permaneceu com 0/5 provas completas, sem certificado.

**Riscos/limites**

- Os recibos invalid_protected_tex agregam falhas de preservação, sem registrar qual marcador, fragmento ou sintaxe invalidou a resposta.

### 2026-12-13T23:43:53Z — ADR-122 remove ALBERT, tradução automática e certificação Lean do loop padrão de manuscrito.

- Session ID: `session-8ce786f503d0de79e77e`
- Fingerprint final: `88d8c6152eb4758e5699bd2baf8523fe2b63c1e4d4e6aa38c0d16994c933ec9b`
- Git final: `6eb3647c99fa`; status relevante: 30 item(ns)
- Delta factual: 0 adicionados, 21 modificados, 0 removidos

**Mudanças**

- O M3 disponibiliza o TeX integral no idioma original. O runner prepara revisão de manuscrito sem configuração formal e verifica os pareceres canônicos de S20 para as edições técnicas aceitas.
- Desativados os despachos do tradutor. Planos históricos seguem consultáveis e perfis AMKL formais exigem seleção explícita.

**Validações**

- 93 testes passaram. A integração atravessou dois ciclos e os júris com pdfLaTeX e Poppler locais, modelos simulados e chamadas a ALBERT, tradução e certificação interceptadas. Também foi auditado o recibo histórico da tradução.
- Check local do projeto e git diff --check passaram.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py` | `40e0f9bb1977` | `09adfc9b2293` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `528219a13f55` | `7a18715cbb4a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `071875248b4d` | `1d638bcbc89a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `b533d543f444` | `abfe35ef4f65` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `3b1c12bd471d` | `c408de3ed004` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/latex_source.py` | `dbcd1b07a0d8` | `9806506f64b3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/latex_translation.py` | `97e7704641f8` | `eeae886fce47` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/monitor.py` | `97bfe0fd67f8` | `c4d1dbd93de6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `582c9a2fe199` | `324c6fd78242` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `c7abc3866905` | `7260ee9bcca3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/technical_review.py` | `ac4575aab912` | `f3c0192fbe89` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `72f1e22c8e68` | `e10698d555eb` |
| modified | `control/test_albert.py` | `9a5fb322f65a` | `d92f7048fcfa` |
| modified | `control/test_local_loopback_full_cycle.py` | `c98463467aae` | `da581cba8ed8` |
| modified | `control/test_loop_primer_terminal.py` | `b0a3bb24d7b7` | `d20901afe5a4` |
| modified | `docs/architecture.md` | `fb037c9527f4` | `032137f4d710` |
| modified | `docs/decisions.md` | `13d6f73318ef` | `3e420ec5ad3c` |
| modified | `docs/runbook.md` | `ccee8cc9c016` | `3014e6f547bf` |
| modified | `scripts/local_loopback_full_cycle.py` | `fcbcf7b2037f` | `35b326bd860e` |
| modified | `scripts/loop_primer_terminal.py` | `c5c4fe5cb1e6` | `a94b12732d7e` |
| modified | `scripts/watch_loop_cycles.py` | `8726d40264a3` | `fa6abe8adf99` |

### 2026-12-13T23:54:08Z — Teste real do ADR-122 em arrumar-workers com um ciclo iniciado e o TeX integral. Tentativa attempt-f48e638f-92fe-447e-b42c-6e20b78b70d4.

- Session ID: `session-374b71962167c633c9c5`
- Fingerprint final: `88d8c6152eb4758e5699bd2baf8523fe2b63c1e4d4e6aa38c0d16994c933ec9b`
- Git final: `6eb3647c99fa`; status relevante: 30 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Decisões**

- O diagnóstico GLOBAL_PLATEAU registrou ganho médio de 0,10 com MDE 0,25. A política, sem relatórios de gates finais, aplicou PAUSE por TECHNICAL_BLOCK e preservou o champion v0000.

**Validações**

- Conferidos 13 gates aprovados, 20 chamadas reais, duas respostas de workers rejeitadas pelo contrato e nenhuma chamada de tradução ou ALBERT.
- O júri inicial ficou inconclusivo. Na rodada extra, três jurados favoreceram a candidata e o meta-revisor confirmou.

### 2026-12-14T00:01:38Z — ADR-123 fixa o mínimo de 50 ciclos avaliados consecutivos para GLOBAL_PLATEAU.

- Session ID: `session-796ad556b4745adb1335`
- Fingerprint final: `110340f5d8721cb96e8f0d54b5a16cff5cc3bdcf6b7bb7f1fd4501554fb10e8a`
- Git final: `6eb3647c99fa`; status relevante: 38 item(ns)
- Delta factual: 0 adicionados, 11 modificados, 0 removidos

**Mudanças**

- O diagnóstico publica OBSERVING quando o sinal recente de estagnação global ainda carece da janela mínima. M10 aplica a política comum de candidatas nesse estado.

**Decisões**

- A nova versão do diagnóstico exige 50 avaliações consecutivas abaixo do MDE. Rejeição interrompe a sequência e julgamento extra pertence ao mesmo ciclo.

**Validações**

- 129 testes de diagnóstico, política e contratos e 32 testes do runner e terminal passaram. O replay da tentativa real classificou o ciclo inicial como OBSERVING na regra nova e revalidou o PAUSE histórico pela versão original.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/diagnosis.py` | `59036f5bb923` | `ddf7eb59729a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `e655e793d572` | `08208fd49ff9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/refocus.py` | `f346e70a2639` | `0dc6397af743` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `e10698d555eb` | `56facea51373` |
| modified | `config/schemas/diagnosis-manifest.schema.json` | `9a58a0e027f0` | `c5276da30aed` |
| modified | `config/schemas/diagnosis.schema.json` | `6a2d9ccb1f2c` | `60e6668f9326` |
| modified | `control/test_contracts.py` | `e0df4ab91352` | `84ee1bddf5d7` |
| modified | `control/test_m10_policy_finalization.py` | `ff4916be05e1` | `62890a4c7314` |
| modified | `control/test_m9_diagnosis.py` | `3c2ba880144c` | `0ba3b249ba28` |
| modified | `docs/decisions.md` | `3e420ec5ad3c` | `b5d1ae99be7c` |
| modified | `docs/runbook.md` | `3014e6f547bf` | `f4d89ef68271` |

### 2026-12-14T00:27:42Z — Teste real do ADR-123 na branch arrumar-workers. A tentativa attempt-28d604df-8bd1-4a2c-b062-2790b4a7fde4 concluiu um ciclo com o TeX integral.

- Session ID: `session-b97070e9cb32558a010e`
- Fingerprint final: `110340f5d8721cb96e8f0d54b5a16cff5cc3bdcf6b7bb7f1fd4501554fb10e8a`
- Git final: `6eb3647c99fa`; status relevante: 38 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Mudanças**

- A pedido do W31, o operador apontou o Teorema Unicidade do limite no texto congelado. A autorização e os bytes de entrada foram preservados.

**Decisões**

- M9 versão 1.2.0 registrou OBSERVING com uma rodada avaliada de cinquenta necessárias. M10 aplicou ARCHIVE_PARETO. A candidata ficou arquivada e o champion foi preservado. O runner parou no limite de um ciclo concluído.

**Validações**

- Quatorze chamadas reais, sem rejeição de schema, e 13 gates aprovados. Três jurados empataram a comparação, com confirmação do meta-revisor. A entrega M13 foi revalidada.

### 2026-12-14T00:47:36Z — Organização dos artefatos de execução da branch arrumar-workers desde a criação no reflog em 12/12/2026 às 19h55.

- Session ID: `session-633cce6e4d0cbb507f5f`
- Fingerprint final: `0d180fbf98ed18268932c91fb9cf6d0185f4bf163c90660c0529503f26a60de3`
- Git final: `6eb3647c99fa`; status relevante: 42 item(ns)
- Delta factual: 2 adicionados, 2 modificados, 2 removidos

**Mudanças**

- Movidos 289 arquivos em 15 lotes auxiliares, 14 lotes de acompanhamento e dois relatórios para o acervo histórico. O inventário local relaciona as 15 raízes canônicas e os caminhos anteriores.
- A lixeira recuperável recebeu 51 itens, incluindo uma preparação substituída sem despacho, cópias idênticas do TeX e resíduos de compilação. Os PDFs e a evidência canônica foram preservados.

**Validações**

- Conferidos 216 links, os 51 itens na lixeira e os hashes de plano, desfecho e journal das 15 tentativas. A última entrega foi auditada novamente como ARCHIVE_PARETO em CYCLE_COMPLETE. Check local aprovado.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `arquivo-historico/relatorios/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md` | `-` | `532c1b6ca53a` |
| added | `arquivo-historico/relatorios/relatorio-w31-albert-2026-12-13.md` | `-` | `8a691242a52d` |
| modified | `arquivo-historico/INDICE.md` | `180508cc1be6` | `d28be88b5622` |
| modified | `arquivo-historico/README.md` | `2e0b2f764fe4` | `f5d1b5b515f8` |
| deleted | `docs/execucoes/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md` | `225b5a1e7905` | `-` |
| deleted | `docs/execucoes/relatorio-w31-albert-2026-12-13.md` | `994eeb08395a` | `-` |

### 2026-12-14T00:52:33Z — Consolidação do histórico das 15 tentativas da branch arrumar-workers para publicação com as mudanças do loop.

- Session ID: `session-eac08e428015e6df8ed7`
- Fingerprint final: `41f95543cb66004e9cdd945b6a373a7b30f0fc66039a989d9d4e0ced68d89eec`
- Git final: `6eb3647c99fa`; status relevante: 43 item(ns)
- Delta factual: 1 adicionados, 1 modificados, 0 removidos

**Mudanças**

- Adicionado relatório versionado com tentativas, contagem de ciclos, desfechos e resultados dos júris dos ADRs 122 e 123.

**Decisões**

- O acervo privado e as raízes canônicas das tentativas mantêm as políticas de custódia dos ADRs 097 e 098.

**Validações**

- Conferidos os eventos canônicos das 15 tentativas, check local, sintaxe Python e JavaScript e validação de shell. A auditoria M13 do ciclo de revisão direta já foi revalidada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `arquivo-historico/relatorios/historico-execucoes-arrumar-workers.md` | `-` | `36ffff6d9c21` |
| modified | `arquivo-historico/INDICE.md` | `d28be88b5622` | `43403067e609` |

### 2026-12-14T01:05:09Z — Validação pré-merge do PR 86 e ajuste do preflight para usar a lista de modelos Luna já normalizada.

- Session ID: `session-ffdfe9ff193701374018`
- Fingerprint final: `27f64bb712e17503727b9e19ac1c5c6981138e0dfad4303c1115d8bdff9dc42d`
- Git final: `dd036faffa74`; status relevante: 1 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- Removida a deduplicação e ordenação redundantes após a retirada do tradutor. O preflight consulta o catálogo com a saída canônica de _luna_models.

**Decisões**

- Validação executada localmente porque GitHub Actions está desativado no repositório.

**Validações**

- A descoberta local executou 899 testes carregados, com 893 aprovados e 6 skips. Dez módulos exigiram o diretório do pacote no PYTHONPATH. A reexecução desses módulos aprovou 98 testes, com 8 skips, e a revalidação do runner e do terminal aprovou mais 32 testes.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `arquivo-historico/relatorios/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md` | `532c1b6ca53a` | `1de2ada25d37` |
| modified | `scripts/local_loopback_full_cycle.py` | `35b326bd860e` | `0841344abddd` |

### 2026-12-21T22:33:58Z — ADR-124: corrigidos bloqueios de isolamento AppArmor/bwrap, continuidade multiciclo, entrada PDF+ZIP, histórico limitado, contratos de revisão direta e auditoria Pareto; validados 8 ciclos completos reais com chatgpt/gpt-6-luna e chatgpt/gpt-5.6-luna via OmniRoute.

- Session ID: `session-17d4c899e1f95ed2c723`
- Fingerprint final: `76b4d678fd757d151a6ac5c5cd021bedca5b53ee7ac92e1b4e24b326bb9d1844`
- Git final: `e9d8b40abd3f`; status relevante: 16 item(ns)
- Delta factual: 0 adicionados, 16 modificados, 0 removidos

**Mudanças**

- scripts/amkl_gateway_isolation.py: fallback bwrap mantendo todas as verificações fail-closed de gateway_network_isolated() sob kernel.apparmor_restrict_unprivileged_userns=1.
- inference_backends.py: inspect_luna_catalog() usa loopback IPv4 127.0.0.1 com Host localhost:20128 e teto de 4 MiB.
- orchestrator.py, execution.py, scientific_brief.py, inference.py, gates.py: propagação do paper.tex do champion promovido, histórico limitado task_history em manuscript_review, enum de affected_claims vigente no ciclo, schema replace_text para W11/W51, briefing direto anti-input_return e guarda de KeyError em math_critical_issues.
- policy.py, finalization.py, delivery.py, evaluation.py: exclusão de referências Pareto futuras na revalidação histórica multiciclo e omissão de duplicatas imutáveis source/* no pacote cego quando latex-source/*.tex existir.
- scripts/local_loopback_full_cycle.py: suporte a --pdf-input / artigo.pdf + source.zip, severidade 100 em manuscript_review, max_extra_judgments=None em context_only e atualização/revinculação do claim de proveniência a cada ciclo.

**Decisões**

- ADR-124 documentado em docs/decisions.md e arquivo-historico/orientacao/PLANS.md preservando todos os invariantes fail-closed, PDF imutável e auditoria M13.

**Validações**

- 8 ciclos completos reais auditados (M13 status=pass) via OmniRoute com chatgpt/gpt-6-luna e chatgpt/gpt-5.6-luna: attempt-b784d335 (5 ciclos consecutivos LaTeX, 59/59 chamadas stop, ARCHIVE_PARETO), attempt-84272885 (1 ciclo PDF+ZIP, original_pdf.unchanged=true, 13 chamadas, ARCHIVE_PARETO) e attempt-f943b3b6 (2 ciclos LaTeX, 30 chamadas, REFOCUS_AND_CONTINUE).
- Regressão completa: py_compile, bash -n bin/*.sh, bash bin/check.sh, scripts/m13_system_check.py (28/28 ok), unittest discover -s control (1007 testes, 1003 pass inicialmente + 4 erros de assinatura corrigidos e revalidados 13/13 em test_adr075_review_contract e testes multiciclo/PDF+ZIP).

**Riscos/limites**

- W41 mantém maxItems=1 no schema local (ADR-112); se o modelo tentar enviar 2 edições em uma única proposta W41, a resposta é rejeitada como schema_invalid sem travar o ciclo. Chamadas remotas via OmniRoute ainda dependem da estabilidade do upstream ChatGPT.

**Próximos passos**

- Opcional: commitar as alterações da ADR-124 ou executar um novo ciclo em modo AMKL formal quando houver política matemática alvo congelada.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `7a18715cbb4a` | `94c7d82087f7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `176069b71bd6` | `a0b0930a9c0d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `1d638bcbc89a` | `4d7ce4a38ef3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/finalization.py` | `0e5329b5b9fb` | `c94e6a31c0d7` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `abfe35ef4f65` | `240b054ff300` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `c408de3ed004` | `c062b2923252` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `008caccba346` | `849d13cbb956` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `324c6fd78242` | `58447297898a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `08208fd49ff9` | `58ac14c8da3a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `7260ee9bcca3` | `686b3a9c4537` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `56facea51373` | `fd109b19eb8f` |
| modified | `control/test_amkl_luna_20128.py` | `bf1a26cbc948` | `159c97e54411` |
| modified | `control/test_local_loopback_full_cycle.py` | `da581cba8ed8` | `ef6ee957ac87` |
| modified | `docs/decisions.md` | `b5d1ae99be7c` | `b7c91bb84725` |
| modified | `scripts/amkl_gateway_isolation.py` | `d4b1fb8669ae` | `23a96b7adda6` |
| modified | `scripts/local_loopback_full_cycle.py` | `0841344abddd` | `a69815f487bf` |

### 2026-12-21T22:56:41Z — ADR-125 (branch feat/adr125-omniroute-any-model a partir de 42958aa): removida a restrição exclusiva aos dois modelos GPT-Luna / prefixo chatgpt/ no OmniRoute 20128 e liberado o uso de variantes explícitas de esforço (chatgpt/gpt-6.1-terra + chatgpt/gpt-6.1-terra-low) e qualquer <provider>/<model> listado no OmniRoute.

- Session ID: `session-c453b00e124b10318fc4`
- Fingerprint final: `91fd03d35fe0b1bbe97c28eee6d950e6431a64785958ea3ed209e1e9810fbd98`
- Git final: `42958aae8d8a`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 10 modificados, 0 removidos

**Mudanças**

- gateway_evidence.py: adicionados omniroute_model_parts(), omniroute_model_base_group() e omniroute_served_models(); luna_model_group() aceita qualquer <provider>/<model> explícito sem aliases dinâmicos (auto/default/latest) e preserva variantes de esforço distintas como grupos próprios.
- inference.py, inference_providers.py, scripts/local_loopback_full_cycle.py: aceitação de qualquer <provider>/<model> em LUNA_20128_ENDPOINT com reported_upstream derivado do prefixo, compatibilidade com perfis históricos v2 e validação de served_model em provider_failure() aceitando o nome nativo sem sufixo de esforço quando o alvo solicitado declara esse sufixo.
- docs/examples/omniroute-terminal-models.json e scripts/loop_primer_terminal.py: inclusão de variantes gpt-6.1-terra-low/medium/high e atalho M para digitar qualquer ID <provider>/<model> no terminal, preservando modelos salvos no preset.

**Decisões**

- ADR-125 documentada em docs/decisions.md e arquivo-historico/orientacao/PLANS.md mantendo rejeição fail-closed de aliases dinâmicos, sobreposição exata entre produção e avaliação, e substituição silenciosa de modelo ou provedor.

**Validações**

- Offline: 108/108 testes em test_amkl_luna_20128, test_amkl_luna_exploratory, test_amkl_luna_local, test_amkl_gateway, test_loop_primer_terminal, test_omniroute_luna_launcher e test_inference_providers; scripts/m13_system_check.py (28/28 OK); py_compile, bash -n e bin/check.sh OK.
- Execução real ao vivo (attempt-20b632bc-2127-4cd8-9646-665891b5e184): prepare + preflight OK (catalog_status=listed para chatgpt/gpt-6.1-terra e chatgpt/gpt-6.1-terra-low), todos os 6 workers (W11, W31, W41, W51, W21, W22) concluídos em chatgpt/gpt-6.1-terra, 13 gates aprovados e 1ª avaliação do juror-math em chatgpt/gpt-6.1-terra-low reconciliada (served_model=gpt-6.1-terra).

**Riscos/limites**

- Bloqueio externo de cota da conta ChatGPT no OmniRoute na 2ª chamada do júri (B/A) de attempt-20b632bc e em attempt-f7ace885: HTTP 400 'The ChatGPT user has reached their Subscription Sharing usage limit. Ask the user to try again after their usage limit resets or use an API key instead.'

**Próximos passos**

- Após o reset do limite da conta ChatGPT no OmniRoute (ou usando outro provedor/chave API), executar novamente 1 ciclo completo com terra-models.json (chatgpt/gpt-6.1-terra + chatgpt/gpt-6.1-terra-low) e auditar com m13_system_check.py.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `b1893a1557f0` | `2eb3b915fb13` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `c062b2923252` | `93c5cfcd1ff6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `f8d7ad06e6e1` | `a2f536058270` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `fd109b19eb8f` | `ca63884030aa` |
| modified | `control/test_amkl_luna_20128.py` | `159c97e54411` | `3b95f12d830f` |
| modified | `control/test_amkl_luna_exploratory.py` | `cc8cad05d897` | `3eb8da978c29` |
| modified | `docs/decisions.md` | `b7c91bb84725` | `628ee8df2520` |
| modified | `docs/examples/omniroute-terminal-models.json` | `e016fded080d` | `7f672e0dc4df` |
| modified | `scripts/local_loopback_full_cycle.py` | `a69815f487bf` | `54ebe2e9cb4f` |
| modified | `scripts/loop_primer_terminal.py` | `a94b12732d7e` | `75fed649bc47` |

### 2026-12-21T23:29:11Z — ADR-125 validada ao vivo com ciclo completo PROMOTE (v0000 -> v0001) usando chatgpt/gpt-6.1-terra e chatgpt/gpt-6.1-terra-low em attempt-9ab61d63-7461-411d-bb8c-b7d28a509757.

- Session ID: `session-9942b3cd3e3e64127f8c`
- Fingerprint final: `91fd03d35fe0b1bbe97c28eee6d950e6431a64785958ea3ed209e1e9810fbd98`
- Git final: `42958aae8d8a`; status relevante: 10 item(ns)
- Delta factual: 0 adicionados, 0 modificados, 0 removidos

**Validações**

- Execução real completa (attempt-9ab61d63-7461-411d-bb8c-b7d28a509757): 13/13 chamadas reconciliadas (6 workers em chatgpt/gpt-6.1-terra + 6 jurados cegos e 1 meta-revisor em chatgpt/gpt-6.1-terra-low, todos finish_reason=stop), 13 gates aprovados, ação PROMOTE para versions/champion/v0001 (tex sha256 3bdba6c1...) e auditoria independente scripts/m13_system_check.py --verify-root retornando status=pass.

**Próximos passos**

- Opcional: commitar feat/adr125-omniroute-any-model e abrir PR.

### 2026-12-22T07:15:04Z — Branch loop-sério criada a partir da main (ef49eb5), manuscrito MOA-VAP convertido para LaTeX/ZIP e ADR-126 implementado para contexto em PDF+ZIP e janela declarada em --context-only; tentativa 10 ciclos concluiu ciclo 1 e parou em UNCERTAIN por timeout de 360 s em W22 no ciclo 2.

- Session ID: `session-503cf57227890733ec86`
- Fingerprint final: `d9f6d8c0350d225bcd8107cbe822b5e21791856ca7f8c08bc9f8ad7f6579b0be`
- Git final: `ef49eb545381`; status relevante: 7 item(ns)
- Delta factual: 2 adicionados, 5 modificados, 0 removidos

**Mudanças**

- Reconstruído manuscritos/moa-vap/paper.tex (18 páginas, 55.671 bytes, compilando sem erros via pdflatex), empacotado source.zip e criado manuscritos/moa-vap/luna-models.json com chatgpt/gpt-6.1-terra-medium nos 15 workers e chatgpt/gpt-6.1-terra-high nos 4 avaliadores.
- ADR-126: em orchestrator.py (_task), entradas PDF+ZIP em manuscript_review entregam somente latex-source/paper.tex aos workers (omitindo artifacts/extracted/ e artifacts/rendered/); em scripts/local_loopback_full_cycle.py, adicionado --context-limit (1..2000000) exclusivo para --context-only, congelado no plano e coberto em control/test_local_loopback_full_cycle.py.

**Decisões**

- Preservadas intactas as tentativas attempt-61bf9bf2-9bdf-4027-90b2-f47b4c504157 (bloqueada por janela 82.768 pré-ADR-126) e attempt-44b1b8b6-d273-4b26-8851-6e6129606609 (reserva UNCERTAIN r-83278ac4205900f84aef46201aa0996ee1db7109 em W22 no ciclo 2 por timeout de 360 s), sem retry automático.

**Validações**

- pdflatex 2 passes (18 páginas, zero undefined refs/cites), _zip_info OK, validate-luna-models OK, unittest 64/64 OK (test_local_loopback_full_cycle, test_amkl_luna_20128, test_amkl_luna_exploratory) e bin/check.sh OK.
- Execução real attempt-44b1b8b6-d273-4b26-8851-6e6129606609: ciclo 1 concluído em CYCLE_COMPLETE (20 chamadas, 13 gates OK, 2 rodadas de júri, decisão REJECT); ciclo 2 bloqueou em W22 após timeout de 360 s; OmniRoute /v1/models responde HTTP 200.

**Riscos/limites**

- Reserva r-83278ac4205900f84aef46201aa0996ee1db7109 permanece UNCERTAIN na tentativa attempt-44b1b8b6-d273-4b26-8851-6e6129606609 sem prova de não consumo.

**Próximos passos**

- Aguardar autorização explícita do operador para preparar e executar uma nova tentativa isolada de 10 ciclos com --context-limit 400000 (ou decidir se deseja commitar o ADR-126 e manuscritos/moa-vap na branch loop-sério).

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `manuscritos/moa-vap/luna-models.json` | `-` | `3fdae58a885a` |
| added | `manuscritos/moa-vap/paper.tex` | `-` | `e64daf80a820` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `58447297898a` | `3a4fab3cf75b` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `ca63884030aa` | `f02904b31ee3` |
| modified | `control/test_local_loopback_full_cycle.py` | `ef6ee957ac87` | `1fb0e933152a` |
| modified | `docs/decisions.md` | `628ee8df2520` | `de1a8874ccf6` |
| modified | `scripts/local_loopback_full_cycle.py` | `54ebe2e9cb4f` | `2230d70d71cd` |

### 2026-12-24T15:14:29Z — ADR-127 na branch main: Centro de Controle CLI expandido com todas as 62 opções de modelos OmniRoute (incluindo seletor filtrável por papel), esquema animado em tempo real persistente ciclo a ciclo (loop_primer_visualizer.py) e teste real autorizado de 3 ciclos com chatgpt/gpt-6-luna-xhigh (workers) e chatgpt/gpt-6.1-terra-medium (juízes e meta-revisor) auditado com M13 PASS.

- Session ID: `session-39a4363566c1b2c3f6b3`
- Fingerprint final: `81ebff0ef8f7adc29f33cc049ed3d11617b69cd95f7fea940d5245c5d6964bc2`
- Git final: `ef49eb545381`; status relevante: 14 item(ns)
- Delta factual: 1 adicionados, 8 modificados, 0 removidos

**Mudanças**

- docs/examples/omniroute-terminal-models.json: catálogo expandido para 62 modelos explícitos e variantes de esforço (incluindo -low, -medium, -high, -xhigh, -max, -ultra e -persistent); gateway_evidence.py: _LUNA_EFFORT inclui persistent.
- scripts/loop_primer_visualizer.py: novo visualizador read-only animado mostrando toda a topologia (M3, M00, 5 departamentos/15 workers S10..S50, Síntese, Merge, Gates, Júri Cego A/B+B/A e Meta-Revisor, Diagnóstico M9, Decisão/Finalizador M10, seta de retorno de loop e trilha persistente de ciclos).
- scripts/loop_primer_terminal.py e scripts/watch_loop_cycles.py: seletor interativo filtrável de catálogo (Espaço/L), integração do esquema animado em 06 Execução, flags --context-limit e --watch, e flag --animate no monitor.

**Decisões**

- ADR-127 registrado em docs/decisions.md, arquivo-historico/orientacao/PLANS.md e docs/runbook.md mantendo integridade read-only do visualizador e separação obrigatória entre produção e avaliação (meta-reviewer agrupado com jurados).

**Validações**

- Offline: 91/91 testes passando (13 em test_loop_primer_terminal + 78 em test_watch_loop_cycles, test_amkl_luna_20128, test_amkl_luna_exploratory, test_amkl_gateway e test_local_loopback_full_cycle), py_compile e bin/check.sh OK.
- Live (3 ciclos autorizados): attempt-a68ff062-e17b-4231-806c-52824aabeed5 concluída em 8m00s com 3/3 ciclos completos, 46 chamadas (1,63M tokens), 13/13 gates aprovados em todos os ciclos, 100 quadros animados de transição capturados em tempo real e m13_system_check.py --cycle-id 2 PASS.

**Próximos passos**

- Usar loop-primer interativamente (ou loop-primer --watch <attempt_id> / watch_loop_cycles.py --animate --follow) para acompanhar futuras execuções e decidir se deseja commitar as alterações acumuladas na branch main.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `scripts/loop_primer_visualizer.py` | `-` | `2c171030c3b1` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `2eb3b915fb13` | `f81c32478ba1` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `f02904b31ee3` | `14c392662b18` |
| modified | `control/test_loop_primer_terminal.py` | `d20901afe5a4` | `133052f380b6` |
| modified | `docs/decisions.md` | `de1a8874ccf6` | `badeefeab9ea` |
| modified | `docs/examples/omniroute-terminal-models.json` | `7f672e0dc4df` | `7889cd43a84a` |
| modified | `docs/runbook.md` | `f4d89ef68271` | `b3144a3399b0` |
| modified | `scripts/loop_primer_terminal.py` | `75fed649bc47` | `c8689f82e383` |
| modified | `scripts/watch_loop_cycles.py` | `fa6abe8adf99` | `d25050454b46` |

### 2026-12-25T13:04:07Z — ADR-128: loop-primer lê o catálogo vivo do OmniRoute 20128 e substitui modelos perdidos antes de congelar o plano

- Session ID: `session-18e496d59cf9f2ea0f54`
- Fingerprint final: `9412c0039f62a93dfb09f36643a2d011c31e3ab527de390f26ccb77201562c32`
- Git final: `450b4a9a3c70`; status relevante: 20 item(ns)
- Delta factual: 2 adicionados, 16 modificados, 0 removidos

**Mudanças**

- Novo omniroute_catalog.py classifica modelos selecionáveis, apelidos e rotas dinâmicas, e escolhe substitutos preservando a independência entre produção e avaliação
- IDs de múltiplos segmentos e no-think/ aceitos somente na rota 20128; apelidos recusados antes da reserva
- Comando list-models no runner e --maintenance-model no prepare

**Decisões**

- Substituição só antes do plano; durante a execução permanece a recusa sem fallback

**Validações**

- 60 módulos de teste (1028 testes) sem falhas; 993 modelos vivos aceitos pela validação de rota offline; GET autenticado e tela real conferidos, sem inferência

**Riscos/limites**

- Constar no catálogo não prova saída estruturada nem identidade reportada; provedores além de chatgpt/ não foram exercitados com inferência

**Próximos passos**

- Com autorização, enviar uma chamada curta por provedor para conferir identidade e saída estruturada

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/omniroute_catalog.py` | `-` | `139e13b06db7` |
| added | `control/test_omniroute_catalog.py` | `-` | `d3acdf7ae194` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `58aa398dc852` | `02c0e78aca36` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `f81c32478ba1` | `97ec4cabda4a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `93c5cfcd1ff6` | `f3eb04dc364a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `849d13cbb956` | `85bda32116a6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `a2f536058270` | `2f189a147a9c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/__init__.py` | `7ad7aecf52f8` | `36d10a3f1e62` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/monitor.py` | `c4d1dbd93de6` | `f1e878671600` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/transport.py` | `ecbbf1cc91c1` | `f344addfe9f0` |
| modified | `README.md` | `d252ef290d1e` | `34a8cadb9006` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `14c392662b18` | `78a22377a2d7` |
| modified | `control/test_loop_primer_terminal.py` | `133052f380b6` | `b4e4f46af2da` |
| modified | `control/test_maintenance_harness.py` | `1581e8c95900` | `2fbe52ecc807` |
| modified | `docs/decisions.md` | `badeefeab9ea` | `ae94fdf6631a` |
| modified | `docs/runbook.md` | `b3144a3399b0` | `f08396a15d89` |
| modified | `scripts/local_loopback_full_cycle.py` | `2230d70d71cd` | `db7b55eda936` |
| modified | `scripts/loop_primer_terminal.py` | `c8689f82e383` | `8c8da69fd263` |

### 2026-12-25T13:14:02Z — ADR-128: teste real por provedor e correção da reação a provedor indisponível no OmniRoute

- Session ID: `session-040ae6f0069554b26de8`
- Fingerprint final: `72b206a2958f6ffcff19591c64bfd040b58582423a972010b0e74261e5178364`
- Git final: `450b4a9a3c70`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Erros repassados pelo OmniRoute distinguem modelo inexistente, provedor sem login ou configuração e chave do gateway recusada

**Validações**

- Uma chamada curta por provedor (10): chatgpt, cx e kg válidos; cxa, dva, cfp, ddgw e mmcode sem configuração; modelos testados de cu e ollama inexistentes
- 60 módulos (1032 testes) sem falhas

**Riscos/limites**

- cu e ollama tiveram só um modelo testado; os demais modelos deles não foram exercitados

**Próximos passos**

- Configurar no OmniRoute os provedores desejados entre cxa, dva, cfp, ddgw e mmcode

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `85bda32116a6` | `a6605703b48f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/omniroute_catalog.py` | `139e13b06db7` | `24c3c67576c2` |
| modified | `control/test_omniroute_catalog.py` | `d3acdf7ae194` | `8e7fc6190435` |
| modified | `docs/decisions.md` | `ae94fdf6631a` | `a27cbdf1ab36` |
| modified | `scripts/local_loopback_full_cycle.py` | `db7b55eda936` | `75ff89a1cc6b` |
| modified | `scripts/loop_primer_terminal.py` | `8c8da69fd263` | `6120dc910fd6` |

### 2026-12-25T13:35:37Z — ADR-129: loop-primer escolhe arquivos pela janela do gerenciador de arquivos do desktop

- Session ID: `session-7948965f01da3946353d`
- Fingerprint final: `ba0ea1011c7929f71c4da899996ae5ea8311ce56d08f830651f032167b8d1d2b`
- Git final: `450b4a9a3c70`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 8 modificados, 0 removidos

**Mudanças**

- Fonte .tex e JSONs de configuração AMKL e política matemática abrem a janela do desktop via zenity e portal, com caminho digitado como alternativa
- Leitura interativa do catálogo do OmniRoute espera até 15 s; a conferência antes do despacho mantém 4 s

**Validações**

- 1037 testes sem falhas; janela real do Nautilus aberta e fechada pela CLI em GNOME/Wayland, sem iniciar tentativa

**Riscos/limites**

- A seleção com clique foi exercitada com substituto da janela, não por uma pessoa

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `a6605703b48f` | `a9a48cf75bc9` |
| modified | `README.md` | `34a8cadb9006` | `f50867fbd59d` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `78a22377a2d7` | `886f0586077a` |
| modified | `control/test_loop_primer_terminal.py` | `b4e4f46af2da` | `c3c0d3b8dda7` |
| modified | `control/test_omniroute_catalog.py` | `8e7fc6190435` | `9721599ee7aa` |
| modified | `docs/decisions.md` | `a27cbdf1ab36` | `c85df74d9e9c` |
| modified | `docs/runbook.md` | `f08396a15d89` | `ebcd40407b7c` |
| modified | `scripts/loop_primer_terminal.py` | `6120dc910fd6` | `778064e076a7` |

### 2026-12-25T15:53:55Z — ADR-130: tentativas encerradas, ensaios e documentos sem uso movidos para o acervo histórico

- Session ID: `session-ecf2424127f3b787b0c5`
- Fingerprint final: `ee369f604886aa7f93f9d539c232f0ba705c058245887a3e9597f85d02a4396a`
- Git final: `8059ad698976`; status relevante: 29 item(ns)
- Delta factual: 16 adicionados, 11 modificados, 99 removidos

**Mudanças**

- 86 tentativas do runner, replays P2520, ingestões M3, smokes M6, ensaios e três checkouts do OmniRoute saíram de runtime/ para arquivo-historico/local/
- Relatórios datados, exemplos P2520 e patches do gateway saíram de docs/ para o acervo; links e índice atualizados

**Validações**

- 32 mil arquivos conferidos por SHA-256; checkouts por contagem e tamanho; suíte completa sem falhas; auditoria M13 de duas promoções aprovada a partir do acervo

**Riscos/limites**

- Tentativa arquivada só passa na auditoria M13 com o bind mount do runbook; a demo d45eb426 exige também o código do commit 7eddb4f

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `arquivo-historico/evidencias-versionadas/amkl-p2520/amkl-p2520-material-w31-support.json` | `-` | `1bad0db8e637` |
| added | `arquivo-historico/evidencias-versionadas/amkl-p2520/amkl-p2520-proof-obligations.json` | `-` | `24f4a264dabe` |
| added | `arquivo-historico/evidencias-versionadas/amkl-p2520/amkl-p2520-w31-support.json` | `-` | `8acc831604ad` |
| added | `arquivo-historico/evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-destination.patch` | `-` | `c7f0871a0564` |
| added | `arquivo-historico/evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-identity.patch` | `-` | `f03ec0429fe0` |
| added | `arquivo-historico/evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-output-limit.patch` | `-` | `8a3bd57b29bb` |
| added | `arquivo-historico/evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-policy.patch` | `-` | `caf4630cd2f9` |
| added | `arquivo-historico/evidencias-versionadas/patches-gateway/openrouter-generation-preflight-proposta.patch` | `-` | `219502a3a81d` |
| added | `arquivo-historico/relatorios/amkl-fase-04.md` | `-` | `d60674d45843` |
| added | `arquivo-historico/relatorios/amkl-validacao-transporte-remoto.md` | `-` | `67486e9b0fad` |
| added | `arquivo-historico/relatorios/execucoes/divisibilidade/README.md` | `-` | `aabd58ed70b2` |
| added | `arquivo-historico/relatorios/execucoes/divisibilidade/champion-v0001.tex` | `-` | `21997a83a0c0` |
| added | `arquivo-historico/relatorios/execucoes/relatorio-limites-matematica-2026-12-12.md` | `-` | `ab7b4ad34dbf` |
| added | `arquivo-historico/relatorios/execucoes/relatorio-omniroute-sem-albert-2026-12-12.md` | `-` | `ea706144a52a` |
| added | `arquivo-historico/relatorios/execucoes/relatorio-tres-promocoes.md` | `-` | `3f8af28df09c` |
| added | `arquivo-historico/relatorios/relatorio-amkl.md` | `-` | `fa6d18c5740e` |
| modified | `README.md` | `f50867fbd59d` | `30eb96d29cde` |
| modified | `arquivo-historico/INDICE.md` | `43403067e609` | `bb47e95bbaa5` |
| modified | `arquivo-historico/README.md` | `f5d1b5b515f8` | `72cc3bb52a96` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `886f0586077a` | `dabaf15f83f1` |
| modified | `arquivo-historico/relatorios/amkl-adr-062.md` | `6608b4c6d15c` | `4ecfb3f16211` |
| modified | `arquivo-historico/relatorios/amkl-fase-05.md` | `3b255ab8e5bf` | `c308321c85bc` |
| modified | `arquivo-historico/relatorios/amkl-operational-validation-plan.md` | `caea18c63797` | `fafb565316ea` |
| modified | `arquivo-historico/relatorios/relatorio-w31-albert-2026-12-13.md` | `8a691242a52d` | `55070b23a0ca` |
| modified | `docs/decisions.md` | `c85df74d9e9c` | `4cf98f3669ed` |
| modified | `docs/demo-mvp-local.md` | `e53c346f6e90` | `1b63e9a32427` |
| modified | `docs/runbook.md` | `ebcd40407b7c` | `b4df31a84eae` |
| deleted | `docs/amkl-fase-04.md` | `d60674d45843` | `-` |
| deleted | `docs/amkl-validacao-transporte-remoto.md` | `e69231d6dccd` | `-` |
| deleted | `docs/examples/amkl-p2520-material-w31-support.json` | `1bad0db8e637` | `-` |
| deleted | `docs/examples/amkl-p2520-proof-obligations.json` | `24f4a264dabe` | `-` |
| deleted | `docs/examples/amkl-p2520-w31-support.json` | `8acc831604ad` | `-` |
| deleted | `docs/examples/omniroute-3.8.55-amkl-destination.patch` | `c7f0871a0564` | `-` |
| deleted | `docs/examples/omniroute-3.8.55-amkl-identity.patch` | `f03ec0429fe0` | `-` |
| deleted | `docs/examples/omniroute-3.8.55-amkl-output-limit.patch` | `8a3bd57b29bb` | `-` |
| deleted | `docs/examples/omniroute-3.8.55-amkl-policy.patch` | `caf4630cd2f9` | `-` |
| deleted | `docs/examples/openrouter-generation-preflight-proposta.patch` | `219502a3a81d` | `-` |
| deleted | `docs/execucoes/divisibilidade/README.md` | `dffba781c69c` | `-` |
| deleted | `docs/execucoes/divisibilidade/champion-v0001.tex` | `21997a83a0c0` | `-` |
| deleted | `docs/execucoes/relatorio-limites-matematica-2026-12-12.md` | `b7f299400ae4` | `-` |
| deleted | `docs/execucoes/relatorio-omniroute-sem-albert-2026-12-12.md` | `f193bdc2f74c` | `-` |
| deleted | `docs/execucoes/relatorio-tres-promocoes.md` | `808465ab3d61` | `-` |
| deleted | `docs/relatorio-amkl.md` | `fa6d18c5740e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/extracted/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/text.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/document.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/original/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `164af122f0a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/manifest.json` | `26c4895a9558` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/artifacts/rendered/4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/budgets.yaml` | `dc93a24029f2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/decision-policy.yaml` | `461def203733` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/gates.yaml` | `2ee0a93dee8e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/M00.yaml` | `ea31c2793102` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S10.yaml` | `8c36e3ea25e5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S20.yaml` | `c678a7e34e9e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S30.yaml` | `66f5d6d2a6ab` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S40.yaml` | `854934a64ae0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/S50.yaml` | `3c48da76c4a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W11.yaml` | `0588bfa650a1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W12.yaml` | `cf8dce421cb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W13.yaml` | `9b8c02d0dfa5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W21.yaml` | `4d3d7071c99f` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W22.yaml` | `4d355a126e38` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W23.yaml` | `162ed11152ba` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W31.yaml` | `49379aa93856` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W32.yaml` | `efff22dd1810` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W33.yaml` | `f9228cea7abf` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W41.yaml` | `850af2b8d765` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W42.yaml` | `87166f6e2a6a` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W43.yaml` | `e64d84746070` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W51.yaml` | `6d1a822daad4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W52.yaml` | `ec5a1ebcd7ca` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/roles/W53.yaml` | `d4ac4aa981de` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/rubrics/evaluation.yaml` | `be7af3ac8ff1` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-proposal.schema.json` | `972929226bb8` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/agent-task.schema.json` | `902377791bc4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/budget-event.schema.json` | `50a2c40ab3ad` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/candidate-manifest.schema.json` | `a96174c2d8fe` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-audit.schema.json` | `235dd80de607` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/control-center-draft.schema.json` | `61190b3c62b5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/decision.schema.json` | `285c0e47f450` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/department-packet.schema.json` | `636d3ce4d7a3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis-manifest.schema.json` | `9a58a0e027f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/diagnosis.schema.json` | `6a2d9ccb1f2c` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-manifest.schema.json` | `cd70b4553114` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/evaluation-report.schema.json` | `033e24d66a53` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/event.schema.json` | `379ed1074542` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-gate-report.schema.json` | `ede3c466919b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/final-report.schema.json` | `dd19b7227a10` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/finalization-receipt.schema.json` | `deee358a793d` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/gate-report.schema.json` | `c71be17e4ef0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/inference-receipt.schema.json` | `04326435eee4` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/jury-verdict.schema.json` | `6eec116240c5` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/m6-context-selection.schema.json` | `4c36824267da` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-evidence.schema.json` | `6a0701a384f0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-issue.schema.json` | `a49f1362bbf6` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/math-verification.schema.json` | `e7ed4dd8ef86` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/meta-verdict.schema.json` | `8f5f4388e9ef` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/observability-event.schema.json` | `e4d1ac474059` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/refocus-plan.schema.json` | `9ec2d4eedc73` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/run-manifest.schema.json` | `9e12eaa7a653` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/schemas/snapshot.schema.json` | `b4b31330300e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/config/system.yaml` | `4a2decdb7ff3` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/events/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.jsonl` | `57a0b96e15b7` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/locks/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.lock` | `e3b0c44298fc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/state/snapshots/ingest-4d07d27bcd2e2a85ab58dca0ad4ad60a9dd193fc90ddb4a29eaa9e3847f3bb46.json` | `95c70e79a10b` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/baseline.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/ingestion-manifest.json` | `4c6526c99553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/latex-source/paper.tex` | `7e34784969c0` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/manifest.json` | `c6a2db8a48bc` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/coordinates.html` | `a44cde846345` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/manifest.json` | `f5797f233321` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/normalized.json` | `9306a4ee1407` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/pages/page-1.png` | `671f568e8204` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/reconstructed.tex` | `db8da49b31d2` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/source_ready.json` | `223a581f4553` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text-page-1.txt` | `cb946f2c6569` | `-` |
| deleted | `runtime/m3-real-attempts/attempt-76477c9a-62ee-4291-bbde-5e6a287cb334/versions/champion/v0000/source/text.txt` | `cb946f2c6569` | `-` |

### 2026-12-25T16:48:53Z — ADR-131: loop-primer com busca de modelos e barra de rolagem, Esc volta à página anterior e menu ao fim da run (modelos, documentos, reiniciar, limites, chave, sair). Suíte completa: 1051 testes, 0 falhas, 14 pulados; após o último ajuste, 87 testes relacionados e bin/check.sh ok. CLI percorrida em terminal real com runner simulado, sem inferência.

- Session ID: `session-ffaceaf6b9b7c3613419`
- Fingerprint final: `6b9c8bcffdd50dd056fa1896556e37d6503949d7cdf3eed67efdf979e5549531`
- Git final: `7628b8e57e3d`; status relevante: 8 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `30eb96d29cde` | `091d980616df` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `dabaf15f83f1` | `70c15c2cec33` |
| modified | `control/test_loop_primer_terminal.py` | `c3c0d3b8dda7` | `dc39e6b983ac` |
| modified | `docs/decisions.md` | `4cf98f3669ed` | `8b2a7e0a5b87` |
| modified | `docs/runbook.md` | `b4df31a84eae` | `31f5614546cd` |
| modified | `scripts/loop_primer_terminal.py` | `778064e076a7` | `8ca8484cecee` |

### 2026-12-25T17:00:15Z — ADR-132: respostas de agy/ servidas por antigravity deixam de ser recusadas por identidade, e aliases do mesmo provedor formam um só grupo de independência.

- Session ID: `session-ae63058dc0c3fb8bfcb4`
- Fingerprint final: `09d132bfbc9582f6c358b4e2be409db524fc3214192d1d78950e64a105c405da`
- Git final: `0b064dee8961`; status relevante: 0 item(ns)
- Delta factual: 1 adicionados, 7 modificados, 4 removidos

**Mudanças**

- gateway_evidence.py: omniroute_reported_provider() traduz agy, fb e gld; omniroute_identities() aceita planos anteriores só para leitura.
- inference.py, inference_providers.py, omniroute_catalog.py e local_loopback_full_cycle.py usam o nome reportado no plano, no grupo de independência e na substituição.
- control/test_adr132_provider_alias.py: aceitação, recusa, independência e planos congelados.

**Decisões**

- ADR-132: a tabela contém só equivalências comprovadas no OmniRoute 3.8.55; nome desconhecido falha fechado.

**Validações**

- Suíte completa sobre a main com o ADR-131: 61 módulos, 1061 testes, 17 pulados; os 4 testes que exigem .venv no checkout foram repetidos com uma .venv temporária e passaram.

**Riscos/limites**

- fb e gld foram confirmados só no código do gateway; agy foi confirmado também em resposta real anterior. Nenhuma inferência nova foi feita.

**Próximos passos**

- Confirmar em uma run nova, autorizada pelo usuário, que a resposta de agy/ é aceita.

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `control/test_adr132_provider_alias.py` | `-` | `ff957525237a` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `97ec4cabda4a` | `f46e5795b45e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `f3eb04dc364a` | `4d41b8cd4e8e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `2f189a147a9c` | `5cbea0e4f450` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/omniroute_catalog.py` | `24c3c67576c2` | `bb3b337158d6` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `70c15c2cec33` | `5e2c317db218` |
| modified | `docs/decisions.md` | `8b2a7e0a5b87` | `aee684d3548b` |
| modified | `scripts/local_loopback_full_cycle.py` | `75ff89a1cc6b` | `7d66de55d909` |
| deleted | `input/inbox/artigo.pdf` | `4d07d27bcd2e` | `-` |
| deleted | `input/inbox/source.zip` | `bd7940fcadec` | `-` |
| deleted | `manuscritos/moa-vap/luna-models.json` | `3fdae58a885a` | `-` |
| deleted | `manuscritos/moa-vap/paper.tex` | `e64daf80a820` | `-` |

### 2026-12-25T17:19:09Z — ADR-133: o preparo context-only congela a janela de contexto que o catálogo do OmniRoute informa para cada modelo, no lugar de 82.768 fixos; se a conta de um token por byte não couber, mede a dois bytes por token; o terminal explica o bloqueio e sugere trocar o modelo. Causa das runs 56c6015d e f071a85b, paradas no júri. Preparo real conferido sem inferência: o par A/B estimado em 144.543 tokens cabe na janela de 1.000.000. Suíte completa sem falhas.

- Session ID: `session-c083efc47a38df7d69ef`
- Fingerprint final: `792df4fe71624b8cf80a6164c5a1e6fb63dc4e81be509fc645f59c6f8bfd5eda`
- Git final: `d481193d2edc`; status relevante: 14 item(ns)
- Delta factual: 4 adicionados, 12 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `input/inbox/artigo.pdf` | `-` | `4d07d27bcd2e` |
| added | `input/inbox/source.zip` | `-` | `bd7940fcadec` |
| added | `manuscritos/moa-vap/luna-models.json` | `-` | `3fdae58a885a` |
| added | `manuscritos/moa-vap/paper.tex` | `-` | `e64daf80a820` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `4d41b8cd4e8e` | `378fce9d2bd6` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `a9a48cf75bc9` | `779970b983c3` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/omniroute_catalog.py` | `bb3b337158d6` | `d81bcb7651c1` |
| modified | `README.md` | `091d980616df` | `927aa243f331` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `5e2c317db218` | `b1830694ed6c` |
| modified | `control/test_local_loopback_full_cycle.py` | `1fb0e933152a` | `1e91eb256606` |
| modified | `control/test_loop_primer_terminal.py` | `dc39e6b983ac` | `a86bd586684c` |
| modified | `control/test_omniroute_catalog.py` | `9721599ee7aa` | `2ab87bf0efd6` |
| modified | `docs/decisions.md` | `aee684d3548b` | `df409a405b71` |
| modified | `docs/runbook.md` | `31f5614546cd` | `05d0ccd0aaa7` |
| modified | `scripts/local_loopback_full_cycle.py` | `7d66de55d909` | `d580af318e83` |
| modified | `scripts/loop_primer_terminal.py` | `8ca8484cecee` | `f5ba664ae896` |

### 2026-12-25T17:46:40Z — ADR-134: Claude do Antigravity recebe o schema na mensagem de sistema; defeitos de forma são acertados com original preservado; causa do júri legível; conferência do ADR-133 corrigida

- Session ID: `session-0fc0730965b37cf3eece`
- Fingerprint final: `6d96530a6e122840aa3a934d1101282450bae4e999911a3cf97f6851f226e8c6`
- Git final: `08bed568b6bf`; status relevante: 20 item(ns)
- Delta factual: 0 adicionados, 18 modificados, 0 removidos

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `4d7ce4a38ef3` | `cd3c6b64e222` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `f46e5795b45e` | `78283a826433` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `378fce9d2bd6` | `92af302b558d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `779970b983c3` | `f0d6c7c3638d` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `4fb8ab66af9f` | `91ff78e8ec32` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `8d811bb467c7` | `e2c235d6010c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/schema_contract.py` | `b56c55ee1932` | `6a31600ba636` |
| modified | `README.md` | `927aa243f331` | `e61a6e4576fb` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `b1830694ed6c` | `24010233ee2e` |
| modified | `control/test_adr069_failure_containment.py` | `83e5cd981edd` | `5cd2689209e0` |
| modified | `control/test_amkl_luna_exploratory.py` | `3eb8da978c29` | `5ce95cc8d3c8` |
| modified | `control/test_local_loopback_full_cycle.py` | `1e91eb256606` | `039ad1d26374` |
| modified | `control/test_m125_inference_routing.py` | `097e2ab0e741` | `2392e35fb026` |
| modified | `control/test_m131_routed_evaluation.py` | `ae8039495d3c` | `f62db1829fef` |
| modified | `docs/decisions.md` | `df409a405b71` | `b64b7f17d858` |
| modified | `docs/runbook.md` | `05d0ccd0aaa7` | `8306743bc9e7` |
| modified | `scripts/local_loopback_full_cycle.py` | `d580af318e83` | `a50ceb30ea19` |
| modified | `scripts/loop_primer_terminal.py` | `f5ba664ae896` | `afb8f055a9b3` |

### 2026-12-25T19:05:52Z — ADR-135: chamadas simultâneas na revisão de TeX, trabalho local sem repetição e manuscrito em UTF-8 literal nas mensagens, com a mesma informação e as mesmas decisões

- Session ID: `session-9c353c71d9b3ea0995cb`
- Fingerprint final: `e03b4915c12774680d672eaf4bd608b8d880ff5f2001dde800561178a186c97a`
- Git final: `9050fbf8e68a`; status relevante: 26 item(ns)
- Delta factual: 3 adicionados, 21 modificados, 0 removidos

**Mudanças**

- lanes.py sobrepõe só a espera por modelo dos produtores, de W21/W22 e dos três jurados; entrega na ordem da execução em série
- Limite concurrency congelado no plano (padrão 4); --concurrency 1 conserva a execução em série; planos sem o campo seguem em série
- Vagas por modelo na fila do ADR-119
- pure_cache.py lembra verificações puras por conteúdo exato; journals reaproveitam só linhas idênticas; pasta de fontes TeX por processo
- visible_json escreve o manuscrito em UTF-8 literal; hashes continuam na forma canônica ASCII
- Visualizador mostra vários workers ativos

**Decisões**

- ADR-135 aceito; estende os ADRs 119 e 120
- AMKL e captura de respostas brutas continuam em série

**Validações**

- Suíte completa em paralelo, em clone: 1.092 testes. As falhas restantes também ocorrem no código original: adr070 e amkl_study
- Testes de launcher e runtime, que exigem o .venv, passam no checkout real
- Simulação offline de 2 ciclos: 97,8 s para 31,4 s; trabalho local 31,8 s para 8,3 s; entrada 168,0 mil para 148,6 mil tokens; 48 de 48 partes de mensagem com a mesma informação

**Riscos/limites**

- Nenhuma run real foi feita
- Uma falha que encerra a run pode encontrar até três chamadas a mais já enviadas
- Provedores podem recusar chamadas simultâneas

**Próximos passos**

- Medir uma run real autorizada pelo usuário
- O gateway reduz a união de operações a no_op para produtores Gemini por agy/

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/lanes.py` | `-` | `fcdeb80ae094` |
| added | `.prime/agent/skills/article-loop/src/article_loop/pure_cache.py` | `-` | `346ce243f716` |
| added | `control/test_adr135_cycle_latency.py` | `-` | `8d8db941fc75` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/budget.py` | `02c0e78aca36` | `7d7749e2e53f` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `a0b0930a9c0d` | `8f31f2d998db` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `cd3c6b64e222` | `4881bc904cf2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/gates.py` | `240b054ff300` | `aa5706a09004` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `92af302b558d` | `c21f676efc54` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/model_dispatch.py` | `034fb5ab433b` | `1d1e73afaa03` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/observability.py` | `91ff78e8ec32` | `ecf1978f2af9` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `3a4fab3cf75b` | `87e7268a29cb` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/policy.py` | `58ac14c8da3a` | `9fda03632cdc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/prompts.py` | `0d85ee1f2224` | `0702cca19b37` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py` | `e2c235d6010c` | `7435383a131c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py` | `686b3a9c4537` | `b8bdb60c0bee` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `f8f237d2e136` | `082fe42d6acc` |
| modified | `README.md` | `e61a6e4576fb` | `ef5723550678` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `24010233ee2e` | `795198ead6ff` |
| modified | `control/test_local_loopback_full_cycle.py` | `039ad1d26374` | `40bef986200c` |
| modified | `docs/decisions.md` | `b64b7f17d858` | `bcf13bcbf6a9` |
| modified | `docs/runbook.md` | `8306743bc9e7` | `90da5a9bb6da` |
| modified | `scripts/local_loopback_full_cycle.py` | `a50ceb30ea19` | `20e1d8237849` |
| modified | `scripts/loop_primer_terminal.py` | `afb8f055a9b3` | `59009212a8f2` |
| modified | `scripts/loop_primer_visualizer.py` | `2c171030c3b1` | `1ee4520e35aa` |

### 2026-12-25T19:35:13Z — ADR-136: produtores Gemini pelo Antigravity recebem todas as opções de edição; integrado ao ADR-135 na branch perf/ciclo-latencia-tokens

- Session ID: `session-400fbd616d653a1340b1`
- Fingerprint final: `f0fdc8b5a86be671268a05df642650d978b36d362b77ff7f3d8562b967e368d8`
- Git final: `bfb9fdf7abd3`; status relevante: 2 item(ns)
- Delta factual: 0 adicionados, 6 modificados, 0 removidos

**Mudanças**

- Schema com união de ramos vai na mensagem de sistema para Gemini por agy/ e antigravity/, com response_format em modo JSON
- ADR-135 e ADR-136 reunidos em uma só branch

**Decisões**

- ADR-136 aceito; estende o ADR-134

**Validações**

- Suíte completa do conjunto em paralelo: 1.103 testes. Restam as falhas intermitentes de adr070 e amkl_study, que já ocorriam antes, e as que exigem o .venv, aprovadas no checkout principal

**Riscos/limites**

- Nenhuma run real foi feita
- gpt-oss no Antigravity e os provedores gemini/ e vertex/ devem ter o mesmo defeito e não foram alterados

**Próximos passos**

- Medir uma run real autorizada pelo usuário e confirmar que o Gemini propõe edições

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `.prime/agent/skills/article-loop/src/article_loop/gateway_evidence.py` | `78283a826433` | `500b75b727f2` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `c21f676efc54` | `c0f95c92144b` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_backends.py` | `f0d6c7c3638d` | `d706791dee61` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `795198ead6ff` | `2f898fd421d4` |
| modified | `control/test_amkl_luna_exploratory.py` | `5ce95cc8d3c8` | `e9a612362830` |
| modified | `docs/decisions.md` | `bcf13bcbf6a9` | `c8403ae03c5d` |

### 2026-12-26T18:52:01Z — Harness dos contratos de worker, devolução dos erros citados pelo júri, fusão de edições disjuntas no mesmo arquivo e Ctrl+C sem corte de chamadas (ADR-137)

- Session ID: `session-b5161d89614567f8ef73`
- Fingerprint final: `df915c54f1f162ec550bfea39fab18db57cae0420ed0ed280f23953207622300`
- Git final: `e2f72f84d0be`; status relevante: 13 item(ns)
- Delta factual: 2 adicionados, 9 modificados, 0 removidos

**Mudanças**

- role_harness.py calcula os fatos locais que cada contrato de worker pede e os acrescenta ao prompt na revisão direta de TeX
- synthesis.py une replace_text disjuntos de propostas diferentes e dá prioridade S20, S30, S10, S40, S50 nos conflitos
- amkl_gateway_isolation.py sobrevive ao SIGINT enquanto o runner encerra

**Decisões**

- ADR-137 revê a regra dos ADRs 067 e 114 que tratava edições de propostas diferentes no mesmo arquivo como conflito
- Não dar pesquisa na internet aos workers: nenhum contrato a pede e os prompts proíbem ferramentas externas

**Validações**

- 1115 testes em 63 módulos, 14 pulados, nenhuma falha; bin/check.sh com saída 0
- Replay só em leitura de 16 ciclos guardados: descartes por sobreposição caem de 26 para 3; 15 de 16 uniões compilam e a outra já falhava com a proposta isolada

**Riscos/limites**

- Nenhuma run real foi feita com o ADR-137; falta confirmar que candidatas passam a ser promovidas
- Uma proposta que quebra a compilação ainda derruba a candidata inteira

**Próximos passos**

- Rodar uma tentativa nova, autorizada pelo usuário, e comparar as decisões

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/role_harness.py` | `-` | `12bddb569e07` |
| added | `control/test_adr137_role_harness.py` | `-` | `6c67ed14bf2c` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `082fe42d6acc` | `ed947dd24046` |
| modified | `README.md` | `ef5723550678` | `8ceb94b9e067` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `2f898fd421d4` | `8d1553ac3b4d` |
| modified | `control/test_adr067_proposal_screening.py` | `70c700c2293e` | `d520af14aec7` |
| modified | `control/test_adr068_scientific_alignment.py` | `f244166365b5` | `c008dd806dbf` |
| modified | `docs/decisions.md` | `c8403ae03c5d` | `8c1dd6149b3d` |
| modified | `docs/runbook.md` | `90da5a9bb6da` | `c7190e8319dc` |
| modified | `scripts/amkl_gateway_isolation.py` | `23a96b7adda6` | `31d4ae071aad` |
| modified | `scripts/local_loopback_full_cycle.py` | `20e1d8237849` | `6315be3df6ce` |

### 2026-12-26T21:22:46Z — ADR-138: tarefas dinâmicas (S70), detecção de texto saturado e expansão por assuntos relacionados (S60), ligadas ao runner, ao terminal e aos painéis e validadas com OmniRoute real

- Session ID: `session-c104d00a172b0bae09cb`
- Fingerprint final: `eb897bf0da09ffb207161ea1d129c99d0f7e349e53c1527cee7494df74c2dc7e`
- Git final: `f26cea919609`; status relevante: 65 item(ns)
- Delta factual: 24 adicionados, 41 modificados, 2 removidos

**Mudanças**

- Departamentos de extensão S70 (W71-W73) e S60 (W61-W63), com contratos, schemas, prompts, política congelada em config/extensions.json e módulos próprios
- Saturação decidida por ciclos quietos e pelo júri; pesquisa pelo /v1/search do OmniRoute, com evidência congelada e citações conferidas
- Opções de prepare e do loop-primer; painel mostra S60/S70 e conta os pacotes do ciclo
- Explicações longas de pareceres e tarefas são cortadas em vez de descartar a resposta; produtores sabem onde perdeu uma candidata preferida pelo júri

**Decisões**

- ADR-138; júri, gates, Pareto, STOP e regra de promoção não mudam

**Validações**

- Suíte completa: 1141 testes, 1 ignorado, nenhuma falha
- attempt-3e849bb4: 8 ciclos, 5 promoções, expansão S60 promovida e parada document_saturated; resultado matemático conferido por força bruta

**Riscos/limites**

- O ajuste final do contrato do W63 e da bibliografia por endereço tem só teste offline
- A revisão das fontes usa o trecho do buscador, não o artigo completo

**Próximos passos**

- Revisar e commitar a branch feat/adr138-s60-expansao-tarefas

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| added | `.prime/agent/skills/article-loop/src/article_loop/arithmetic.py` | `-` | `24f54f9efd4b` |
| added | `.prime/agent/skills/article-loop/src/article_loop/cycle_extensions.py` | `-` | `9480b0518108` |
| added | `.prime/agent/skills/article-loop/src/article_loop/dynamic_tasks.py` | `-` | `444613917541` |
| added | `.prime/agent/skills/article-loop/src/article_loop/extensions.py` | `-` | `af2724b3d4f4` |
| added | `.prime/agent/skills/article-loop/src/article_loop/related_research.py` | `-` | `4ddc827b36e7` |
| added | `.prime/agent/skills/article-loop/src/article_loop/roles.py` | `-` | `e180f4fdc50d` |
| added | `.prime/agent/skills/article-loop/src/article_loop/saturation.py` | `-` | `a52f012a5e7f` |
| added | `config/roles/S60.yaml` | `-` | `225d76e2fcbe` |
| added | `config/roles/S70.yaml` | `-` | `939b37346378` |
| added | `config/roles/W61.yaml` | `-` | `5ff4d5392bc6` |
| added | `config/roles/W62.yaml` | `-` | `6d0770a10989` |
| added | `config/roles/W63.yaml` | `-` | `14d2e3b686cb` |
| added | `config/roles/W71.yaml` | `-` | `3094e61a5595` |
| added | `config/roles/W72.yaml` | `-` | `29b526d2e6b4` |
| added | `config/roles/W73.yaml` | `-` | `3b2d0df1678b` |
| added | `control/test_adr138_extensions.py` | `-` | `5c4a3fb37a67` |
| added | `prompts/immutable/S60.md` | `-` | `4c165d8b217e` |
| added | `prompts/immutable/S70.md` | `-` | `1deff272c256` |
| added | `prompts/immutable/W61.md` | `-` | `5153036044cf` |
| added | `prompts/immutable/W62.md` | `-` | `67c0be6e7317` |
| added | `prompts/immutable/W63.md` | `-` | `fef39b24cd01` |
| added | `prompts/immutable/W71.md` | `-` | `6a83b70e94a3` |
| added | `prompts/immutable/W72.md` | `-` | `6140d043b7b0` |
| added | `prompts/immutable/W73.md` | `-` | `26b6664ffaf8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/activation.py` | `f9d38a453220` | `a42e04a7b7b8` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/control_center.py` | `0b59d010d2b4` | `5c6429dc4179` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/delivery.py` | `94c7d82087f7` | `5071ca0b5336` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/diagnosis.py` | `ddf7eb59729a` | `49bf774bae89` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/evaluation.py` | `8f31f2d998db` | `dfdf70c65225` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/execution.py` | `4881bc904cf2` | `750609f68d42` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference.py` | `c0f95c92144b` | `7deddf012799` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/inference_providers.py` | `5cbea0e4f450` | `949a295b3d7e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/maintenance_harness/monitor.py` | `f1e878671600` | `863814ffb17e` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/math_attestation.py` | `601a4b244b91` | `08ee82840dfc` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/orchestrator.py` | `87e7268a29cb` | `1c005f73ab09` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/prompts.py` | `0702cca19b37` | `fd235c84f9e0` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/role_harness.py` | `12bddb569e07` | `4237f4e97042` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/synthesis.py` | `ed947dd24046` | `4fb3db4954de` |
| modified | `.prime/agent/skills/article-loop/src/article_loop/technical_review.py` | `f3c0192fbe89` | `b586e9edbcbd` |
| modified | `README.md` | `8ceb94b9e067` | `b40c77a486e7` |
| modified | `arquivo-historico/orientacao/PLANS.md` | `8d1553ac3b4d` | `50cd8e7fe8ac` |
| modified | `config/roles/M00.yaml` | `ea31c2793102` | `02dace4f7095` |
| modified | `config/schemas/agent-proposal.schema.json` | `22bf71aec014` | `7379fc878c4f` |
| modified | `config/schemas/agent-task.schema.json` | `902377791bc4` | `d0b280d63c9e` |
| modified | `config/schemas/candidate-manifest.schema.json` | `a96174c2d8fe` | `b06d7948115a` |
| modified | `config/schemas/control-center-draft.schema.json` | `61190b3c62b5` | `dc2d8e6a25f6` |
| modified | `config/schemas/department-packet.schema.json` | `2599236318e9` | `5841638b9a88` |
| modified | `config/schemas/inference-receipt.schema.json` | `3e85c6b77dd9` | `5391d2fac9ce` |
| modified | `config/schemas/refocus-plan.schema.json` | `9ec2d4eedc73` | `9107c2838f20` |
| modified | `control/fixtures/m4/agent_task.json` | `55f9a0877ac1` | `7fd084f5003d` |
| modified | `control/fixtures/m4/prompt-snapshots.json` | `e51910ae6253` | `f16632adb2f4` |
| modified | `control/test_adr070_rehearsal.py` | `f344e56e3fdc` | `c0a834b18c04` |
| modified | `control/test_adr071_input_budget.py` | `5323894d4ad6` | `ad34e97bed72` |
| modified | `control/test_adr137_role_harness.py` | `6c67ed14bf2c` | `959d216c5587` |
| modified | `control/test_amkl_study.py` | `59a128bd5cfa` | `2f257d87c202` |
| modified | `control/test_contracts.py` | `84ee1bddf5d7` | `2e22b8ba1872` |
| modified | `docs/architecture.md` | `032137f4d710` | `d70f39c1fbb0` |
| modified | `docs/decisions.md` | `8c1dd6149b3d` | `039f6f73a0a5` |
| modified | `docs/examples/luna-models.json` | `66283146842d` | `925a99d6d27c` |
| modified | `docs/runbook.md` | `c7190e8319dc` | `8d1595f9a971` |
| modified | `prompts/registry.json` | `24aec69b6358` | `fb9be9dedde2` |
| modified | `scripts/local_loopback_full_cycle.py` | `6315be3df6ce` | `aeeeb8a08cf8` |
| modified | `scripts/loop_primer_terminal.py` | `59009212a8f2` | `d399b034ef9d` |
| modified | `scripts/loop_primer_visualizer.py` | `1ee4520e35aa` | `6b3b4e3ca8ca` |
| modified | `scripts/watch_loop_cycles.py` | `d25050454b46` | `39b065d21772` |
| deleted | `manuscritos/moa-vap/luna-models.json` | `3fdae58a885a` | `-` |
| deleted | `manuscritos/moa-vap/paper.tex` | `e64daf80a820` | `-` |

### 2026-12-26T21:44:28Z — README refeito para o ADR-138, sem mudar a estrutura, e branch entregue por PR

- Session ID: `session-3b87bc85013e4e645d8c`
- Fingerprint final: `52812cd02773b53fe30154537f9094fba63c5e1c89f83ffda7c5a3014ae1e689`
- Git final: `f26cea919609`; status relevante: 65 item(ns)
- Delta factual: 0 adicionados, 2 modificados, 0 removidos

**Mudanças**

- README descreve S60 e S70, tarefas dinâmicas, texto saturado, pesquisa pelo gateway, opções da CLI e a run real de oito ciclos
- ADR-138 corrigido: papéis que recebem a conferência de cálculo e ciclos em que houve tarefa do S70

**Validações**

- Suíte completa: 1141 testes, 1 ignorado, nenhuma falha; bin/check.sh com saída 0; links locais do README conferidos

**Riscos/limites**

- O ajuste final do contrato do W63 e da bibliografia por endereço tem só teste offline

**Arquivos detectados**

| Tipo | Caminho | SHA anterior | SHA final |
|---|---|---|---|
| modified | `README.md` | `b40c77a486e7` | `bffea5dabb89` |
| modified | `docs/decisions.md` | `039f6f73a0a5` | `e15b11a77e39` |
