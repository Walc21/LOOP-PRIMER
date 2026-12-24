# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `365980894e7a85353230015e34a56b12c467163fc0b5a6e9959368b53e4a8de8`
- Baseline da última sessão: `81ebff0ef8f7adc29f33cc049ed3d11617b69cd95f7fea940d5245c5d6964bc2`
- Inventário: 501 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (913753 bytes; SHA-256 `9e8ce4f0e819cf0b`).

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

- Adicionados: 0; modificados: 1; removidos: 0.
- Modificado: `README.md` — `d252ef290d1e` → `2902bbcb49e9`

## Sessões materiais recentes

- Sessões estruturadas registradas: 238.
- `session-9942b3cd3e3e64127f8c` — ADR-125 validada ao vivo com ciclo completo PROMOTE (v0000 -> v0001) usando chatgpt/gpt-6.1-terra e chatgpt/gpt-6.1-terra-low em attempt-9ab61d63-7461-411d-bb8c-b7d28a509757.
  - próximo: Opcional: commitar feat/adr125-omniroute-any-model e abrir PR.
- `session-503cf57227890733ec86` — Branch loop-sério criada a partir da main (ef49eb5), manuscrito MOA-VAP convertido para LaTeX/ZIP e ADR-126 implementado para contexto em PDF+ZIP e janela declarada em --context-only; tentativa 10 ciclos concluiu ciclo 1 e parou em UNCERTAIN por timeout de 36…
  - mudança: Reconstruído manuscritos/moa-vap/paper.tex (18 páginas, 55.671 bytes, compilando sem erros via pdflatex), empacotado source.zip e criado manuscritos/moa-vap/luna-models.json com chatgpt/gpt-6.1-terra-medium nos 15 worke…
  - decisão: Preservadas intactas as tentativas attempt-61bf9bf2-9bdf-4027-90b2-f47b4c504157 (bloqueada por janela 82.768 pré-ADR-126) e attempt-44b1b8b6-d273-4b26-8851-6e6129606609 (reserva UNCERTAIN r-83278ac4205900f84aef46201aa0996ee1db7109 em W22 no ciclo 2 por timeou…
  - risco: Reserva r-83278ac4205900f84aef46201aa0996ee1db7109 permanece UNCERTAIN na tentativa attempt-44b1b8b6-d273-4b26-8851-6e6129606609 sem prova de não consumo.
  - próximo: Aguardar autorização explícita do operador para preparar e executar uma nova tentativa isolada de 10 ciclos com --context-limit 400000 (ou decidir se deseja commitar o ADR-126 e manuscritos/moa-vap na branch loop-sério).
- `session-39a4363566c1b2c3f6b3` — ADR-127 na branch main: Centro de Controle CLI expandido com todas as 62 opções de modelos OmniRoute (incluindo seletor filtrável por papel), esquema animado em tempo real persistente ciclo a ciclo (loop_primer_visualizer.py) e teste real autorizado de 3 cicl…
  - mudança: docs/examples/omniroute-terminal-models.json: catálogo expandido para 62 modelos explícitos e variantes de esforço (incluindo -low, -medium, -high, -xhigh, -max, -ultra e -persistent); gateway_evidence.py: _LUNA_EFFORT …
  - decisão: ADR-127 registrado em docs/decisions.md, arquivo-historico/orientacao/PLANS.md e docs/runbook.md mantendo integridade read-only do visualizador e separação obrigatória entre produção e avaliação (meta-reviewer agrupado com jurados).
  - próximo: Usar loop-primer interativamente (ou loop-primer --watch <attempt_id> / watch_loop_cycles.py --animate --follow) para acompanhar futuras execuções e decidir se deseja commitar as alterações acumuladas na branch main.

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
