# Segunda execução completa do LOOP-PRIMER

Em 10 de dezembro de 2026, o LOOP-PRIMER completou uma nova execução real sobre o
manuscrito *Divisores comuns e a troca de uma parcela*. Na segunda tentativa, o
sistema publicou o **champion v0001** com a decisão `PROMOTE`. O Lean certificou
três declarações, os 13 gates passaram e cada um dos três jurados favoreceu o
challenger nas duas ordens cegas. A meta-revisão confirmou a avaliação, e o M13
reproduziu o resultado a partir das evidências da tentativa. A execução terminou
com a promoção. [Fonte LaTeX do champion publicado](champion-v0001.tex)

## Ponto de partida e parâmetros

Voltamos à `main` do PR 81 (`4fc62e9`) para abrir
`codex/segunda-execucao-verdadeira` em outro checkout. Essa foi a mudança de
cidade. O checkout recebeu por fast-forward o histórico versionado da primeira
execução até `9941b84` e a compatibilidade do corpus histórico registrada em
`724e59f`, o commit usado na segunda execução. A estrutura operacional continuou
a mesma, da ingestão à auditoria de entrega. As duas promoções usaram o mesmo
ambiente Lean, a mesma política matemática, a mesma rota e a mesma política de
decisão. Cada tentativa começou com uma raiz e um identificador novos.
[Compatibilidade do corpus no ADR-093](../../../../docs/decisions.md#adr-093--verificador-lean-do-corpus-histórico)

| Parâmetro | Valor |
| --- | --- |
| Entrada | Mesmo PDF inicial da primeira promoção e mesmo ZIP com a fonte LaTeX |
| Perfil | OmniRoute Luna v6 com início direto, via endpoint local `http://localhost:20128/v1/chat/completions` |
| Transporte | Mensagens `system` e `user`, resposta sem streaming e validação local do JSON pelo schema da etapa |
| Produção | `chatgpt/gpt-6-luna`, incluindo as duas revisões de escopo |
| Júri e meta-revisão | `chatgpt/gpt-5.6-luna`, três jurados em duas ordens cegas e uma meta-revisão |
| Modo formal | AMKL completo com cooperação entre W32, W33 e W31, apêndice certificado e Lean 4.28.0 |
| Limites por tentativa | 1 ciclo, até 2 revisões formais por produtor, 22 chamadas, concorrência 1 e zero retries automáticos de transporte |
| Tokens e tempo | 5.453.376 tokens de teto global, com subteto de 1.817.792 por ciclo, e 23.400 s de prazo técnico |
| Contabilidade | Identidade reportada pelo gateway. O perfil registra custo quando informado. Nesta execução, o valor monetário ficou desconhecido. |

[Guia de transporte](../../../../docs/OMNIROUTE_INFERENCE_GUIDE.md) ·
[Configuração do perfil v6](../../../../docs/examples/amkl-inference-omniroute-luna-direct.yaml)

## Duas tentativas até a promoção

| Tentativa | Decisão | Chamadas | Tokens reportados |
| --- | --- | ---: | ---: |
| `attempt-42d97939-1677-4716-8317-7f7e3977dd1a` | `REQUEST_EXTRA_JUDGMENT` | 15 | 90.562 |
| `attempt-6d84492f-b557-41d9-a448-d03fcd2e3d88` | `PROMOTE` | 18 | 115.535 |
| Total | | 33 | 206.097 |

Na primeira tentativa, as três provas passaram sem revisão formal e os 13
gates foram aprovados. O jurado de matemática considerou o challenger correto
e o favoreceu nas duas apresentações, mas emitiu pareceres diferentes sobre a
correção da entrada. Essa divergência explica o julgamento adicional. A base foi
preservada e abriu-se uma nova tentativa com os mesmos parâmetros.

Na segunda tentativa, W33 precisou de duas revisões formais e W31 precisou de
uma. Depois da admissão das provas, o júri foi consistente nas duas ordens. A
rota registrou 19 chamadas de produção e 14 de avaliação no conjunto das duas
tentativas.

O apêndice generaliza a troca `b ↦ a + b` para `b ↦ k*a + b`. Sob a hipótese
`d ∣ a`, a operação preserva a divisibilidade por `d`. A prova usa a igualdade
`1*a + b = a + b` para recuperar o caso original. Esse é o mesmo conjunto de
resultados do primeiro champion. A segunda execução obteve outra redação dos
termos Lean, com o mesmo corpo de artigo, os mesmos enunciados e a mesma
estratégia de prova.

## O primeiro challenger

A primeira execução mostrou que o LOOP-PRIMER conseguia chegar da ingestão à
promoção em uma execução real. Foram seis tentativas e 37 chamadas. As cinco
primeiras encerraram na produção formal, antes de haver material para o júri.
Ao longo dessas tentativas, mudaram a entrada e a divisão dos alvos. O ciclo
promovido consolidou a generalização em W32, o caso unitário em W33 e a
composição das provas em W31, que precisou de duas revisões.

Houve variação nas respostas dos modelos. Na segunda execução, ela apareceu
tanto nas revisões de prova quanto no parecer do jurado sobre a mesma entrada
nas duas ordens. A diferença entre seis tentativas e duas descreve o caminho
percorrido em cada campanha. As variantes testadas na primeira campanha e a
variação entre chamadas limitam qualquer conclusão sobre eficiência das
branches.

O primeiro challenger merece seu lugar na história do LOOP-PRIMER. Foi ele
que estabeleceu o precedente, com um manuscrito, alvos verificáveis e uma
promoção documentada que a segunda execução pôde reproduzir. A segunda
promoção dá continuidade a esse trabalho.

## Identidades para auditoria

| Evidência | Identidade |
| --- | --- |
| PDF inicial, SHA-256 | `2357442ddbd4dc8bff0e875bba3defcc2dee617a9890bd77c8d0bf79a514f711` |
| ZIP-fonte inicial, SHA-256 | `717d09f930c898744c1576fd283eb459622e22c753d104223edaa8ac511e62ae` |
| Plano da primeira tentativa da segunda execução | `271303ef9902eac33cb93c209e9d5af266f3dbdb662ea0a3cc810151b3974f2f` |
| Plano da tentativa promovida | `e54bb76ddcae5ade7965798e89d1c2d09205a5c95ca643b5c723ae39d8587def` |
| Conteúdo inicial da tentativa promovida | `0b60ef8a077d22cce14d0688d4f7613ec4572897682191968dee284942e0c9f5` |
| Conteúdo do segundo champion | `6b23ded69bc7fc72a42f383e68e12a1708d5193b6da1016329cbbe730be4743d` |
| Conteúdo do primeiro champion | `cab76e83ee0f9af319d955eb6f793998ab53c3f54d3d43192ebfee2ecb693e03` |
| Fonte LaTeX do segundo champion, SHA-256 | `21997a83a0c07d621d0568aef13813cb36e83f0ff091f1931a2ea141bfe715f5` |
| PDF renderizado do segundo champion, SHA-256 | `2f1fb14ddcde1d07261048d933d74ea0223a5e0b51a86057c33ef4a0ade91a81` |
| Decisão de promoção, SHA-256 | `195a20aa47be8c102e68db4ff88e10b197a385bc38877d86e2636c526da799ec` |

O ZIP histórico da primeira execução permanece em
`arquivo-historico/local/divisibilidade/loop-primer-ciclo-real-divisibilidade.zip`, com SHA-256
`d4852d8f239634839116702e5e9994ee95d9a4612363cf5da92d1c97308e5627`.
O relatório HTML e a auditoria M13 da segunda execução permanecem no checkout
operacional em `runtime/segunda-execucao-divisibilidade.YE2Irc7O/`, junto ao PDF
renderizado. Esses caminhos apontam para a evidência local das duas campanhas.
