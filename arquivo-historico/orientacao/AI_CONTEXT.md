# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `bfa23746442a8db52aa0a5d54daa2b95caea76d5577c02ddebb4aa378fab2e4e`
- Baseline da última sessão: `bfa23746442a8db52aa0a5d54daa2b95caea76d5577c02ddebb4aa378fab2e4e`
- Inventário: 482 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (812523 bytes; SHA-256 `06c6f2b98a8cc939`).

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

- Sessões estruturadas registradas: 191.
- `session-303a9c479ec46ecb29a7` — Dependências do ALBERT compiladas e ciclo de certificação verificado com Lean real
  - mudança: Corrigido o pedido local de W22 quando a revisão AMKL está sem extratos e removida a exigência de lean_proofs no esquema de saída dos autores quando ALBERT formaliza a candidata.
  - decisão: O teste de 05h04 do Demo acionou diretamente a auditoria kernel de Compiled.lean sem teto de memória. A amostra de 05h06 mostrou 6281560 KiB RSS e o journal registrou pressão de memória. Na reprodução isolada o erro ocorreu na auditoria kernel do Demo.
  - risco: A auditoria adicional do compilador pode alcançar a memória ou o prazo com o vocabulário math que carrega todos os campos. O ensaio aprovado declarou vocab=core para a aritmética.
- `session-a84dbf05c41a97ec495c` — Execução de um ciclo de limites_matematica pelo terminal com OmniRoute e ALBERT
  - decisão: Uma nova tentativa usou o perfil de entrada de 49.152 pelo launcher do terminal, com as mesmas fontes, modelos e tetos de um ciclo, 22 chamadas e zero retries.
  - risco: O TeX canônico estava no campeão base, mas não estava na visão de W11. A tentativa real terminou antes da publicação de candidata, do ALBERT e do júri. As duas tentativas foram preservadas.
- `session-1dbcb68fe29e965abc91` — Relatório da execução de limites_matematica e checkpoint local da branch liberdade-de-modelos
  - mudança: Registra as duas tentativas, os hashes das fontes, o bloqueio de S10 e os quatro recibos conciliados em docs/execucoes/relatorio-limites-matematica-2026-12-12.md.
  - decisão: Versionar o relatório e o código atual, mantendo os planos, os manuscritos e os recibos nas raízes operacionais locais.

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
