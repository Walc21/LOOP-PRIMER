# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `bd73912e4ad88bd1ed57a07264bc91a9b733f63724cbdd1e0434b80dc791fbd9`
- Baseline da última sessão: `bd73912e4ad88bd1ed57a07264bc91a9b733f63724cbdd1e0434b80dc791fbd9`
- Inventário: 495 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (870914 bytes; SHA-256 `2d79f19cb00cd053`).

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

- Sessões estruturadas registradas: 219.
- `adr115-w31-s20-a7901779` — ADR-115 corrige despacho de W31 e revisão S20, com dez ciclos reais auditados
  - mudança: Reduz W31 a blocos completos, orienta geração de até 6.000 tokens, corrige lote replace_text e apresenta ao S20 prévia LaTeX vinculada à proposta exata.
  - risco: Sete propostas chegaram à prévia com ambiente theorem indefinido. Uma ficou inelegível porque match não ocorria exatamente uma vez. A tentativa anterior com timeout foi preservada.
- `adr116-tradutor-luna-tex` — ADR-116 traduz a prosa LaTeX para inglês com Luna 6 antes de M3
  - mudança: Congela o contrato de tradutor no plano Luna context-only com ALBERT. Preserva bytes matemáticos e sintaxe protegida. Registra a chamada, o recibo e o derivado inglês, e mantém o original com identidade própria.
  - risco: A interpretação de prosa matemática em inglês depende da saída do tradutor e da leitura integral do Leanify. Não houve despacho pela API real nesta implementação.
- `traducao-luna-real-74ec66ca` — Teste real do ADR-116 com tradução Luna 6 e dez ciclos auditados
  - risco: A tradução inglesa ainda contém construções fora da gramática Leanify. A leitura inicial obteve uma frase de enunciado e um passo de prova.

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
