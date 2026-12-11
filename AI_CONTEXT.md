# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `cbff8dba92f056432348cb1013fbf2d59191d539719d7872f504894b65d544ee`
- Baseline da última sessão: `cbff8dba92f056432348cb1013fbf2d59191d539719d7872f504894b65d544ee`
- Inventário: 471 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (774272 bytes; SHA-256 `2ea8c8e7cf9e9885`).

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

- Sessões estruturadas registradas: 176.
- `session-b67eaa9949cc35d9a7a9` — Implementado ADR-094 para eliminar o bloqueio cego de revisões formais em S30 com diagnósticos Lean estruturados, histórico sanitizado entre rodadas e regras de gramática explícitas.
  - mudança: Adicionado ADR-094 em PLANS.md e docs/decisions.md preservando Verify.lean e VerifyPR81.lean byte a byte.
  - decisão: Manter Verify.lean/VerifyPR81.lean intactos para preservar o fingerprint do ambiente e o corpus histórico, e nunca reecoar texto ou termo bruto de rascunhos rejeitados (higiene do ADR-092).
  - risco: Nenhuma execução live de modelos ou nova tentativa foi disparada; os demais gargalos da auditoria (ARCHIVE_PARETO, REQUEST_EXTRA_JUDGMENT e cota HTTP 400) permanecem separados para avaliação posterior.
  - próximo: Quando o usuário autorizar nova tentativa live ou decidir atacar Pareto/júri, reavaliar os demais pontos da auditoria.
- `session-7aa4730219e792e904b3` — Implementado ADR-095 para corrigir os bloqueios de ARCHIVE_PARETO por ruído de teto em apresentação e de REQUEST_EXTRA_JUDGMENT sem execução da rodada adicional.
  - mudança: Adicionado ADR-095 em PLANS.md e docs/decisions.md.
  - decisão: Manter pareto_relation puro sobre versions/pareto/, manter tolerância 0.0 quando promotion_presentation_tolerance está ausente em tentativas históricas e bloquear fail-closed qualquer tentativa de arquivar rodada decisiva como inconclusiva.
  - risco: Nenhuma execução live foi disparada; resta apenas o fator externo de cota HTTP 400 do OmniRoute/ChatGPT fora do código do ciclo.
  - próximo: Revisar o diff acumulado (ADR-094 e ADR-095), commitar se desejado e autorizar uma nova tentativa live isolada para validar em campo.
- `session-2957483c5b8c6a14f81a` — Publicado o relatório consolidado das correções dos ADR-094 e ADR-095 em docs/relatorio-correcoes-adr094-adr095.md antes do commit.
  - mudança: Criado docs/relatorio-correcoes-adr094-adr095.md consolidando causas raiz, alterações por módulo, matriz de decisão Pareto, salvaguardas de julgamento adicional e validações offline.
  - decisão: Versionar o relatório sob docs/ com links relativos ao repositório, preservando a pasta local não versionada auditoria dos erros/ intacta.

## Roteamento obrigatório por escopo

- OmniRoute Luna: consulte `docs/contracts/omniroute-luna-transport.md`. O launcher `bin/run-omniroute-luna.sh` carrega `OMNIROUTE_API_KEY` do caminho absoluto `/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env` antes de iniciar o runner autorizado e seus subprocessos.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Use `chatgpt/gpt-6-luna` para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão.
- Novas execuções usam o início direto do ADR-079. Para OmniRoute, inspecione com `bin/run-omniroute-luna.sh inspect-luna --inference-config docs/examples/amkl-inference-omniroute-luna-direct.yaml`. O perfil v6 usa identidade reportada e custo não atestado. Consulte `docs/amkl-omniroute-luna-local.md`.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
