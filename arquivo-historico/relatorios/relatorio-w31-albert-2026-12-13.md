# Teste do contrato em inglês de W31

Execução de 13 de dezembro de 2026. Tentativa `attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6` na branch `arrumar-workers`. Manuscrito integral, OmniRoute Luna, ALBERT e janela declarada de 100.000 tokens por chamada.

O plano congelado tem SHA-256 `5fc9c417c464617a8884bbe6aaf253f9d3504446f162334fed32156631720fcf`. Os links para `runtime/` referenciam os artefatos locais da tentativa.

Antes do teste real, o ALBERT e o Lean certificaram o [exemplo isolado](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/grammar-example-check/receipt.json) com enunciado e prova em inglês controlado. No [exemplo afim](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/affine-v2-check/reading.json), o Leanify leu todas as frases, incluindo sete sentenças da prova, mas a [certificação automática](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/affine-v2-check/receipt.json) ficou aberta. A obrigação original, com o mesmo testemunho epsilon/3, foi verificada separadamente no Lean em [AffineCheck.lean](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/AffineCheck.lean). Três testes de integração passaram antes do despacho real.

| Ciclo | Estado | Chamadas | Rejeições de resposta | W31 no merge | Frases de enunciado lidas | Frases de prova lidas | Provas lidas por completo | Gates reprovados |
|---:|---|---:|---:|---|---:|---:|---|---|
| 1 | CYCLE_REJECTED | 6 | 2 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-5c5639267932a616f1c2e567ab9ee0ab/f1c774eafeb977a24106c318285a846c911f36d4b5e6c558e1d7b071fe850ac1.json) |
| 2 | CYCLE_REJECTED | 4 | 0 | sim | 3 | 0 | 0/5 | [latex_compile_safe, render, pdf_valid, correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-1eb2d0ea8e985f36c147c769cb27b922/f491a9507fd727a1f4f2320676417453efa235e2b5b89dc882f6c1b847c89a39.json) |
| 3 | CYCLE_REJECTED | 7 | 3 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-acbca6e616761c389f04859bd623196d/ca6c4fdb9d1d18fb6cb3e3f9831b0070e46e685b545e159ad235609177c55c30.json) |
| 4 | CYCLE_REJECTED | 5 | 2 | sim | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-6cfa5633df401d357ca19792cbd7cea4/aadc5ede40e8157a3e1e40c415f1204eb7c4637c9120b60beb2aceae1360fbba.json) |
| 5 | CYCLE_REJECTED | 8 | 2 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-9673c3480a3830aed1f9ab4ac7f2879c/f273ee17e3185079076ea8012b9390b5224688db97d0503095c92a66f1015d89.json) |
| 6 | CYCLE_REJECTED | 4 | 3 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-edc64f8a18f8231ef6f9293298bd157c/f577ac5c0a149565f7f41d3d230db23981556bc745856ea8942e9e1bb84a1b9a.json) |
| 7 | CYCLE_REJECTED | 9 | 2 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-3e3756219bff9984c0044f5ea521c48b/89e18ce86b8b6c5187ff38247c4e1488d4d86c703e5e297b45b9cd670db86abf.json) |
| 8 | CYCLE_REJECTED | 11 | 0 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-d96242dad1f57d0e03a37b5de2c6076c/8968b7edb51838f503dcfcf84ee9cfdbbcadf84a1f2e7e5493b6e7d3b520fed6.json) |
| 9 | CYCLE_REJECTED | 2 | 2 | não | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-6bd5270d62e804bff23d9a2ea45d0832/52d81ee86e65673a413143a7e117af6055b7cb9ed589be204357fa43353349dd.json) |
| 10 | CYCLE_REJECTED | 4 | 1 | sim | 0 | 0 | 0/5 | [correctness_math](../local/execucoes/local-full-cycle/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/state/gates/c-18a3405751abb3a0d6cf324e041b68d3/39a011c137c78a73b5bef2db16f93cfe0324f05f21b363532c2e1d07621e5a0a.json) |

Finalização do runner: gates_failed. 10 ciclos iniciados, 10 rejeições auditadas e 0 chamadas ao júri. Chamadas da API: 60. Rejeições de resposta: 17.

Ciclos em que W31 publicou edição localizada: [1, 2, 3, 5, 7, 8, 10]. Ciclos com contribuição W31 no merge: [2, 4, 10]. Ciclos em que a candidata alterou o TeX: [2, 10].

| Papel | Diagnóstico da resposta rejeitada | Ocorrências |
|---|---|---:|
| W21 | maxLength:requested_validations | 1 |
| W31 | oneOf:patch_or_operations | 2 |
| W51 | maxLength:requested_validations | 2 |
| W52 | maxLength:requested_validations | 4 |
| W52 | oneOf:patch_or_operations | 1 |
| W53 | maxLength:requested_validations | 6 |
| W53 | oneOf:patch_or_operations | 1 |

[Snapshot final](../local/arrumar-workers/monitoramento/attempt-a09f6711-1b1a-4551-86e2-f783ec1b3cf6/snapshot.json) · [Log de acompanhamento](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/monitor.log) · [Resultado do runner](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/fim.json)

[Esclarecimentos durante a execução](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/esclarecimentos.txt)

## O que chegou aos gates

- O runner encerrou no limite de dez ciclos iniciados. O journal confirmou que os dez partiram do mesmo champion. Não houve promoção nem consulta ao júri.
- Das sete edições `replace_text` submetidas por W31, cinco foram rejeitadas antes do merge por falta de aprovação compatível de S20. No ciclo 4, o merge registrou um `no_op` do W31. No ciclo 10, a alteração efetiva definiu `theorem` no preâmbulo, mas não reescreveu enunciado ou prova.
- No ciclo 2, a alteração incluiu em inglês o teorema de unicidade do limite e a prova com o mesmo argumento de contradição e o mesmo testemunho ε = |L₁ − L₂|/3. A falta da declaração de `theorem` causou o erro do PDF. Em uma cópia da candidata, inserir `\newtheorem{theorem}[teorema]{Teorema}` foi suficiente para o PDF voltar a compilar, mas o ALBERT ainda reportou leitura incompleta. No [diagnóstico da cópia](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/ciclo-02-reproducao/albert/reading.json), o Leanify marcou “an accumulation point” como substantivo desconhecido, deixou a frase “If … has limits …” como prosa e não conseguiu resolver ε e δ depois das declarações recusadas. [Log da compilação com a declaração](../local/arrumar-workers/teste-w31-ingles-Ku7zoc/ciclo-02-reproducao/declarado.log).
- O ALBERT reportou `incomplete_reading` nas dez candidatas. Em todas, a cobertura foi de zero das cinco provas completas. A mudança de idioma no ciclo 2 permitiu a leitura de três frases de enunciado.
