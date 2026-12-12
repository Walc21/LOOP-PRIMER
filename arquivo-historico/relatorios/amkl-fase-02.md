# AMKL — fase 2/5 · Agência matemática cumulativa

## Ambiente e integridade

O trabalho partiu de `19884dec86e51ea02a3568b59f742708fbf2fdc4` na
branch local `feature/amkl`. A `main`, a referência local
`origin/main` e a tag `amkl-experimental-base` apontam para
`5e35ef966b1c004f2fcd6227632ced590d0ce6d7`. O relatório da auditoria
já estava fora do índice e conservou o SHA-256
`1f588bc9ee13443a3782afaa2539799c4fe48ca8c301881ec12bcd8cb533f062`.
O corpus, os relatórios de certificação, o protocolo v1, os backups e
as evidências anteriores foram preservados.
[Auditoria independente](auditoria-independente-amkl.md) · [Fase 1](amkl-fase-01.md)

O verificador executou Lean 4.28.0 real, build
`7e01a1bf5c70fc6167d49c345d3bf80596e9a79b`, com a mesma identidade
formal da fase 1. A integração usou respostas determinísticas nos
pontos de inferência, uma nova raiz descartável e a semente 102 nas
duas condições. O consumo de créditos foi zero.

## Correções

| Achado | Classificação | Resultado |
|---|---|---|
| P1-01 · Reativação adaptativa | **RESOLVIDO** | Em P03, C atribuiu uma redução a W31 já ativo e voltou a atribuí-la por cobertura periódica. B recebeu os mesmos lemas e registrou zero reduções. |
| P1-02 · Transferência encadeada | **RESOLVIDO** | O M13 validou P01 → P02 → P03 em B e C, com dois ciclos por célula e reaproveitamento de conhecimento certificado. |
| P2-02 · Memória auxiliar e recuperação | RESOLVIDO | Investigações com proveniência, instanciação confirmada pelo kernel e cobertura periódica limitada pelo saldo. |
| P2-04 · Persistência e recuperação | RESOLVIDO | Resultado por submissão vinculado à entrada e ao pai. Reabertura por SHA-256, reconciliação do ledger e diagnóstico separado das dependências. |

### P1-01 · Reativação adaptativa

O protocolo v2 registra a especialização do quadrado de uma soma
em P03, usando P02, e o deslocamento de uma soma de naturais em P10,
usando P09. As implicações foram aceitas pelo Lean. O planejador usa
os enunciados públicos e só entrega o termo composto à tarefa M6
quando todas as premissas da rota estão disponíveis. A origem
matemática da rota está registrada no protocolo. A prova resultante
segue pela revisão de escopo e pela admissão formal ordinárias.
[Protocolo v2](../../experiments/amkl-protocol-v2/protocol.json)

Em C/P03, W31 já estava ativo no primeiro ciclo e recebeu a
redução com a instância `fun n => AMKL.Square n 2` de P02. O
plano do segundo ciclo registrou a atribuição por cobertura
periódica. No primeiro ciclo, W31 estava em `RUN` e recebeu os
mesmos três lemas em ambas as condições. A tarefa de B registrou
zero reduções prontas e a de C registrou uma. A sonda de premissa
rejeitada confirmou que o planejador mantém a redução pendente
até obter um recibo válido.

### P1-02 · Transferência encadeada

Cada célula vincula protocolo, condição, semente, posição e teto de
ciclos à configuração autorizada. A semente fixa a tentativa irmã,
a execução, o ciclo final, o hash do evento e a raiz da biblioteca.
O M13 reaplica a auditoria de cada elo. O destino instala somente a
vista certificada e seu histórico por conteúdo, incluindo
dependências e recibos. A rejeição científica conserva os lemas
já certificados. A transferência ocupa o início do ciclo 0,
e o ciclo 1 recebe a vista local publicada pelo ciclo anterior.
[Transferência](../../.prime/agent/skills/article-loop/src/article_loop/amkl/transfer.py)

Nas duas condições, o M13 validou os dois ciclos de P01, P02 e
P03. As seis células terminaram com disposição final `REJECT`.
Em cada cadeia, a raiz final de P01 entrou em P02 e a raiz final
de P02 entrou em P03. O lema de P01 permaneceu disponível, e os
dois certificados de P03 em cada condição registraram
`AMKL.Square` de P02 como dependência, com o SHA-256
`4ac9c3847e5233eb29ae9604f5a674b54b0d4ffe875016c24c8d3d3cc87175a3`.
A auditoria confirmou o inventário das origens após as
transferências e reabriu as sementes com a execução do Lean
bloqueada. Os casos adversariais recusaram condição e semente
distintas, raiz e hash de evento adulterados e um recibo
corrompido em C/P01 durante a auditoria de C/P03.

### P2-02 · Memória auxiliar e recuperação

Em B e C, o fluxo M6 registra tentativas revisadas, extratos sem
revisão, falhas e bloqueios. Uma prova certificada da negação pode
gerar uma anotação de refutação. O histórico auxiliar é separado dos
lemas e o próximo ciclo recebe até três anotações do mesmo produtor.
C também registra hipóteses sobre reduções e estratégias de aplicação.
Uma anotação não pode satisfazer uma premissa.

A busca prefere o tipo elaborado exato. Na ausência de um tipo exato
e com um molde de aplicação declarado, ela procura até três lemas por
premissa, prioriza o enunciado de origem e submete até duas aplicações
por ciclo ao Lean sob o ledger M12. A cobertura nos ciclos ímpares
pode atribuir uma rota já disponível fora do conjunto de mudanças
recentes. As atribuições respeitam o saldo de planejamento e o limite
de uma por produtor e por família. A cobertura periódica pode
acrescentar até uma atribuição. Uma aplicação reprovada deixou sua
premissa pendente na sonda adversarial.
[Busca e agenda](../../.prime/agent/skills/article-loop/src/article_loop/amkl/search.py)

### P2-04 · Persistência e recuperação

A admissão grava um resultado por submissão antes de materializar o
recibo e o manifesto. O estágio vincula ambiente, base, autoridade,
submissão, pai e dependências. Sua releitura valida o objeto por
SHA-256. O ponteiro ativo só muda depois que a vista completa é
validada. O grafo diferencia ausência, rejeição, indisponibilidade,
ciclo e espera por outra dependência bloqueada.

Os testes injetaram falta de espaço antes do recibo imutável, antes
da mudança do ponteiro e depois da publicação do ponteiro. Também
alteraram um resultado de estágio. Em outra sequência, o Lean
terminou e o recibo foi gravado, a reconciliação foi interrompida, a
publicação foi interrompida após o estágio e a retomada concluiu com
uma única operação formal e nenhuma reserva em aberto. As retomadas
com resultado durável foram exercitadas com nova execução do Lean
explicitamente bloqueada.
[Admissão](../../.prime/agent/skills/article-loop/src/article_loop/amkl/library.py)

## Validação direcionada

Execute da raiz do repositório, apontando a variável para a instalação
local do Lean 4.28.0. A integração do runner também usa `pdflatex`.

```bash
export AMKL_TEST_LEAN_TOOLCHAIN="$HOME/.elan/toolchains/leanprover--lean4---v4.28.0"
export PYTHONPATH=".prime/agent/skills/article-loop/src"

.venv/bin/python -m unittest -v control.amkl_cumulative_integration
.venv/bin/python -m unittest -v control.test_amkl_formal_budget \
  control.amkl_lean_integration.LibraryIntegration
.venv/bin/python -m unittest -v control.test_amkl control.test_amkl_experiment \
  control.amkl_operational_integration control.amkl_attestation_integration \
  control.amkl_continuity_integration
.venv/bin/python -m unittest -v control.amkl_corpus_integration \
  control.amkl_lean_integration.LeanKernelIntegration \
  control.test_m7_math_attestation control.test_claim_revalidation
```

- **16 testes** de orçamento e biblioteca passaram após a mudança
  de persistência, incluindo ENOSPC, adulteração, concorrência,
  dependências e recuperação com Lean real.
- **23 testes** da fase 1 passaram. As 17 soluções de referência
  reproduziram o relatório versionado, e a suíte direcionada manteve
  as recusas por axiomas, sintaxe proibida, atestação inválida e
  alteração semântica de fonte.
- Na retomada, **quatro testes direcionados** passaram. Eles cobriram
  a validação de instâncias sem atribuição prematura, as dependências
  ausentes ou rejeitadas, a reconciliação com Lean real e o isolamento
  por condição, semente e ordem do protocolo.
- A **integração pareada de ponta a ponta passou** com seis células
  e doze ciclos. Em P03, o M13 reconciliou 23 chamadas roteadas
  simuladas em cada condição e 4 operações Lean em B contra 8 em C.
- Os testes da cadeia usam o runner normal, com a descoberta e a
  inferência de modelos substituídas localmente. A política M7 da
  fixture registra antes da execução os hashes das duas árvores
  editoriais efetivamente usadas. Os gates, o ledger e o M13 são os
  da aplicação. [Integração reproduzível](../../control/amkl_cumulative_integration.py)

## Limitações residuais

- As reduções pré-registradas cobrem P03 e P10. A aquisição efetiva
  depende de uma prova que passe pelo escopo e pelo kernel. A busca
  por instanciações usa moldes finitos e um limite de candidatos.
- A cadeia recebe explicitamente a semente de uma origem já
  concluída. As posições são crescentes, com saltos permitidos
  para subconjuntos do corpus. O checkpoint de gate M7 conserva sua
  evidência local, mas segue sem autorização para transferência.
- A validade de um enunciado Lean como formalização do manuscrito
  continua sujeita à revisão de fidelidade e aos hashes de fonte da
  fase 1. Os testes medem operação e integridade com respostas
  determinísticas. A eficácia científica com modelos permanece
  sem medição.
- A recuperação direta começa quando existe estágio durável. Para
  despacho M12 com consumo ambíguo e sem recibo recuperável, a
  execução continua bloqueada.
- A regressão global e a auditoria integral ficaram fora da fase.

## Commits e Git

- `a5a8d30` registrou o plano e o ADR-054.
- `73e1f97` documentou a reutilização da identidade dos arquivos Lean.
- `9cff638` introduziu a recuperação por submissão e o diagnóstico do grafo.
- `04083f7` reutilizou hashes do ambiente Lean no mesmo processo,
  com invalidação por identidade e metadados do arquivo. A identidade
  lógica e os hashes das certificações permaneceram os mesmos.
- `970b64d` vinculou os objetos de estágio por digest de conteúdo.
- `34afd95` integrou protocolo, reduções, memória, runner e auditoria
  da cadeia.
- `82978c2` e `9e8c6e3` limitaram o reaproveitamento do inventário
  Lean a uma auditoria somente leitura e incluíram a conferência
  dos arquivos e do harness na saída.
- `e3629fd` pareou as cadeias de B e C com a mesma semente e
  acrescentou verificações sobre as entradas de W31, as dependências
  dos certificados e a contagem de chamadas.

O commit desta entrega pode ser consultado com
`git log -1 --format=%H -- docs/amkl-fase-02.md`.
Os commits ficaram locais em `feature/amkl`, e a `main` e a tag de
referência conservaram seus hashes. O relatório independente preexistente
ficou fora do índice Git.
