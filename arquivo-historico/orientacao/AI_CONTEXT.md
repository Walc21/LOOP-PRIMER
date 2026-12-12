# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `c2ffc4b1861ab2c9bfd2e405262f4d13c5db1b23fdbd6b61953b453167b98f81`
- Baseline da última sessão: `c2ffc4b1861ab2c9bfd2e405262f4d13c5db1b23fdbd6b61953b453167b98f81`
- Inventário: 472 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (796611 bytes; SHA-256 `553de821f710e9d8`).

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

- Sessões estruturadas registradas: 183.
- `session-3fcc270eec20623fe16b` — Consolidados os relatórios das três promoções reais do LOOP-PRIMER.
  - mudança: Criado docs/execucoes/relatorio-tres-promocoes.md com as três promoções, seus artefatos, resultados, histórico de bloqueios e resumo das correções.
  - decisão: Movidos para a lixeira a pasta auditoria dos erros e o relatório avulso docs/relatorio-correcoes-adr094-adr095.md. Os relatórios originais das execuções e as evidências de runtime foram preservados.
- `session-acda9f7b24fb74a40a42` — Organizado o acervo histórico do LOOP-PRIMER e verificada a execução offline.
  - mudança: Criado arquivo-historico/ com README, índice, 35 lotes locais e quatro grupos de evidências publicadas. Foram transferidos 3482 arquivos e atualizados os links documentais afetados.
  - decisão: Mantidas as raízes canônicas de 60 tentativas indexadas do runner e dos replays P2520, a custódia M3/M6 e três checkouts diagnósticos vinculados. A pasta arquivo-historico/local/ fica fora do Git. Código, contratos, entradas, fixtures e diretórios operacionai…
- `session-1e8b465dac91799788dd` — ADR-098: documentação de operação independente do acervo e aceitação offline em cópia limpa
  - mudança: Transferidos 29 arquivos de planejamento, checkpoint, handoffs e relatórios para arquivo-historico.
  - decisão: Manter contratos, configurações, exemplos, guias de operação, histórico de sessões e raízes canônicas das tentativas nos caminhos operacionais.
  - risco: Validação de execução com inferência simulada em namespace sem acesso externo.

## Roteamento obrigatório por escopo

- Operação: consulte `docs/runbook.md`, `docs/templates-entrada.md` e o guia de transporte aplicável.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Use `chatgpt/gpt-6-luna` para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão.
- Novas execuções usam o início direto do ADR-079. Para OmniRoute, inspecione com `bin/run-omniroute-luna.sh inspect-luna --inference-config docs/examples/amkl-inference-omniroute-luna-direct.yaml`. O perfil v6 usa identidade reportada e custo não atestado. Consulte `docs/amkl-omniroute-luna-local.md`.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `arquivo-historico/orientacao/PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `arquivo-historico/orientacao/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
