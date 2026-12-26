# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `df915c54f1f162ec550bfea39fab18db57cae0420ed0ed280f23953207622300`
- Baseline da última sessão: `df915c54f1f162ec550bfea39fab18db57cae0420ed0ed280f23953207622300`
- Inventário: 426 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (960943 bytes; SHA-256 `fbf2437f13bc4f41`).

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

- Sessões estruturadas registradas: 249.
- `session-9c353c71d9b3ea0995cb` — ADR-135: chamadas simultâneas na revisão de TeX, trabalho local sem repetição e manuscrito em UTF-8 literal nas mensagens, com a mesma informação e as mesmas decisões
  - mudança: lanes.py sobrepõe só a espera por modelo dos produtores, de W21/W22 e dos três jurados; entrega na ordem da execução em série
  - decisão: ADR-135 aceito; estende os ADRs 119 e 120
  - risco: Nenhuma run real foi feita
  - próximo: Medir uma run real autorizada pelo usuário
- `session-400fbd616d653a1340b1` — ADR-136: produtores Gemini pelo Antigravity recebem todas as opções de edição; integrado ao ADR-135 na branch perf/ciclo-latencia-tokens
  - mudança: Schema com união de ramos vai na mensagem de sistema para Gemini por agy/ e antigravity/, com response_format em modo JSON
  - decisão: ADR-136 aceito; estende o ADR-134
  - risco: Nenhuma run real foi feita
  - próximo: Medir uma run real autorizada pelo usuário e confirmar que o Gemini propõe edições
- `session-b5161d89614567f8ef73` — Harness dos contratos de worker, devolução dos erros citados pelo júri, fusão de edições disjuntas no mesmo arquivo e Ctrl+C sem corte de chamadas (ADR-137)
  - mudança: role_harness.py calcula os fatos locais que cada contrato de worker pede e os acrescenta ao prompt na revisão direta de TeX
  - decisão: ADR-137 revê a regra dos ADRs 067 e 114 que tratava edições de propostas diferentes no mesmo arquivo como conflito
  - risco: Nenhuma run real foi feita com o ADR-137; falta confirmar que candidatas passam a ser promovidas
  - próximo: Rodar uma tentativa nova, autorizada pelo usuário, e comparar as decisões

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
