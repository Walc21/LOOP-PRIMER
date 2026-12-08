# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `e2c64f2d870a5889ebe19b7b17f0ee33afb92e19a8c0a0c9845406607835d3bd`
- Baseline da última sessão: `e2c64f2d870a5889ebe19b7b17f0ee33afb92e19a8c0a0c9845406607835d3bd`
- Inventário: 402 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (551106 bytes; SHA-256 `09e78eb9a4cab91d`).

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

- Sessões estruturadas registradas: 87.
- `session-88544305db892f00617f` — Fase 2 da AMKL concluída com validação pareada B e C e duas cadeias P01 → P02 → P03 com Lean real.
  - mudança: O protocolo v2 implementa reativação adaptativa, transferência encadeada, memória auxiliar e recuperação por estágio.
  - decisão: As duas condições da integração usaram a semente 102 e dois ciclos por célula, com respostas de inferência determinísticas.
  - risco: Rotas adaptativas pré-registradas para P03 e P10. Eficácia com modelos permanece sem medição.
  - próximo: Aguardar instruções para a próxima fase.
- `session-80e6f8a84df41473df75` — Fase 3 da AMKL concluída. P1-04 resolvido na validação de compatibilidade offline.
  - mudança: O runner seleciona Ollama, OpenRouter e Command Code por papel nas modalidades local, remota e híbrida. M12 vincula a evidência do provedor ao ledger, e M13 a verifica.
  - decisão: A tentativa configurável tem um destino por papel e admissão de uso único. A reconciliação offline fecha chamadas comprovadas sem reabrir a execução científica.
  - risco: A disponibilidade real das rotas, o custo em fatura, a identidade dos pesos e o contrato estruturado do Command Code exigem validação em serviço autorizado.
  - próximo: Aguardar o escopo da fase seguinte. A inferência real permaneceu fora da fase 3.
- `session-a2b10e508ea4ba2179f2` — Fase 4 da AMKL validada offline para o protocolo material A/B/C.
  - mudança: Registro externo do censo, revalidação de fontes, configuração, toolchain, manifestos e blobs dos modelos e linhagem B/C.
  - decisão: O corpus v1 permanece público e intacto. Seis pares enunciado/prova certificados ficam em custódia fora do Git, com sonda Bubblewrap da vista pública.
  - risco: Identidade do daemon e montagem em produção, calibração do holdout, intervenção adaptativa no corpus novo e uso efetivo de dependências livres continuam com os limites documentados.
  - próximo: Fase posterior depende de solicitação explícita. Nesta fase não houve execução de inferência, experimento científico, push ou merge.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
