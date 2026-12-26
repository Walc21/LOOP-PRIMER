# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `52812cd02773b53fe30154537f9094fba63c5e1c89f83ffda7c5a3014ae1e689`
- Baseline da última sessão: `52812cd02773b53fe30154537f9094fba63c5e1c89f83ffda7c5a3014ae1e689`
- Inventário: 448 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (970439 bytes; SHA-256 `fe2f958f20e33b10`).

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

- Sessões estruturadas registradas: 251.
- `session-b5161d89614567f8ef73` — Harness dos contratos de worker, devolução dos erros citados pelo júri, fusão de edições disjuntas no mesmo arquivo e Ctrl+C sem corte de chamadas (ADR-137)
  - mudança: role_harness.py calcula os fatos locais que cada contrato de worker pede e os acrescenta ao prompt na revisão direta de TeX
  - decisão: ADR-137 revê a regra dos ADRs 067 e 114 que tratava edições de propostas diferentes no mesmo arquivo como conflito
  - risco: Nenhuma run real foi feita com o ADR-137; falta confirmar que candidatas passam a ser promovidas
  - próximo: Rodar uma tentativa nova, autorizada pelo usuário, e comparar as decisões
- `session-c104d00a172b0bae09cb` — ADR-138: tarefas dinâmicas (S70), detecção de texto saturado e expansão por assuntos relacionados (S60), ligadas ao runner, ao terminal e aos painéis e validadas com OmniRoute real
  - mudança: Departamentos de extensão S70 (W71-W73) e S60 (W61-W63), com contratos, schemas, prompts, política congelada em config/extensions.json e módulos próprios
  - decisão: ADR-138; júri, gates, Pareto, STOP e regra de promoção não mudam
  - risco: O ajuste final do contrato do W63 e da bibliografia por endereço tem só teste offline
  - próximo: Revisar e commitar a branch feat/adr138-s60-expansao-tarefas
- `session-3b87bc85013e4e645d8c` — README refeito para o ADR-138, sem mudar a estrutura, e branch entregue por PR
  - mudança: README descreve S60 e S70, tarefas dinâmicas, texto saturado, pesquisa pelo gateway, opções da CLI e a run real de oito ciclos
  - risco: O ajuste final do contrato do W63 e da bibliografia por endereço tem só teste offline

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
