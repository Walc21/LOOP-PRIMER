<div align="center">

# 🔬 LOOP-PRIMER
### Agência científica cumulativa para manuscritos, provas Lean e conhecimento matemático auditável.

[![Scorecard supply-chain security](https://github.com/Walc21/LOOP-PRIMER/actions/workflows/scorecard.yml/badge.svg)](https://github.com/Walc21/LOOP-PRIMER/actions/workflows/scorecard.yml)
[![CodeQL](https://github.com/Walc21/LOOP-PRIMER/actions/workflows/codeql.yml/badge.svg?event=push)](https://github.com/Walc21/LOOP-PRIMER/actions/workflows/codeql.yml)
[![CI Suite](https://github.com/Walc21/LOOP-PRIMER/actions/workflows/ci.yml/badge.svg)](https://github.com/Walc21/LOOP-PRIMER/actions/workflows/ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)](.github/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Architecture: RLM](https://img.shields.io/badge/Architecture-RLM%20(Max%20Depth%202)-purple.svg)](docs/architecture.md)
[![Agents: 21 + 8 Roles](https://img.shields.io/badge/Agents-21%20Base%20%2B%208%20Extension%20Roles-orange.svg)](docs/architecture.md#catálogo-exato-de-21-papéis)
[![Verification: Deterministic Gates](https://img.shields.io/badge/Verification-13%20Deterministic%20Gates-red.svg)](docs/decisions.md)

<p align="center">
  <b>Trabalho científico especializado sob estado canônico, evidência verificável e admissão fail-closed.</b>
</p>

</div>

Para começar uma nova run, use o [runbook local](docs/runbook.md) e os
[templates de entrada](docs/templates-entrada.md).

> **MVP local demonstrado de ponta a ponta.** O LOOP-PRIMER recebeu um artigo
> sintético, gerou e avaliou uma revisão, aplicou uma decisão e concluiu o
> ciclo em `CYCLE_COMPLETE` com auditoria aprovada. Foram **12 chamadas reais
> no Ollama**, **13 gates aprovados**, decisão **`REJECT`** e custo externo
> zero em **2 min 32 s**. [Roteiro da demonstração](docs/demo-mvp-local.md) ·
> [Auditoria](arquivo-historico/evidencias-versionadas/local-qwen-mvp/audit.json) ·
> [Registros e artefatos](arquivo-historico/evidencias-versionadas/local-qwen-mvp/README.md)

> **Revisão de TeX com modelos remotos demonstrada.** Uma run real pelo
> OmniRoute partiu de uma questão de matemática sem solução e fez **8 ciclos**
> e **5 promoções de champion**. Ela criou tarefas durante a execução,
> acrescentou assuntos relacionados com citação e parou sozinha com o texto
> saturado. [Evidência no ADR-138](docs/decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60)

> **Estado estrutural:** os marcos M0–M14 estão implementados e validados
> offline dentro de seus contratos. Isso não habilita por si só modelo, Prime
> Agent, provedor, API paga ou ciclo científico real. Em novas tentativas, o
> comando explícito de início aciona o preflight e vincula a execução ao
> plano, à rota e aos limites técnicos. [ADR-079](docs/decisions.md#adr-079--início-direto-e-remoção-dos-tetos-financeiros)

## Sumário

- [Demonstração real de ponta a ponta](#demonstração-real-de-ponta-a-ponta)
- [Visão geral executiva](#visão-geral-executiva)
- [O que o sistema faz — e o que ele não afirma fazer](#o-que-o-sistema-faz--e-o-que-ele-não-afirma-fazer)
- [Mapa arquitetural](#mapa-arquitetural)
- [Conhecimento matemático adaptativo](#conhecimento-matemático-adaptativo)
- [Princípios e contratos não negociáveis](#princípios-e-contratos-não-negociáveis)
- [Ciclo de vida e máquina de estados](#ciclo-de-vida-e-máquina-de-estados)
- [Agentes, departamentos e workers](#agentes-departamentos-e-workers)
- [Fluxo completo de uma tarefa](#fluxo-completo-de-uma-tarefa)
- [Fonte científica e M3](#fonte-científica-e-m3)
- [M6 e execução limitada de uma tarefa](#m6-e-execução-limitada-de-uma-tarefa)
- [Inferência roteada e envelopes confiáveis](#inferência-roteada-e-envelopes-confiáveis)
- [Estado, evidências e observabilidade](#estado-evidências-e-observabilidade)
- [Gates, avaliação, júri e decisão](#gates-avaliação-júri-e-decisão)
- [Centro de Controle local](#centro-de-controle-local)
  - [Centro de Controle da CLI (`loop-primer`)](#centro-de-controle-da-cli-loop-primer)
    - [Modelos do OmniRoute](#modelos-do-omniroute)
    - [Escolha de arquivos](#escolha-de-arquivos)
- [Configuração e política](#configuração-e-política)
- [Operação segura](#operação-segura)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Estado atual de prontidão](#estado-atual-de-prontidão)
- [Navegação para documentos internos](#navegação-para-documentos-internos)
- [Contribuição e limites para agentes](#contribuição-e-limites-para-agentes)

---

## Demonstração real de ponta a ponta

A execução de demonstração começou com um PDF sintético de uma página e sua
fonte LaTeX. Cinco propostas do produtor formaram o candidato. Depois dos
13 gates, o Qwen2.5 1.5B Instruct emitiu seis pareceres cegos nas duas ordens
de apresentação e um meta-parecer. O sistema aplicou `REJECT` porque o
critério matemático do júri ficou reprovado. A verificação aritmética local
havia passado. A auditoria executada em um processo separado confirmou a
decisão, os 12 recibos reconciliados e a preservação do PDF original.

| Resultado observado | Evidência |
|---|---|
| Estado final `CYCLE_COMPLETE` e auditoria `pass` | [Resultado da run](arquivo-historico/evidencias-versionadas/local-qwen-mvp/outcome.json) |
| Artigo original e revisão | [PDF](arquivo-historico/evidencias-versionadas/local-qwen-mvp/artigo-original.pdf), [fonte revisada](arquivo-historico/evidencias-versionadas/local-qwen-mvp/revisado.tex) |
| Decisão aplicada `REJECT` | [Decisão](arquivo-historico/evidencias-versionadas/local-qwen-mvp/decision.json), [referência publicada](arquivo-historico/evidencias-versionadas/local-qwen-mvp/rejection-reference.json) |
| Histórico de quatro tentativas, com eventos, pareceres e recibos | [Registros para download](arquivo-historico/evidencias-versionadas/local-qwen-mvp/registros-qwen.zip), [hashes SHA-256](arquivo-historico/evidencias-versionadas/local-qwen-mvp/SHA256SUMS) |

A demonstração estabelece que o fluxo completo funciona com inferência local
para esse artigo sintético. A execução usa a mesma família de modelo nos três
papéis de júri e registra essa diversidade reduzida.

Uma segunda demonstração usou o `loop-primer` com modelos remotos pelo OmniRoute,
em 26 de dezembro de 2026. A entrada era um LaTeX só com o enunciado: listar os
triângulos retângulos inteiros de perímetro 2520.

| Ciclo | Resultado observado |
|---|---|
| 0 | O júri preferiu a candidata, mas ela perdeu em apresentação: `ARCHIVE_PARETO`. |
| 1 | `PROMOTE` da solução completa: 12 triângulos, com área máxima 272160. |
| 2 | Nenhuma melhoria incorporada. O texto foi considerado saturado. |
| 3 | `PROMOTE` da expansão do S60, com duas fontes de periódicos. |
| 4 e 5 | `PROMOTE` de ajustes no texto expandido, com tarefas criadas pelo S70. |
| 6 | `PROMOTE` de mais um ajuste, já sem tarefa aberta. |
| 7 | `REJECT` e parada por `document_saturated`. |

A lista, a área máxima e as contagens da expansão foram conferidas por força
bruta fora do LOOP. Essa run usou `--saturation-cycles 1 --max-expansions 1`,
limites menores que o padrão. Os artefatos ficam no `runtime/` local, fora do
Git; o [ADR-138](docs/decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60)
registra as três tentativas feitas, duas delas interrompidas pelo operador.

## Visão geral executiva

O **LOOP-PRIMER** é um sistema arquitetural para organizar revisão, refinamento,
avaliação e decisão sobre manuscritos científicos — com ênfase atual em fontes
LaTeX e PDF — de forma local, reproduzível e auditável. Ele trata o trabalho
científico como uma sequência de propostas especializadas submetidas a
contratos de identidade, proveniência, estado, orçamento, validação e decisão.

O problema central não é apenas “obter uma resposta de um modelo”. É impedir
que uma resposta não rastreável se torne, por acidente, estado científico. Para
isso, o sistema separa três responsabilidades:

1. **Papéis especializados propõem conteúdo e evidência.** M00 coordena e
   sintetiza; departamentos e workers recebem tarefas fechadas e produzem
   propostas estruturadas. Na revisão de TeX, também podem pedir trabalho a
   outro papel, dentro de um contrato de tarefa.
2. **O LOOP controla o protocolo.** Identidade de run, ciclo, papel, política,
   orçamento, hashes, receipts, transições e decisões são derivados ou
   validados localmente; não são delegados ao modelo. A pesquisa de assuntos
   relacionados também é feita pelo LOOP, nunca por um papel.
3. **Componentes canônicos aplicam efeitos.** Apenas merge, gates, política e
   finalizador, em suas fases próprias, podem construir challenger, validar,
   decidir destino e publicar uma disposição.

Essa separação permite testar a arquitetura sem chamar um modelo e permite, sob
autorização específica, admitir uma inferência limitada sem converter o backend
em autoridade do sistema. Uma arquitetura pronta e uma suíte offline aprovada
demonstram contratos e comportamento estrutural; não demonstram que um artigo
real foi melhorado, que um modelo está disponível ou que uma conclusão
científica é verdadeira.

No vocabulário dos contratos públicos, M10 publica uma **canonical, content-addressed `Decision`**;
as **M10 CLIs are operational** somente dentro das fronteiras fail-closed documentadas.

## O que o sistema faz — e o que ele não afirma fazer

| Tema | O que o sistema suporta estruturalmente | O que não deve ser inferido |
|---|---|---|
| Ingestão e preservação | Identificação por SHA-256, congelamento do PDF, inspeção conservadora de fonte opcional e derivados separados. | Que extração, OCR, reconstrução ou compilação provam equivalência matemática com o original. |
| Validação determinística | Schemas fechados, invariantes de estado, contenção de paths, hashes e gates locais versionados. | Que um gate prova qualquer propriedade além de seu verificador. |
| Papéis especializados | Topologia de 21 papéis de base e 8 de extensão, tarefas focais, ativação esparsa e propostas estruturadas. | Que um agente pode alterar champion, decidir promoção ou ampliar sua própria autoridade. |
| Tarefas dinâmicas | Pedidos ligados a um trecho literal, com papel, objetivo e condição de aceite, conferidos e registrados pelo LOOP. | Que uma tarefa `resolved` prova que o trecho está correto. |
| Expansão por assuntos relacionados | Detecção de texto saturado, pesquisa pelo gateway, evidência congelada e citações conferidas. | Que “saturado” quer dizer completo ou correto, ou que a fonte foi lida por inteiro: a revisão usa o trecho do buscador. |
| Execução roteada | Registry, router, admissão, backend limitado, output durável, receipt e reconciliação. | Que existe target ativo, ou que disponibilidade, autorização ou confiabilidade de um modelo já foram demonstradas. |
| Orçamento | Reserva anterior ao consumo, limites em múltiplos níveis, reconciliação e preservação de `UNCERTAIN`. | Que falha, timeout ou ambiguidade devolvem saldo, autorizam retry ou escolhem fallback automaticamente. |
| Gates e júri | Treze gates M7, comparação cega, rubrica versionada, meta-review e veto matemático. | Que pontuação ou consenso substituem avaliação humana ou certificam verdade científica geral. |
| Decisão e Pareto | Política fechada, `Decision` content-addressed, relação Pareto e finalização transacional. | Que o modelo escolhe livremente a ação ou que Pareto equivale a “melhor artigo” em sentido absoluto. |
| Centro de Controle | Projeções locais, SSE, controles canônicos e editor tipado allowlisted. | Que a interface expõe shell, executa ação arbitrária ou habilita inferência ao ser aberta. |
| Execução com inferência real | Um ciclo sintético local concluído e auditado, sob admissão e orçamento por tentativa. | Que qualquer manuscrito ou configuração nova terá o mesmo desfecho. |
| Qualidade científica | Evidência estruturada, revisão por dimensões e rastreabilidade de decisões. | Que há garantia de correção, qualidade, novidade, publicação ou aceitação por pares. |

A **AMKL** integra o planejamento e a verificação ao ciclo do manuscrito. Sua biblioteca certificada tem raiz própria e recibos verificáveis. A disposição de um manuscrito e a admissão matemática são efeitos distintos.

## Mapa arquitetural

O desenho é contract-first: camadas inferiores preservam fonte e estado;
camadas intermediárias organizam trabalho e, quando autorizado, inferência;
camadas superiores validam, decidem e publicam efeitos. Observabilidade projeta
evidência já confirmada, sem se tornar uma segunda fonte de verdade.

```mermaid
flowchart TB
    A["Entrada e evidência de fonte<br/>PDF, fonte opcional, SHA-256"]
    B["Orquestração e estado canônico<br/>event log, snapshots, locks"]
    C["Planejamento e papéis<br/>M00, ativação, AgentTask"]
    X["Extensões do ciclo<br/>S70: tarefas · S60: assuntos relacionados"]
    D["Workers especializados<br/>propostas e evidência"]
    E["Inferência roteada<br/>router, orçamento, backend, receipt"]
    F["Validação, gates e júri<br/>schemas, 13 gates, avaliação cega"]
    G["Decisão e finalização<br/>Decision, Pareto, finalizador"]
    H["Observabilidade e Centro de Controle<br/>projeções, SSE, auditoria local"]

    A --> B --> C --> D
    C -.->|revisão de TeX| X
    X -.->|ordens de serviço e fontes congeladas| D
    G -.->|texto saturado| X
    D -.->|quando autorizada| E
    D --> F
    E --> F --> G --> B
    D --> K["AMKL: provas, revisão e biblioteca certificada"]
    K --> C
    K -.->|atestação independente| F
    B -.->|somente leitura| H
    G -.->|estado confirmado| H
```

### Camadas e responsabilidades

| Camada | Responsabilidade canônica | Principais contratos |
|---|---|---|
| Entrada e fonte | Congelar a entrada, registrar identidade e produzir derivados verificáveis. | `input/inbox/`, M3, `SOURCE_READY`, manifests e SHA-256. |
| Estado durável | Aceitar somente transições válidas e conservar histórico recuperável. | Event log encadeado, snapshots derivados, locks e idempotência. |
| Planejamento | Selecionar escopo, modo e dependências sem executar trabalho especulativo. | Blackboard, grafo de impacto, view fechada e `AgentTask`. |
| Organização de papéis | Distribuir análise entre M00, cinco departamentos e quinze workers. | Catálogo versionado em `config/roles/` e profundidade máxima 2. |
| Extensões do ciclo | Criar e fechar tarefas durante a execução e expandir o texto saturado. | `task_requests`, `task_closures`, `research_queries`, `related_topics` e a política congelada da tentativa. |
| Execução | Admitir uma fronteira consumidora apenas após rota, orçamento e contexto válidos. | M6, M12, M12.5, M12.5.1, output e `InferenceReceipt`. |
| Síntese e validação | Consolidar propostas, construir challenger imutável e testar propriedades programadas. | `DepartmentPacket`, merge isolado, `GateReport` e schemas. |
| Avaliação e diagnóstico | Comparar candidatos cegamente, aplicar rubrica e classificar evolução. | `JuryVerdict`, meta-veredito, avaliação e diagnóstico. |
| Decisão e disposição | Escolher ação por política fechada e aplicá-la sem mudar conteúdo avaliado. | `Decision`, finalizador, champion, Pareto e rejected. |
| Observabilidade e controle | Projetar estado, orçamento e erros; solicitar apenas operações canônicas. | Status, logs allowlisted, SSE e ledger separado da Central. |

## Conhecimento matemático adaptativo

A AMKL transforma resultados formais submetidos pelos papéis em objetos reutilizáveis sob uma identidade de ambiente. Uma proposta permanece sujeita à revisão de escopo e à verificação local. O merge canônico, os gates, o júri cego e M10 determinam a disposição do challenger.

```mermaid
flowchart LR
 P[Planejamento M5] --> V[Vista e tarefas M6] --> W[Workers]
 W --> R[Revisão de escopo] --> A[Admissão AMKL]
 W --> L[Lean isolado] --> A
 A --> B[Raiz certificada] --> V
 W --> M[Merge canônico] --> G[Gates M7] --> J[Júri M8] --> D[Decisão M10]
 L -. atestação independente .-> G
```

### Estado e transições

Considere \(S_t=(M_t,\mathcal L_t,E_t,B_t)\), onde \(M_t\) é o manuscrito canônico, \(\mathcal L_t\) a raiz ativa da biblioteca, \(E_t\) os eventos e recibos e \(B_t\) o saldo de orçamento. A notação resume a implementação. O planejamento seleciona uma vista \(V_t=\operatorname{retrieve}(\mathcal L_t,\text{contexto}_t)\) segundo condição, limites e permissões. A biblioteca pode publicar uma nova raiz após revisão e verificação formal. A decisão canônica determina o destino do manuscrito. Uma rejeição pode conservar \(M_{t+1}=M_t\) enquanto \(\mathcal L_{t+1}\) contém conhecimento adicional certificado localmente. Nenhuma dessas transições garante melhora científica global.

```mermaid
flowchart LR
 M0[Champion do ciclo atual] --> C[Challenger] --> D{Decisão M10}
 D -->|PROMOTE| B[Challenger vira Champion]
 D -->|Arquivo Pareto, rejeição ou continuação| A[Champion atual é mantido]
 B --> V[Auditoria M13]
 A --> V
 V -->|Próximo ciclo previsto no plano| R[Revalidar claims e planejar em M5]
 V -.->|Texto saturado, com expansão disponível| X[Ciclo de expansão S60 e S20]
 X -.-> C
 L[Raiz AMKL publicada] --> R
 D -->|Pausa, julgamento extra ou encerramento| E[Saída ou checkpoint]
```

O próximo ciclo planejado começa com o Champion vigente, identificado pelo
ponteiro canônico (ou pelo baseline de M3 se nunca houve promoção). A
revalidação vincula as claims à versão que será usada por M5. O PDF original
continua sendo a evidência de origem. Os limites do plano e o STOP se aplicam
à continuação. O perfil de apêndice certificado do ADR-089 admite um ciclo
por tentativa.

Na revisão de TeX com a pesquisa ligada, os ciclos quietos também contam. Quando
o texto satura, o ciclo seguinte é de expansão: trabalham só S60 e S20. Se o texto
satura de novo depois da última expansão permitida, a run encerra com
`document_saturated` ([ADR-138](docs/decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60)).

### Lema, certificação e dependências

Cada submissão vincula enunciado, termo, origem e ambiente. O núcleo endereçado por hash distingue identidade matemática e proveniência. A admissão exige revisão aplicável e recibo formal aceito no ambiente fixado. Dependências são identificadas e verificadas. Rejeição, pendência e indisponibilidade permanecem visíveis.

```mermaid
flowchart LR
 S[Submissão] --> R[Revisão de escopo] --> A{Admissão}
 S --> T[Tipo e termo] --> K[Kernel Lean em sandbox] --> F[Recibo de tipo axiomas e dependências] --> A
 A -->|aprovada| L[Objeto e raiz imutável]
 A -->|pendente ou rejeitada| Q[Evidência preservada]
```

```mermaid
flowchart BT
 A[Lema certificado A] --> C[Lema C]
 B[Lema certificado B] --> C
 C --> D[Composição proposta] --> V[Verificação independente Lean]
```

Lean verifica a declaração fechada no ambiente e política de axiomas registrados. Inspeção de tipo não equivale a prova do alvo. A atestação de correção do manuscrito exige vínculo entre afirmação, fonte, tipo elaborado e evidência aplicável. Consulte [ADR-047 a ADR-050](docs/decisions.md#adr-047--camada-de-conhecimento-matemático-adaptativo) e a [fase 1](arquivo-historico/relatorios/amkl-fase-01.md).

### Recuperação, reativação e transferência

A biblioteca possui objetos endereçados por hash e raízes versionadas. O planejamento recupera lemas por contexto e entrega vistas fechadas aos papéis. No modo completo, reduções públicas verificáveis podem orientar reativação dentro dos limites M5. Hipóteses e estratégias têm memória própria, separada da biblioteca certificada.

```mermaid
flowchart LR
 O[Objetos por hash] --> R[Raiz certificada] --> S[Seleção por contexto] --> V[Vista fechada M6] --> W[Papel autorizado] --> P[Proposta] --> O
```

```mermaid
flowchart LR
 A[Problema de origem] --> M[Auditoria M13] -->|origem e raiz verificadas| I[Importação por hash] --> B[Nova tentativa isolada] --> V[Vista inicial]
```

A transferência depende de configuração e origem auditável. O baseline não carrega vista da biblioteca. As condições experimentais são A `baseline`, B `partial` e C `complete`. A comparação exige protocolo, orçamento, isolamento e tratamento de faltantes. O estudo material atual fixa modelos Ollama locais. Veja [ADR-052 e ADR-054](docs/decisions.md#adr-052--condições-experimentais-isoladas-e-métricas-pareadas-da-amkl) e o [corpus](experiments/amkl-corpus-v1/README.md).

### Inferência, orçamento e auditoria

```mermaid
flowchart LR
 P[Plano e política] --> C[Pré-condições e STOP] --> R[Reserva M12] --> I[Admissão] --> B[Backend]
 B --> E[Resposta e receipt] --> X[Reconciliação] --> A[Auditoria M13]
 B -->|consumo ambíguo| U[UNCERTAIN]
```

O ledger reserva tokens, tempo e custo antes da chamada. Operações Lean compartilham o saldo de tempo e possuem recibos próprios. Uma reserva `UNCERTAIN` conserva débito até existir evidência suficiente para reconciliação. A captura opcional de respostas Ollama liga corpo, hash, saída e receipt. M13 reabre eventos, artefatos, orçamento e proveniência no escopo do relatório.

### Operação e reprodução

Os comandos de inspeção não iniciam inferência:

```bash
.venv/bin/python scripts/amkl.py --help
.venv/bin/python scripts/amkl.py plan --help
.venv/bin/python scripts/amkl.py audit --help
.venv/bin/python scripts/amkl_study.py --help
.venv/bin/python scripts/amkl_experiment.py plan --help
.venv/bin/python scripts/local_loopback_full_cycle.py --help
.venv/bin/python scripts/m13_system_check.py --help
```

`amkl.py plan` oferece `baseline`, `partial` e `complete`. O estudo material oferece registro, preparação de células, isolamento e métricas. Seus pré-requisitos estão em [prontidão experimental](docs/relatorio-prontidao-experimental-amkl.md) e [fase 4](arquivo-historico/relatorios/amkl-fase-04.md). O runner configurado oferece `prepare`, `preflight`, `run`, `status`, `reconcile` e `list-models`. O início explícito aplica o plano e os limites do perfil selecionado. O catálogo contém rotas locais e remotas configuráveis, incluindo Ollama, OpenRouter e Command Code. Exemplos não atestam disponibilidade ou autorização. O [runbook](docs/runbook.md#ciclo-completo-com-omniroute-luna) descreve o início direto Luna e os perfis que exigem hash e prazo explícitos.

### Evidência e limites

| Evidência | Escopo e resultado |
|---|---|
| Fases 1–4 | Lean local e inferência simulada exercitaram integridade, isolamento, composição e linhagem. |
| P02 local | A primeira chamada bloqueou no prefill, com reserva `UNCERTAIN`. Nenhum ciclo AMKL integral foi concluído nessa tentativa. |
| Diagnóstico de modelos | Qwen CUDA produziu saída sintética válida. Spark e Qwen3.5 falharam nos critérios de julgamento matemático testados. |
| Experimento comparativo | Superioridade causal, generalização e comparação científica A/B/C continuam pendentes. |
| Próxima avaliação | Modelos remotos de maior capacidade exigem plano, identidade, limites, autorização e validação próprios. |

Consulte a [auditoria independente](arquivo-historico/relatorios/auditoria-independente-amkl.md), a [fase 5](arquivo-historico/relatorios/amkl-fase-05.md) e o [diagnóstico operacional](arquivo-historico/relatorios/amkl-operational-validation-plan.md). No caminho AMKL, três ciclos consecutivos com modelos remotos ainda dependem de um plano executável e sua validação. O estudo material existente não comprova essa configuração, e a run de oito ciclos do ADR-138 é da revisão direta de TeX, sem AMKL.

## Princípios e contratos não negociáveis

### 1. Imutabilidade e identidade de conteúdo

- O PDF de entrada é identificado por SHA-256 e preservado sem anotação,
  recompressão, substituição ou sobrescrita. O SHA-256 é uma impressão
  digital calculada dos bytes e permite conferir se o PDF original é o
  mesmo que deu origem aos derivados. A ingestão copia os bytes sem criptografá-los.
- Fonte aceita, extração, reconstrução, renderização, challenger e relatórios
  são derivados distintos, em paths e manifests próprios.
- Publicações anteriores não são corrigidas “no lugar”. Uma nova tentativa ou
  versão recebe identidade e raiz próprias.
- Conteúdo avaliado não pode mudar entre júri e finalização sem nova avaliação.

### 2. Evidência e contenção

- Locators e paths precisam permanecer sob raízes autorizadas; traversal,
  arquivo especial e symlink são rejeitados nas fronteiras aplicáveis.
- Eventos, tarefas, propostas, outputs, manifests, gates, decisões e receipts
  carregam identidades e hashes que precisam corresponder aos bytes locais.
- Ausência ou ambiguidade de evidência não é preenchida por aproximação,
  posição, OCR implícito, semântica provável ou conteúdo inventado.
- Resultado de pesquisa é dado não confiável. A resposta é congelada com hash, e
  toda URL ou entrada de bibliografia nova precisa vir dela.
- A evidência operacional pode ser auditada; ela não amplia o contrato nem a
  autoridade de quem a produziu.

### 3. Durabilidade

Publicações duráveis seguem a sequência **staging → `fsync` do arquivo/árvore
→ `os.replace` → `fsync` do diretório-pai**. Locks, idempotência e comparação de
hash evitam duas verdades concorrentes. Falhas reais de I/O propagam; somente
incompatibilidades de `fsync` de diretório explicitamente documentadas para a
plataforma podem ser toleradas.

### 4. Separação de autoridade

- Papéis produzem propostas e evidência; somente o merge canônico escreve o
  challenger.
- Nenhum agente escreve diretamente no champion.
- Um papel pode pedir uma tarefa a outro. O LOOP confere papel, trecho literal,
  limites e repetição antes de aceitá-la.
- Nenhum papel acessa a internet. Só o LOOP pesquisa, e só no ciclo de expansão.
- O modelo não determina identidade de protocolo. Seu domínio, quando houver
  inferência, é o payload científico permitido pelo schema projetado.
- O LOOP deriva run, ciclo, papel, base, versão de prompt e demais campos
  confiáveis; política e finalizador determinam e aplicam a disposição.

### 5. Fail-closed

Contexto excessivo, hash divergente, estado incompatível, schema inválido,
autorização ausente ou expirada, orçamento insuficiente, arquivo inseguro e
evidência incompleta bloqueiam a ação. O sistema não usa “melhor esforço” para
atravessar uma fronteira contratual e não converte falha técnica em sucesso
científico.

### 6. Orçamento e ordem de inferência

A ordem canônica da fronteira consumidora é:

```text
route → reserve → admit → backend → receipt → reconcile → stop
```

Seleção e materialização de contexto, validação de schema e preflight precisam
passar antes dessa cadeia; overflow determinístico é recusado antes de routing,
orçamento e backend. Um resultado conhecido e válido pode ser publicado como
output write-once antes do receipt. Se o pedido pode ter sido enviado, mas não
há receipt suficiente para provar o resultado, a reserva permanece
`UNCERTAIN`: não há retry, fallback, release ou refund implícitos.

### 7. Dublês de teste

Componentes com `is_test_double=True` são identificados como dublês e falham
fechados fora de testes. Seu uso exige `allow_test_doubles=True` estritamente
booleano na API de teste; JSON persistido e CLIs operacionais não expõem esse
bypass. Um dublê prova o contrato estrutural exercitado, não disponibilidade ou
qualidade de um backend real.

## Ciclo de vida e máquina de estados

Os estados são uma enumeração fechada em `config/system.yaml`, e as transições
são validadas pela máquina de estados. O caminho progressivo principal é:

```mermaid
flowchart LR
    NEW --> INGESTED --> SOURCE_READY
    SOURCE_READY --> CYCLE_PLANNED --> DEPARTMENTS_RUNNING --> SYNTHESIS_READY
    SYNTHESIS_READY --> CANDIDATE_BUILT --> GATES_PASSED --> EVALUATED
    EVALUATED --> DIAGNOSED --> DECIDED --> COMMITTING --> CYCLE_COMPLETE
    COMMITTING --> FINALIZED
    CYCLE_COMPLETE --> CYCLE_PLANNED
    CYCLE_COMPLETE --> FINALIZED

    ANY["Qualquer estado ativo não terminal"] -.->|pausa explícita| PAUSED
    PAUSED -.->|somente resume_to preservado| SAME["Estado exato de retomada"]
    ANY -.->|falha técnica| TECHNICAL_FAILURE
```

O diagrama mostra as grandes fases, não autoriza saltos. `PAUSED` conserva um
único `resume_to` e não pode contornar a sequência. `FINALIZED` e
`TECHNICAL_FAILURE` são terminais. Depois de `CYCLE_COMPLETE`, o sistema pode
planejar outro ciclo ou finalizar; `COMMITTING` também pode chegar a
`FINALIZED` quando o pacote terminal foi integralmente revalidado.

As extensões não criam estados. A leitura do S70 e a pesquisa do S60 acontecem em
`DEPARTMENTS_RUNNING`. A checagem de saturação vem depois da decisão e só escolhe o
modo do próximo ciclo ou encerra a run.

| Fase | Estados | Significado |
|---|---|---|
| Preparação da fonte | `NEW`, `INGESTED`, `SOURCE_READY` | A entrada existe, o original foi preservado e as evidências locais requeridas passaram. |
| Planejamento | `CYCLE_PLANNED` | Agenda, tarefas, views e ativação foram fixadas para o ciclo. |
| Trabalho departamental | `DEPARTMENTS_RUNNING`, `SYNTHESIS_READY` | Papéis produzem e consolidam propostas; receipts determinam o que foi recebido. |
| Candidatura e gates | `CANDIDATE_BUILT`, `GATES_PASSED` | O merge publicou challenger imutável e os gates obrigatórios passaram. |
| Avaliação e diagnóstico | `EVALUATED`, `DIAGNOSED` | Júri/meta-review foram validados e a evolução foi classificada. |
| Decisão e persistência | `DECIDED`, `COMMITTING`, `CYCLE_COMPLETE` | Política publicou a ação e o finalizador aplicou a disposição. |
| Controle e encerramento | `PAUSED`, `FINALIZED`, `TECHNICAL_FAILURE` | Progressão suspensa, encerrada com pacote válido ou abortada tecnicamente. |

### Ações canônicas de decisão

As ações são valores fechados de política — não comandos livres de um modelo:

| Ação | Efeito pretendido |
|---|---|
| `PROMOTE` | Publicar como nova versão histórica do champion um challenger já avaliado e aprovado. |
| `ARCHIVE_PARETO` | Preservar um trade-off não dominado, com relação Pareto revalidada. |
| `REJECT` | Preservar a referência do challenger sem promovê-lo. |
| `REFOCUS_AND_CONTINUE` | Produzir refoco reversível para o próximo ciclo a partir de diagnóstico permitido. |
| `CONTINUE_UNCHANGED` | Planejar continuidade sem alterar a estratégia por refoco. |
| `REQUEST_EXTRA_JUDGMENT` | Solicitar julgamento adicional dentro do limite persistido. |
| `PAUSE` | Suspender progressão conservando estado e reservas relevantes. |
| `FINALIZE` | Encerrar somente com pacote final e gates finais vinculados. |
| `ABORT_TECHNICAL` | Registrar encerramento técnico sem alegar conclusão científica. |

## Agentes, departamentos e workers

A topologia de base é fixa: **1 gerente + 5 departamentos + 15 workers**. A
revisão de TeX acrescenta **2 departamentos de extensão + 6 workers**. A topologia
organiza responsabilidade, não concede acesso direto ao estado canônico.

```mermaid
flowchart TB
    M00["M00<br/>coordenação e síntese"]
    M00 --> S10["S10<br/>estrutural e auditorial"]
    M00 --> S20["S20<br/>verificação matemática"]
    M00 --> S30["S30<br/>fortalecimento matemático"]
    M00 --> S40["S40<br/>texto e semântica"]
    M00 --> S50["S50<br/>formatação e PDF"]
    S10 --> W1["W11 · W12 · W13"]
    S20 --> W2["W21 · W22 · W23"]
    S30 --> W3["W31 · W32 · W33"]
    S40 --> W4["W41 · W42 · W43"]
    S50 --> W5["W51 · W52 · W53"]
    M00 -.->|extensão| S60["S60<br/>assuntos relacionados"]
    M00 -.->|extensão| S70["S70<br/>análise do documento"]
    S60 -.-> W6["W61 · W62 · W63"]
    S70 -.-> W7["W71 · W72 · W73"]
```

Na revisão de TeX pelo `loop-primer`, dois departamentos de extensão entram só quando têm trabalho
([ADR-138](docs/decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60)):
**S70** (W71 a W73) cria e fecha tarefas durante a execução, e **S60** (W61 a W63) acrescenta assuntos
relacionados, com citação, quando o texto já não incorpora melhorias. O caminho AMKL e os planos
congelados não os usam.

M00 opera em `RUN`. Os demais papéis podem receber `RUN`, `CHECK`, `SHIFT` ou
`FREEZE`: executar, revisar evidência existente, explorar alternativa limitada
motivada por diagnóstico, ou permanecer inativo. No primeiro ciclo auditável,
os cinco departamentos de base participam; depois, o grafo de impacto governa ativação
esparsa. `FREEZE` não gera chamada, subagente ou trabalho especulativo.

Com as tarefas dinâmicas ligadas, os 15 workers de base ficam ativos nos ciclos
normais, porque qualquer um pode receber uma ordem. Quem está fora do núcleo e não
recebeu tarefa entrega um `no_op` local, sem chamada. No ciclo de expansão, os
departamentos S10, S30, S40 e S50 ficam congelados.

M5 registra o modo de cada papel no mapa de ativação. No ciclo completo, M6
valida esse mapa e seu hash. M00 admite os departamentos ativos, e cada
subgerente admite os próprios workers ativos. Um departamento AMKL
congelado tem um pacote local `no_change`, sem tarefa nem chamada.

| ID | Camada | Responsabilidade | Limites de autoridade | Produto ou evidência esperada |
|---|---|---|---|---|
| `M00` | Coordenação | Planejar ciclos, sintetizar propostas e aplicar decisões canônicas. | Produz propostas; não escreve champion nem challenger diretamente. | Agenda, síntese gerencial e decisão submetida à política canônica. |
| `S10` | Departamento estrutural/auditorial | Consolidar a auditoria estrutural. | Consolida; não promove, finaliza ou altera estado por conta própria. | `DepartmentPacket` estrutural com propostas aceitas e evidência. |
| `W11` | Worker estrutural | Propor correções de resumo e introdução. | Proposta apenas; escopo e base vêm da `AgentTask`. | `AgentProposal` com locators e operações verificáveis. |
| `W12` | Worker estrutural | Propor correções de organização e dependências lógicas. | Proposta apenas; não escreve o manuscrito canônico. | `AgentProposal` sobre arquitetura lógica. |
| `W13` | Worker estrutural | Propor correções de contribuições e conclusão. | Proposta apenas; não decide suficiência científica. | `AgentProposal` sobre contribuições e conclusão. |
| `S20` | Departamento de verificação | Consolidar validação técnica e matemática. | Revisa dependências técnicas; não substitui gates ou júri. | `DepartmentPacket` de verificação matemática. |
| `W21` | Worker de verificação | Verificar definições, notação e hipóteses. | Registra achados; não declara correção global. | `AgentProposal` e locators para definições e hipóteses. |
| `W22` | Worker de verificação | Verificar teoremas, lemas e provas. | Não promove; seu gate final é só uma parte do pacote `FINALIZE`. | `AgentProposal`; `FinalGateReport` matemático quando exigido. |
| `W23` | Worker de verificação | Verificar cálculos e reprodutibilidade. | Não executa disposição ou altera evidência histórica. | `AgentProposal` sobre cálculos e reprodutibilidade. |
| `S30` | Departamento de fortalecimento | Consolidar propostas de fortalecimento matemático. | Mudanças matemáticas retornam a S20 antes de síntese ou merge. | `DepartmentPacket` de fortalecimento. |
| `W31` | Worker de fortalecimento | Propor melhorias de enunciados e constantes. | Proposta condicionada à verificação posterior. | `AgentProposal` para enunciados e constantes. |
| `W32` | Worker de fortalecimento | Propor generalizações justificadas. | Não amplia hipóteses ou conclusões sem evidência e revisão. | `AgentProposal` de generalização. |
| `W33` | Worker de fortalecimento | Propor aplicações e exemplos. | Não transforma exemplo em prova ou decisão. | `AgentProposal` para aplicações e exemplos. |
| `S40` | Departamento textual/semântico | Consolidar propostas textuais e semânticas. | Possível efeito técnico retorna a S20 antes de síntese ou merge. | `DepartmentPacket` textual/semântico. |
| `W41` | Worker textual | Propor correções linguísticas. | Não altera significado técnico sem revisão correspondente. | `AgentProposal` linguística. |
| `W42` | Worker semântico | Propor precisão de significado e escopo. | Não decide validade da afirmação científica. | `AgentProposal` de precisão semântica. |
| `W43` | Worker textual | Propor coesão e estilo acadêmico. | Estilo não compensa falha matemática. | `AgentProposal` de coesão e estilo. |
| `S50` | Departamento de formatação/PDF | Consolidar conformidade de apresentação sem alterar semântica. | Necessidade semântica volta a M00 e ao departamento responsável. | `DepartmentPacket` de formatação/PDF. |
| `W51` | Worker de formatação | Propor correções de LaTeX e referências. | Não altera conteúdo avaliado na finalização. | `AgentProposal`; `FinalGateReport` de integridade quando exigido. |
| `W52` | Worker de formatação | Propor correções de equações, figuras e tabelas. | Atua na apresentação; não decide validade matemática. | `AgentProposal` de apresentação matemática. |
| `W53` | Worker de conformidade | Verificar conformidade do PDF final. | O relatório atesta verificações programadas, não qualidade científica geral. | `AgentProposal`; `FinalGateReport` de PDF quando exigido. |
| `S60` | Departamento de extensão | Consolidar a expansão do manuscrito por assuntos relacionados. | Só atua com o texto saturado; a expansão depende das aprovações de W21 e W22. | `DepartmentPacket` de expansão. |
| `W61` | Worker de assuntos relacionados | Propor consultas de busca sobre os assuntos mais próximos. | Não pesquisa; consultas de até 160 caracteres, conferidas pelo LOOP. | `AgentProposal` com `research_queries`. |
| `W62` | Worker de assuntos relacionados | Escolher os assuntos mais próximos entre as fontes coletadas. | Só usa fontes da evidência congelada. | `AgentProposal` com `related_topics`. |
| `W63` | Worker de assuntos relacionados | Inserir no manuscrito os assuntos escolhidos, com citação. | Só acrescenta texto; não remove nem cita fora da evidência. | `AgentProposal` de inserção, sempre técnica. |
| `S70` | Departamento de extensão | Consolidar a análise do documento e as tarefas pedidas. | Não edita o texto. | `DepartmentPacket` de análise. |
| `W71` | Worker de análise | Pedir tarefas sobre o que falta para o documento cumprir seu objetivo. | Pede; não executa nem decide. | `AgentProposal` com `task_requests`. |
| `W72` | Worker de análise | Pedir tarefas sobre passos de prova e cálculos não justificados. | Pede; não declara o texto correto. | `AgentProposal` com `task_requests`. |
| `W73` | Worker de análise | Conferir se as tarefas abertas foram cumpridas no texto atual. | Só fecha com trecho literal do novo texto. | `AgentProposal` com `task_closures`. |

Workers são folhas: não existe recursão autônoma ilimitada. Em uma sessão Prime
Agent especificamente autorizada, a raiz deve aplicar `/rlm-max-depth 2` apenas
naquela sessão, sem `--global`: M00 está na profundidade 0, departamentos na 1
e workers na 2. Mesmo nessa configuração, workers não decidem promoção ou
finalização; decisão e efeito continuam sujeitos a schemas, gates, política,
locks e finalizador.

## Fluxo completo de uma tarefa

O fluxo abaixo distingue preparação determinística, fronteiras de autorização,
inferência potencial, bloqueios e evidência. Nem toda tarefa precisa chamar um
modelo: execução offline e papéis congelados percorrem apenas as partes
aplicáveis.

```mermaid
flowchart TB
    SRC["1. Fonte imutável<br/>PDF e identidade SHA-256"]
    M3["2. M3<br/>ingestão e validação local"]
    READY["3. SOURCE_READY<br/>evidência de fonte"]
    SELECT["4. Seleção explícita de contexto<br/>locators e hashes"]
    PLAN["5. Planejamento e AgentTask<br/>view fechada e, na revisão de TeX, ordens do S70"]
    ENVELOPE["6. Envelope confiável<br/>identidade do LOOP"]
    AUTH{"Autorização e<br/>configuração válidas?"}
    PREFLIGHT{"Contexto, schema,<br/>deadline e limites cabem?"}
    ROUTE["7. Route<br/>decisão write-once"]
    RESERVE["8. Reserve<br/>ledger de orçamento"]
    ADMIT["9. Admit<br/>receipt de admissão"]
    BACKEND["10. Backend potencial<br/>uma chamada admitida"]
    OUTPUT["Output científico válido<br/>write-once e hash-bound"]
    RECEIPT["11. InferenceReceipt<br/>metadados e hashes"]
    RECON["12. Reconcile<br/>uso, custo e reserva"]
    VALIDATE["13. Validação de proposta<br/>schema e identidade M6"]
    PACKETS["M6 · pacotes dos departamentos"]
    MERGE["M7 · síntese, merge e challenger"]
    GATES["14. Gates locais<br/>GateReport"]
    JURY["15. Júri e avaliação<br/>bundle cego e rubrica"]
    DIAG["16. Diagnóstico<br/>evolução do ciclo"]
    DECIDE["17. Decision<br/>política fechada"]
    FINAL["18. Persistência e finalização<br/>disposição atômica"]
    BLOCK["BLOCKED<br/>sem ultrapassar a fronteira"]
    FAILED["FAILED_OUTPUT<br/>receipt e outcome preservados<br/>sem retry ou refund"]
    UNCERTAIN["UNCERTAIN<br/>preservar reserva e evidência"]

    SRC --> M3 --> READY --> SELECT --> PLAN --> ENVELOPE --> AUTH
    AUTH -->|não| BLOCK
    AUTH -->|sim| PREFLIGHT
    PREFLIGHT -->|não| BLOCK
    PREFLIGHT -->|sim| ROUTE --> RESERVE --> ADMIT --> BACKEND
    BACKEND -->|resultado válido| OUTPUT --> RECEIPT --> RECON --> VALIDATE
    BACKEND -->|resposta fora do schema| FAILED
    BACKEND -->|ambiguidade pós-envio| UNCERTAIN
    VALIDATE --> PACKETS --> MERGE --> GATES
    GATES -->|aprovados| JURY --> DIAG --> DECIDE --> FINAL
    GATES -->|falha| BLOCK

    classDef local fill:#dbeafe,stroke:#1d4ed8,color:#111827;
    classDef auth fill:#fef3c7,stroke:#b45309,color:#111827;
    classDef infer fill:#ffedd5,stroke:#c2410c,color:#111827;
    classDef evidence fill:#dcfce7,stroke:#15803d,color:#111827;
    classDef blocked fill:#fee2e2,stroke:#b91c1c,color:#111827;
    class SRC,M3,READY,SELECT,PLAN,ENVELOPE,ROUTE,RESERVE,ADMIT,RECON,VALIDATE,PACKETS,MERGE,GATES,DIAG,DECIDE,FINAL local;
    class AUTH,PREFLIGHT auth;
    class BACKEND,JURY infer;
    class OUTPUT,RECEIPT evidence;
    class BLOCK,FAILED,UNCERTAIN blocked;
```

No diagrama, azul indica processamento local determinístico; amarelo,
fronteiras de autorização/admissão; laranja, inferência potencial; verde,
evidência durável; e vermelho, parada conservadora.

Rota, reserva, admissão e recibo pertencem a uma chamada. Os pacotes e o
merge reúnem as propostas para uma decisão de ciclo.

Na revisão de TeX, dois caminhos mudam o trabalho entre os passos 5 e 13:

- **Tarefas do S70.** Diante de um texto novo, W71 e W72 pedem tarefas, e W73
  confere as que estavam abertas. O LOOP valida os pedidos e entrega cada ordem no
  prompt do papel indicado. Uma tarefa termina como `resolved`, `declined` ou
  `exhausted`, esta depois de duas entregas sem promoção.
- **Expansão do S60.** Com o texto saturado, W61 propõe consultas, o LOOP pesquisa
  e congela as fontes, W62 escolhe os assuntos e W63 os insere. W21 e W22 revisam a
  inserção, que segue para o merge, os gates e o júri como qualquer candidata.

Detalhes no [ADR-138](docs/decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60).

Uma reprovação nos gates preserva o `GateReport` e bloqueia a progressão a
partir de `CANDIDATE_BUILT`. Gates aprovados liberam o júri. A política usa a
avaliação e o diagnóstico publicados para emitir a `Decision`, e o finalizador
aplica a disposição aos mesmos bytes avaliados.

## Fonte científica e M3

M3 transforma uma entrada não confiável em uma base local rastreável sem
alterar o original:

1. aceita o PDF canônico em `input/inbox/artigo.pdf`, recusa entrada insegura e
   congela seus bytes;
2. registra tamanho, SHA-256 e modo de fonte em `INGESTED` antes das
   transformações subsequentes;
3. inspeciona `source.zip`, quando presente, sem extração insegura; uma fonte
   LaTeX só é preferida se cumprir o contrato estrutural;
4. publica separadamente árvores de original, extração e renderização, cada uma
   com manifest e hash;
5. calcula o gate `SOURCE_READY` a partir de limites versionados de tamanho,
   páginas, cobertura textual, equações, referências e amostra visual;
6. só então disponibiliza o baseline editável e a evidência para planejamento.

`SOURCE_READY` significa **prontidão rastreável da fonte para as etapas
seguintes**. Não significa que o manuscrito está correto, que a reconstrução é
matematicamente equivalente ou que uma melhoria foi aprovada.

No modo `PDF_ONLY_RECONSTRUCTION`, `normalized.json` preserva a transcrição
textual canônica usada pela evidência M3. `reconstructed.tex` é uma
representação auxiliar, sanitizada e compilável quando possível; não substitui
a transcrição. Uma reconstrução ou diagnóstico corretivo recebe artefato
separado e create-only. Falha de compilação permanece fail-closed em `INGESTED`
e não autoriza reescrever uma tentativa congelada, escolher outro PDF ou
iniciar inferência.

## M6 e execução limitada de uma tarefa

M6 define a orquestração hierárquica por tarefas, workspaces, handles e receipts.
No runner AMKL, o plano considera o impacto registrado e os alvos formais.
O despacho segue S30 → S20 → S10 → S40 → S50 conforme o mapa de M5.
Em cooperação formal, o Lean verifica W32 e W33 antes de W31. S20 revisa
o material de S30 antes de sua consolidação e da síntese. Consulte o
[ADR-090](docs/decisions.md#adr-090--agenda-m5-e-despacho-canônico-m6).

Na revisão de TeX, o S70 lê o texto antes dos produtores, e as ordens dele entram
nos prompts do mesmo ciclo. No ciclo de expansão, W61, W62 e W63 trabalham nessa
ordem, e o S20 revisa a proposta do W63.

### Encaminhamento de provas propostas

- Em AMKL, **W31** propõe enunciados ou constantes, **W32** generalizações
  e **W33** aplicações ou exemplos. São os papéis que podem encaminhar
  provas em `lean_proofs`. Cada item aponta para a claim e o locator da
  tarefa. Uma proposta é uma indicação para verificação.
- No perfil cooperativo, S30 despacha W32 e W33 antes de W31. Cada auxiliar
  precisa passar pelo Lean para poder integrar a vista de W31. O Lean
  verifica também o termo de W31 com as dependências declaradas. No
  perfil ordinário, as provas elegíveis seguem para revisão de escopo
  antes da verificação de admissão.
- **W21 e W22** avaliam escopo em S20. W22 também pode registrar a
  solicitação de `correctness_math`. A verificação determinística
  confronta tipo, axiomas e dependências no ambiente fixado. O gate
  matemático de M7 confere a evidência admitida e seu vínculo com o
  manuscrito produzido.
- **Se Lean reprovar**, o termo fica fora da biblioteca e o recibo é
  preservado para inspeção. A rejeição pode decorrer da gramática ou da
  falha em demonstrar o enunciado no ambiente configurado. Cada revisão
  disponível no plano devolve a obrigação ao mesmo worker para uma nova
  entrega, enquanto houver orçamento técnico. Se faltar uma entrega obrigatória
  após as revisões, a cooperação bloqueia. Indisponibilidade ou execução
  incerta também bloqueia o uso daquela prova e conserva a evidência.
- **Se Lean aprovar**, o termo fica elegível para a biblioteca AMKL. A publicação exige
  as duas aprovações de escopo e as dependências certificadas. Rejeição
  ou falta de concordância em S20 exclui o item. Se um dos três alvos
  cooperativos faltar na publicação AMKL, o fluxo registra o bloqueio antes
  de M7. M7 só encaminha o challenger ao júri quando os gates passam.
  O arquivo Pareto guarda manuscritos com trade-offs, conforme o júri e M10.

```mermaid
flowchart LR
 P[Prova candidata de W31, W32 ou W33] -->|Cooperação| L{Lean preliminar}
 P -->|Fluxo ordinário| S{Escopo W21 e W22}
 L -->|Aprovada| S
 L -->|Rejeitada| X[Termo excluído e recibo preservado]
 S -->|Duas aprovações| A{Lean para admissão}
 S -->|Item sem aprovação| X
 A -->|Rejeitada| X
 A -->|Certificada| M[AMKL e evidência para M7]
 X -->|Alvo cooperativo ausente| B[Bloqueio antes do merge]
```

O Lean também inspeciona tipos e verifica reduções, dependências e
evidências de reutilização da biblioteca. Essas operações são do
verificador local. Consulte o
[ADR-091](docs/decisions.md#adr-091--destino-das-provas-e-entrada-do-ciclo-seguinte).

### Smoke oficial de M6

O smoke controlado prepara uma prova operacional mínima
do caminho routed, sem iniciar o ciclo completo:

- aceita no máximo uma `AgentTask`, restrita a `S10` ou `W11`;
- fixa uma chamada, uma unidade concorrente, zero retry, zero fallback, um
  ciclo, custo máximo zero, `deny_remote` e target único;
- aceita somente endpoint HTTP com host textual literal `127.0.0.1`, porta
  explícita e path exato `/v1/chat/completions`, caso uma execução local seja
  autorizada;
- exige seleção M3 explícita, estrutural, hash-bound e create-only; não escolhe
  páginas, não trunca e não usa fallback semântico;
- materializa task, view, prompt, wrapper, schema, saída reservada e overhead
  antes de criar uma tentativa;
- executa preflight antes de attempt, route, ledger, reserva ou backend;
- revalida M3 e a seleção imediatamente antes da fronteira consumidora;
- para depois do outcome da tarefa, sem M7, síntese, júri, novo ciclo ou
  continuação automática.

Use `--execute` para iniciar o smoke. O comando padrão responde `DISABLED`.
Overflow de contexto resulta em `BLOCKED` antes de efeitos. Erro ambíguo
depois do envio resulta em `UNCERTAIN`, com preservação da tentativa.

O dialeto estruturado OpenAI-compatible aceito nessa superfície é um contrato
de compatibilidade do envelope e do path; não é prova de que um modelo obedecerá
ao schema. A resposta ainda precisa passar pelo parser, pelo schema científico
fechado e pela composição confiável do LOOP. M6 é infraestrutura de admissão e
contenção, não um loop científico contínuo ou globalmente habilitado.

## Inferência roteada e envelopes confiáveis

### Da tarefa à proposta

`AgentTask` é o pedido canônico: vincula run, ciclo, papel, modo de ativação,
base SHA-256, escopo, locators de entrada, schema de saída, versão de prompt e
restrições. Para workers, o schema de saída é `agent-proposal.schema.json`; para
subgerentes, `department-packet.schema.json`.

Quando há inferência routed autorizada, o modelo recebe apenas contexto
materializado e o contrato científico necessário. Ele produz o **payload
científico** de uma proposta: escopo, evidência, operações, claims afetados,
dependências, risco, confiança e validações solicitadas. Com as extensões ligadas,
pode incluir pedidos e fechamentos de tarefa, consultas e assuntos relacionados.
Campos de protocolo são proibidos nesse payload.

O LOOP então:

1. acerta defeitos de forma sem conteúdo científico, guardando o original
   ([ADR-134](docs/decisions.md#adr-134--resposta-estruturada-rota-sem-schema-no-transporte-e-defeitos-de-forma)),
   corta explicações acima do limite sem tocar no veredito nem nas citações, e
   valida o payload pelo schema científico projetado;
2. deriva da `AgentTask` o envelope confiável — versão, `proposal_id`,
   `role_id`, `cycle_id`, `base_hash` e `prompt_version`;
3. compõe `AgentProposal` sem permitir sobreposição entre payload e identidade;
4. revalida a proposta completa pelo schema canônico e pela identidade M6;
5. publica output e manifest write-once, emite receipt e reconcilia a reserva;
6. entrega os mesmos bytes validados ao workspace do orquestrador.

Assim, o modelo não controla `run_id`, papel, política, orçamento, rota,
provider, decisão, identidade confiável ou disposição. Para jurados routed, a
mesma separação distingue `actor_id` do avaliador e `routing_role_id` usado
somente para selecionar política e contabilização; avaliadores não criam novos
papéis na topologia.

### Routing, backend e recuperação

`ModelRegistry` valida targets e rotas versionados; `ModelRouter` escolhe uma
rota deterministicamente a partir do papel efetivo, capacidades, privacidade,
limites e independência; `InferenceRuntime` é o único componente que une rota,
ledger, backend, output, receipt e reconciliação.

Decisões de rota e receipts são metadados write-once vinculados por hash. Eles
não armazenam artigo integral, prompt completo, contexto materializado,
mensagem privada ou credencial. Se um receipt existente corresponde à mesma
requisição, a recuperação reconcilia esse receipt em vez de chamar novamente o
backend. Escalada, quando permitida, exige reason code fechado, limite e nova
decisão persistida; não é retry silencioso.

A pesquisa do S60 usa `POST /v1/search` do OmniRoute, na mesma porta das
inferências (`127.0.0.1:20128`). O runner continua sem rota direta para fora. As
consultas não levam e-mail, URL, caminho nem trecho longo do manuscrito, mas chegam
a buscadores externos.

### Orçamento de geração por chamada

Novas tentativas AMKL podem ativar `generation` na seleção de inferência.
O teto geral é **50.000 tokens de saída por chamada**. O runner usa o menor
valor entre pedido, run, papel, capacidade declarada do alvo e contexto
disponível. O [contrato de geração](docs/contracts/model-generation-budget.md)
informa o teto efetivo no prompt de produtores, júri e meta-revisão.

M12 reserva entrada e saída antes do despacho. O preflight calcula a soma
das reservas para todos os ciclos, incluindo os dois julgamentos cegos
de cada jurado. Ajustes de orçamento são explícitos. O recibo guarda os
limites e o uso observado para conferência em M13. Uma resposta truncada
é contabilizada quando o uso é conhecido e fica fora da decisão científica.

Consulte a [auditoria e o exemplo de configuração](docs/amkl-generation-budget-audit.md)
para definir limites menores, planejar múltiplos ciclos e interpretar
bloqueios.

A [seleção experimental OmniRoute Luna v4](docs/examples/amkl-inference-omniroute-luna-local.yaml)
fixa `localhost:20128`, `chatgpt/gpt-6-luna` na produção e
`chatgpt/gpt-5.6-luna` no júri e na meta-revisão. O Markdown orienta a
geração e o LOOP valida o uso recebido contra o limite local. A assinatura
opera sem teto upstream. A rota exige prova efetiva da política do gateway
e de um teto incremental verificável dentro do orçamento de USD 10. O comando
`inspect-luna` projeta a agenda de 66 chamadas sem iniciar inferência.
[Operação, evidências e orçamento](docs/amkl-omniroute-luna-local.md)

Num checkout independente, o launcher Luna usa o Python da `.venv` desse
checkout e a credencial do arquivo operacional descrito no contrato de
transporte. Uma cópia local de evidências pode ser consultada em um diretório
de referência ignorado pelo Git. Os caminhos e a identidade de execução
continuam vinculados à origem. Se a implementação mudou, um plano congelado
com a identidade anterior continua sendo evidência e exige outra tentativa,
com autorização própria, para executar o código novo.

## Estado, evidências e observabilidade

O estado científico pertence ao repositório, não à sessão de um modelo ou do
Prime Agent. Os principais registros são:

- **event log:** eventos append-only, sequenciais, com `previous_event_hash`,
  `event_hash`, transição, ator, payload limitado e hashes de artefatos;
- **snapshots:** projeções derivadas do log, úteis para consulta, nunca
  substitutos dos eventos autoritativos;
- **receipts M6 e de inferência:** provam admissão, identidade, rota, resultado
  conhecido e vínculo com output sem registrar o conteúdo integral;
- **ledger de orçamento:** conserva autorização, reserva, admissão,
  reconciliação, alertas, progresso e `UNCERTAIN` por run;
- **artefatos científicos:** fonte, challenger, gate report, avaliação,
  diagnóstico, decisão e receipt final ligados por hashes;
- **registros das extensões:** tarefas abertas e fechadas, evidência da pesquisa,
  assuntos escolhidos e estado de saturação de cada ciclo;
- **logs estruturados:** somente campos operacionais allowlisted, com rotação e
  cadeia de hash; segredos e conteúdo científico integral ficam fora.

Observabilidade informa uso confirmado, reservado e comprometido, saldo por
limite, deadlines, chamadas, concorrência, alertas, estado, diagnóstico,
próxima ação e nível de assurance. Ela não inventa eventos ainda não
persistidos e não transforma uma visão derivada em prova científica.

## Gates, avaliação, júri e decisão

### Gates

M7 executa um conjunto ordenado de treze verificadores locais:

`contracts_state`, `source_provenance`, `latex_compile_safe`, `render`,
`pdf_valid`, `references_labels`, `asset_inventory`, `claim_dependencies`,
`math_critical_issues`, `forbidden_metatext`, `local_budget`,
`manifest_integrity` e `correctness_math`.

Cada resultado registra versão do verificador, hashes de entrada antes/depois,
exit code, duração, classificação, saída limitada e locators de evidência.
Gates não chamam modelo ou rede. `correctness_math` é duro e não pode ser
compensado por clareza, estilo ou contribuição. Ainda assim, “passou” significa
somente que as condições programadas daquele verificador foram satisfeitas.

Fora dos gates, o LOOP avalia igualdades numéricas do LaTeX com frações exatas e
informa o resultado aos workers de S20 e S30, a W63 e a W72. É um fato para esses
papéis, não uma aprovação.

### Júri e rubrica

Depois dos gates requeridos, M8 apresenta exatamente dois candidatos sob IDs
neutros em ordens A/B e B/A. Metadados de autoria, ordem de criação e condição
de champion são removidos; inconsistência posicional, divergência e veto são
evidências explícitas. A rubrica versionada possui oito dimensões:

- `correctness_math`;
- `proof_completeness`;
- `logical_coherence`;
- `scientific_contribution`;
- `semantic_precision`;
- `clarity`;
- `format_integrity`;
- `reproducibility`.

Vereditos são consolidados por meta-review antes de `EVALUATED`. O júri avalia
evidência observável e não solicita cadeia privada de raciocínio.

Quando a maioria prefere uma candidata que não foi promovida, os produtores do
ciclo seguinte recebem as dimensões em que ela ficou pior e as citações do júri,
sem notas nem autoria. A regra de promoção não muda.

### Diagnóstico, Pareto, decisão e STOP

M9 classifica progresso, plateau, oscilação, regressão ou inconclusão e pode
produzir refoco reversível. M10 revalida as evidências M7–M9 e consulta uma
tabela fechada para publicar uma única `Decision`. `ARCHIVE_PARETO` compara as
oito dimensões sob o gate matemático e preserva referências históricas, mesmo
quando dominadas depois.

Na revisão de TeX com pesquisa, um ciclo é quieto quando não promoveu, ou promoveu
menos de 3% de mudança nas palavras, e não há tarefa aberta. Dois ciclos quietos
seguidos declaram o texto saturado, desde que a maioria do júri não aponte erro
matemático, prova incompleta ou preferência pela candidata recusada.

O finalizador é o único escritor de disposição. Sob lock, ele revalida
`Decision`, candidato, gates, avaliação, diagnóstico e relação Pareto, registra
`COMMITTING` e aplica o efeito sem modificar o conteúdo. `FINALIZE` exige ainda
o pacote final hash-bound com relatórios de W22, W51 e W53 vinculados ao mesmo
manifest, PDF renderizado e relatório final.

`control/STOP` e os controles canônicos impedem novas admissões ou mutações
conforme a fase; não apagam reservas, receipts ou evidência. STOP não autoriza
editar JSONL manualmente, reembolsar `UNCERTAIN` ou pular para uma decisão.

## Centro de Controle local

O Centro de Controle M14 é uma interface de observabilidade e solicitação de
controles sobre as fontes canônicas existentes. O caminho oficial é:

```bash
bash bin/start-control-center.sh
```

Depois, abra [http://127.0.0.1:8765](http://127.0.0.1:8765) no mesmo computador.
O launcher fixa o bind em `127.0.0.1`, valida a raiz e inicia somente o servidor
project-local. Abrir os assets com `file://` não é suportado: faltariam a origem
HTTP, `/assets/` e a API `/api/v1`.

```mermaid
flowchart LR
    B["Navegador local"] --> S["Servidor loopback<br/>127.0.0.1"]
    S --> API["API local<br/>/api/v1"]
    API --> P["Projeções e SSE<br/>leitura canônica"]
    P --> E["Estado e evidência local"]
    API --> C["Controles explícitos<br/>preflight · checkpoint · pause<br/>resume · stop · finalize"]
    C --> K["APIs canônicas do LOOP"]
    API --> D["Rascunho tipado<br/>diff · validação · confirmação"]
    D --> CFG["Configuração allowlisted<br/>somente futuras runs"]
    X["Rede externa"] -.->|bloqueada| S
    Y["Shell ou arquivo arbitrário"] -.->|não exposto| API
```

GETs projetam snapshots, journals, orçamento, erros e metadados de artefatos sem
efeitos colaterais. SSE usa cursor derivado de fontes duráveis, backfill e
deduplicação; queda do stream recua para polling somente leitura. A interface
não oferece download por path, shell, `bootstrap`, `run_cycle`, backend,
inferência ou adaptador arbitrário.

POSTs canônicos verificam same-origin, confirmação, `Idempotency-Key`,
hash/versão esperados e pré-condições; os resultados entram em um ledger de
auditoria separado e hash-encadeado. Repetir a mesma chave devolve o mesmo
resultado em vez de reaplicar o efeito.

O editor não aceita YAML livre. Ele expõe apenas campos tipados e allowlisted,
gera diff e validação cruzada, vincula o rascunho ao hash-base e publica por
staging e rename atômico. A aplicação é bloqueada enquanto houver run não
terminal e só afeta runs futuras. O comando de início aplica o preflight,
a política de conteúdo, a rota e os limites técnicos da configuração.

### Centro de Controle da CLI (`loop-primer`)

Além da interface web loopback, o projeto oferece o Centro de Controle
interativo no terminal ([`scripts/loop_primer_terminal.py`](scripts/loop_primer_terminal.py)
e [`scripts/loop_primer_visualizer.py`](scripts/loop_primer_visualizer.py)),
instalável localmente com `bash bin/install-loop-primer.sh` ou executado
diretamente pela raiz do checkout:

```bash
bin/loop-primer
# Opcional: fixa a mesma janela de contexto para todos os modelos
bin/loop-primer --context-limit 400000
# Opcional: desliga as tarefas novas e a pesquisa de assuntos relacionados
bin/loop-primer --no-dynamic-tasks --no-related-research
```

A janela de contexto de cada modelo é lida no catálogo do OmniRoute ao preparar a
tentativa, sem configuração manual
([ADR-133](docs/decisions.md#adr-133--janela-de-contexto-real-de-cada-modelo)).

A CLI pede, nesta ordem, a chave do OmniRoute, os modelos por papel, o arquivo
`.tex` e os limites de ciclos. Depois mostra o plano congelado com os modelos
escolhidos. Nenhuma inferência é enviada antes de você digitar `INICIAR`. Esc volta à
página anterior sem perder as escolhas; na primeira, sai da CLI.

Ao fim da run, ou se algo der errado, a CLI abre um menu em vez de encerrar: trocar os
modelos, trocar os documentos, reiniciar a run do zero, mudar os limites, trocar a chave
ou sair. Cada opção leva à página correspondente e depois à autorização. Reiniciar cria
uma tentativa nova e preserva a anterior ([ADR-131](docs/decisions.md#adr-131--navegação-do-terminal-busca-volta-e-menu-ao-fim-da-run)).

Principais recursos da CLI ([ADR-125](docs/decisions.md#adr-125--liberdade-de-modelos-explícitos-no-omniroute-20128-e-variantes-de-esforço), [ADR-126](docs/decisions.md#adr-126--contexto-de-revisão-em-pdfzip-e-janela-declarada-em---context-only), [ADR-127](docs/decisions.md#adr-127--centro-de-controle-cli-catálogo-completo-de-modelos-e-esquema-animado-persistente), [ADR-128](docs/decisions.md#adr-128--catálogo-vivo-do-omniroute-e-substituição-automática-antes-do-plano), [ADR-129](docs/decisions.md#adr-129--escolha-de-arquivos-pela-janela-do-gerenciador-de-arquivos) e [ADR-138](docs/decisions.md#adr-138--tarefas-dinâmicas-s70-e-expansão-por-assuntos-relacionados-s60)):

- **Seleção de modelos por função com o catálogo vivo do OmniRoute:** a tela
  `02 Modelos por papel` lista os 15 workers de base (`W11..W53`), os 6 de extensão
  (`W61..W63` e `W71..W73`), agrupados por departamento, e os 4 papéis de avaliação (`juror-math`,
  `juror-contrib`, `juror-clarity` e `meta-reviewer`). A lista vem direto do
  gateway ([detalhes](#modelos-do-omniroute)). `Espaço` abre a
  busca por parte do nome ou do provedor, com barra de rolagem e mouse. O operador
  também pode informar um ID `<provedor>/<modelo>`
  personalizado com `M` ou aplicar o modelo em lote com `P` (todos os workers) e
  `A` (toda a avaliação). A validação de independência entre produção e avaliação
  permanece fail-closed.
- **Escolha de arquivos na janela do gerenciador de arquivos:** a fonte `.tex` e
  os JSONs de configuração são escolhidos na janela do desktop
  ([detalhes](#escolha-de-arquivos)).
- **Chamadas simultâneas por fase:** os produtores de um ciclo e, depois, os três
  jurados são chamados ao mesmo tempo, até quatro por vez
  ([ADR-135](docs/decisions.md#adr-135--ciclo-mais-rápido-e-com-menos-tokens)).
  `--concurrency 1` faz uma chamada por vez.
- **Fatos locais por contrato:** cada worker recebe os dados que o seu contrato pede e
  que o gateway não fornece, como referências, avisos do compilador e erros já apontados
  pelo júri. Edições de workers diferentes entram juntas quando não se sobrepõem
  ([ADR-137](docs/decisions.md#adr-137--harness-dos-contratos-constatações-do-júri-e-fusão-por-trecho)).
- **Tarefas novas e expansão do texto:** S70 cria tarefas a partir da leitura do documento e S60
  acrescenta assuntos relacionados quando o texto satura. Os dois vêm ligados; desligue com
  `--no-dynamic-tasks` e `--no-related-research`. `--saturation-cycles` define quantos ciclos
  quietos declaram o texto saturado, e `--max-expansions`, quantas expansões a run pode fazer. O
  padrão de ambos é 2 ([runbook](docs/runbook.md#tarefas-novas-e-expansão-do-texto)).
  Consultas curtas vão a buscadores externos: desligue a pesquisa se o tema for confidencial.
- **Esquema animado em tempo real e persistente ciclo a ciclo:** após a
  confirmação explícita (`INICIAR`), a tela `06 Execução` renderiza a estrutura
  completa do sistema — **Ingestão M3 → Planejamento M00 → 5 departamentos / 15
  workers (`S10..S50`, `W11..W53`) → Síntese → Merge Canônico → Gates Locais →
  Júri Cego M8 (`J-Math`, `J-Contrib`, `J-Clarity` A/B+B/A e `Meta-Rev`) →
  Diagnóstico M9 → Decisão M10 → Finalizador M10** e seta de retorno para o
  próximo ciclo. Uma linha própria mostra S70 e S60 nos ciclos em que trabalham. O documento é acompanhado em tempo real conforme avança pelos
  papéis ativos, preservando uma **trilha persistente de ciclos** (loop a loop)
  e o feed cronológico dos últimos passos.
- **Acompanhamento somente leitura de tentativas existentes:** o mesmo esquema
  animado pode ser acoplado a qualquer tentativa sem escrever em sua árvore de
  evidências:

```bash
bin/loop-primer --watch <ATTEMPT_ID>
# Ou via monitor de ciclos em modo animado ANSI:
.venv/bin/python scripts/watch_loop_cycles.py --attempt-id <ATTEMPT_ID> --animate --follow
```

#### Modelos do OmniRoute

A CLI lê os modelos do OmniRoute local (`127.0.0.1:20128`) a cada abertura e após
cada recusa. Todo modelo de texto anunciado pelos provedores aparece no seletor,
sem lista para manter. Imagem, áudio, vídeo, embeddings e rotas automáticas
(`auto`, combos) ficam de fora, porque uma rota automática pode trocar o modelo
entre chamadas.

Se um modelo escolhido antes deixar de existir, a CLI o substitui antes de congelar
o plano, nesta ordem:

1. mesma família no mesmo provedor, com o esforço mais próximo;
2. família mais parecida no mesmo provedor;
3. mesma família em outro provedor.

A troca nunca usa a família do outro lado, produção ou avaliação. Trocar de
provedor muda quem recebe o manuscrito: confira a lista de modelos na confirmação.

| Situação | O que a CLI faz |
|---|---|
| Modelo perdido, com substituto | Mostra `[trocado: era …]` ao lado do papel. |
| Modelo perdido, sem substituto aceitável | Mostra `[recusado]` e espera uma escolha manual. |
| Provedor recusa por falta de login ou configuração no OmniRoute | Retira da lista todos os modelos dele e volta à escolha de modelos. |
| OmniRoute fora do ar | Avisa e usa a [lista offline](docs/examples/omniroute-terminal-models.json) de 62 modelos. |
| Modelo perdido durante a execução | Encerra a tentativa, sem troca. A correção exige outra tentativa e novo `INICIAR`. |

Aparecer no catálogo não garante que o provedor aceite a chamada. Para ver a lista
em JSON, sem enviar inferência:

```bash
bin/run-omniroute-luna.sh list-models
```

O diagnóstico após uma parada inesperada usa `chatgpt/gpt-6.1-terra` ou um
substituto, mostrado na confirmação. Para executar sem ele, use `--no-maintenance`.
Regras completas no [ADR-128](docs/decisions.md#adr-128--catálogo-vivo-do-omniroute-e-substituição-automática-antes-do-plano).

#### Escolha de arquivos

A CLI abre a janela do gerenciador de arquivos do desktop (no GNOME, a do Nautilus)
para escolher:

- a fonte `.tex` do manuscrito;
- com `--manual-lean` ou `--formal-cooperation`, o JSON da configuração AMKL e o da
  política matemática. `--amkl-config` e `--math-policy` informam esses caminhos
  direto no comando; se você passar só um, a janela pede o outro.

Se você fechar a janela, Enter abre de novo, `D` permite digitar o caminho e Esc
volta à página anterior. A janela depende do pacote `zenity` do sistema. Sem ele, ou sem sessão gráfica
(por SSH, por exemplo), a CLI pede o caminho digitado. Links simbólicos são
recusados nos dois casos. Decisão no [ADR-129](docs/decisions.md#adr-129--escolha-de-arquivos-pela-janela-do-gerenciador-de-arquivos).

## Configuração e política

| Grupo | Função |
|---|---|
| `config/system.yaml` | Catálogo fechado de estados, ações, modos, pipeline e autoridade de escrita. |
| `config/gates.yaml` | Limites de `SOURCE_READY`, gates prévios e conjunto ordenado de treze gates M7. |
| `config/decision-policy.yaml` | Precedência, mapeamento de classificações, limites e papéis exigidos para finalização. |
| `config/budgets.yaml` | Defaults de execução, privacidade, orçamento, observabilidade, targets e routing. |
| `config/roles/*.yaml` | Topologia, responsabilidade, parent/children, profundidade e modos de cada papel. |
| `config/extensions.json` | Só na tentativa: escolha congelada de tarefas dinâmicas, pesquisa e limites de saturação, com hash no plano. |
| `config/rubrics/evaluation.yaml` | Escala, dimensões, thresholds e natureza compensável ou dura. |
| `config/schemas/*.json` | Formas fechadas e invariantes de tarefas, propostas, eventos, reports, receipts e decisões. |

Configuração é versionada e validada estrutural e cruzadamente. Durante uma
run, limites e política vinculados não podem ser trocados para ampliar
autoridade; alterações são destinadas a uma nova run e exigem nova autorização
quando envolvem execução. Endpoint local, nome de modelo, target, rota ou perfil
de orçamento são apenas dados de configuração — não prova de disponibilidade e
não habilitação automática.

Os defaults globais são deliberadamente conservadores: execução, modelos,
targets locais/remotos, APIs pagas e perfis de orçamento permanecem
desabilitados até configuração e consentimento explícitos.

As duas extensões vêm ligadas no `loop-primer` e desligadas no `prepare` do runner,
que as liga com `--dynamic-tasks` e `--related-research`.

## Operação segura

### Runtime local canônico

Este checkout usa CPython 3.14, declarado em `.python-version`, e somente
`$ROOT/.venv/bin/python` para comandos Python operacionais. Prepare o ambiente
com `bash bin/bootstrap-deps.sh`. O bootstrap recusa uma `.venv` movida,
quebrada ou criada por outra linha minor; remova-a e recrie-a em vez de usar
`python3` ou `pip` do sistema. Python 3.11--3.13 permanece apenas como matriz de
compatibilidade de pacote na CI.

### Validação offline

```bash
bin/check.sh
```

Esse check local valida superfícies canônicas, configuração, topologia,
profundidade, orçamento, observabilidade e defaults fail-closed. Ele não inicia
modelo, Ollama, Prime Agent, endpoint, API paga ou ciclo científico.

### Centro de Controle

```bash
bash bin/start-control-center.sh
```

Esse comando inicia somente a interface loopback descrita acima. A existência
do servidor e da UI não muda `live_ready`, não registra autorização de run e
não chama backend.

Para inspeção segura:

- prefira checks, status e projeções somente leitura;
- preserve `control/STOP`, roots de tentativa e reservas `UNCERTAIN`;
- não edite eventos, snapshots, manifests, receipts, ledgers ou pointers à mão;
- não trate arquivos em `runtime/` como configuração ou código atual;
- use `--no-related-research` quando o tema do manuscrito não puder sair da
  máquina nem em consultas curtas;
- consulte o [runbook](docs/runbook.md) antes de qualquer operação além das
  duas entradas acima;
- não invente um comando live. Execução científica requer decisão humana nova
  e um procedimento explicitamente delimitado.

## Estrutura do repositório

```text
LOOP-PRIMER/
├── .github/                         # CI e metadados de colaboração
├── .prime/
│   └── agent/
│       ├── prompts/                 # Templates project-local descobríveis
│       └── skills/article-loop/     # Pacote Python e interface Prime isolada
├── bin/                             # Entradas shell locais e fail-closed
├── config/
│   ├── roles/                       # 21 papéis de base e 8 de extensão
│   ├── rubrics/                     # Rubrica de avaliação
│   └── schemas/                     # JSON Schemas canônicos
├── control/                         # Testes contratuais e de marcos
├── docs/                            # Arquitetura, ADRs, contratos e runbooks
├── input/inbox/                     # Entrada canônica, tratada como não confiável
├── artifacts/                       # Original e derivados content-addressed
├── prompts/                         # Núcleos imutáveis, overlays e registry
├── scripts/                         # CLIs e componentes canônicos por marco
├── state/                           # Eventos, snapshots, locks, ledgers e decisões
├── versions/                        # Champion, challengers, Pareto e rejected
├── workspaces/                      # Merge e trabalho isolado por execução
├── reports/                         # Relatórios canônicos ou projeções derivadas
├── logs/                            # Metadados operacionais allowlisted
├── runtime/                         # Preset do terminal e tentativas novas
├── arquivo-historico/                # Acervo, índice de tentativas e evidências publicadas
├── AGENTS.md                        # Política canônica para agentes
└── README.md                        # Visão geral arquitetural
```

### Áreas que merecem atenção

- **`.prime/agent/skills/article-loop/`** contém os módulos do sistema e a
  camada de integração. Ela não autoriza alterar a instalação, o núcleo ou a
  configuração global do Prime Agent.
- **`config/`** e **`config/schemas/`** materializam contratos versionados; a
  documentação não os substitui.
- **`control/`** contém testes de contrato, unidade, integração offline,
  recuperação, concorrência e adulteração.
- **`docs/`** contém a arquitetura detalhada, decisões e procedimentos; ADRs
  têm precedência sobre descrições públicas conflitantes.
- **`scripts/`** implementa pontes e CLIs canônicas; **`bin/`** oferece poucas
  entradas operacionais com defaults conservadores.
- **`state/`** é estado durável do produto. Não é cache descartável.
- **`runtime/`**, quando presente, contém artefatos e evidências locais de
  tentativas. Não é fonte de implementação, pode conter tentativas congeladas,
  não é local seguro para reescrita e não deve ser versionado como produto
  documental sem política explícita.
- O [acervo histórico](arquivo-historico/README.md) guarda as tentativas encerradas e
  os lotes antigos, com um índice por ID e desfecho. Para auditar uma tentativa
  arquivada, siga o [runbook](docs/runbook.md#consultar-e-auditar-tentativas-arquivadas).
- **`AGENTS.md`** fixa autoridade, segurança e checkpoint. Planejamento e
  contexto de manutenção estão no acervo.

## Estado atual de prontidão

O MVP sintético tem uma execução com inferência real e entrega auditada, e a
revisão de TeX tem uma run real de oito ciclos pelo OmniRoute. As seções abaixo descrevem a cobertura estrutural e os requisitos para novas runs.

### 1. Estruturalmente implementado e validado offline

- máquina de estados, event log, recuperação e publicação durável;
- ingestão M3, preservação de fonte e gate `SOURCE_READY`;
- 21 papéis de base e 8 de extensão, prompts, blackboard, planejamento e ativação esparsa;
- tarefas dinâmicas, detecção de texto saturado e expansão por assuntos relacionados;
- M6 por tasks, workspaces, receipts e dublês explicitamente controlados;
- síntese, merge, challenger, treze gates, júri, diagnóstico e refoco;
- política canônica, Pareto, finalizador e auditoria independente da entrega;
- orçamento, observabilidade, routing, outputs e envelopes confiáveis;
- Centro de Controle loopback (web M14 com projeções, SSE, controles e drafts
  tipados) e Centro de Controle da CLI (`loop-primer` com catálogo vivo
  do OmniRoute, busca de modelos, volta entre páginas, menu final e esquema animado em tempo real
  persistente ciclo a ciclo, além da janela de escolha de arquivos).

“Validado offline” significa que contratos e cenários determinísticos foram
exercitados sem depender de um manuscrito real, modelo ou serviço externo. Não
é uma certificação científica.

### 2. Execução por comando explícito e preflight

- qualquer chamada de modelo local ou remoto;
- sessão Prime Agent e configuração de profundidade;
- smoke oficial M6 com endpoint loopback;
- envio de conteúdo a provedor, mesmo que gratuito;
- pesquisa de assuntos relacionados em buscadores externos, pelo OmniRoute;
- uso de API paga ou orçamento monetário;
- execução científica real, ciclos adicionais e julgamento routed real.

As novas execuções usam configuração atual válida, contexto admissível,
provider e modelo identificados e limites técnicos vinculados à tentativa.
O custo conhecido é registrado como dado contábil. [ADR-079](docs/decisions.md#adr-079--início-direto-e-remoção-dos-tetos-financeiros)

### 3. Não afirmado ou fora de escopo

- qualidade, correção, novidade ou publicabilidade de um artigo real;
- completude ou correção de um texto por ter sido declarado saturado;
- conferência das fontes citadas além do trecho devolvido pelo buscador;
- confiabilidade, disponibilidade ou adequação de um modelo específico;
- autonomia ilimitada, recuperação por tentativa automática ou decisão livre
  do modelo;
- operação remota do Centro de Controle, shell arbitrário ou edição genérica;
- sucesso live por decorrência de arquitetura, testes ou interface disponível.

Nos defaults versionados atuais, `live_ready=false`, execução de modelos está
desabilitada, APIs pagas estão desabilitadas, não há departamentos ou targets
ativos e a política de conteúdo remoto é `deny_remote`.

## Navegação para documentos internos

| Documento | Quando consultar |
|---|---|
| [Arquitetura canônica](docs/architecture.md) | Topologia, estado, fluxo de dados e autoridade de componentes. |
| [Decisões arquiteturais](docs/decisions.md) | Motivos, invariantes e consequências normativas de cada marco. |
| [Compatibilidade do Prime Agent](docs/compatibility.md) | Superfícies verificadas, limites de versão e profundidade RLM. |
| [Runbook local](docs/runbook.md) | Instalação, preparação de runs, tarefas novas e expansão, início, acompanhamento, auditoria e STOP. |
| [Templates de entrada](docs/templates-entrada.md) | Formatos por arquivo, respostas de IA, exemplos e validadores. |
| [Centro de Controle](docs/control-center.md) | Inicialização loopback, segurança, SSE, controles e configuração. |
| [Contrato do smoke M6](docs/m6-official-smoke.md) | Escopo de uma tarefa, preflight, contexto e parada obrigatória. |
| [Aceitação M13](docs/m13-system-acceptance.md) | Prova offline de composição e limites da auditoria de entrega. |
| [Demonstração do MVP com Ollama](docs/demo-mvp-local.md) | Ciclo real concluído, decisão, artefatos e instruções de auditoria. |
| [Acervo histórico](arquivo-historico/README.md) | Planejamento, handoffs, relatórios e registros de execuções anteriores. |
| [Política para agentes](AGENTS.md) | Autoridade, segurança, escopo e protocolo de checkpoint. |

## Contribuição e limites para agentes

Antes de editar, contribuidores assistidos por IA devem ler `AGENTS.md` e
abrir as fontes específicas do escopo. Contratos, schemas, configuração e ADRs
prevalecem sobre exemplos, runtime e documentação histórica.

Mudanças devem preservar fontes e evidências, manter defaults fail-closed e
adicionar testes proporcionais. Alterações de arquitetura, política, segurança,
estado durável ou comportamento de execução exigem atualização prévia de
[`PLANS.md`](arquivo-historico/orientacao/PLANS.md) e do ADR aplicável. Serviços, modelos, Prime Agent, rede e APIs não
devem ser iniciados por padrão.

Consulte também [CONTRIBUTING.md](CONTRIBUTING.md) e
[SECURITY.md](SECURITY.md). O projeto é distribuído sob a licença
[MIT](LICENSE).

**Autor:** [@Walc21](https://github.com/Walc21)
