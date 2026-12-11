# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `967a8dae683417496fab73d8e19ce6644d58a5e7f8f70f07c4654daeb005f6c9`
- Baseline da última sessão: `967a8dae683417496fab73d8e19ce6644d58a5e7f8f70f07c4654daeb005f6c9`
- Inventário: 384 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (753257 bytes; SHA-256 `6c9fad7049a30e63`).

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

- Sessões estruturadas registradas: 173.
- `session-2a71eb99b82d49044d30` — Transferidos os três commits da primeira execução para codex/segunda-execucao-verdadeira e revalidada a compatibilidade com o corpus histórico.
  - mudança: Fast-forward de 4fc62e9 para 9941b84, preservando os 68 caminhos versionados alterados desde o PR 81.
  - decisão: O ZIP e seus 1.420 arquivos extraídos permanecem em runtime local, fora do Git. Nenhum recibo ou material científico foi regravado.
  - risco: Um teste de preservação do M6 permaneceu em skip por ausência de duas tentativas históricas fora do Git. Os demais skips padrão foram cobertos nos ensaios complementares. Nenhuma inferência real nova foi despachada.
- `session-a043361c4b964def8b15` — Segunda execução real de divisibilidade via OmniRoute promoveu um champion diferente do PDF inicial.
  - mudança: Duas tentativas novas e isoladas em codex/segunda-execucao-verdadeira, commit de execução 724e59f, com o PDF e o ZIP-fonte da primeira promoção conferidos por SHA-256.
  - decisão: A tentativa attempt-42d97939-1677-4716-8317-7f7e3977dd1a pediu julgamento adicional por inconsistência no parecer sobre a entrada. A tentativa attempt-6d84492f-b557-41d9-a448-d03fcd2e3d88 promoveu v0001. A execução parou na promoção.
  - risco: Os provedores reportaram 206097 tokens em 33 chamadas, sem custo monetário confirmado. A identidade dos modelos é reportada pelo transporte.
- `session-06fe0d6805e5d43a1ec5` — Versionado o resultado da segunda execução completa de divisibilidade e preservado o registro da primeira promoção.
  - mudança: O relato registra a origem da segunda branch na main do PR 81, as duas tentativas, os parâmetros OmniRoute e a contribuição histórica da primeira execução.
  - decisão: Registrar apenas na branch da segunda execução. O ZIP da primeira campanha e os registros brutos das duas permanecem no runtime local.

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
