# Histórico das execuções da branch arrumar-workers

A branch foi criada a partir de `b4c9c0e` em 12 de dezembro de 2026 às 19h55
(horário de Brasília). O quadro abaixo cobre as execuções registradas na
branch até o teste do ADR-123, todas com o manuscrito integral de 17.143 bytes.

SHA-256 do manuscrito: `21631f2339e2157624f7a7df573cb7e4a605fb3950618ed48729e2bd906cba5b`.

## Execuções registradas

| Preparação (Brasília) | Tentativa | Perfil | Ciclos iniciados / concluídos | Desfecho |
| --- | --- | --- | ---: | --- |
| 13/12 00:32 | `attempt-97aee3d2-c9cc-40ab-a19a-50b2cb979268` | ALBERT | 1 / 0 | `gates_failed` |
| 13/12 01:23 | `attempt-35c8706d-aa16-4732-abaa-da0421949990` | ALBERT | 10 / 0 | `gates_failed` |
| 13/12 11:50 | `attempt-6affdbcd-8885-44a0-95bc-0270758518ae` | ALBERT | 10 / 0 | `gates_failed` |
| 13/12 12:05 | `attempt-dbb60da5-0af1-4114-a741-b347187301d9` | ALBERT | 10 / 0 | `gates_failed` |
| 13/12 13:09 | `attempt-adca0aaf-39ba-405b-ae36-c73ad4c932e9` | ALBERT | 10 / 0 | `gates_failed` |
| 13/12 13:32 | `attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6` | ALBERT | 10 / 0 | `gates_failed` |
| 13/12 15:22 | `attempt-92b47e2f-56ca-4fc7-8f9f-a5dd66ccd8e2` | ALBERT | 4 / 0 | `blocked` |
| 13/12 15:55 | `attempt-fce87444-5ec7-4760-a0b4-cc3b529679ca` | ALBERT | 2 / 0 | `gates_failed` |
| 13/12 16:03 | `attempt-a7901779-c937-4968-b78a-16ec5a67a360` | ALBERT | 10 / 0 | `gates_failed` |
| 13/12 16:45 | `attempt-74ec66ca-cf6c-4026-b179-07ecc6181a66` | ALBERT e tradução | 10 / 0 | `gates_failed` |
| 13/12 18:02 | `attempt-3dfebefb-43de-456f-8f77-6b78c4c073a8` | ALBERT e tradução | 1 / 0 | `gates_failed` |
| 13/12 19:01 | `attempt-16446ce3-8625-4793-940d-d7fa9c84b291` | ALBERT e tradução | 1 / 0 | `gates_failed` |
| 13/12 19:57 | `attempt-f94824d7-5d98-4771-8847-6b45a8d727e0` | ALBERT e tradução | 1 / 0 | `reading_repair_pending` |
| 13/12 20:49 | `attempt-f48e638f-92fe-447e-b42c-6e20b78b70d4` | revisão direta | 1 / 0 | `PAUSE` |
| 13/12 21:23 | `attempt-28d604df-8bd1-4a2c-b062-2790b4a7fde4` | revisão direta | 1 / 1 | `ARCHIVE_PARETO` |

Houve ainda uma preparação substituída do ADR-115, com preflight e sem
despacho. Os estados terminais da tabela vêm dos resultados do runner, e
as contagens usam os eventos canônicos de cada ciclo.

## Revisão direta do manuscrito

- **ADR-122.** Os 13 gates passaram. O júri inicial ficou inconclusivo. No
  julgamento extra, os três jurados favoreceram a candidata e o meta-revisor
  confirmou. O diagnóstico de platô global aplicável à época levou a `PAUSE`
  com motivo `TECHNICAL_BLOCK`. O champion foi preservado.
- **ADR-123.** Os 13 gates passaram, com 14 chamadas reais e zero respostas
  incompatíveis com o schema. Os três jurados empataram, com confirmação
  do meta-revisor. Após uma rodada avaliada, o diagnóstico ficou em
  `OBSERVING` e a decisão arquivou a candidata em Pareto como `ARCHIVE_PARETO`.
  O runner confirmou `CYCLE_COMPLETE` e a auditoria M13 reproduziu a entrega.

As [notas sobre o contrato de W31](relatorio-w31-albert-2026-12-13.md) e o
[diagnóstico do ADR-117](relatorio-adr117-feedback-gramatica-albert-2026-12-13.md)
documentam as etapas anteriores. O [índice geral do acervo](../INDICE.md)
aponta para o inventário local com os locators e hashes dos registros.
Os logs brutos, recibos de inferência, snapshots e artefatos com caminhos
locais ficam no armazenamento da máquina que executou as tentativas.
