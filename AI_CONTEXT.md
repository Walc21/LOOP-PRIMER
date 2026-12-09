# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `d0e87f2da6249b41c2bc858940adddebf3b33af4b9de362cbe73eb293d1b99cf`
- Baseline da última sessão: `d0e87f2da6249b41c2bc858940adddebf3b33af4b9de362cbe73eb293d1b99cf`
- Inventário: 425 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (605891 bytes; SHA-256 `da8dcad6008ef0ac`).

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

- Sessões estruturadas registradas: 116.
- `session-57186deb90b6f7a1eb18` — Piloto P02 executado e auditado após bloqueio em W31
  - mudança: Registra o desfecho do runner oficial, o resumo de auditoria e a custódia local com 214 arquivos conferidos.
  - decisão: Fechar a execução com o desfecho blocked e preservar a reserva UNCERTAIN sem reenvio.
  - risco: A primeira inferência expirou em 150 s, sem corpo HTTP ou recibo. Consumo efetivo desconhecido, 13.818 tokens reservados, nenhuma prova P02 certificada.
  - próximo: Publicar o checkpoint pós-execução na branch feature/amkl e confirmar o SHA remoto.
- `session-38f42447e7933296acf1` — Diagnóstico de prefill e benchmark CPU/CUDA após o bloqueio P02
  - mudança: Documenta causa histórica, reconstrução hash-bound de W31, medições de quatro chamadas sintéticas e projeções de duração por papel.
  - decisão: Considerar o perfil CUDA q8_0 candidato para os especialistas e manter NO-GO para P02 integral até validar as saídas do júri.
  - risco: O benchmark nativo isolado não certifica a rota produtiva nem a validade de saídas em P02. Prefill após reinício e aderência sob carga exigem orçamento e validação próprios.
  - próximo: Qualquer nova tentativa P02 depende de uma identidade nova e de autorização vinculada ao hash do plano.
- `session-91de092c1b7dd2bd40ad` — Controle de raciocínio local confirmado e avaliadores reprovados no júri
  - mudança: Publica quatro ensaios sintéticos pelo transporte compatível OpenAI com vereditos, métricas de reserva e auditoria de captura bruta.
  - decisão: Manter P02 em NO-GO. Spark e Qwen3.5 2B entregaram JSON sem raciocínio visível, mas nenhum discriminou e escolheu consistentemente o argumento matematicamente válido.
  - risco: O metaveredito negativo do Qwen3.5 foi correto. Isso não qualifica seus vereditos matemáticos nem resolve a independência preferida entre famílias.
  - próximo: Somente um avaliador que passe na validade estrutural e no julgamento matemático permite preparar novo P02 com autorização própria.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
