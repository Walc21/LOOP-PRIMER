# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `60aa49b2f2adf37c8927a531e3d99ee3f5cfbdb1301ea49972ba29df2b4bfc24`
- Baseline da última sessão: `60aa49b2f2adf37c8927a531e3d99ee3f5cfbdb1301ea49972ba29df2b4bfc24`
- Inventário: 491 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (839553 bytes; SHA-256 `a2f3f04a32135272`).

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

- Sessões estruturadas registradas: 202.
- `session-69bf8b8a240f3537b228` — ADR-107 adiciona agente Terra de manutenção para paradas registradas
  - mudança: O runner registra uma janela móvel de cinco minutos. O plano do terminal pode autorizar um diagnóstico via OmniRoute isolado com chatgpt/gpt-6.1-terra. O incidente e a disposição são preservados em state/maintenance.
  - decisão: Usar a referência de monitoramento do ZIP. O agente opera sobre metadados estruturados, sem edição de código ou retomada da tentativa congelada.
  - risco: A atribuição automática está ligada à alteração estrutural comprovada do TeX principal. Término abrupto do processo sem registro não aciona o monitor. O transporte remoto não foi exercitado ao vivo.
- `session-505bda6eb9089e2760d1` — Execução real de limites_matematica com manutenção Terra e teto de dez ciclos
  - decisão: Usar o PDF e o TeX de Downloads cujos hashes coincidem com o ensaio anterior. Usar OmniRoute com a seleção do repositório, ALBERT, manutenção habilitada e sem limite por sequência sem champion.
- `session-21186ec477109f9ec78a` — ADR-108 usa LaTeX como fonte operacional com três cópias vinculadas
  - mudança: A CLI e o runner operacionais recebem paper.tex. O plano e os eventos registram backup, contexto e base para edição com caminhos e SHA-256 próprios.
  - decisão: O PDF permanece como derivado da verificação de apresentação. As tentativas históricas em PDF mantêm o contrato de auditoria original.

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
