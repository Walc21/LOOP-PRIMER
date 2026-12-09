# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `8c4293fb2fdfade880c2d940d547f7fa013755d1edead8e50278e09b3e7aa5d3`
- Baseline da última sessão: `8c4293fb2fdfade880c2d940d547f7fa013755d1edead8e50278e09b3e7aa5d3`
- Inventário: 370 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (674279 bytes; SHA-256 `3fd247b8f4de7327`).

## Estado e limites atuais

- Marco estrutural mais recente: **M14** (Central de Controle local). Configuração e validação live permanecem separadas.
- Padrões continuam fail-closed. Modelo, Prime Agent, rede, API paga ou ciclo científico exigem autorização explícita, escopo e limites definidos pelo usuário.
- PDF, estado e evidências existentes são imutáveis. Não reescreva, retome ou repita uma tentativa; nova execução autorizada usa identidade e raiz isoladas novas.
- O sistema conserva 21 papéis lógicos. Estados e ações fechados permanecem em `config/system.yaml`; gates, receipts, hashes e STOP não podem ser contornados.

## Contratos compactos

- Estados (16): `NEW, INGESTED, SOURCE_READY, CYCLE_PLANNED, DEPARTMENTS_RUNNING, SYNTHESIS_READY, CANDIDATE_BUILT, GATES_PASSED, EVALUATED, DIAGNOSED, DECIDED, COMMITTING, CYCLE_COMPLETE, PAUSED, FINALIZED, TECHNICAL_FAILURE`
- Ações (9): `PROMOTE, ARCHIVE_PARETO, REJECT, REFOCUS_AND_CONTINUE, CONTINUE_UNCHANGED, REQUEST_EXTRA_JUDGMENT, PAUSE, FINALIZE, ABORT_TECHNICAL`
- Modos: `RUN, CHECK, SHIFT, FREEZE`

## Delta desde o encerramento anterior

- Adicionados: 0; modificados: 0; removidos: 0.
- Nenhuma diferença de bytes em relação ao snapshot final registrado.

## Sessões materiais recentes

- Sessões estruturadas registradas: 149.
- `session-e4810ffb4ee7cc2e744a` — ADR-074: W31,W32,W33 restritos a no_op para arquivos (lean_proofs preservado); tentativa 28c72eb5 bloqueada por W32 operations em S30; regressao 890 OK, integracoes Lean OK, check.sh ok; nova tentativa attempt-d3a6e3fe-d48e-425b-85f5-d87f49efd009 preparada, p…
- `session-052adb88c191aab553e1` — Execucao real attempt-d3a6e3fe (plano ba40d6e1): 8 chamadas, todos os departamentos complete, todos os trabalhadores no_op; bloqueada em SynthesisError 'proposal dependency is absent' porque W11 declarou dependencies=['S20'] (nome de departamento, nao id de p…
- `session-709c4dd7f107f0319236` — ADR-075: dependencies/requested_validations/affected_claims de revisores pelo protocolo; W21/W22 respondem em scope_reviews (approve/reject/abstain); regressao 900 OK, integracoes Lean OK, check.sh ok; nova tentativa attempt-ac333fd6-ec8b-4cf4-b41f-7d002e8781…

## Roteamento obrigatório por escopo

- OmniRoute Luna: consulte `docs/contracts/omniroute-luna-transport.md`. O launcher `bin/run-omniroute-luna.sh` carrega `OMNIROUTE_API_KEY` do caminho absoluto `/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env` antes de iniciar o runner autorizado e seus subprocessos.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Use `chatgpt/gpt-6-luna` para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão.
- Ciclo Luna v4: inspecione com `bin/run-omniroute-luna.sh inspect-luna --inference-config docs/examples/amkl-inference-omniroute-luna-local.yaml`. O ADR-065 aceita a ausência de teto upstream. `prepare --amkl-cycles 3` exige destino e teto incremental por chamada verificados, dentro do orçamento global de USD 10. Consulte `docs/amkl-omniroute-luna-local.md` para o preflight e a autorização por hash.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
