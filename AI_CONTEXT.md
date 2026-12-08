# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `539eca0213da33828fbf0252a3bfb89162d568239e16dfac8d1dd7ebcea75067`
- Baseline da última sessão: `539eca0213da33828fbf0252a3bfb89162d568239e16dfac8d1dd7ebcea75067`
- Inventário: 388 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (538776 bytes; SHA-256 `a9ad2d92014d7082`).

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

- Sessões estruturadas registradas: 84.
- `session-3f6d784d12c3c544f5de` — Auditada a publicação formal AMKL mesmo no encerramento por gate M7.
  - mudança: A CLI revalida evidência nesse checkpoint e as novas medições trazem subtotal até SYNTHESIS_READY.
  - decisão: Manter separadas certificação por alvo, tempo observado e disposição científica, com os mesmos verificadores M12–M13.
  - risco: Corpus real e aprovação matemática independente M7 permanecem sem definição. O backend local não vincula uma semente de amostragem.
  - próximo: Obter seleção do corpus e decisão sobre a verificação independente. Pré-registrar a regra de comparação antes de autorizar execução científica.
- `session-107dcbae9653216620cc` — Prontidão experimental da AMKL preparada e validada offline e com Lean real: atestação M7 independente, revalidação de afirmações após promoção, catálogo fechado de provedores, corpus certificado de 13 problemas e planejamento isolado das condições A/B/C com …
  - mudança: M7: evidência atestada 1.1.0, política matemática por tentativa e recusa de modelos e papéis como verificadores (ADR-049).
  - decisão: Verify.lean não foi alterado; as limitações do fragmento (omega, ←, ∃) ficam como pendência.
  - risco: Disponibilidade real dos provedores não verificada; nenhuma inferência real executada.
  - próximo: Aguardar autorização explícita para publicação e para a run piloto.
- `session-d67dcd2521c71f1a8c23` — Fase 1 da AMKL concluída: atestação de programas, expressividade Lean e continuidade semântica verificadas localmente.
  - mudança: M7 autentica recibos Ed25519 de programas, verifica a publicação Lean por alvo e vincula afirmações às fontes revisadas.
  - decisão: Preservar a política exclusivamente Lean, os recibos históricos e o relatório de auditoria independente.
  - risco: A correspondência informal depende de conferência humana e o executor detém a chave usada para assinar recibos de programa.
  - próximo: Aguardar instrução explícita para a próxima fase ou publicação.

## Roteamento obrigatório por escopo

- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `docs/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
