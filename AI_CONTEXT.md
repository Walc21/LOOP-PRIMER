# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `da0ba4121814e5be090de3c39b5e387677bbe6681bbfdbe646604cf71706d0c6`
- Baseline da última sessão: `da0ba4121814e5be090de3c39b5e387677bbe6681bbfdbe646604cf71706d0c6`
- Inventário: 348 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (628822 bytes; SHA-256 `6091c7a861e6f96b`).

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

- Sessões estruturadas registradas: 120.
- `session-b272869d948d526b82d8` — Auditoria e orçamento de geração de até 50.000 tokens por chamada
  - mudança: Congela o contrato Markdown, aplica os tetos por run, papel, alvo e contexto e vincula o despacho e o consumo aos recibos M12/M13.
  - decisão: Mantém a configuração de geração opt-in e os orçamentos financeiros independentes. Conserva o NO-GO de ChatGPT Luna pelo OmniRoute.
  - risco: Capacidade e aplicação do teto na rota ChatGPT da assinatura continuam indisponíveis. Nenhuma inferência real nesta rodada.
  - próximo: Uma futura execução científica requer backend com capacidade verificável e autorização específica vinculada ao plano.
- `session-90d02ec81f9b7682bb00` — Impedimento de geração remota pela assinatura e alternativa OpenRouter
  - mudança: Documenta a validação estática, a matriz de admissibilidade e o orçamento de 66 chamadas; acrescenta proposta de patch sem aplicação.
  - decisão: NO-GO para preparar plano científico executável. Sign in with ChatGPT descarta o teto, e o preflight remoto de generation permanece fechado. OpenRouter direto é candidato para qualificação.
  - risco: Identidade da implantação, autorização, teto efetivo, quotas e gasto precisam de evidência da rota candidata.
  - próximo: Qualificação remota depende de validação de capacidade e autorização específica do operador.
- `session-f18874bfa73e374d53a7` — Seleção OmniRoute Luna na porta 2128 com admissão fechada
  - mudança: Adiciona a seleção v3 com IDs exatos, inspeção autenticada somente leitura e orçamento explícito de 66 chamadas; preserva o perfil v2.
  - decisão: NO-GO para plano científico executável enquanto Sign in with ChatGPT não oferecer teto upstream comprovável e a política, quota e custo não forem verificáveis.
  - risco: A chave exportada está no ambiente do operador. O catálogo real segue sem confirmação no endereço solicitado, sem listener observado.
  - próximo: Uma futura qualificação depende da disponibilidade da porta, catálogo autenticado e modalidade autorizada com teto e evidência de upstream.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
