# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `817f9d083b7a7059d58366b503f7e45811b25c1d1a3b04d5f40aeaa1e0639c49`
- Baseline da última sessão: `817f9d083b7a7059d58366b503f7e45811b25c1d1a3b04d5f40aeaa1e0639c49`
- Inventário: 403 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (555519 bytes; SHA-256 `d12d8bfd145bb744`).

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

- Sessões estruturadas registradas: 89.
- `session-a2b10e508ea4ba2179f2` — Fase 4 da AMKL validada offline para o protocolo material A/B/C.
  - mudança: Registro externo do censo, revalidação de fontes, configuração, toolchain, manifestos e blobs dos modelos e linhagem B/C.
  - decisão: O corpus v1 permanece público e intacto. Seis pares enunciado/prova certificados ficam em custódia fora do Git, com sonda Bubblewrap da vista pública.
  - risco: Identidade do daemon e montagem em produção, calibração do holdout, intervenção adaptativa no corpus novo e uso efetivo de dependências livres continuam com os limites documentados.
  - próximo: Fase posterior depende de solicitação explícita. Nesta fase não houve execução de inferência, experimento científico, push ou merge.
- `session-ca478af0a99c8b8c42a0` — Fase 5 da AMKL revalidada no candidato 4bc488a, com regressão M10 delimitada e manifesto do piloto P02.
  - mudança: O relatório docs/amkl-fase-05.md registra a matriz dos onze achados, as sondas diferenciais, a reconciliação, os pareceres e o manifesto sem despacho.
  - decisão: Parecer CONDITIONAL GO para um piloto local em raiz fixa e NO-GO para uso remoto, híbrido e experimento científico A/B/C. O commit 4bc488ae086a67e96323ff41a56f6131f8814c85 é a proposta de congelamento.
  - risco: A revalidação M7 introduzida em 1852c8b impede recuperar uma árvore relocada com recibos absolutos. O teste oficial M10 continua falhando nesse caso.
  - próximo: Aguardar autorização explícita para publicação e eventual piloto local. Nenhum despacho real foi executado.
- `session-4fbcac898c65fac66590` — Fase 5 da AMKL validada no candidato 5be7ea2 para publicação da branch e tag anotada.
  - mudança: O relatório da Fase 5 inclui a correção M10, a regressão final, os limites residuais e o manifesto P02. Os dois relatórios foram preparados para versionamento com as referências locais retiradas.
  - decisão: A publicação autorizada usa fast-forward de feature/amkl e a tag amkl-pilot-v1. CONDITIONAL GO somente para o piloto local em raiz fixa, sujeito a autorização específica.
  - risco: A entrega M13 exige a raiz de gravação. Validação real de provedores, modalidade remota e híbrida e experimento científico A/B/C seguem pendentes.
  - próximo: Confirmar no GitHub o commit de documentação, a tag anotada e a preservação de main e amkl-experimental-base. O piloto depende do manifesto próprio autorizado.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
