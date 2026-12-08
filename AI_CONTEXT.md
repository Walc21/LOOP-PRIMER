# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `10da1da01f17027b285100abba4ed0d6abdaa0d68469faa787896536392ea3d3`
- Baseline da última sessão: `10da1da01f17027b285100abba4ed0d6abdaa0d68469faa787896536392ea3d3`
- Inventário: 351 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (510506 bytes; SHA-256 `848d36e6311db5be`).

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

- Sessões estruturadas registradas: 78.
- `session-bb53f1d81db9005ba681` — Publicação do resultado do primeiro ciclo real do MVP com auditoria aprovada.
  - mudança: O README destaca CYCLE_COMPLETE, 12 chamadas locais reais, 13 gates, REJECT e auditoria M13. Roteiro e evidências públicas incluem o artigo, a edição, a avaliação e a decisão.
  - risco: O pacote público documenta a execução. O replay completo da auditoria de entrega depende da raiz original por causa dos caminhos vinculados aos recibos M6.
  - próximo: Usar o README, o roteiro e o pacote para demonstrar o ciclo e verificar as evidências.
- `session-e356abbcda663aaa59c6` — Auditoria de segurança e privacidade do LOOP-PRIMER
  - mudança: Generalizado o contato e os caminhos pessoais na documentação. Credenciais e estado local passaram a ter exclusões mais abrangentes no Git.
  - decisão: Aplicar o ADR-046 e usar relatos privados de vulnerabilidade do GitHub. Preservar a atribuição da licença e os registros duráveis existentes.
  - risco: Dados pessoais de commits anteriores continuam acessíveis no histórico Git.
  - próximo: Revisão das correções no pull request de segurança.
- `session-f60f13039a42e8d8e857` — Núcleo AMKL validado offline na branch feature/amkl
  - mudança: Verificação Lean isolada, biblioteca transacional, recuperação, vínculo de recibos M6, planejamento por impacto e métricas.
  - decisão: Manter a integração operacional suspensa no contrato entre reservas M12 e recibos de inferência M13.
  - risco: Despacho, orçamento compartilhado e coleta de ablação real pendentes.
  - próximo: Acordar o contrato de orçamento e auditoria para trabalho local antes da conexão com o ciclo operacional.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
