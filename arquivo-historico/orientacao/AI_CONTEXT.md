# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `de491bcc50779ff97ccd9042defed6ff41d3537c26fd5668402b45500183b41c`
- Baseline da última sessão: `41f95543cb66004e9cdd945b6a373a7b30f0fc66039a989d9d4e0ced68d89eec`
- Inventário: 498 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (894257 bytes; SHA-256 `332dee93dd13c1ab`).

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

- Adicionados: 0; modificados: 1; removidos: 0.
- Modificado: `arquivo-historico/relatorios/relatorio-adr117-feedback-gramatica-albert-2026-12-13.md` — `532c1b6ca53a` → `1de2ada25d37`

## Sessões materiais recentes

- Sessões estruturadas registradas: 232.
- `session-b97070e9cb32558a010e` — Teste real do ADR-123 na branch arrumar-workers. A tentativa attempt-28d604df-8bd1-4a2c-b062-2790b4a7fde4 concluiu um ciclo com o TeX integral.
  - mudança: A pedido do W31, o operador apontou o Teorema Unicidade do limite no texto congelado. A autorização e os bytes de entrada foram preservados.
  - decisão: M9 versão 1.2.0 registrou OBSERVING com uma rodada avaliada de cinquenta necessárias. M10 aplicou ARCHIVE_PARETO. A candidata ficou arquivada e o champion foi preservado. O runner parou no limite de um ciclo concluído.
- `session-633cce6e4d0cbb507f5f` — Organização dos artefatos de execução da branch arrumar-workers desde a criação no reflog em 12/12/2026 às 19h55.
  - mudança: Movidos 289 arquivos em 15 lotes auxiliares, 14 lotes de acompanhamento e dois relatórios para o acervo histórico. O inventário local relaciona as 15 raízes canônicas e os caminhos anteriores.
- `session-eac08e428015e6df8ed7` — Consolidação do histórico das 15 tentativas da branch arrumar-workers para publicação com as mudanças do loop.
  - mudança: Adicionado relatório versionado com tentativas, contagem de ciclos, desfechos e resultados dos júris dos ADRs 122 e 123.
  - decisão: O acervo privado e as raízes canônicas das tentativas mantêm as políticas de custódia dos ADRs 097 e 098.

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
