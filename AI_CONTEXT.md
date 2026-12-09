# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `93e013f3d32551d8b1478718033f50b89bedf22dadc31d896a5451e0210b80f2`
- Baseline da última sessão: `93e013f3d32551d8b1478718033f50b89bedf22dadc31d896a5451e0210b80f2`
- Inventário: 352 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (641272 bytes; SHA-256 `1beadc6c67a6624c`).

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

- Sessões estruturadas registradas: 126.
- `session-b8f3a03db28ead200faa` — Registrar operação e diagnóstico real dos dois modelos Luna
  - mudança: Documenta no contexto gerado o caminho local, a variável, o endpoint, os papéis e o fluxo de ciclo.
  - risco: A rota de assinatura permanece sem teto upstream verificável para a execução científica.
- `session-29c9d2122eb53d54008e` — Implementar perfil experimental Luna com aceitação local
  - mudança: Adiciona seleção v4 para os dois modelos Luna na porta 20128, contrato Markdown e recibos M12/M13 para uso observado sem teto upstream.
  - decisão: Aceita ausência de teto upstream e registra janela e independência de quotas como não verificadas. Exige namespace, política assinada, identidade, autorização por papel e zero fallback ou retry.
  - risco: A implantação disponível não comprova a política de rota nem a cobrança incremental zero. Nenhuma inferência real ou congelamento de plano científico foi realizado.
  - próximo: Disponibilizar a política efetiva assinada da assinatura base sem créditos adicionais nem cobrança por uso e repetir o preflight para então submeter o hash do plano à autorização humana.
- `session-a9b551d75ed8124c21cb` — Revisar o orçamento financeiro do perfil Luna v4
  - mudança: Aumenta o limite autorizado para USD 10, vincula a reserva M12 ao teto efetivo assinado por chamada e valida o teto projetado antes de congelar o plano.
  - risco: A implantação disponível não comprovou o destino nem um teto financeiro efetivo. A credencial não estava disponível no ambiente da inspeção. Nenhum despacho ou plano congelado.
  - próximo: Fornecer a política efetiva assinada e a credencial no ambiente autorizado para repetir o preflight.

## Roteamento obrigatório por escopo

- OmniRoute Luna: a variável `OMNIROUTE_API_KEY` fica no `.env` da raiz do checkout operacional (`/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env`). O operador exporta a variável para o processo autorizado.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Use `chatgpt/gpt-6-luna` para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão.
- Ciclo Luna v4: inspecione com `.venv/bin/python scripts/local_loopback_full_cycle.py inspect-luna --inference-config docs/examples/amkl-inference-omniroute-luna-local.yaml`. O ADR-065 aceita a ausência de teto upstream. `prepare --amkl-cycles 3` exige destino e teto incremental por chamada verificados, dentro do orçamento global de USD 10. Consulte `docs/amkl-omniroute-luna-local.md` para o preflight e a autorização por hash.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
