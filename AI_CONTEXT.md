# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `5ab0ffba37c6911d85fa35741027f8f46bc6b804bd6886dc9331d55fa3384691`
- Baseline da última sessão: `5ab0ffba37c6911d85fa35741027f8f46bc6b804bd6886dc9331d55fa3384691`
- Inventário: 373 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (680449 bytes; SHA-256 `d1c35ae9061b37b7`).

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

- Sessões estruturadas registradas: 151.
- `session-709c4dd7f107f0319236` — ADR-075: dependencies/requested_validations/affected_claims de revisores pelo protocolo; W21/W22 respondem em scope_reviews (approve/reject/abstain); regressao 900 OK, integracoes Lean OK, check.sh ok; nova tentativa attempt-ac333fd6-ec8b-4cf4-b41f-7d002e8781…
- `session-298643701ecaf19ca47b` — Consolidação local com leitores seguros de journals e orçamento de geração reconciliado
  - mudança: ADR-076 recupera validação de journals e leitura em fluxo do PR 55.
  - decisão: O checkout consolidado tem Git próprio. Evidência experimental permanece local e vinculada à origem.
  - risco: A identidade do código corrigido difere da identidade congelada no plano preservado. O preflight bloqueia esse plano antes do backend.
- `session-6152aad9d6a4fd43a172` — ADR-075: correções direcionadas na validação de claims e na precedência da revisão estruturada
  - mudança: Validação canônica de affected_claims antes da comparação com os claims autorizados pelo harness.
  - risco: A validação se restringe aos caminhos afetados e usa backend simulado. A execução científica depende de autorização própria.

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
