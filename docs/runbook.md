# Runbook local do article-loop

Este runbook descreve as camadas operacionais M11, M12, M12.5 e M12.5.1. O estado durável do
produto continua no repositório; a sessão Prime Agent é apenas um executor
externo. O LaTeX original de novas execuções e as versões publicadas são imutáveis.

## Preparação e verificação

Na raiz do projeto, prepare a `.venv` canônica do checkout e execute:

```sh
bash bin/bootstrap-deps.sh
bash bin/check.sh
.venv/bin/python scripts/article_loop_command.py preflight --root .
```

`.python-version` fixa CPython 3.14 e os launchers usam somente
`$ROOT/.venv/bin/python`; a matriz 3.11--3.13 da CI é apenas compatibilidade de
pacote. `check.sh` é local e determinístico: valida os templates planos, os arquivos
canônicos, a profundidade 2, os defaults fail-closed e os contratos M12 de
orçamento/observabilidade. `article-preflight` é
read-only quando executado fora de uma sessão Prime e informa que não há
`PrimeRLMAdapter` explícito; isso não é aprovação para execução live.

O formato de `.prime/agent/settings.json` não foi inventado. A configuração
versionada atual mantém chamadas de modelo e APIs pagas desabilitadas, e o
launcher falha fechado enquanto essa condição permanecer.

## Ciclo completo com OmniRoute Luna

### Interface no terminal

Instale o comando uma vez com `bash bin/install-loop-primer.sh`. O destino
padrão é `~/.local/bin`, que precisa estar no `PATH`. Execute `loop-primer`
em um terminal interativo. A tela pede a chave sem exibi-la, lê na porta 20128
todos os modelos de texto que o OmniRoute oferece naquele momento, de qualquer
provedor (com busca em `Espaço` e entrada manual em `M`) e permite alterar os 21 workers (15 de base e 6 de extensão), os três jurados e o meta-revisor
separadamente ou em lote (`P` para todos os workers, `A` para toda a avaliação).
Após confirmar com `INICIAR`, a tela `06 Execução` exibe um esquema animado em
tempo real com toda a topologia do sistema (M3 -> M00 -> 5 departamentos / 15
workers -> Síntese -> Merge -> Gates -> Júri Cego A/B+B/A & Meta-Revisor ->
Diagnóstico -> Decisão -> Finalizador e retorno para o próximo ciclo), mostrando
o documento avançando em tempo real e preservando a trilha persistente de cada
ciclo concluído ou rejeitado. A janela de contexto de cada modelo é lida no catálogo
ao preparar a tentativa ([ADR-133](decisions.md#adr-133--janela-de-contexto-real-de-cada-modelo)).
O comando também aceita `--context-limit <N>`, que fixa outra janela para todos, e `--watch <ATTEMPT_ID>` (ou
`scripts/watch_loop_cycles.py --attempt-id <ID> --animate --follow`) para
acoplar o esquema animado em modo somente leitura a uma tentativa em andamento.
No modo `--context-only`, os workers compartilham a regra de geração pela
janela do modelo. A saída disponível é calculada a partir do espaço restante
depois das mensagens e do schema da chamada.

Os produtores de um ciclo e, depois, os três jurados são chamados ao mesmo tempo, até
quatro por vez ([ADR-135](decisions.md#adr-135--ciclo-mais-rápido-e-com-menos-tokens)). O
comando aceita `--concurrency <N>`, de 1 a 8. Use `--concurrency 1` para uma chamada por vez,
por exemplo se o provedor recusar chamadas simultâneas.

Cada worker recebe, além do manuscrito, os fatos locais que o seu contrato pede: estrutura,
enunciados, referências, avisos do compilador ou dados do PDF, conforme o papel. S20 e S30 recebem
também os erros matemáticos que o júri citou na base atual. Edições de workers diferentes entram
juntas quando os trechos não se sobrepõem
([ADR-137](decisions.md#adr-137--harness-dos-contratos-constatações-do-júri-e-fusão-por-trecho)).

#### Tarefas novas e expansão do texto

O terminal liga por padrão os dois departamentos de extensão do
[ADR-138](decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60):

- **S70, tarefas dinâmicas.** Ao ler uma base nova, W71 (lacunas) e W72 (provas e cálculos) criam
  tarefas ligadas a um trecho literal, com objetivo, papel e condição de aceite. O papel indicado recebe
  a ordem no prompt. W73 fecha a tarefa quando o novo texto a cumpre.
- **S60, assuntos relacionados.** Depois de dois ciclos quietos seguidos o texto é considerado saturado.
  No ciclo seguinte, W61 propõe consultas, o LOOP pesquisa pelo OmniRoute, W62 escolhe os assuntos mais
  próximos e W63 os acrescenta com citação. W21 e W22 precisam aprovar a proposta, e os gates e o júri
  decidem como em qualquer ciclo.

| Opção do terminal | Opção de `prepare` | Efeito |
|---|---|---|
| `--no-dynamic-tasks` | sem `--dynamic-tasks` | desliga S70 |
| `--no-related-research` | sem `--related-research` | desliga S60 e a pesquisa |
| `--saturation-cycles <N>` | igual | ciclos quietos seguidos que declaram o texto saturado (padrão 2) |
| `--max-expansions <N>` | igual | ciclos de expansão antes de encerrar (padrão 2) |

Em `prepare`, as duas extensões ficam desligadas se nada for informado. Um ciclo é quieto quando não
promoveu, ou promoveu menos de 3% de mudança nas palavras, e não há tarefa aberta. O júri também precisa
concordar: se a maioria aponta erro matemático no texto, dá menos de 3 em completude das provas ou
prefere a candidata que foi recusada, o texto ainda não está completo e S60 espera. A run encerra com `document_saturated` quando satura de novo depois
da última expansão. Isso quer dizer que os modelos não incorporaram mais nada, não que o texto esteja
correto.

Nenhum papel acessa a internet: só o LOOP pesquisa, e só no ciclo de expansão. Saem consultas de até
160 caracteres, sem e-mail, URL, caminho ou trecho longo do manuscrito. Elas chegam a buscadores
externos pelo OmniRoute; use `--no-related-research` se o tema do texto for confidencial.

Os registros de cada ciclo ficam em `state/formal/<run>/cycles/c<ciclo>/` da tentativa:
`dynamic-tasks.json`, `dynamic-task-results.json`, `related-evidence.json`, `related-selection.json` e
`saturation.json`.

O runner usa `runtime/model-dispatch/` para aguardar uma vaga do modelo
antes da admissão. Cada modelo tem tantas vagas quanto o limite da tentativa.
Tentativas simultâneas no mesmo checkout compartilham essa espera para o mesmo modelo. O monitor registra
`inference_waiting_model` e `inference_context_blocked`; no bloqueio
durante a compilação, o evento inclui a estimativa e a janela declarada.
Se `OMNIROUTE_API_KEY` já estiver no ambiente ou declarada literalmente no
`.env` local, Enter conserva a chave. O preset em `runtime/loop-primer-preset.json`
lembra só os modelos e os limites. Use `Ctrl+U` para limpar um limite lembrado.

Esc volta à página anterior e conserva o que você já preencheu; na primeira página, sai
([ADR-131](decisions.md#adr-131--navegação-do-terminal-busca-volta-e-menu-ao-fim-da-run)).
`Ctrl+C` sai de qualquer página. Durante a execução, ele espera as respostas já enviadas e
encerra sem iniciar outras. Na escolha de modelo, digite partes do nome ou do
provedor em qualquer ordem (`opus high`). A lista tem barra de rolagem e aceita setas,
PgUp, PgDn, Home, End, a roda do mouse e clique. `Ctrl+U` limpa a busca.

A escolha de arquivos abre a janela do gerenciador de arquivos do desktop
([ADR-129](decisions.md#adr-129--escolha-de-arquivos-pela-janela-do-gerenciador-de-arquivos)).
Se você fechar a janela, Enter abre de novo e `D` permite digitar o caminho. Ao voltar
para essa página, Enter mantém o arquivo atual e `J` escolhe outro. Sem
sessão gráfica ou sem o pacote `zenity`, a tela pede o caminho digitado.

Selecione um arquivo `.tex` completo em UTF-8. Use PgUp e PgDn para percorrer
o plano e conferir o SHA-256 do original congelado. O M3 indexa o
manuscrito no idioma de entrada e fornece aos workers `context.tex` em
modo somente leitura. Os workers propõem operações sobre a base canônica
`latex-source/paper.tex`. O S20 revisa as mudanças técnicas e o júri cego
avalia as candidatas que passam pelos gates locais, incluindo compilação
LaTeX, PDF, referências, integridade e pendências matemáticas críticas.

O perfil de revisão do ADR-122 opera com o manuscrito original, sem
tradução automática ou certificação formal. A opção `--manual-lean`
seleciona um perfil AMKL explícito com os JSONs da configuração e da
política matemática. Os planos históricos com ALBERT ou tradução podem
ser inspecionados com `status` e com o monitor.

Deixe o total em branco para rodar sem teto por contagem. O terminal usa
`--context-only`, com contabilidade de uso e geração dimensionada pelo contexto.
O segundo limite conta ciclos
completos consecutivos sem promoção. Revise o envelope e digite `INICIAR`
para autorizar o despacho. A interface acompanha a finalização de cada ciclo.
Ao atingir um dos limites, o runner encerra antes de abrir outro ciclo.

Ao fim da run, ou se a preparação ou a execução falhar, a CLI mostra um menu:

| Opção | O que abre antes de `05 Autorizar execução` |
|---|---|
| Trocar os modelos | A página de modelos, com o catálogo relido. |
| Trocar os documentos | A janela de arquivos; depois os JSONs, nos perfis que os usam. |
| Reiniciar a run do zero | Nada: usa as mesmas escolhas e relê o arquivo. |
| Mudar os limites de ciclos | Os dois limites. |
| Trocar a chave do OmniRoute | A chave e os modelos. |
| Sair | Encerra a CLI. |

Se o OmniRoute recusou um modelo ou a chave, a opção que corrige o problema já vem
marcada. Toda opção prepara uma tentativa nova, que só começa com outro `INICIAR`. A
anterior fica preservada e nunca é retomada. Uma chamada já enviada pode ter sido
cobrada. Esc em uma página aberta pelo menu volta ao menu.

O catálogo é relido a cada abertura e após cada recusa
([ADR-128](decisions.md#adr-128--catálogo-vivo-do-omniroute-e-substituição-automática-antes-do-plano)).
Se um modelo escolhido antes não existir mais, a tela o substitui e mostra
`[trocado: era …]`. A troca prefere o mesmo provedor e nunca usa a família do
outro lado (produção ou avaliação). `[recusado]` indica que não houve substituto
aceitável. Confira os modelos listados antes de digitar `INICIAR`: cada provedor
escolhido recebe o conteúdo do manuscrito. Durante a execução não há troca. A
perda de um modelo encerra a tentativa e a correção exige outra. Se o OmniRoute
não responder, a tela avisa e usa a
[lista offline](examples/omniroute-terminal-models.json).

Para ver o catálogo em JSON, sem enviar inferência:

```bash
bin/run-omniroute-luna.sh list-models
```

Antes do júri, se um worker devolver a tarefa, o terminal mostra o motivo
e o que precisa de esclarecimento. Enter envia a resposta ao mesmo papel
dentro da rota autorizada. Esc encerra a contribuição desse worker no
ciclo. A resposta esclarece o material já admitido. Para substituir a
fonte, prepare outra tentativa. Use PgUp e PgDn para ler justificativas
longas.

Ao executar diretamente pelo runner, liste as devoluções pendentes com
`.venv/bin/python scripts/local_loopback_full_cycle.py input-returns --attempt-id ID`.
Envie o esclarecimento pela entrada padrão de
`.venv/bin/python scripts/local_loopback_full_cycle.py reply-input --attempt-id ID --return-id HASH`.
Use `--decline` para dispensar a contribuição. Os comandos de resposta
operam localmente. O runner já em execução recebe a resposta e decide o
próximo despacho.

W21 e W22 devolvem rejeições de operações técnicas e de escopo ao worker
autor para esclarecimento. A réplica e a reavaliação ficam vinculadas à
proposta original. O júri recebe somente a candidata que passar pelos
gates canônicos.

### Manutenção após uma interrupção

A confirmação `INICIAR` no terminal cobre um diagnóstico com
`chatgpt/gpt-6.1-terra` (ou o substituto mostrado na confirmação) se ocorrer uma parada inesperada em uma etapa
local, no júri ou depois dele. O agente recebe os marcos operacionais
estruturados dos últimos cinco minutos. Ele pode devolver ou descartar
uma contribuição quando os recibos e o artefato ligam a falha a um
worker. Quando a autoria da falha não pode ser comprovada, o resultado
fica inconclusivo. A atribuição automática implementada verifica a
operação exata que deixou o TeX principal incompleto ou o removeu.
Use `--no-maintenance` para desabilitar a consulta.
O relatório fica em `state/maintenance/result.json` da tentativa.

Quando houver devolução, escolha `Refazer a tarefa` no menu final para preparar uma
nova tentativa. A nova autorização vem na tela seguinte. O worker
recebe a tarefa vinculada à fonte e à base originais, com a falha concreta
a corrigir. A nova proposta passa pelos departamentos e pela validação
que recusou a anterior. Também é possível usar `--maintenance-from ID`
com os mesmos arquivos de entrada. O diagnóstico não reabre a execução
anterior. Uma parada normal por limite de ciclos não aciona o agente.
O monitor acompanha paradas registradas pelo runner. Uma morte abrupta
do processo sem registro não produz diagnóstico automático.

O progresso também pode ser consultado pelo comando
`.venv/bin/python scripts/local_loopback_full_cycle.py cycle-status --attempt-id ID`.
O status mostra separadamente os ciclos concluídos e rejeitados. Em uma
tentativa de revisão de manuscrito no modo `--context-only`, uma falha
recuperável da candidata fecha o ciclo como `CYCLE_REJECTED`. A tentativa
preserva o relatório, usa o mesmo champion no próximo ciclo e informa
aos workers os gates que falharam. O limite de ciclos inclui as
rejeições. STOP, reservas abertas ou incertas e falhas de integridade
continuam bloqueando novos despachos.

O diagnóstico de `GLOBAL_PLATEAU` exige 50 ciclos avaliados consecutivos
com ganho abaixo do limiar. Antes disso, indícios de platô global ficam
em `OBSERVING` e a política avalia a candidata pelas regras usuais.

### Monitorar uma tentativa

Em outro terminal, use o ID devolvido pelo `prepare`.

```bash
.venv/bin/python scripts/watch_loop_cycles.py --attempt-id "$ATTEMPT_ID" --follow
```

Sem `--follow`, o comando gera uma fotografia da tentativa já existente.
O relatório fica em `runtime/monitoramento/<attempt-id>/snapshot.json`.
Ele indexa os arquivos da tentativa e todas as fontes de log encontradas,
inclusive as rotações. Por ciclo, mostra transições, ativações, chamadas
e rejeições de schema, pacotes departamentais e gates. Para uma resposta
rejeitada com cópia privada, o relatório traz o locator, o hash e se
houve truncamento. O conteúdo bruto permanece no arquivo de origem.
Quando só a forma da resposta foi ajustada (ADR-134), o log traz o evento
`inference_normalized_output`, e o original fica em
`state/inference/<run>/normalized/`.
O monitor acompanha o lock e o desfecho da execução, sem iniciar o
runner nem escrever na árvore da tentativa.

### Preparação por argumentos

Para uma nova tentativa, preencha o [JSON de modelos Luna](examples/luna-models.json)
com um ID `chatgpt/<modelo>` para cada um dos 19 papéis de base. Os seis papéis de
extensão (W61 a W63 e W71 a W73) são opcionais e, sem eles, usam os modelos de W31 a W33. Use um host Linux
com OmniRoute em `127.0.0.1:20128`, pdfLaTeX, Poppler e os comandos
`unshare`, `ip` e `setpriv`. Forneça `OMNIROUTE_API_KEY` no ambiente
do processo pelo seu meio local de credenciais. Execute a partir da raiz
do checkout. Defina `SOURCE_DIR` como o diretório de entrada com `paper.tex`.

```bash
luna() {
    .venv/bin/python scripts/amkl_gateway_isolation.py -- \
        .venv/bin/python scripts/local_loopback_full_cycle.py "$@"
}

LUNA_MODELS=docs/examples/luna-models.json
.venv/bin/python scripts/local_loopback_full_cycle.py validate-luna-models \
    --luna-models "$LUNA_MODELS" --amkl-cycles 1
luna prepare --luna-models "$LUNA_MODELS" \
    --source-dir "$SOURCE_DIR" --context-only --cycle-limit 1
```

Copie o `attempt_id` devolvido por `prepare` para `ATTEMPT_ID`.
`validate-luna-models` verifica o JSON, a independência e o orçamento de
geração offline. `prepare` congela as rotas no plano. Para declarar toda a
política em YAML, passe o [perfil Luna v6](examples/amkl-inference-omniroute-luna-direct.yaml)
a `--inference-config` em vez de `--luna-models`.
`preflight` verifica a admissão e pode consultar o catálogo do gateway.
Passe `--context-only` em novas preparações manuais quando quiser usar
o mesmo perfil do terminal. Ele dispensa cotas de execução e deixa respostas
recusadas com consumo conciliado fora do ciclo atual.
Se a rota declarada deve chamar diretamente os modelos configurados,
inclua `--skip-luna-catalog` no `prepare`. O plano congela essa escolha.
Para selecionar um perfil formal AMKL, forneça `--amkl-config` e
`--math-policy` com os JSONs da tentativa. A política atestada deve
referenciar o mesmo ambiente Lean da configuração AMKL. Consulte o
[contrato de entrada](templates-entrada.md#entradas-fornecidas-pelo-operador).

Para o perfil de apêndice certificado em um ciclo, habilite
`certified_appendix` na política matemática, selecione `partial` ou
`complete` em AMKL e configure um alvo para cada um de W31, W32 e W33, na
mesma claim. Registre a claim e sua âncora nos dois JSON. Use
`--formal-cooperation --formal-revisions 3` no `prepare` para o regime
de três propostas substitutas. Esse perfil exige um `paper.tex` autônomo
e a âncora descrita no
[ADR-089](decisions.md#adr-089--apêndice-reproduzível-a-partir-de-provas-certificadas).

```bash
luna preflight --attempt-id "$ATTEMPT_ID"
# Execute run quando autorizar o início da inferência real.
luna run --attempt-id "$ATTEMPT_ID"
luna status --attempt-id "$ATTEMPT_ID"
```

O início direto registra o hash do plano e aplica o prazo técnico. Consulte
`status` para distinguir uma conclusão de um bloqueio e obter
`canonical_run_id`. Com o ciclo concluído e a tentativa quiescente, use
esse valor como `RUN_ID` para auditar a entrega.

```bash
.venv/bin/python scripts/m13_system_check.py \
    --verify-root "runtime/local-full-cycle/$ATTEMPT_ID" --run-id "$RUN_ID"
```

Para uma parada solicitada, siga o [procedimento de STOP](#estados-pausa-e-stop).
Preserve o plano e os recibos da tentativa interrompida. O
[guia Luna](amkl-omniroute-luna-local.md) explica a admissão, os recibos e as
condições de reconciliação.

### Consultar e auditar tentativas arquivadas

Tentativas encerradas ficam em `arquivo-historico/local/execucoes/local-full-cycle/`
([ADR-130](decisions.md#adr-130--tentativas-encerradas-no-acervo-histórico)), e o
[índice](../arquivo-historico/INDICE.md) lista cada uma com seu desfecho. Para ler
relatórios, logs e versões, abra os arquivos ali mesmo.

`status`, `--watch` e a auditoria M13 procuram a tentativa em `runtime/`, e os recibos
gravam esse caminho. Apresente o acervo no caminho antigo só durante o comando:

```bash
mkdir -p runtime/local-full-cycle
unshare -rm sh -c 'mount --bind arquivo-historico/local/execucoes/local-full-cycle runtime/local-full-cycle &&
  exec .venv/bin/python scripts/m13_system_check.py --verify-root "runtime/local-full-cycle/$1" --run-id "$2"' \
  sh "$ATTEMPT_ID" "$RUN_ID"
```

A montagem existe só dentro do comando e nada muda de lugar. Use isso apenas para
leitura: não inicie nem retome uma run sobre o acervo. Uma tentativa arquivada também
não serve de origem para `--maintenance-from` sem voltar a `runtime/local-full-cycle/`.

Para arquivar uma tentativa nova, confirme que ela terminou, mova a pasta inteira para o
acervo e acrescente a linha dela no índice.

## Outras seleções de inferência AMKL

Os [templates de inferência](templates-entrada.md#yaml-de-inferência-amkl)
cobrem rotas locais, remotas e híbridas. Ajuste IDs de modelo, digests,
endpoints e preços à instalação e à autorização aplicáveis. Use
`.venv/bin/python scripts/local_loopback_full_cycle.py` com os mesmos
subcomandos e entradas de preparação acima. Em uma célula experimental,
forneça `--attempt-id` com o ID gerado pelo planejador e os caminhos para
os JSON e o diretório de fontes da célula.

Nos perfis que exigem autorização vinculada ao plano, passe a `run`
`--human-authorized --plan-sha256 "$PLAN_SHA256" --deadline-utc "$DEADLINE_UTC"`,
com o hash devolvido por `prepare` e um prazo futuro em UTC. O
[guia experimental](relatorio-prontidao-experimental-amkl.md) descreve
registro, preparação de células e limites do ensaio.

Para investigar uma interrupção, use primeiro `status`. O subcomando
`reconcile --attempt-id "$ATTEMPT_ID"` pode fechar lançamentos quando existe
prova durável de consumo. A reconciliação não despacha chamadas nem retoma
o ciclo. Preserve a reserva e a tentativa quando o consumo permanece incerto.

## Comandos locais

A ponte uniforme retorna JSON em stdout e um erro JSON limitado em stderr. O
modo `run` é dry-run por padrão. Um ID pode ser passado por argumento ou por um
objeto JSON em `--input`; campos desconhecidos são recusados.

```sh
.venv/bin/python scripts/article_loop_command.py bootstrap --root . --pdf input/inbox/artigo.pdf
.venv/bin/python scripts/article_loop_command.py status --root . [--run-id RUN_ID]
.venv/bin/python scripts/article_loop_command.py checkpoint --root . [--run-id RUN_ID]
.venv/bin/python scripts/article_loop_command.py pause --root . [--run-id RUN_ID]
.venv/bin/python scripts/article_loop_command.py resume --root . [--run-id RUN_ID]
.venv/bin/python scripts/article_loop_command.py stop --root . [--run-id RUN_ID]
.venv/bin/python scripts/article_loop_command.py run --root . [--run-id RUN_ID] [--cycle-id N] [--dry-run]
.venv/bin/python scripts/article_loop_command.py finalize --root . [--run-id RUN_ID] [--cycle-id N]
```

`bootstrap` pode publicar os artefatos M3 e, por isso, só deve receber um PDF
regular que o operador pretende ingerir. `finalize` chama o finalizador M10 e
nunca contorna Decision, gates, diagnóstico ou hashes. Os comandos de pausa,
retomada, parada e checkpoint delegam à API durável existente; não se deve
editar JSONL, snapshots, manifests ou pointers manualmente.

## Templates Prime Agent

Os comandos `/article-bootstrap`, `/article-preflight`, `/article-run`,
`/article-status`, `/article-checkpoint`, `/article-pause`,
`/article-resume`, `/article-stop` e `/article-finalize` são descobertos
diretamente em `.prime/agent/prompts/`. Cada um chama uma única API existente,
valida seus argumentos e termina o turno quando a API registra admissão ou
espera. Não há polling textual, `gather()` ou criação implícita de filhos.

## Launcher e dry-run

```sh
bash bin/start-prime.sh
bash bin/start-prime.sh --dry-run --template article-status
```

O launcher padrão executa somente `check`, o preflight local e uma confirmação
JSON com `prime_started: false` e `model_called: false`. Ele não inicia um
processo Prime, não altera o estado e não acessa a rede.

Uma execução autorizada futura teria de ser explícita:

```sh
bash bin/start-prime.sh --live --template article-run
```

Antes de encaminhar apenas `--skill article-loop` e
`--prompt-template article-run` ao binário, o launcher exige configuração live
versionada, limites técnicos positivos, ausência
de `control/STOP`, preflight M3 aprovado e `prime-agent` no `PATH`. Atualmente
o orçamento/configuração fail-closed impede essa passagem; nenhum comando
compensa isso com `sudo`, instalação, `--autonomous`, `/refine`, segredo ou
opção global.

Dentro da sessão autorizada, o adaptador real deve ser construído com as
superfícies documentadas de `rlm` e `agent_message`, após consultar e aplicar
`/rlm-max-depth 2` sem `--global`. O retorno de `rlm()` é somente um handle;
resultados detalhados devem ser receipts em arquivos canônicos.

## Comandos de continuidade do Prime Agent

Estas superfícies pertencem à sessão Prime e não substituem o estado durável
do article-loop:

- `/goal` mantém um objetivo explícito da sessão; não autoriza modelo, muda
  `run_id`/`cycle_id` nem prova uma transição científica.
- `/autonomous` é uma política de continuidade supervisionada, com gates e
  limites; não é usado por M11 e não pode ligar execução live ou ignorar STOP.
- `/refine` atua sobre estado suplementar depois de um turno e pode exigir
  modelo; não reescreve prompts imutáveis, não cria autorização e não substitui
  proposta, receipt ou evento canônico.
- `/compact` resume contexto de conversa; a compactação deve preservar, no
  projeto, run/cycle/state, hashes, filhos, issues, orçamento e próxima
  transição. Ela não reconstrói evidência nem altera o event log.

M11 não executa nenhum dos quatro comandos. Uma operação futura deve registrá-
los como ferramentas de sessão, mantendo os mesmos limites e autorizações do
run.

## Estados, pausa e STOP

O caminho inicial esperado é `NEW -> INGESTED -> SOURCE_READY`. Um ciclo
planejado passa por `CYCLE_PLANNED -> DEPARTMENTS_RUNNING`; as etapas M7--M10
continuam responsáveis pelas transições posteriores. `status` é a fonte de
consulta operacional, não uma prova científica.

Para impedir novas mutações, crie o sentinel somente com intenção explícita do
operador:

```sh
touch control/STOP
.venv/bin/python scripts/article_loop_command.py status --root .
```

Não remova o sentinel durante trabalho ativo. Após a confirmação de parada e
uma decisão operacional documentada, remova-o manualmente e revalide o estado;
o comando `stop` mantém a transição durável e não promete reembolso de trabalho
incerto. `pause` preserva o estado e reservas existentes para retomada.

## Backup e recuperação

Antes de uma operação autorizada, copie para um destino separado os diretórios
de estado e evidência que pretende preservar, sem sobrescrever a origem. Nunca
edite o PDF original. Em crash, reexecute primeiro `check.sh`, consulte
`status`, e deixe as APIs de `DurableStore`/`Orchestrator` reconciliar receipts,
snapshots e locks. Não apague temporários, não reescreva eventos e não use
`git reset`, `git clean` ou `force-push` como recuperação.

## Troubleshooting

- `root must be ...`: execute o comando na raiz correta e não passe um link
  simbólico como raiz.
- `control/STOP blocks new operations`: preserve o sentinel e investigue o
  estado antes de qualquer retomada.
- `live execution is not explicitly enabled and authorized`: comportamento
  esperado com `config/budgets.yaml` fail-closed; M11/M12 não habilitam
  execução.
- `prime-agent is not available in PATH`: a instalação externa não foi
  confirmada; não instale nem substitua o binário dentro deste projeto.
- `live execution requires an explicit PrimeRLMAdapter`: a chamada foi feita
  fora de uma sessão Prime com o adaptador injetado; use dry-run ou uma sessão
  futura explicitamente autorizada.

## M12: orçamento e observabilidade

`BudgetLedger` registra uma execução por `run_id` em
`state/budgets/<run_id>.jsonl`. Cada reserva é feita sob lock antes da fronteira
consumidora e inclui ciclo, departamento, papel, chamada, tentativa, provider e
modelo identificadores. O ledger usa tokens inteiros não negativos; reservas
abertas continuam comprometidas até reconciliação, receipt/handle ou prova de
não admissão. Um resultado desconhecido fica `UNCERTAIN`, e uma reconciliação
acima da estimativa bloqueia novas reservas.

O status JSON pode ser consultado junto ao estado existente com um `run_id`:

```sh
.venv/bin/python scripts/article_loop_command.py status --root . --run-id RUN_ID --cycle-id N
```

Ele expõe `usage_by_limit` e `balance` para total, ciclo, departamento, papel,
modelo, chamadas, concorrência, retries, wall time, ciclos e julgamentos,
além de reservas, alertas, última melhoria, diagnóstico, próxima ação e
`assurance`. `human_status()` fornece a versão curta para operadores.

Os perfis `calibration` e `overnight` são tetos de planejamento e permanecem
desabilitados no arquivo versionado. O perfil só pode ser escolhido
explicitamente em uma configuração futura; isso não autoriza modelo, Prime
Agent, rede ou custo. A execução live também exige autorização registrada no
ledger, vinculada ao run, perfil, hash da configuração, provider/modelo e teto.

Os eventos do ledger e os logs em `logs/<run_id>.jsonl` são hash-bound,
sincronizados com `fsync`, e os logs rotacionam por tamanho sem apagar os
arquivos anteriores. A superfície de log usa allowlist: credenciais, cookies,
auth, prompts completos, artigo integral e mensagens privadas não são
persistidos. Alertas de 50%, 80%, 95% e 100% são idempotentes por limite/run,
assim como deadline, falta de progresso e reserva órfã.

Após crash, execute `check.sh`, consulte o status, preserve reservas
`UNCERTAIN` e reconcilie por receipt/handle. Não devolva saldo manualmente nem
edite o JSONL. `control/STOP` impede novas reservas; `pause()` conserva ledger
e reservas, e `stop()` não promete reembolso de trabalho incerto. Nenhum
supervisor prolongado usa loop textual infinito.

## M12.5: habilitar, verificar e desabilitar inferência

O arquivo versionado é intencionalmente inerte: `inference.enabled` e os três
campos `allow_*` são `false`, `targets` e `role_routes` são vazios. Para uma
execução futura autorizada, declare cada target com ID único, provider, model,
backend, flags `local`/`paid`, tier, capabilities, limites, grupo de
independência, endpoint, nome da variável de ambiente, timeout e fallback;
depois declare para cada papel a lista ordenada de targets e capacidades
obrigatórias. Nunca grave o valor de uma credencial no YAML: somente seu nome
em `api_key_env`.

Antes de habilitar qualquer chamada:

```sh
.venv/bin/python scripts/article_loop_command.py check --root .
.venv/bin/python scripts/article_loop_command.py preflight --root .
.venv/bin/python scripts/article_loop_command.py status --root . --run-id RUN_ID
```

`check` valida schema, duplicatas, referências, ciclos, capacidades, endpoint,
permissões e o hash da política. `preflight` continua offline por padrão; um
backend efetivo só fica pronto quando estiver registrado no runtime. O status
expõe target escolhido, provider/model, tokens, reservas abertas, receipts,
rota/escalation mais recente, `UNCERTAIN` e nível de assurance.

Em novas tentativas, invoque `run --attempt-id '<attempt-uuid>'`. O runner
registra o início e vincula o plano à configuração e ao hash da rota.
O ledger reserva tokens, tempo e chamadas. Custos conhecidos ficam na
contabilidade e custos desconhecidos são registrados como tais.
[ADR-079](decisions.md#adr-079--início-direto-e-remoção-dos-tetos-financeiros)

O fluxo operacional é sempre `route -> reserve -> admit -> backend -> durable
output -> receipt -> reconcile -> M6 receipt`. Em crash após o receipt, repita
a mesma requisição: o runtime
reconcilia o receipt write-once sem nova chamada. Em timeout ou falha depois da
admissão sem receipt, preserve `UNCERTAIN`, investigue o backend e só então
registre escalation explícita com reason code permitido. Não faça retry
automático. Saída inválida é registrada com hash e `schema_invalid`, mas nunca
entra no pipeline científico.

Para desabilitar, pare novas admissões, resolva receipts/reservas abertas e
então restaure `inference.enabled: false`, todos os `allow_*: false`, e nenhum
target ativo. Não apague `state/inference/` nem edite o ledger. O backend local
aceita apenas `localhost`, `127.0.0.1` ou `::1`, sem proxy/redirect; iniciar um
servidor ou instalar runtime local é uma operação externa separada e não faz
parte destes comandos.

## AFTER M12.5.1 — HUMAN CONFIGURATION

A Phase A terminou no estado deliberadamente inerte. `bin/check.sh` deve
reportar `implementation_ready: true`, `configuration_ready: false` e
`live_ready: false`, com `execution.enabled: false`, nenhum departamento,
target ou rota e `privacy.remote_content_mode: deny_remote`. Não altere esses
campos durante uma validação de código.

Uma fase humana posterior precisa fornecer e revisar, em configuração
versionada, todos estes itens antes de qualquer smoke:

1. mapa completo S10–S50 para `prime` ou `routed`, sem mistura por trabalhador
   em departamento Prime;
2. target local explícito, incluindo runtime já instalado, endpoint loopback e
   model ID confirmado pelo usuário;
3. se autorizado, target remoto com provider, model, endpoint HTTPS explícito
   e apenas o nome da variável de ambiente da credencial;
4. preços inteiros em microunits por milhão de tokens para todo target pago;
5. rotas ordenadas por papel e capacidades obrigatórias;
6. modo de privacidade do run: `deny_remote`, `scoped_remote` ou
   `full_remote`;
7. perfil M12 habilitado, com limites técnicos e configuração vinculada ao
   `routing_policy_hash`;
8. backend registrado no runtime e preflight local aprovado.

Nunca coloque o valor da chave no YAML, linha de comando, log, handoff ou
arquivo de exemplo. `api_key_env` contém somente o nome da variável. Não use
proxy, redirect, autodiscovery ou fallback de endpoint. A configuração precisa
ser revisada antes de habilitar `execution`, `inference`, `allow_remote` ou
`allow_paid`.

Inicie o smoke com `--execute` em uma nova tentativa. O smoke oficial M6
admite uma tarefa local com `deny_remote`. Confirme output durável, recibo
de inferência, reconciliação e entrega M6. Preserve a tentativa diante de
`UNCERTAIN` ou divergência de integridade.

Para inspecionar o estado sem tocar em credenciais ou iniciar backends:

```sh
.venv/bin/python scripts/article_loop_command.py check --root .
.venv/bin/python scripts/article_loop_command.py preflight --root .
```

O exemplo estrutural fica em `docs/examples/m1251-human-configuration.yaml` e
não é configuração ativa.

## Aceitação e auditoria M13

Execute `.venv/bin/python scripts/m13_system_check.py` para a suíte offline completa de
aceitação M13. `--keep-workspace CAMINHO_NOVO` conserva evidência sintética fora
do Git. Para auditar somente a evidência existente, use `--verify-root CAMINHO
--run-id ID` (opcionalmente `--cycle-id N`), em workspace quiescente e no caminho
original. Nenhum desses comandos habilita configuração live no repositório.

Consulte `docs/m13-system-acceptance.md` para a matriz A–T, estrutura da entrega,
limites do verificador e distinção entre artefato promovido e PDF final terminal.
