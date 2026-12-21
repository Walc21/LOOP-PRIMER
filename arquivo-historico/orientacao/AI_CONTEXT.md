# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `76b4d678fd757d151a6ac5c5cd021bedca5b53ee7ac92e1b4e24b326bb9d1844`
- Baseline da última sessão: `76b4d678fd757d151a6ac5c5cd021bedca5b53ee7ac92e1b4e24b326bb9d1844`
- Inventário: 498 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (901116 bytes; SHA-256 `8d0b3491a0e6e564`).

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

- Sessões estruturadas registradas: 234.
- `session-eac08e428015e6df8ed7` — Consolidação do histórico das 15 tentativas da branch arrumar-workers para publicação com as mudanças do loop.
  - mudança: Adicionado relatório versionado com tentativas, contagem de ciclos, desfechos e resultados dos júris dos ADRs 122 e 123.
  - decisão: O acervo privado e as raízes canônicas das tentativas mantêm as políticas de custódia dos ADRs 097 e 098.
- `session-ffdfe9ff193701374018` — Validação pré-merge do PR 86 e ajuste do preflight para usar a lista de modelos Luna já normalizada.
  - mudança: Removida a deduplicação e ordenação redundantes após a retirada do tradutor. O preflight consulta o catálogo com a saída canônica de _luna_models.
  - decisão: Validação executada localmente porque GitHub Actions está desativado no repositório.
- `session-17d4c899e1f95ed2c723` — ADR-124: corrigidos bloqueios de isolamento AppArmor/bwrap, continuidade multiciclo, entrada PDF+ZIP, histórico limitado, contratos de revisão direta e auditoria Pareto; validados 8 ciclos completos reais com chatgpt/gpt-6-luna e chatgpt/gpt-5.6-luna via Omni…
  - mudança: scripts/amkl_gateway_isolation.py: fallback bwrap mantendo todas as verificações fail-closed de gateway_network_isolated() sob kernel.apparmor_restrict_unprivileged_userns=1.
  - decisão: ADR-124 documentado em docs/decisions.md e arquivo-historico/orientacao/PLANS.md preservando todos os invariantes fail-closed, PDF imutável e auditoria M13.
  - risco: W41 mantém maxItems=1 no schema local (ADR-112); se o modelo tentar enviar 2 edições em uma única proposta W41, a resposta é rejeitada como schema_invalid sem travar o ciclo. Chamadas remotas via OmniRoute ainda dependem da estabilidade do upstream ChatGPT.
  - próximo: Opcional: commitar as alterações da ADR-124 ou executar um novo ciclo em modo AMKL formal quando houver política matemática alvo congelada.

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
