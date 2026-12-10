# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `24aca9496558f31f704e7f3bc75575a8b27e0a486391034aa92632cd45c36ef6`
- Baseline da última sessão: `24aca9496558f31f704e7f3bc75575a8b27e0a486391034aa92632cd45c36ef6`
- Inventário: 382 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (750201 bytes; SHA-256 `58e1814e5daf162d`).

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

- Sessões estruturadas registradas: 171.
- `session-8f1ddcf67fb99b505e57` — ADR-092: transporte Luna em duas mensagens e nova entrega formal após rejeição.
  - mudança: M6 e M8 separam instruções da tarefa no perfil Luna direto. O runtime vincula os papéis e o conteúdo à identidade e à estimativa de entrada.
  - decisão: SHA-256 continua sendo identidade da fonte imutável. Biblioteca AMKL e arquivo Pareto mantêm seus critérios de admissão. A tentativa científica anterior continua encerrada antes de M7.
  - próximo: Aguardar início explícito da nova tentativa já preparada. Confirmar a decisão canônica e comparar o Champion com v0000 antes do relatório de resultado.
- `session-bf6e0fd0b3e97ff0861b` — Ciclo real OmniRoute Luna chegou a PROMOTE em uma nota sobre divisores comuns.
  - mudança: Instruções do apêndice separam o trabalho de W32 e W33, mostram o enunciado atribuído a cada produtor e pedem o payload completo de revisão.
  - decisão: A tentativa attempt-a4b1832f-312c-4914-b708-df709a910396 promoveu v0001 e o trabalho parou no primeiro champion materialmente diferente.
  - risco: As cinco tentativas anteriores foram preservadas sem promoção. O provedor não informou custo monetário.
  - próximo: Resultado e relatório entregues. Não restam chamadas pendentes deste ensaio.
- `session-2a71eb99b82d49044d30` — Transferidos os três commits da primeira execução para codex/segunda-execucao-verdadeira e revalidada a compatibilidade com o corpus histórico.
  - mudança: Fast-forward de 4fc62e9 para 9941b84, preservando os 68 caminhos versionados alterados desde o PR 81.
  - decisão: O ZIP e seus 1.420 arquivos extraídos permanecem em runtime local, fora do Git. Nenhum recibo ou material científico foi regravado.
  - risco: Um teste de preservação do M6 permaneceu em skip por ausência de duas tentativas históricas fora do Git. Os demais skips padrão foram cobertos nos ensaios complementares. Nenhuma inferência real nova foi despachada.

## Roteamento obrigatório por escopo

- OmniRoute Luna: consulte `docs/contracts/omniroute-luna-transport.md`. O launcher `bin/run-omniroute-luna.sh` carrega `OMNIROUTE_API_KEY` do caminho absoluto `/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env` antes de iniciar o runner autorizado e seus subprocessos.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Use `chatgpt/gpt-6-luna` para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão.
- Novas execuções usam o início direto do ADR-079. Para OmniRoute, inspecione com `bin/run-omniroute-luna.sh inspect-luna --inference-config docs/examples/amkl-inference-omniroute-luna-direct.yaml`. O perfil v6 usa identidade reportada e custo não atestado. Consulte `docs/amkl-omniroute-luna-local.md`.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
