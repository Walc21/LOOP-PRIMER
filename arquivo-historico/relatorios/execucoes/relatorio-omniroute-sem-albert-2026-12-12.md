# Execução com OmniRoute e Lean local

Em 12 de dezembro de 2026, a branch `sanitização-afrouxamento` completou um ciclo com a API real do OmniRoute para o artigo *Divisores comuns e a troca de uma parcela*. A auditoria M13 aprovou a entrega em `CYCLE_COMPLETE` às 16h53min48s, horário de São Paulo. A decisão `PROMOTE` publicou a candidata `c-9caab9f5a55052a9250918cb888e3e59` como champion `v0001`. A medição do ciclo registrou 291,38 s. [Resultado auditado][resultado] · [Champion publicado][champion]

## Entradas e plano

A tentativa `attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40` reutilizou o PDF e a fonte LaTeX do teste anterior de divisibilidade. O PDF original permaneceu intacto, conforme a auditoria. A verificação matemática usou o AMKL com Lean 4.28.0 local e admitiu três provas. O plano foi preparado sem ALBERT. [Plano vinculado à execução][plano] · [Configuração AMKL][amkl] · [Publicação formal][formal]

| Entrada | SHA-256 |
| --- | --- |
| `artigo.pdf` | `2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711` |
| `source.zip` | `717d09f930c898744c1576fd283eb459622e22c753d104223edaa8ac511e62ae` |
| `paper.tex` dentro do ZIP | `ac5a3f3fe11861b53817486ae92f58280cf96a430f29a163244a45980c5842bf` |

O perfil `context-only` fixou um ciclo e concorrência 1. As cotas de tokens acumulados, chamadas, retries, tempo total e custo ficaram sem valor no plano. A geração calculou a saída pela janela de contexto declarada e pelo espaço ocupado pela entrada. O despacho direto usou os dois modelos conferidos no catálogo do teste anterior. O plano admitido tem SHA-256 `0a48a323efaaeecd7b12cf5c54364b253a48b5ca90a3006f73e02eb189548950` e vincula a implementação `b773c03c474be608887c735fd26abcca402003010ef588494b9b8a6b728bad75`. [Admissão][admissao] · [ADR-104](../../../docs/decisions.md#adr-104--inferência-dimensionada-pelo-contexto)

## Fechamento e avaliação

O journal M6 registrou os recibos de W32, W33, W31, W11, W41, W51, W21 e W22. O último recibo de worker foi o de W22, na sequência 50. `WORKERS_SETTLED` entrou na sequência 51, seguido dos pacotes de S20, S30, S10, S40 e S50 nas sequências 52 a 56. Os 13 gates passaram, incluindo o de correção matemática. [Journal M6][m6] · [Relatório dos gates][gates]

A primeira rodada do júri foi inconclusiva. O sistema preservou essa rodada e executou a avaliação cega adicional prevista pela política. A segunda rodada favoreceu a candidata e confirmou sua elegibilidade para promoção. Cada worker fez uma chamada. O teste real teve zero workers descartados e um lote vazio de edições técnicas. O descarte de propostas com consumo conciliado e a continuação do ciclo foram exercitados na validação offline da mudança, com 137 testes aprovados. [Primeira avaliação][juri-inicial] · [Avaliação decisiva][juri-final] · [Histórico de validação](../../../docs/AI_HISTORY.md)

## Uso da API

| Etapa | Modelo | Chamadas conciliadas | Tokens de entrada | Tokens de saída | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Workers | `chatgpt/gpt-6-luna` | 8 | 55.741 | 4.717 | 60.458 |
| Jurados nas duas rodadas | `chatgpt/gpt-5.6-luna` | 12 | 56.400 | 7.617 | 64.017 |
| Meta-revisão | `chatgpt/gpt-5.6-luna` | 2 | 1.455 | 162 | 1.617 |
| **Total reportado** | | **22** | **113.596** | **12.496** | **126.092** |

O maior teto de saída calculado foi **78.740 tokens**, em uma chamada da meta-revisão. A maior entrada estimada desta execução foi de 28.762 tokens. O teste offline de admissão cobriu uma entrada serializada acima da antiga cota de 32.768. O provedor não reportou custo monetário para as 22 chamadas. [Recibos de inferência][inferencias] · [Ledger][ledger]

Os links para `runtime/` referenciam evidências locais da tentativa. O relatório e as alterações de código são os artefatos versionados.

[plano]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/run-plan.json
[admissao]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/execution-started.json
[amkl]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/config/amkl.json
[resultado]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/outcome.json
[champion]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/versions/champion/v0001/manifest.json
[formal]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/formal/ingest-2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711/cycles/c0000/publication.json
[m6]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/orchestration/ingest-2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711/journal.jsonl
[gates]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/gates/c-9caab9f5a55052a9250918cb888e3e59/354f00a945ca60443f52f0492faa769bd7a83fe2635d953a560b794f053fa9b2.json
[juri-inicial]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/evaluations/ingest-2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711/c0000-inconclusive-r0/evaluation.json
[juri-final]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/evaluations/ingest-2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711/c0000/evaluation.json
[inferencias]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/inference/ingest-2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711/receipts/
[ledger]: ../../local/execucoes/local-full-cycle/attempt-baf84610-dcae-4ba0-a9e5-3b43f226cd40/state/budgets/ingest-2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711.jsonl
