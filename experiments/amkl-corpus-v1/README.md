# Corpus matemático AMKL v1

Corpus de problemas formalizáveis para o experimento controlado da AMKL. Ele
foi preparado e certificado localmente. Nenhuma run científica foi executada
com ele.

## Conteúdo

| Caminho | Acesso | Conteúdo |
|---|---|---|
| `public/problems.json` | público | enunciado informal, enunciado Lean, hipóteses, fonte, ambiente lógico, critério de sucesso, dificuldade, dependências, estrutura, equivalentes no núcleo ou no Mathlib, elegibilidade |
| `reserved/reference-solutions.json` | reservado | provas de referência, uma ou mais rotas por problema |
| `validation/lean-core-v4.28.0.json` | público | resultado da certificação das rotas reservadas pelo verificador AMKL, vinculado aos hashes dos dois arquivos |
| `schemas/` | público | esquemas JSON dos arquivos público e reservado |
| `MANIFEST.json` | público | SHA-256 dos arquivos congelados |

## Problemas

| Id | Declaração | Dificuldade | Dependências | Estrutura | Rotas certificadas |
|---|---|---|---|---|---|
| P01 | `AMKL.SqSucc` | 1 | — | direto | direct |
| P02 | `AMKL.SqSum` | 1 | — | direto, dependência compartilhada | direct |
| P03 | `AMKL.SqTwo` | 2 | P02 | decomponível, rotas alternativas, transferência | direct, via:P02 |
| P04 | `AMKL.SqSumThree` | 2 | P02 | decomponível, rotas alternativas, dependência compartilhada | direct, via:P02 |
| P05 | `AMKL.PowTwo` | 1 | — | direto, dependência compartilhada | direct |
| P06 | `AMKL.SqSuccPow` | 2 | P01, P05 | decomponível, dependência compartilhada, transferência | via:P01,P05 |
| P07 | `AMKL.TwoPowSucc` | 1 | — | direto, dependência compartilhada | direct |
| P08 | `AMKL.Geom` | 3 | P07 | decomponível, rotas alternativas, dependência compartilhada | direct, via:P07 |
| P09 | `AMKL.Gauss` | 3 | — | direto, dependência compartilhada | direct |
| P10 | `AMKL.GaussSucc` | 2 | P09 | transferência, decomponível | via:P09 |
| P11 | `AMKL.GaussHalf` | 3 | P09 | decomponível, transferência | via:P09 |
| P12 | `AMKL.OddSum` | 3 | — | direto, transferência de técnica | direct |
| P13 | `AMKL.EvenSum` | 2 | P09 | decomponível, rotas alternativas, transferência | direct, via:P09 |

As dependências indicam uma rota certificada que reutiliza o lema de outro
problema. Elas não obrigam o produtor a usar essa rota. A ordem do arquivo é
uma ordem topológica e define a sequência de apresentação nas condições
experimentais.

## Ambiente lógico

Todos os problemas usam o núcleo do Lean 4.28.0, sem importações, com a
política `kernel-checked-closed-propositions-v1` e os axiomas
`Classical.choice`, `Quot.sound` e `propext`. O identificador do ambiente é
`6619d5c152538e438d36c198ba7d229176be3f94439b59625d981446e6da6a9d`. Uma
máquina com outro binário ou outra biblioteca do Lean produz outro
identificador, e a validação recusa a execução.

## Critério de sucesso

Um problema é resolvido quando o verificador AMKL certifica, no ambiente
registrado, uma declaração cujo tipo elaborado tem o mesmo hash do enunciado
registrado (`type_sha256` do relatório de validação), sem axiomas fora da
lista e sem diagnósticos. A atestação `lean_kernel` do ADR-049 aplica esse
critério à afirmação correspondente do manuscrito.

## Separação entre material público e reservado

- Os agentes produtores recebem apenas campos de `public/problems.json`
  (`scripts/amkl_corpus.py view <id>`). Esse comando não lê o arquivo
  reservado.
- `scripts/amkl_corpus.py check` falha quando algum termo de prova de
  referência aparece no arquivo público.
- O preparo das condições copia para cada tentativa somente a parte pública.
  O diretório `reserved/` não deve ser montado nem copiado para tentativas,
  prompts ou contextos de modelos.

## Política de contaminação

Os enunciados são identidades clássicas. É provável que versões deles e de
suas provas estejam nos dados de treinamento dos modelos. O corpus não mede
descoberta de resultados novos. Ele mede o custo e a taxa de certificação sob
orçamento fixo e o efeito de reutilizar lemas certificados, comparando as
condições A, B e C com os mesmos modelos. A contaminação afeta igualmente as
três condições, mas pode reduzir a diferença observável entre elas. Os
enunciados Lean foram escritos para este corpus, com `List` em vez de
`Finset`, para não coincidirem literalmente com os enunciados do Mathlib.

## Candidatos excluídos

Duas identidades foram testadas e ficaram fora da v1 porque nenhuma prova de
referência foi certificada no fragmento aceito pelo verificador:

- `6 · Σ_{i ≤ n} i² = n(n + 1)(2n + 1)`: o `simp only` não normaliza o
  polinômio resultante.
- `4 · Σ_{i ≤ n} i³ = (n(n + 1))²`: o `simp` esgota o limite de heartbeats.

O verificador rejeita hoje provas com `omega` (o núcleo usa o ambiente lógico
capturado antes da elaboração) e não aceita `←`, argumentos nomeados, `%` e
`∃`. Essas limitações restringem os problemas e as provas possíveis e estão
registradas como pendência no relatório de prontidão.

## Comandos

```bash
.venv/bin/python scripts/amkl_corpus.py check
.venv/bin/python scripts/amkl_corpus.py validate --lean "$AMKL_LEAN"
.venv/bin/python scripts/amkl_corpus.py view P03
```

`validate --write` regrava o relatório de validação e `freeze` regrava o
manifesto. Os dois só devem ser usados ao preparar uma nova versão do corpus.
