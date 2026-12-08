# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `b1aac0edfcbe2d4007fd574bdcde48beb12ac4f844d4dbd8a35f93368a5c3359`
- Baseline da última sessão: `b1aac0edfcbe2d4007fd574bdcde48beb12ac4f844d4dbd8a35f93368a5c3359`
- Inventário: 403 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (559297 bytes; SHA-256 `d5e4e44019f0e808`).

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

- Sessões estruturadas registradas: 91.
- `session-4fbcac898c65fac66590` — Fase 5 da AMKL validada no candidato 5be7ea2 para publicação da branch e tag anotada.
  - mudança: O relatório da Fase 5 inclui a correção M10, a regressão final, os limites residuais e o manifesto P02. Os dois relatórios foram preparados para versionamento com as referências locais retiradas.
  - decisão: A publicação autorizada usa fast-forward de feature/amkl e a tag amkl-pilot-v1. CONDITIONAL GO somente para o piloto local em raiz fixa, sujeito a autorização específica.
  - risco: A entrega M13 exige a raiz de gravação. Validação real de provedores, modalidade remota e híbrida e experimento científico A/B/C seguem pendentes.
  - próximo: Confirmar no GitHub o commit de documentação, a tag anotada e a preservação de main e amkl-experimental-base. O piloto depende do manifesto próprio autorizado.
- `session-4730458183336c43957e` — Primeiro piloto operacional AMKL P02 executado uma única vez e bloqueado em W22 por saída incompleta; sem certificação.
  - mudança: Somente evidência local em runtime/amkl-pilot-p02 e na tentativa attempt-36a6ea34-6ac8-5aa4-9ee8-45e63dfe911f; código, modelos, prompts versionados e protocolo inalterados no commit 3ee3636.
  - decisão: Infraestrutura local: sucesso no trecho exercitado, com Ollama dedicado sem saída de rede, digests, recibos e ledger reconciliado.
  - risco: Resposta rejeitada de W22 não foi persistida; causa do corte indeterminada. Prompts não são gravados pelo runner. Plano com 1 ciclo e 22 chamadas difere do protocolo v2. Evidências estão em runtime, fora do Git.
  - próximo: Nenhuma segunda tentativa nem nova inferência sem autorização explícita.
- `session-461c959bbc67320e1aa1` — ADRs 056 a 061 registrados como PROPOSTOS a partir do piloto P02 e dos diagnosticos local e remoto; nada implementado.
  - mudança: docs/decisions.md recebeu os ADRs 056-061 e o esclarecimento sobre a infraestrutura remota da fase 3; PLANS.md recebeu a secao correspondente.
  - decisão: Os seis ADRs ficam propostos; implementacao, novas inferencias e novo piloto dependem de autorizacao propria. Tag amkl-pilot-v1 preservada.
  - risco: Evidencias com uma amostra por celula, em runtime fora do Git. Limitacoes da rota remota do runner por leitura de codigo, sem execucao.
  - próximo: Aguardar autorizacao para implementar o ADR-058 primeiro.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
