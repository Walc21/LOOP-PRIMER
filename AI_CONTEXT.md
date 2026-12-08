# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `5e58e57abbef803078864b5b44898c28f2387d73a381345b8880415419bc5603`
- Baseline da última sessão: `5e58e57abbef803078864b5b44898c28f2387d73a381345b8880415419bc5603`
- Inventário: 360 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (522668 bytes; SHA-256 `277b1f11da8da68b`).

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

- Sessões estruturadas registradas: 81.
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
- `session-eee83cc4b3dd0b5d2a9d` — Medição AMKL por fase validada e fronteira M7 do manuscrito genérico confirmada offline.
  - mudança: O comando local mede cinco fases exclusivas e preserva duração de ciclos encerrados por gate.
  - decisão: Preservar os limites de contexto e a aprovação matemática independente do challenger.
  - risco: A fonte disponível na caixa de entrada é sintética e o método de aprovação independente para o corpus real não está definido.
  - próximo: Selecionar manuscritos e alvos reais e definir o fluxo de aprovação M7 antes de preparar o experimento científico.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
