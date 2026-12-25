# LOOP-PRIMER — execução de limites_matematica

Em 12 de dezembro de 2026, na branch `liberdade-de-modelos`, as duas tentativas para o artigo *A definição de limite na matemática* terminaram no ciclo 0. A primeira parou na admissão da entrada de W31. A segunda chegou à síntese e parou porque S10 recebeu uma proposta de efeito técnico sem a aprovação de S20. O bloqueio ocorreu antes da criação da candidata, do ALBERT e do júri.

## Entradas e configuração

O terminal recebeu `limites_matematica.pdf` e `limites_matematica.tex` avulsos. As duas tentativas congelaram o mesmo PDF e empacotaram uma cópia byte a byte do `.tex` como `paper.tex` no ZIP interno. A ingestão publicou esse membro em `versions/champion/v0000/latex-source/paper.tex`.

| Entrada | SHA-256 |
| --- | --- |
| `limites_matematica.pdf` | `c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94` |
| `limites_matematica.tex` | `21631f2339e2157624f7a7df573cb7e4a605fb3950618ed48729e2bd906cba5b` |

As duas tentativas configuraram o ALBERT, um ciclo, teto de 22 chamadas, concorrência 1 e zero retries. A produção foi roteada para `chatgpt/gpt-6-luna`. O júri e a meta-revisão estavam roteados para `chatgpt/gpt-5.6-luna`.

## Resultado por tentativa

| Tentativa | Desfecho registrado em São Paulo | Limite de entrada | Chamadas conciliadas | Ciclos completos |
| --- | --- | ---: | ---: | ---: |
| Interativa, [`4ae4eff4`][primeiro-resultado] | 07:13:32 · `InferenceRoutingError` em W31 | 32.768 | 0 | 0 |
| Launcher, [`e54ef647`][segundo-resultado] | 07:18:41 · `SynthesisError` em S10 | 49.152 | 4 | 0 |

Na primeira tentativa, a reconstrução local da entrada de W31 apontou cerca de 42,4 mil bytes. O runner usa os bytes do prompt e do schema de transporte para estimar a entrada de forma conservadora. O limite foi atingido antes de qualquer reserva ou chamada. A segunda tentativa usou pelo launcher a janela de 49.152, com os mesmos arquivos, modelos e teto de chamadas. [Primeiro plano][primeiro-plano] · [Segundo plano][segundo-plano]

## Bloqueio da síntese

A visão de W11 incluía o texto extraído do PDF e deixava de fora o conteúdo de `paper.tex`. A proposta recebida solicitava substituir `latex-source/paper.tex` por inteiro e marcava `risk.level=high` e `technical_effect_possible=true`. O runner exige aprovação de S20 vinculada à proposta quando uma operação declara possível efeito técnico. [Proposta de W11][proposta-w11] · [Visão de W11][visao-w11]

O pacote de S20 foi consolidado antes da resposta de W11 e registrou uma lista vazia em `dependency_reviews`. S10 registrou `blocked` porque a proposta técnica ficou sem a aprovação exigida. A síntese recusou o pacote com `blocked department cannot synthesize` e o estado final permaneceu `DEPARTMENTS_RUNNING`. O champion base `v0000` foi preservado. [Pacote de S20][pacote-s20] · [Pacote de S10][pacote-s10]

## Consumo observado no OmniRoute

| Papel | Tokens de entrada | Tokens de saída | Total |
| --- | ---: | ---: | ---: |
| W31 | 12.809 | 748 | 13.557 |
| W11 | 11.457 | 285 | 11.742 |
| W41 | 11.427 | 883 | 12.310 |
| W51 | 11.449 | 647 | 12.096 |
| **Total reportado** | **47.142** | **2.563** | **49.705** |

As quatro chamadas foram conciliadas no ledger. O custo monetário ficou indeterminado em todos os recibos. W21 e W22 receberam resultados locais de revisão nesta tentativa. [Ledger da segunda tentativa][ledger] · [Recibos de inferência][inferencias]

Os planos vinculam a mesma implementação por SHA-256 `857ad2dd29c2e20530bb12b9e707cce34e1226c4c588e2b388b305c474bbc8ec`. Os links em `runtime/` apontam para evidências que permanecem no checkout operacional. [Histórico da execução](../../../docs/AI_HISTORY.md#2026-12-12t101942z--execução-de-um-ciclo-de-limites_matematica-pelo-terminal-com-omniroute-e-albert)

[primeiro-resultado]: ../../local/execucoes/local-full-cycle/attempt-4ae4eff4-56e3-45e2-bd1b-7199b64342ff/outcome.json
[primeiro-plano]: ../../local/execucoes/local-full-cycle/attempt-4ae4eff4-56e3-45e2-bd1b-7199b64342ff/run-plan.json
[segundo-resultado]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/outcome.json
[segundo-plano]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/run-plan.json
[proposta-w11]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/state/orchestration/ingest-c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94/receipts/c89a169bbebf11d2a9fb637374645023179296463e0542127610aacbf80b853a/artifact.json
[visao-w11]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/workspaces/ingest-c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94/cycle-0000/W11/view.json
[pacote-s20]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/state/orchestration/ingest-c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94/receipts/7320deb5f34d92804811a30859b7bf062f39da0f55a9c9efe546b09f7957f748/artifact.json
[pacote-s10]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/state/orchestration/ingest-c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94/receipts/4d80ec0e753598ef5d1226e1cd0a04aad98f19819ac19cf0163c7fb21ec44dcc/artifact.json
[ledger]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/state/budgets/ingest-c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94.jsonl
[inferencias]: ../../local/execucoes/local-full-cycle/attempt-e54ef647-27ac-43ce-bc7f-87da61a1f474/state/inference/ingest-c957c7184008d29eaeb9b83720bfe7fd070775c678c160b8f70db3482e6f8c94/receipts/
