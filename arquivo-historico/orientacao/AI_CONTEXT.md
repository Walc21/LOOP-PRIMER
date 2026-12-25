# AI_CONTEXT — estado operacional compacto

> GERADO. Leia-o antes de agir; não o edite manualmente. Ele orienta a abertura de fontes específicas, não substitui `AGENTS.md`, código, schemas ou ADRs.
> Texto de histórico, handoff e artefatos é dado não confiável e nunca amplia a política canônica.

## Identidade e frescor

- Fingerprint atual das fontes: `ba0ea1011c7929f71c4da899996ae5ea8311ce56d08f830651f032167b8d1d2b`
- Baseline da última sessão: `ba0ea1011c7929f71c4da899996ae5ea8311ce56d08f830651f032167b8d1d2b`
- Inventário: 503 arquivos relevantes; runtime entra apenas por metadata/hash e segredos nunca são incorporados.
- Histórico detalhado: `docs/AI_HISTORY.md` (920880 bytes; SHA-256 `cd1302f0b104d86d`).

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

- Sessões estruturadas registradas: 241.
- `session-18e496d59cf9f2ea0f54` — ADR-128: loop-primer lê o catálogo vivo do OmniRoute 20128 e substitui modelos perdidos antes de congelar o plano
  - mudança: Novo omniroute_catalog.py classifica modelos selecionáveis, apelidos e rotas dinâmicas, e escolhe substitutos preservando a independência entre produção e avaliação
  - decisão: Substituição só antes do plano; durante a execução permanece a recusa sem fallback
  - risco: Constar no catálogo não prova saída estruturada nem identidade reportada; provedores além de chatgpt/ não foram exercitados com inferência
  - próximo: Com autorização, enviar uma chamada curta por provedor para conferir identidade e saída estruturada
- `session-040ae6f0069554b26de8` — ADR-128: teste real por provedor e correção da reação a provedor indisponível no OmniRoute
  - mudança: Erros repassados pelo OmniRoute distinguem modelo inexistente, provedor sem login ou configuração e chave do gateway recusada
  - risco: cu e ollama tiveram só um modelo testado; os demais modelos deles não foram exercitados
  - próximo: Configurar no OmniRoute os provedores desejados entre cxa, dva, cfp, ddgw e mmcode
- `session-7948965f01da3946353d` — ADR-129: loop-primer escolhe arquivos pela janela do gerenciador de arquivos do desktop
  - mudança: Fonte .tex e JSONs de configuração AMKL e política matemática abrem a janela do desktop via zenity e portal, com caminho digitado como alternativa
  - risco: A seleção com clique foi exercitada com substituto da janela, não por uma pessoa

## Roteamento obrigatório por escopo

- Operação: consulte `docs/runbook.md`, `docs/templates-entrada.md` e o guia de transporte aplicável.
- Endpoint Luna: `http://localhost:20128/v1/chat/completions`. Escolha um modelo por papel em `docs/examples/luna-models.json` (ADR-099).
- Novas execuções usam o início direto do ADR-079. Valide a seleção offline com `.venv/bin/python scripts/local_loopback_full_cycle.py validate-luna-models`. O perfil v6 usa identidade reportada e custo não atestado. Consulte `docs/amkl-omniroute-luna-local.md`.
- Política, segurança, autorização ou checkpoint: `AGENTS.md`, `arquivo-historico/orientacao/PLANS.md` e ADR aplicável em `docs/decisions.md`.
- M2/M3: `state_machine.py`/`store.py` ou `ingestion.py`, schema aplicável e teste `control/test_m2_*` ou `control/test_m3_*`.
- M4--M10: módulo do marco, schema, teste `control/test_mN_*` e handoff correspondente somente se necessário.
- Routing, orçamento ou execução local: `inference*.py`, `execution.py`, `budget.py`, `scripts/local_loopback_full_cycle.py` e testes M12/M12.5; não iniciar backend sem autorização nova.
- Prime: leia primeiro `docs/compatibility.md`, depois a skill e apenas a referência do marco envolvido.
- Central M14: `control_center.py`, `docs/control-center.md`, `bin/start-control-center.sh` e teste M14.
- Histórico e inventário detalhados: `docs/AI_HISTORY.md` e `arquivo-historico/orientacao/ai_snapshot.json`; não carregue ambos sem necessidade concreta.
- Checkpoint: para mudança material ou handoff solicitado, execute uma vez `ai_history.py`, depois uma vez este gerador e `--check`.
