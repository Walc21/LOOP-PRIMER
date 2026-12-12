# LOOP-PRIMER — três promoções reais

As duas execuções de divisibilidade e a execução de congruências chegaram a `PROMOTE` e `CYCLE_COMPLETE`, com auditoria M13 aprovada. Cada tentativa publicou sua própria versão `v0001` em uma raiz isolada. O hash de conteúdo identifica a versão de cada campanha.

| Promoção | Data e hora em São Paulo | Tentativa | Chamadas de modelo | Tokens reportados |
| --- | --- | --- | ---: | ---: |
| 1ª · Divisibilidade | 10/12/2026, 17:12 | [`a4b1832f`][primeira-decisao] | 17 | 108.028 |
| 2ª · Divisibilidade | 10/12/2026, 19:00 | [`6d84492f`][segunda-decisao] | 18 | 115.535 |
| 3ª · Congruências | 11/12/2026, 21:22 | [`eecd6181`][terceira-decisao] | 18 | 116.156 |
| **Total das tentativas promovidas** | | | **53** | **339.719** |

Nas três promoções, os 13 gates passaram, três declarações Lean foram admitidas, os três jurados favoreceram o challenger nas duas ordens cegas e a meta-revisão confirmou o resultado. Os totais da tabela vêm dos recibos de modelo das tentativas promovidas. O custo monetário permaneceu desconhecido. [M13 da primeira][primeira-decisao] · [M13 da segunda][segunda-m13] · [M13 da terceira][terceira-decisao]

## 1ª promoção · Divisores comuns e a troca de uma parcela

A primeira campanha chegou à promoção na sexta tentativa, após cinco paradas na produção formal. Ao todo, foram 37 chamadas e 274.909 tokens reportados na campanha. Na tentativa promovida, W32 formalizou a generalização para `b ↦ k*a + b` sob a hipótese `d ∣ a`. W33 certificou a identidade `1*a + b = a + b`. W31 precisou de duas revisões para compor os resultados e recuperar o caso original.

[Relatório original][primeira-html] · [Inventário das seis tentativas][primeira-inventario] · [PDF do champion][primeira-pdf] · [Fonte LaTeX][primeira-tex] · [ZIP histórico][primeira-zip]

## 2ª promoção · Divisibilidade com a mesma entrada

A segunda campanha usou o mesmo PDF de entrada e o mesmo ZIP-fonte da primeira promoção, em um checkout preparado a partir do PR 81 e com a compatibilidade Lean registrada em `724e59f`. O primeiro ciclo chegou a `REQUEST_EXTRA_JUDGMENT` após o jurado de matemática divergir sobre a correção do texto de entrada entre as apresentações A/B e B/A. Essa tentativa registrou 15 chamadas e 90.562 tokens.

A segunda tentativa chegou a `PROMOTE` após duas revisões de W33 e uma de W31. O apêndice certificou os mesmos três enunciados da primeira promoção com outra redação dos termos Lean. A campanha somou 33 chamadas e 206.097 tokens reportados.

[Registro versionado][segunda-doc] · [Relatório HTML][segunda-html] · [PDF do champion][segunda-pdf] · [Fonte LaTeX][segunda-tex] · [Auditoria M13][segunda-m13]

## 3ª promoção · Congruências

O manuscrito trata da preservação da igualdade de restos pela multiplicação por `k`. O apêndice do champion certifica a extensão a `x ↦ k*x + c` no W32, a identidade `k*x + 0 = k*x` no W33 e a composição que recupera o caso multiplicativo no W31.

Na tentativa promovida, o Lean rejeitou a proposta inicial do W32. O plano de revisão descartou essa proposta da seleção e abriu um lote de três propostas com estratégias distintas, mantendo os recibos. O Lean certificou a **segunda das três novas**. Após completar o lote, o runner entregou essa proposta a M6. W33 e W31 foram certificados sem revisão adicional. A cadeia do W32 registra os quatro recibos de modelo e a seleção.

O ciclo fez 11 chamadas de produção e sete de avaliação ao OmniRoute, com `chatgpt/gpt-6-luna` na produção e `chatgpt/gpt-5.6-luna` no júri e na meta-revisão. O plano registrou um ciclo, teto de 38 chamadas, concorrência 1, zero retries de transporte e despacho direto sem consulta ao catálogo. As 18 chamadas e as oito operações Lean foram reconciliadas.

[Plano congelado][terceira-plano] · [Cadeia de revisão do W32][terceira-cadeia] · [Parecer consolidado][terceira-juri] · [Decisão e auditoria M13][terceira-decisao] · [Fonte LaTeX do champion][terceira-tex]

### Tentativas anteriores na campanha de congruências

Os ciclos `09edb44d` e `dbdd87b9` concluíram com `ARCHIVE_PARETO`. O júri favoreceu o challenger, mas a política histórica exigia ganho sem queda em qualquer dimensão. Nas rodadas subsequentes, duas tentativas pararam com `invalid_catalog`, uma antes de W33 e outra antes de W32. A primeira tentativa com despacho direto obteve três respostas de W32, todas rejeitadas pelo Lean. A execução promovida exercitou em campo o lote de três novas propostas.

[Arquivamento original][pareto-original] · [Reteste Terra][reteste-terra] · [Catálogo rejeitado antes do W33][catalogo-w33] · [Catálogo rejeitado antes do W32][catalogo-w32] · [Primeiro despacho direto][primeiro-post-direto]

## Diagnóstico e mudanças validadas

A auditoria anterior à terceira promoção cobriu 25 tentativas. Houve 16 bloqueios por falta de entrega formal certificada, atribuídos ao W32 em nove casos, ao W33 em quatro e ao W31 em três. Outros dois bloqueios tiveram HTTP 400, e uma tentativa terminou com o W33 admitido e sem desfecho persistido. Dois ciclos pediram julgamento adicional e dois chegaram ao arquivamento Pareto. Esses números descrevem o recorte histórico da auditoria.

| Mudança | Comportamento registrado |
| --- | --- |
| ADR-094 · Diagnósticos Lean | Os recibos de rejeição registram categorias sanitizadas. As revisões recebem a causa preservada e orientações sobre a gramática fixada. |
| ADR-095 · Promoção | Até 0,35 de queda em clareza ou formato, com piso de 4,0 no challenger. As seis dimensões técnicas exigem ausência de regressão, ganho em pelo menos uma delas e saldo total positivo. |
| ADR-095 · Júri inconclusivo | Uma rodada cega adicional pode ser admitida se houver orçamento. O M13 vincula os recibos da rodada anterior e da decisiva. |
| ADR-072 · Catálogo | A opção explícita `--skip-luna-catalog` congela o despacho direto no plano. O runner continua conferindo a rota, a identidade reportada, o schema e o orçamento. |
| ADR-082 · Lote do S30 | Para um produtor cuja entrega inicial ficou inelegível, três novas propostas são verificadas. A primeira certificada segue ao M6 após o lote, com a seleção vinculada aos recibos no M13. |

A tentativa promovida de congruências passou pelo lote do W32 e concluiu com uma única rodada de júri. O checkpoint da implementação registra quatro integrações com Lean e 54 testes de transporte, disponibilidade e M13 aprovados antes do fechamento. [Contratos, ADR-072 e ADR-082][adrs] · [Diagnósticos e decisão, ADR-094 e ADR-095][adrs-correcoes] · [Histórico técnico][historico]

## Identidade dos artefatos promovidos

| Promoção | SHA-256 da árvore de conteúdo do champion |
| --- | --- |
| 1ª · Divisibilidade | `cab76e83ee0f9af319d955eb6f793998ab53c3f54d3d43192ebfee2ecb693e03` |
| 2ª · Divisibilidade | `6b23ded69bc7fc72a42f383e68e12a1708d5193b6da1016329cbbe730be4743d` |
| 3ª · Congruências | `372699002508fd1888e073d621947d83e79ee60ed920825e84199611a01f85a6` |

As evidências locais da segunda execução ficam no checkout operacional `segunda-execucao-verdadeira`. Os links para `runtime/` dependem da disponibilidade dessas raízes no mesmo ambiente. A fonte versionada do segundo champion também está no repositório. [Fonte versionada][segunda-tex]

[primeira-decisao]: ../../arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade/tentativas/attempt-a4b1832f-312c-4914-b708-df709a910396/outcome.json
[primeira-html]: ../../arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade/relatorio-ciclo-divisibilidade.html
[primeira-inventario]: ../../arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade/LEIA-ME.md
[primeira-pdf]: ../../arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade/champion-divisibilidade.pdf
[primeira-tex]: ../../arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade/champion-v0001.tex
[primeira-zip]: ../../arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade.zip
[segunda-decisao]: /home/victor/.codex/worktrees/segunda-execucao-verdadeira/repositorio/runtime/local-full-cycle/attempt-6d84492f-b557-41d9-a448-d03fcd2e3d88/outcome.json
[segunda-doc]: divisibilidade/README.md
[segunda-html]: /home/victor/.codex/worktrees/segunda-execucao-verdadeira/repositorio/runtime/segunda-execucao-divisibilidade.YE2Irc7O/relatorio-segunda-execucao.html
[segunda-pdf]: /home/victor/.codex/worktrees/segunda-execucao-verdadeira/repositorio/runtime/segunda-execucao-divisibilidade.YE2Irc7O/champion-divisibilidade.pdf
[segunda-tex]: divisibilidade/champion-v0001.tex
[segunda-m13]: /home/victor/.codex/worktrees/segunda-execucao-verdadeira/repositorio/runtime/segunda-execucao-divisibilidade.YE2Irc7O/auditoria-m13.json
[terceira-decisao]: ../../runtime/local-full-cycle/attempt-eecd6181-2a1a-4348-897e-f03d915c883f/outcome.json
[terceira-plano]: ../../runtime/local-full-cycle/attempt-eecd6181-2a1a-4348-897e-f03d915c883f/run-plan.json
[terceira-cadeia]: ../../runtime/local-full-cycle/attempt-eecd6181-2a1a-4348-897e-f03d915c883f/state/formal/ingest-a2a65b7e93df98d0f842366a68410c431ad2de66b614c1c16e766f9e5cc58946/cycles/c0000/revisions-W32.json
[terceira-juri]: ../../runtime/local-full-cycle/attempt-eecd6181-2a1a-4348-897e-f03d915c883f/state/evaluations/ingest-a2a65b7e93df98d0f842366a68410c431ad2de66b614c1c16e766f9e5cc58946/c0000/evaluation.json
[terceira-tex]: ../../runtime/local-full-cycle/attempt-eecd6181-2a1a-4348-897e-f03d915c883f/versions/champion/v0001/latex-source/paper.tex
[pareto-original]: /home/victor/.codex/worktrees/segunda-execucao-verdadeira/repositorio/runtime/local-full-cycle/attempt-09edb44d-ffcd-41be-9f6d-e0aec48a47bd/outcome.json
[reteste-terra]: /home/victor/.codex/worktrees/terceira-execucao-reteste/repositorio/runtime/terceira-execucao-congruencias-reteste/relatorio-consolidado.md
[catalogo-w33]: ../../runtime/local-full-cycle/attempt-0917b623-dc6d-47bd-82de-0ef89f2d0c58/outcome.json
[catalogo-w32]: ../../runtime/local-full-cycle/attempt-88b68af0-d68c-4883-83d3-e260d3955fe3/outcome.json
[primeiro-post-direto]: ../../runtime/local-full-cycle/attempt-40eb2a76-33a3-4670-acf3-918b18f49db2/outcome.json
[adrs]: ../decisions.md#adr-072--verificação-de-disponibilidade-do-omniroute
[adrs-correcoes]: ../decisions.md#adr-094--diagnósticos-lean-estruturados-e-orientação-de-revisão-em-s30
[historico]: ../AI_HISTORY.md
