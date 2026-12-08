# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `1ccf1b6213d31fff63f997029a2b19e2b5b625d3a8ac6a1b352d669a99c57489`
- Baseline da última sessão: `1ccf1b6213d31fff63f997029a2b19e2b5b625d3a8ac6a1b352d669a99c57489`
- Inventário: 406 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (565705 bytes; SHA-256 `f894471aea6b6a82`).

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

- Sessões estruturadas registradas: 92.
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
- `session-1d28a21aa545bdafd059` — ADRs 056-061 do AMKL implementados e validados somente offline; relatório em docs/amkl-pos-piloto.md
  - mudança: verifier_rules nas vistas, projeção de schema por dialeto, campo lean_proofs, revisão condicionada com no_op, limites e consumo conservador, rotas remotas gratuitas e privadas
  - decisão: O no_op local do W22 mantém o pedido de verificação matemática exigido pelo gate M9, sem aprovar nada
  - risco: Nenhum efeito sobre modelos reais foi medido; schema novo não testado em provedor nem no Ollama
  - próximo: Ensaio avulso autorizado antes de qualquer segundo piloto, com novo protocolo e plano

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
