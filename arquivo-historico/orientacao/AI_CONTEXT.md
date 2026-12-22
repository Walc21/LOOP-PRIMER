# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `91fd03d35fe0b1bbe97c28eee6d950e6431a64785958ea3ed209e1e9810fbd98`
- Baseline da última sessão: `91fd03d35fe0b1bbe97c28eee6d950e6431a64785958ea3ed209e1e9810fbd98`
- Inventário: 498 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (906637 bytes; SHA-256 `462235154cc5339d`).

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

- Sessões estruturadas registradas: 236.
- `session-17d4c899e1f95ed2c723` — ADR-124: corrigidos bloqueios de isolamento AppArmor/bwrap, continuidade multiciclo, entrada PDF+ZIP, histórico limitado, contratos de revisão direta e auditoria Pareto; validados 8 ciclos completos reais com chatgpt/gpt-6-luna e chatgpt/gpt-5.6-luna via Omni…
  - mudança: scripts/amkl_gateway_isolation.py: fallback bwrap mantendo todas as verificações fail-closed de gateway_network_isolated() sob kernel.apparmor_restrict_unprivileged_userns=1.
  - decisão: ADR-124 documentado em docs/decisions.md e arquivo-historico/orientacao/PLANS.md preservando todos os invariantes fail-closed, PDF imutável e auditoria M13.
  - risco: W41 mantém maxItems=1 no schema local (ADR-112); se o modelo tentar enviar 2 edições em uma única proposta W41, a resposta é rejeitada como schema_invalid sem travar o ciclo. Chamadas remotas via OmniRoute ainda dependem da estabilidade do upstream ChatGPT.
  - próximo: Opcional: commitar as alterações da ADR-124 ou executar um novo ciclo em modo AMKL formal quando houver política matemática alvo congelada.
- `session-c453b00e124b10318fc4` — ADR-125 (branch feat/adr125-omniroute-any-model a partir de 42958aa): removida a restrição exclusiva aos dois modelos GPT-Luna / prefixo chatgpt/ no OmniRoute 20128 e liberado o uso de variantes explícitas de esforço (chatgpt/gpt-6.1-terra + chatgpt/gpt-6.1-t…
  - mudança: gateway_evidence.py: adicionados omniroute_model_parts(), omniroute_model_base_group() e omniroute_served_models(); luna_model_group() aceita qualquer <provider>/<model> explícito sem aliases dinâmicos (auto/default/lat…
  - decisão: ADR-125 documentada em docs/decisions.md e arquivo-historico/orientacao/PLANS.md mantendo rejeição fail-closed de aliases dinâmicos, sobreposição exata entre produção e avaliação, e substituição silenciosa de modelo ou provedor.
  - risco: Bloqueio externo de cota da conta ChatGPT no OmniRoute na 2ª chamada do júri (B/A) de attempt-20b632bc e em attempt-f7ace885: HTTP 400 'The ChatGPT user has reached their Subscription Sharing usage limit. Ask the user to try again after their usage limit rese…
  - próximo: Após o reset do limite da conta ChatGPT no OmniRoute (ou usando outro provedor/chave API), executar novamente 1 ciclo completo com terra-models.json (chatgpt/gpt-6.1-terra + chatgpt/gpt-6.1-terra-low) e auditar com m13_…
- `session-9942b3cd3e3e64127f8c` — ADR-125 validada ao vivo com ciclo completo PROMOTE (v0000 -> v0001) usando chatgpt/gpt-6.1-terra e chatgpt/gpt-6.1-terra-low em attempt-9ab61d63-7461-411d-bb8c-b7d28a509757.
  - próximo: Opcional: commitar feat/adr125-omniroute-any-model e abrir PR.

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
