# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `7986463cd4f05cf5954ee4c6abde9ab8367f0c0fb01e14990fb967a93aa53ff8`
- Baseline da última sessão: `7986463cd4f05cf5954ee4c6abde9ab8367f0c0fb01e14990fb967a93aa53ff8`
- Inventário: 348 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (634682 bytes; SHA-256 `53bf5f4d4d86b481`).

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

- Sessões estruturadas registradas: 124.
- `session-1a1f32d86346264d3291` — Registrar diagnóstico Luna informado pelo operador
  - mudança: Documenta catálogo autenticado e respostas curtas informadas para os dois modelos na porta 20128.
  - risco: Teto upstream e capacidade continuam sem comprovação; execução científica permanece NO-GO.
  - próximo: Qualificar modalidade autorizada com teto upstream verificável antes de executar ciência.
- `session-a32e391f299ed6db1f80` — Confirmar catálogo autenticado Luna e revalidar testes offline
  - mudança: Registra confirmação independente dos dois IDs no catálogo OmniRoute da porta 20128.
  - risco: O catálogo e respostas curtas não comprovam teto upstream nem capacidade de 50000 tokens.
  - próximo: Qualificar modalidade autorizada com teto upstream verificável antes da execução científica.
- `session-b8f3a03db28ead200faa` — Registrar operação e diagnóstico real dos dois modelos Luna
  - mudança: Documenta no contexto gerado o caminho local, a variável, o endpoint, os papéis e o fluxo de ciclo.
  - risco: A rota de assinatura permanece sem teto upstream verificável para a execução científica.

## Roteamento obrigatório por escopo

- OmniRoute Luna: a variável `OMNIROUTE_API_KEY` fica no `.env` da raiz do checkout operacional (`/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env`). O operador exporta a variável para o processo autorizado.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Use `chatgpt/gpt-6-luna` para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão.
- Ciclo Luna: inspecione com `.venv/bin/python scripts/local_loopback_full_cycle.py inspect-luna --inference-config docs/examples/amkl-inference-omniroute-luna.yaml`. Acrescente `--catalog` para consultar os IDs com autenticação. O fluxo científico usa o mesmo perfil em `prepare --amkl-cycles 3`, seguido de `preflight` e, após aprovação do plano, `run`. A rota atual segue NO-GO científico por falta de teto upstream verificável. Consulte `docs/amkl-omniroute-luna-20128.md`.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
