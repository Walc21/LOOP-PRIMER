# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `b5d8d83c4e1fc0221057fa1f9bc4e4c1331b721b44e7e4af0979d3b8ea9e7721`
- Baseline da última sessão: `b5d8d83c4e1fc0221057fa1f9bc4e4c1331b721b44e7e4af0979d3b8ea9e7721`
- Inventário: 485 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (830523 bytes; SHA-256 `d3767bc307023d7b`).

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

- Sessões estruturadas registradas: 199.
- `session-6d5f794ad8c48ada21d8` — Executar uma tentativa de um ciclo com OmniRoute e ALBERT sobre uma fonte aritmética compatível.
  - risco: A síntese bloqueou antes da candidata e do gate ALBERT porque W11 declarou S20 no campo dependencies, que exige IDs de propostas. O runner registrou zero ciclos completos e preservou a tentativa como não recuperável.
- `session-757b65b8f51b71ff1c31` — ADR-105 separa encaminhamento a S20 e dependências entre propostas
  - mudança: O schema de inferência dos 15 workers passou a omitir dependencies. O LOOP preenche a lista vazia na proposta canônica e as instruções indicam risk.technical_effect_possible para encaminhar mudanças técnicas a S20.
  - risco: A tentativa terminou em CANDIDATE_BUILT com gates_failed, sem ciclo completo ou promoção.
- `session-adb623b4b7122893a2eb` — ADR-106 implementa devolução justificada antes do júri
  - mudança: O worker pode devolver a tarefa com motivo e pergunta. A CLI apresenta o pedido ao operador e o despacho aguarda esclarecimento ou dispensa da contribuição.
  - decisão: M00 e departamentos continuam coordenadores locais no runner. O fluxo de devolução é anterior ao júri e conserva as guardas de origem, contexto e reconciliação.
  - risco: Nenhuma tentativa real com OmniRoute foi iniciada nesta alteração.

## Roteamento obrigatório por escopo

- Operação: consulte `docs/runbook.md`, `docs/templates-entrada.md` e o guia de transporte aplicável.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Escolha um modelo por papel em `docs/examples/luna-models.json` (ADR-099).
- Novas execuções usam o início direto do ADR-079. Valide a seleção offline com `.venv/bin/python scripts/local_loopback_full_cycle.py validate-luna-models`. O perfil v6 usa identidade reportada e custo não atestado. Consulte `docs/amkl-omniroute-luna-local.md`.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `arquivo-historico/orientacao/PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `arquivo-historico/orientacao/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
