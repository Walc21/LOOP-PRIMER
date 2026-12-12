# AMKL — correções arquiteturais pós-piloto

Data: 2026-12-08 · Branch: `feature/amkl` · Base: `b60f524`

Os ADRs 056 a 061 foram implementados e validados **somente offline**: respostas
simuladas e Lean 4.28.0 real. Não houve inferência, rede, custo, push, merge,
tag ou congelamento novo.

## Veredito para um segundo piloto

**Ainda não, nem local nem remoto, sem um ensaio avulso antes.** O harness passa
offline, mas as propriedades que travaram o piloto dependem de um modelo real.

| Rota | O que está pronto | O que falta antes de um piloto completo |
| --- | --- | --- |
| Local | contratos, auditoria M5–M13, contabilidade | ensaio de papel com prova certificada; o modelo 3B testado nunca provou o P02; confirmar que o Ollama compila o schema novo |
| Remota | rota gratuita ou paga, projeção de schema, privacidade | escolher modelo válido (o preview testado expirava em 2026-12-08); ensaio de compatibilidade do schema projetado, que mudou desde os testes reais |

Um piloto também exige nova versão de protocolo, novo registro e novo plano: o
schema, os prompts compilados e as vistas mudaram de identidade.

## Matriz dos ADRs

| ADR | Assunto | Estado | Commit |
| --- | --- | --- | --- |
| 058 | regras do verificador nas vistas | implementado, offline | `971d84b` |
| 056 | projeção de schema por provedor | implementado, offline | `50167ff` |
| 057 | campo `lean_proofs` | implementado, offline; ganho com modelo real não medido | `ee87ef3` |
| 059 | revisão só com extract e `NO_OP` | implementado, com um desvio (abaixo) | `6e30261` |
| 060 | limites, resposta rejeitada, consumo | implementado, offline; limites não calibrados | `9dfaa7f` |
| 061 | rotas remotas explícitas | implementado, offline | `09aff43` |

`996a538` atualiza as fixtures M4. O texto de cada decisão, com a implementação e
os resíduos, está em [decisions.md](../../docs/decisions.md).

## O que mudou

- **058.** W31–W33 e W21/W22 recebem `verifier_rules`: versão do Lean, imports,
  formas de termo, táticas e axiomas. Um teste falha se a lista divergir de
  `Verify.lean`, que não foi alterado.
- **056.** Alvo remoto declara `schema_dialect`. O schema enviado só perde ou
  reescreve restrições; a validação local segue integral. O recibo guarda o hash
  do schema enviado.
- **057.** A prova vai em `lean_proofs`; o formato inline antigo continua lido e
  gera o mesmo hash de extract.
- **059.** Sem extract elegível, W21/W22 não são chamados e recebem um recibo
  local `no_op`, que o M13 recalcula. Extract inválido é registrado na vista do
  revisor em vez de abortar o ciclo.
- **060.** Limites no schema, chave repetida rejeitada, detector de laço,
  resposta rejeitada guardada (0600, nunca relida) e uso contraditório debitado
  pelo teto.
- **061.** Preço zero declarado sem valor fictício, `data_policy` e `valid_until`
  por alvo, caminho do projeto trocado por `project:` nos prompts remotos.

## Desvios e efeitos colaterais

1. **W22 sem objeto (059).** O W22 é o único autor do pedido de verificação
   matemática exigido pelo gate M9. Sem esse pedido, todo ciclo sem prova ficava
   bloqueado. O `no_op` local mantém o pedido para os claims do ciclo. Ele não
   aprova nada, mas nesses ciclos o W22 não lê o artigo. Reveja se discordar.
2. **Prompts maiores.** O prompt compilado inclui o schema oficial inteiro, agora
   com `lean_proofs` e limites, para todos os papéis, além de `verifier_rules`.
3. **Limites só locais.** Comprimentos acima de 1024 não vão ao provedor.
4. **057 antes da evidência.** A proposta pedia comparação real antes de adotar o
   campo; a implementação veio antes, por sua autorização.

## Falhas reproduzidas offline

| Falha observada | Reprodução e resultado |
| --- | --- |
| HTTP 400 por `oneOf`/`uniqueItems` | schema projetado não contém as construções recusadas |
| `by ring` rejeitada | regras declaram as táticas aceitas; `ring` não está entre elas |
| W21/W22 com `extracts: []` | ciclo M5–M13 sem prova não os chama e passa na auditoria |
| patch inventado | `no_op` válido, sem diff e sem aprovação |
| laços nas saídas D1 e M2 | detector reconhece os dois padrões |
| teto atingido com `completion_tokens: 0` | reserva fica `UNCERTAIN` pelo teto |
| conteúdo nulo e saída perdida | corpo preservado, sem nova tentativa |
| caminho local no prompt | trocado por alias; remanescente recusa o despacho |

## Validação

- Testes novos ou ampliados: `control/test_amkl_contracts_postpilot.py`,
  `control/test_amkl_verifier_rules.py`, `control/test_amkl_inference_configured.py`
  (39 testes nos três) e um ciclo sem prova em `amkl_operational_integration.py`.
- Integrações com Lean 4.28.0 real: operacional, cumulativa (local, remota e
  híbrida simuladas), Lean, continuidade, atestação e corpus passaram.
- Regressão integral, executada uma vez: 704 testes, 702 sem falha nem erro (1
  deles ignorado) e **2 falhas**, ambas em `test_m4_prompts`, por hashes de
  prompt antigos. Após atualizar as fixtures, só esse módulo foi reexecutado
  (13/13). A regressão inteira não foi repetida.
- `py_compile` e `bin/check.sh` passaram.
- Evidências históricas: os cinco índices SHA-256 de `arquivo-historico/local/diagnosticos-amkl/amkl-pilot-p02/`
  conferem; os 3 recibos e as 2 propostas da tentativa do piloto validam contra
  os schemas novos, e o hash da política dela é o mesmo.

## Limitações residuais

- Nenhum efeito sobre modelos reais foi medido: adesão às regras, uso de
  `lean_proofs` e `no_op`, taxa de rejeição e de laço.
- Laços que mudam a cada repetição escapam do detector.
- Gratuidade, retenção de dados e validade do modelo são declarações do operador.
- O M13 exige o hash do schema enviado, mas não o recalcula.
- O ensaio de compatibilidade antes do plano é procedimento, não trava de código.
- Só Python 3.14 local; a matriz 3.11–3.13 do CI não foi executada.

## Git

`main` (`5e35ef9`) e as tags `amkl-experimental-base` e `amkl-pilot-v1`
(`3ee3636`) não foram tocadas. O commit que contém este relatório e o checkpoint
é o último de `feature/amkl`; nada foi enviado.
