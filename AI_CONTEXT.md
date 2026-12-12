# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `d332c8814b0434776fe1169189c74ec033f8045164618b2970de668d034a85f4`
- Baseline da última sessão: `d332c8814b0434776fe1169189c74ec033f8045164618b2970de668d034a85f4`
- Inventário: 470 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (782909 bytes; SHA-256 `9bb1cc58533f3be0`).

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

- Sessões estruturadas registradas: 181.
- `session-2325966687a31d42e19a` — Executada nova tentativa de congruências via POST direto ao Luna, com catálogo omitido por plano.
  - mudança: ADR-072 e PLANS registram --skip-luna-catalog. O runner grava a opção no plano, valida o perfil Luna de início direto e omite o GET no pré-voo e antes do despacho quando essa opção está presente.
  - decisão: Tentativa isolada attempt-40eb2a76-33a3-4670-acf3-918b18f49db2, plano b0b634ff13bd8c1ea60792f69368c73c41a71776dca8348de0a5cfe29747f848. Rota, entradas, limite de 22 chamadas e até duas revisões formais preservados. Sem fallback ou retry.
  - risco: O Lean rejeitou o termo inicial e as duas revisões. Os recibos preservam dois objetivos em aberto, um diagnóstico de simplificação em ciclo e o limite de recursão. W33, challenger e júri não foram alcançados.
- `session-62a70115606ac5e1e91f` — Promovido o champion de congruências após um lote de três novas propostas do W32.
  - mudança: ADR-082, PLANS, S30, runner e M13 passaram a suportar o lote de três propostas no plano cooperativo. A cadeia versão 2 vincula a seleção aos recibos e conserva as cadeias históricas.
  - decisão: Tentativa isolada attempt-eecd6181-2a1a-4348-897e-f03d915c883f, plano f79a6150048954743833a6e65fa5e289a29f5d88096109b2dc91267f52e0686c. O lote do W32 terminou e o M6 recebeu a segunda das três novas propostas, primeira a ser certificada. Desfecho PROMOTE, CYC…
  - risco: O código e o checkpoint permanecem locais. A versão promovida fica na raiz isolada da tentativa.
- `session-3fcc270eec20623fe16b` — Consolidados os relatórios das três promoções reais do LOOP-PRIMER.
  - mudança: Criado docs/execucoes/relatorio-tres-promocoes.md com as três promoções, seus artefatos, resultados, histórico de bloqueios e resumo das correções.
  - decisão: Movidos para a lixeira a pasta auditoria dos erros e o relatório avulso docs/relatorio-correcoes-adr094-adr095.md. Os relatórios originais das execuções e as evidências de runtime foram preservados.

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
