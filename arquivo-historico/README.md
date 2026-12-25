# Acervo histórico do LOOP-PRIMER

Este é o ponto de consulta para logs antigos, ensaios de teste, diagnósticos
e versões que tiveram um desfecho registrado. Comece pelo [índice](INDICE.md)
para localizar um lote pelo caminho que ele tinha antes da reorganização ou
para procurar uma tentativa pelo ID e pelo desfecho.

A instalação, a preparação e a execução de novas runs estão no
[runbook](../docs/runbook.md), apoiado pelos
[templates de entrada](../docs/templates-entrada.md).

A reorganização transferiu 35 lotes locais e quatro grupos de evidências
publicadas, com 3.482 arquivos ao todo. A etapa seguinte transferiu 29
documentos de planejamento, trabalho e diagnóstico. O índice lista 101
tentativas do runner e dos replays P2520, arquivadas pelo ADR-130.

| Pasta | Conteúdo |
| --- | --- |
| [`orientacao/`](orientacao) | Planejamento dos marcos, contexto de manutenção e inventário do checkpoint. |
| [`handoffs/`](handoffs) | Registros de passagem entre marcos e de configuração humana durante o desenvolvimento. |
| [`relatorios/`](relatorios) | Auditorias datadas, diagnósticos, validações e planos de execuções anteriores. |
| [`evidencias-versionadas/`](evidencias-versionadas) | Exportações publicadas do MVP Qwen, diagnósticos locais e auditoria terminal do piloto P02. |
| [`local/gateway-omniroute/`](local/gateway-omniroute) | Diagnósticos de transporte, pré-voos, logs e manifestos do gateway. |
| [`local/diagnosticos-amkl/`](local/diagnosticos-amkl) | Ensaios AMKL, preparação e execução P02, benchmarks e validações dos avaliadores locais. |
| [`local/divisibilidade/`](local/divisibilidade) | Preparações de manuscrito, registros de compilação e pacote histórico da primeira promoção, com PDF, HTML e ZIP. |
| [`local/ensaios-do-juri/`](local/ensaios-do-juri) | Sondagens históricas de ordem cega e suas saídas. |
| [`local/validacao-offline/`](local/validacao-offline) | Evidência sintética gerada para testar a reorganização. |
| [`local/execucoes/`](local/execucoes) | Tentativas do runner, replays, ingestões M3, smokes M6, ensaios e snapshots de monitoramento. |
| [`local/arrumar-workers/`](local/arrumar-workers/README.md) | Logs de acompanhamento, snapshots e inventário das execuções da branch. |

## Como consultar

1. Use o [relatório das três promoções](relatorios/execucoes/relatorio-tres-promocoes.md)
   para localizar as versões publicadas e suas auditorias.
2. Para uma tentativa antiga, abra a raiz apontada pelo índice. Consulte
   `outcome.json` para o desfecho, `logs/` para eventos operacionais,
   `state/inference/` para recibos e `versions/` para as disposições.
3. Para um lote portátil, leia o relatório e o manifesto da própria pasta.
   Preserve os caminhos internos ao copiar ou extrair o material.

A pasta `local/` contém material exclusivo desta máquina e está ignorada
pelo Git. Os documentos públicos de `evidencias-versionadas/` acompanham o
repositório. O [MVP Qwen](evidencias-versionadas/local-qwen-mvp/README.md)
inclui um exemplo auditado de `REJECT` e um pacote público com quatro
tentativas.

## Execuções arquivadas

Em 25 de dezembro de 2026, as 86 tentativas do runner, os replays P2520, as
ingestões M3, os smokes M6 e três checkouts diagnósticos saíram de `runtime/` para
`local/`, com os mesmos nomes. Uma run nova continua gravando em `runtime/`.
A auditoria exige apresentar a tentativa no caminho antigo, sem movê-la de volta:
veja o [runbook](../docs/runbook.md#consultar-e-auditar-tentativas-arquivadas).

Código, configuração, schemas, entradas, corpus, fixtures e diretórios
operacionais seguem em seus caminhos. Uma referência que apareça em um
histórico gerado ou em uma cópia datada pode usar o caminho anterior. O
mapa de procedência ajuda a localizar o lote correspondente.

[Tentativas no acervo, ADR-130](../docs/decisions.md#adr-130--tentativas-encerradas-no-acervo-histórico) ·
[Política de reorganização, ADR-097](../docs/decisions.md#adr-097--acervo-histórico-local) ·
[Operação independente do acervo, ADR-098](../docs/decisions.md#adr-098--operação-independente-do-acervo)

## Verificação offline após a transferência

A suíte M13 passou com 28 testes, zero falhas, erros ou skips. O ciclo
sintético preservado percorreu ingestão, propostas, síntese, gates, júri,
decisão e publicação. Terminou em `PROMOTE` e `CYCLE_COMPLETE`. A
auditoria independente reproduziu a entrega integralmente. O teste
complementar AMKL também passou com Lean 4.28.0 e inferência simulada.

Os testes rodaram em um namespace de rede isolado. A auditoria somente
leitura do champion real de congruências continuou aprovada na raiz
original.

[Saída da aceitação M13](local/validacao-offline/2026-12-11-m13/aceitacao-m13.json) ·
[Log dos testes](local/validacao-offline/2026-12-11-m13/testes-m13.log) ·
[Auditoria independente](local/validacao-offline/2026-12-11-m13/auditoria-independente-m13.json)

## Verificação de operação sem o acervo

Em 12 de dezembro de 2026, uma cópia temporária do checkout sem
`arquivo-historico/`, sem o estado das runs anteriores e sem credenciais
passou no check e no preflight. Em um namespace com apenas loopback, a
suíte M13 passou com 28 testes. O ciclo preservado terminou em `PROMOTE` e
`CYCLE_COMPLETE`, e a auditoria independente reproduziu a entrega. A
auditoria somente leitura do champion real de congruências também passou
na raiz canônica.

A bateria complementar passou com 43 testes, incluindo o runner de ciclo
completo, M11, M14 e a integração AMKL com inferência simulada e Lean
4.28.0. Na primeira execução dessa bateria, o sandbox do Lean recusou
capacidades herdadas do namespace. A repetição descartou essas capacidades
depois de subir a interface loopback e completou a bateria.

[Aceitação M13](local/validacao-offline/2026-12-12-sem-acervo/aceitacao-m13.json) ·
[Auditoria independente](local/validacao-offline/2026-12-12-sem-acervo/auditoria-independente-m13.json) ·
[Bateria complementar](local/validacao-offline/2026-12-12-sem-acervo/testes-integracao-com-sandbox.log) ·
[Auditoria do champion de congruências](local/validacao-offline/2026-12-12-sem-acervo/auditoria-champion-congruencias.json)

## Aceitação após o merge local

Em 12 de dezembro de 2026, o checkout integrado na `main` local
(`e38af36`) passou no check e no preflight. A suíte M13 completou os 28
testes. Um ciclo novo, da ingestão à publicação, concedeu `PROMOTE` ao
champion sintético `v0001` e terminou em `CYCLE_COMPLETE`. A auditoria em
processo separado reproduziu a entrega integralmente.

O teste rodou pela CLI em um namespace sem acesso externo, com inferência
simulada e sem iniciar o Centro de Controle. Também passaram dois testes de
integração, um do runner de ciclo completo e outro da AMKL com Lean 4.28.0.
Os requisitos para uma run real estão no
[runbook](../docs/runbook.md#ciclo-completo-com-omniroute-luna).

[Aceitação M13](local/validacao-offline/2026-12-12-pos-merge/aceitacao-m13.json) ·
[Auditoria independente](local/validacao-offline/2026-12-12-pos-merge/auditoria-independente-m13.json) ·
[Integração offline](local/validacao-offline/2026-12-12-pos-merge/testes-runner-lean.log)
