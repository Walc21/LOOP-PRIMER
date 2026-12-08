# Relatório técnico da AMKL no Loop Primer

- **Data** 7 de dezembro de 2026
- **Branch local** `feature/amkl`
- **Base** `amkl-experimental-base` em `5e35ef966b1c004f2fcd6227632ced590d0ce6d7`
- **Prontidão** Núcleo validado offline. Integração operacional suspensa.

A branch, a tag e o objeto de referência foram conferidos antes das edições.
A árvore de trabalho começou limpa e a verificação local de conectividade Git
passou. A `main` e a tag conservam o commit de referência. A implementação é
local e não houve execução experimental, chamada a modelo, início do Prime
Agent ou publicação no GitHub.

## Fontes e autoridade

Foram lidas as oito páginas de *LOOP-PRIMER: um modelo abstrato de agência
científica cumulativa* e as onze páginas de *Loop Primer com Biblioteca
Adaptativa de Lemas*. A solicitação do usuário definiu a autorização, as três
condições principais e o ponto de parada. Os PDFs forneceram os contratos
científicos e arquiteturais. A condição D fica como controle metodológico
adicional para o futuro estudo.

| Fonte | SHA-256 do PDF |
| --- | --- |
| Manuscrito teórico v0.1 | `430b06ca877ae50aaef56b8a753320dc7be3e2d4d23757d17095f6a25888166c` |
| Documento de contratos e biblioteca, 25 de novembro de 2026 | `5a5e5ae8f5cb30f2330e1e6254a84dce5cbf935c20e91151af1f1f48d4e28216` |

## Rastreabilidade

**Validado offline** indica teste local com evidência observável. **Parcial**
indica que há implementação para parte do requisito e explicita o que falta.
**Suspenso** identifica a integração operacional que exige revisão de
contrato.

| Requisito e origem | Implementação e evidência | Situação |
| --- | --- | --- |
| Contexto lógico identificado e certificação de enunciado fechado. Teoria §§4–5 e Contratos §4 | `amkl/Verify.lean` e `amkl/verification.py`. O kernel valida a declaração no ambiente identificado por hashes do compilador, dos imports, do verificador e da política. | Validado offline com Lean 4.28.0. |
| Rejeição de prova inválida, incompleta ou com axioma indevido. Contratos §4.1 | Elaborador com entrada restrita a termos, inspeção de incompletude, verificação explícita do kernel e coleta de axiomas alcançáveis. Testes incluem prova de tipo errado, lacuna, `sorry` transitivo, axioma transitivo, código fora da gramática e tentativa de introduzir comando em um termo. | Validado offline. |
| Correspondência do extrato com a afirmação científica e revisão independente. Contratos §§1.1, 3 e 4.1 | `amkl/evidence.py` vincula a revisão de W21/W22 consolidada por S20 ao hash do extrato, à afirmação e ao contexto. A troca do enunciado invalida o vínculo. | Validado com recibos M6 congelados de uma fixture. A emissão e a circulação das revisões ficam pendentes no runtime. |
| Admissão de lema após `REJECT` e trilha independente. Teoria §4.2 e Corolário 5.6, Contratos §§3, 5 e 8 | `amkl/library.py` e teste `FrozenReceiptIntegration`. O finalizador M10 rejeita o challenger, o lema é certificado por Lean e publicado em raiz própria. O teste compara o manifesto do champion, os eventos originais e o resultado da auditoria M13. | Validado em fixture sintética. Despacho no ciclo operacional suspenso. |
| Persistência, reabertura, dependências reais e integridade do grafo. Contratos §§4–6 | Núcleo e proveniência com identidades distintas. Ordem topológica com desempate determinístico. Dependências são extraídas do tipo e do termo elaborados, comparadas com as declaradas e revistas na reabertura. Um ramo com dependência ausente não bloqueia um ramo independente. | Validado offline. |
| Escrita concorrente, interrupção e recuperação. Contratos §5.1 | Lock exclusivo, objetos e recibos por hash, estágio recuperável, publicação atômica e sincronização durável. A troca da raiz ativa é o ponto de visibilidade. | Validados dois escritores concorrentes e uma interrupção antes da troca da raiz. Queda física de energia e ENOSPC não foram exercitados. |
| Reuso, memória de investigações e reduções conjuntivas. Teoria §§4.2 e 6, Contratos §7 | `amkl/search.py` recupera resultados por ambiente, tipo e relevância textual, mantém registros auxiliares e permite checar aplicações no Lean. O teste `test_impact_closure_plan_and_observed_transfer` compõe e certifica um resultado posterior com dependência real das duas premissas. | Validado offline para casamento de tipo elaborado e composição. Instanciações arbitrárias, varredura periódica e cobertura de domínios amplos permanecem sem validação. |
| Reativação adaptativa e orçamento. Teoria §6, Contratos §§7.1–7.3 | Índice reverso de formas elaboradas, seleção determinística e retorno ao planejador M5. Testes confirmam elegibilidade após completar as premissas e recusa abaixo do saldo ou do limite de papéis. | Planejamento validado offline. Orçamento compartilhado M12 e despacho multiagente suspensos. |
| Três condições e métricas de ablação. Teoria §§7–8, Contratos §9 e matriz do usuário | `scripts/amkl.py` expõe `baseline`, `partial` e `complete`. `amkl/metrics.py` liga observações a recibos, calcula taxa de certificação sob orçamento, reuso direto ou transitivo, aproveitamento após rejeição, fechamento de lacunas, custo e duplicação. | Seleção dos três modos verificada em prévia. Métricas de sucesso, reuso e aproveitamento verificadas em fixtures. Coleta operacional e pareamento do volume de contexto da condição D permanecem pendentes. |
| Evolução e revogação. Contratos §10.1 | Ambiente diferente produz espaço de armazenamento independente. Revogação gera nova raiz, remove descendentes dependentes, conserva a vista histórica e emite fila de revisão vinculada às origens. | Revogação e leitura histórica validadas offline. Ferramenta de migração entre ambientes e revisão automática de candidatos pendentes. |
| Preservação da trilha científica e compatibilidade de módulos. Teoria §3 e Contratos §§1–3 | A AMKL é aditiva. O leitor usa os esquemas de recibo existentes e o planejador usa o M5. O caso sintético usa os gates, o júri, o finalizador e o auditor existentes. | Validado na regressão e na fixture M6–M13. Sem demonstração em execução real. |

## Componentes e decisões

| Arquivos | Responsabilidade |
| --- | --- |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{Verify.lean,verification.py}` | Interface Lean, fingerprints de ambiente e tipo, isolamento e recibo formal. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{library.py,evidence.py}` | Certificação em lote, raiz ativa, recuperação, revogação e releitura dos recibos M6. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{search.py,metrics.py}` | Grafo de justificações, reduções independentes, prévia de impacto e métricas ligadas a recibos. |
| `.prime/agent/skills/article-loop/pyproject.toml` | Inclui `Verify.lean` nos dados do pacote existente. |
| `scripts/amkl.py` | CLI de inspeção e prévia de planejamento. |
| `control/test_amkl.py`, `control/amkl_lean_integration.py` | Contratos na regressão padrão e integração Lean explícita. |
| `PLANS.md`, `docs/decisions.md` | Plano incremental e ADR-047. |

O recibo formal registra a impressão digital da proposição elaborada, os
axiomas e as dependências diretas. A política autoriza, por padrão,
`Classical.choice`, `Quot.sound` e `propext`. Uma prova pode usar um subconjunto
da política. O Lean recebe termos como dados, sem executar comandos de arquivo
oriundos da proposta. A gramática inclui aplicações, binders, conectivos e
táticas selecionadas. A execução usa `bubblewrap` 0.12.0 neste host, com
isolamento de rede, montagem somente leitura dos insumos e limites de
subprocesso. Mudanças observadas nos arquivos do ambiente invalidam a
certificação. A revisão de escopo tem seu próprio recibo e preserva identidade
e responsabilidade científica.

O critério de duplicação é a igualdade da representação elaborada, com
normalização alfa e exclusão de metadados do elaborador. Equivalência
matemática geral exige evidência própria. O hit do índice apenas torna uma
composição elegível. O certificado resultante passa pelo mesmo contrato Lean.

## Incompatibilidade operacional e pendências

Hoje `budget.py` contabiliza toda reserva como chamada. A função
`_verify_routed` em `delivery.py` exige cardinalidade idêntica e vínculo
individual entre reservas M12 e recibos de inferência. Uma reserva Lean com
zero tokens ainda entraria na contagem de chamadas e ficaria sem o recibo de
inferência correspondente. Um orçamento paralelo deixaria de compartilhar
o saldo, em conflito com os contratos §3 e §7.2. A integração foi suspensa
nesse ponto. O M12 e o M13 conservam os critérios anteriores.

A retomada requer um contrato para trabalho local no ledger, com contabilidade
compartilhada e evidência própria, revalidado pelo M13. A integração
subsequente precisa vincular a raiz e o champion ativos em cada tarefa, ligar
admissão e revisão aos pontos autorizados de M6–M10, instalar o impacto no
planejamento efetivo do M00 e exercitar STOP, pausa, tempo e concorrência no
ciclo integrado. O desenho experimental ainda requer unidade e limite de
custo pré-fixados, tarefas e sementes pareadas, isolamento entre histórias,
protocolo de transferência e controle de volume igual para D.

O verificador aceita um subconjunto explícito da linguagem de termos Lean.
A validação usou o Lean 4.28.0, imports da base e um módulo adversarial local.
Há um limite de 16 KiB por termo e de 32 declarações por invocação, incluindo
o fecho de dependências. O tempo padrão por invocação é de 30 segundos.
A adequação da gramática para certificados amplos de Mathlib, incluindo o
exemplo sobre vetores reais do documento de contratos, está pendente. O
isolamento foi exercitado neste host Linux. Outros ambientes e ferramentas
de migração requerem validação própria.

## Seleção dos modos

Use um diretório canônico com a instalação local do Lean em `AMKL_LEAN`. A
prévia lê as raízes selecionadas e escreve JSON no terminal. Use um
identificador de biblioteca próprio por condição e por fluxo independente.

```bash
.venv/bin/python scripts/amkl.py --lean-toolchain "$AMKL_LEAN" --library-id amkl-a plan --mode baseline --cycle 1
.venv/bin/python scripts/amkl.py --lean-toolchain "$AMKL_LEAN" --library-id amkl-b plan --mode partial  --cycle 1
.venv/bin/python scripts/amkl.py --lean-toolchain "$AMKL_LEAN" --library-id amkl-c plan --mode complete --cycle 1
```

| Modo | Biblioteca disponível para tarefas | Ativação por impacto da biblioteca |
| --- | --- | --- |
| `baseline` | Desativada | Desativada |
| `partial` | Ativada | Desativada |
| `complete` | Ativada | Ativada |

Em `complete`, identificadores de redução validada entram por `--reduction`.
`--since` seleciona o cursor de publicação e `--available-seconds` limita a
prévia de alocações adicionais. `--coverage` revisita as reduções informadas
na vista ativa. `status` expõe a identidade do ambiente e o estado da biblioteca.
Perfis de execução real dependem da integração pendente e de autorização
posterior.

## Validação e commits

| Verificação | Resultado |
| --- | --- |
| Regressão da base M0–M14 | 590 casos em 378,238 s. 589 aprovados, 1 ignorado no M6 e 0 falhas. |
| Regressão da branch M0–M14 e AMKL | 595 casos em 360,906 s. 594 aprovados, 1 ignorado no M6 e 0 falhas. Inclui cinco testes unitários novos. |
| Integração explícita com Lean 4.28.0 | 11 testes aprovados, 0 ignorados e 0 falhas. O caso M6–M13 também foi reexecutado com a comparação integral da auditoria antes e depois da admissão. |
| Inspeção estática e sintaxe | `git diff --check` e `compileall` passaram. O analisador da skill Lean registrou zero ocorrências de `sorry` em `Verify.lean`. |
| Prévia experimental | As três configurações foram selecionadas pela CLI e emitiram as combinações de biblioteca e reativação previstas. |

Em uma checagem reproduzível, `AMKL.AddZero` demonstrou
`∀ (n : Nat), n + 0 = n`. `AMKL.Follow` demonstrou a mesma proposição com
outra variável ligada e usou `AMKL.AddZero` no termo aceito pelo kernel.
As duas provas registraram lista vazia de axiomas. A dependência direta
registrada para `AMKL.Follow` foi `AMKL.AddZero`.

| Identidade da checagem | SHA-256 |
| --- | --- |
| Ambiente lógico | `6619d5c152538e438d36c198ba7d229176be3f94439b59625d981446e6da6a9d` |
| Executável Lean | `3e0d0d3d801675359f2d4cf9815bfdb417b20b92fdd9d48b3b14c95bbae28bbf` |
| Tipo elaborado das duas provas | `465a98132c833bfc604a99f05c0f816f25b7513116bc0d6751ce11a2f4b52e14` |

Comandos de reprodução offline, a partir da raiz do repositório.

```bash
.venv/bin/python -m unittest discover -s control -p 'test_*.py' -q
PYTHONPATH=.prime/agent/skills/article-loop/src AMKL_TEST_LEAN_TOOLCHAIN="$AMKL_LEAN" \
  .venv/bin/python -m unittest control.amkl_lean_integration -v
```

O caso ignorado continua sendo
`OfficialM6SmokeTests.test_frozen_real_attempts_remain_byte_for_byte_unchanged`.
Os dois diretórios de tentativas históricas exigidos estão ausentes no checkout.
O teste complementar de preservação passou. A preservação dos bytes daquelas
duas tentativas específicas segue sem verificação. Os testes preexistentes e
suas condições de aceitação foram mantidos.

| Commit local | Entrega |
| --- | --- |
| `48a902a4ee203d1429102ea3e10d82f189e39505` | Verificador Lean isolado e testes formais iniciais. |
| `ced8a67e41c2a2f7047ffcbe320a2fdec07f30cb` | Biblioteca transacional, recibos, revogação e recuperação. |
| `888ee911bf28217946f6199a14f8b0ab20ac849e` | Vínculo M6, planejamento M5, composição, métricas e prévias. |

A liberação para o estudo comparativo permanece condicionada à integração
operacional e à autorização explícita do usuário.
