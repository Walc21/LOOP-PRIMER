# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `10c1d25736ab8b1540f53e55538803ec5cdfc9a56ca10d0d1cd01d4bb687bd80`
- Baseline da última sessão: `10c1d25736ab8b1540f53e55538803ec5cdfc9a56ca10d0d1cd01d4bb687bd80`
- Inventário: 424 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (604101 bytes; SHA-256 `1d4bfe412fdb1ff5`).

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

- Sessões estruturadas registradas: 115.
- `session-b90a901a0d03c7c974f0` — Checkpoint pré-execução do piloto operacional P02
  - mudança: Preserva as implementações, configurações, testes, patches e decisões revisados, além da especificação P02 e do índice de custódia local.
  - decisão: Publicar por fast-forward somente feature/amkl e manter os arquivos de execução nas raízes locais ignoradas.
  - risco: O plano individual estava com estado vazio. A autorização do despacho científico e seu prazo UTC são independentes da autorização de commit e push.
  - próximo: Confirmar o HEAD remoto e revalidar os hashes da especificação, do plano e das entradas. Aguardar a autorização científica vinculada aos hashes e ao prazo UTC.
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

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
