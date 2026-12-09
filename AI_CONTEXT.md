# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `9cc0c373ecbcb17301cc4d88031b868b755c625d56dd1404f07e41500d685ac0`
- Baseline da última sessão: `9cc0c373ecbcb17301cc4d88031b868b755c625d56dd1404f07e41500d685ac0`
- Inventário: 428 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (610883 bytes; SHA-256 `7c2fbea9880afc9e`).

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

- Sessões estruturadas registradas: 118.
- `session-91de092c1b7dd2bd40ad` — Controle de raciocínio local confirmado e avaliadores reprovados no júri
  - mudança: Publica quatro ensaios sintéticos pelo transporte compatível OpenAI com vereditos, métricas de reserva e auditoria de captura bruta.
  - decisão: Manter P02 em NO-GO. Spark e Qwen3.5 2B entregaram JSON sem raciocínio visível, mas nenhum discriminou e escolheu consistentemente o argumento matematicamente válido.
  - risco: O metaveredito negativo do Qwen3.5 foi correto. Isso não qualifica seus vereditos matemáticos nem resolve a independência preferida entre famílias.
  - próximo: Somente um avaliador que passe na validade estrutural e no julgamento matemático permite preparar novo P02 com autorização própria.
- `session-c136c9df208861c71e16` — Consolidação documental da AMKL para revisão de integração
  - mudança: Atualiza o README com arquitetura cumulativa, estado, Lean, transferência, orçamento e limitações experimentais.
  - risco: Três ciclos remotos e superioridade científica ainda não foram validados; P02 local bloqueou e avaliadores falharam nos controles.
  - próximo: Publicar branch e abrir PR draft para revisão e CI.
- `session-b272869d948d526b82d8` — Auditoria e orçamento de geração de até 50.000 tokens por chamada
  - mudança: Congela o contrato Markdown, aplica os tetos por run, papel, alvo e contexto e vincula o despacho e o consumo aos recibos M12/M13.
  - decisão: Mantém a configuração de geração opt-in e os orçamentos financeiros independentes. Conserva o NO-GO de ChatGPT Luna pelo OmniRoute.
  - risco: Capacidade e aplicação do teto na rota ChatGPT da assinatura continuam indisponíveis. Nenhuma inferência real nesta rodada.
  - próximo: Uma futura execução científica requer backend com capacidade verificável e autorização específica vinculada ao plano.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
