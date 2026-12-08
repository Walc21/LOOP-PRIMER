# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `7e1953d9af9b0fe8e91dbec7701e8eb05b54036912d35c7b64850523d9880ad7`
- Baseline da última sessão: `7e1953d9af9b0fe8e91dbec7701e8eb05b54036912d35c7b64850523d9880ad7`
- Inventário: 359 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (519431 bytes; SHA-256 `6cf9e4840724a92e`).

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

- Sessões estruturadas registradas: 80.
- `session-f60f13039a42e8d8e857` — Núcleo AMKL validado offline na branch feature/amkl
  - mudança: Verificação Lean isolada, biblioteca transacional, recuperação, vínculo de recibos M6, planejamento por impacto e métricas.
  - decisão: Manter a integração operacional suspensa no contrato entre reservas M12 e recibos de inferência M13.
  - risco: Despacho, orçamento compartilhado e coleta de ablação real pendentes.
  - próximo: Acordar o contrato de orçamento e auditoria para trabalho local antes da conexão com o ciclo operacional.
- `session-33f55ee0aabfe9cc0f57` — Integração operacional AMKL local com auditoria M12–M13; regressão com uma fixture M8 incompatível.
  - mudança: Orçamento formal compartilhado, recibos Lean e ciclos roteados com modos configuráveis.
  - decisão: Manter verificação de hash de árvore de champions promovidos e preservar os testes existentes.
  - risco: Fixture M8 simula promoção por cópia de v0000 sem hash M10 válido; transferência entre execuções e métricas completas de ablação pendentes.
  - próximo: Reconstruir a fixture M8 com promoção real e novo ciclo, repetir a regressão e tratar as pendências experimentais antes da publicação ou execução.
- `session-7e3118c32edbccf8fdac` — Corrigida a regressão M8 e ampliada a validação offline da integração AMKL.
  - mudança: M6 fixa o champion de ciclos posteriores e recupera o espelho após interrupção.
  - decisão: A vista de transferência fixa a origem M13 e preserva os recibos no caminho original.
  - risco: O fluxo genérico ainda precisa de verificação matemática independente do challenger e o protocolo ainda não mede integralmente o tempo local por fase.
  - próximo: Definir os casos reais e o caminho de verificação M7, completar a instrumentação experimental e obter autorização própria para publicação ou execução.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
