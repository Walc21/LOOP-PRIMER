# Auditoria dos contratos antes da nova tentativa

A referência remota é a [main do LOOP-PRIMER no GitHub, commit `4fc62e9`](https://github.com/Walc21/LOOP-PRIMER/commit/4fc62e97f9173ea4dc8b6024cb7d86b05ca2699c), confirmada em `origin`. A comparação usa a árvore desse commit e o checkout de `codex/primeira-execucao-verdadeira`, incluindo sua configuração e suas alterações locais. A operação para na revisão, antes de preparar ou despachar uma nova tentativa real.

## Papéis e seus contratos

| Papel | Entrega verificada no contrato |
|---|---|
| M3 | Fixa identidade e hash do PDF de origem. Publica `SOURCE_READY` quando a fonte utilizável passa nos critérios de ingestão. |
| M5 / M00 | Derivam agenda e dependências a partir do impacto, dos alvos autorizados e dos limites. Fixam a ativação para M6. |
| M6 | Valida as vistas fechadas, tarefas, recibos e hierarquia. Uma tarefa congelada fica sem despacho. No AMKL, a agenda é S30 → S20 → S10 → S40 → S50, filtrada pela ativação. |
| S30 / W31, W32, W33 | Consolidam fortalecimento. W31 trabalha em enunciados e constantes, W32 em generalizações, W33 em aplicações e exemplos. Em AMKL, esses três papéis podem propor termos em `lean_proofs`. |
| S20 / W21, W22, W23 | Consolidam verificação. W21 confere definições, notação e hipóteses, W22 teoremas e provas, W23 cálculos e reprodutibilidade. A revisão estruturada de escopo AMKL cabe a W21 e W22. W22 também registra o pedido de gate matemático. |
| S10 / W11, W12, W13 | Consolidam estrutura. W11 trata resumo e introdução, W12 organização e dependências lógicas e W13 contribuições e conclusão. |
| S40 / W41, W42, W43 | Consolidam texto e semântica. W41 trata linguagem, W42 significado e escopo e W43 coesão e estilo. |
| S50 / W51, W52, W53 | Consolidam apresentação. W51 trata LaTeX e referências, W52 apresentação matemática e W53 conformidade do PDF final. |
| M7 → M8 → M9 → M10 → M13 | Merge e gates → júri cego e meta-revisão → diagnóstico → decisão transacional → auditoria independente. |

Os 21 YAMLs de papéis, `config/system.yaml` e os schemas canônicos de `AgentTask`, `AgentProposal` e `DepartmentPacket` coincidem com a main. As alterações de prompts imutáveis concentram-se em W31, W32 e W33, com foco na entrega formal e no relato do que falta. W22 continua podendo solicitar verificação sem emitir o certificado. A restrição de uma única tarefa S10 ou W11 pertence ao smoke oficial.

## Divergências encontradas

| Achado | Disposição |
|---|---|
| A branch introduziu cooperação e oferecia a qualquer alvo sem apoio os roteiros de enumeração, maximização e triângulos do P2520. | Corrigido. Sem apoio específico, W32 e W33 recebem orientação de acordo com seu papel e com o alvo registrado. W31 recebe os nomes e os IDs dos dois auxílios certificados. A revisão formal também parte da obrigação que falhou. |
| Um auxílio aprovado preliminarmente pelo Lean podia ser excluído na revisão de escopo e deixar a tentativa falhar mais adiante como divergência de integridade. | Corrigido. O dispatcher conserva a publicação e recusa a passagem a M7 com os papéis cujos alvos ficaram de fora. Rejeição formal e veto de escopo ficam identificáveis pelos recibos. |
| O runner devolvia `stopped` para `CONTINUE_UNCHANGED` e `REFOCUS_AND_CONTINUE`, embora M10 tivesse aplicado a decisão em `CYCLE_COMPLETE`. | Corrigido. M13 confere `next-cycle.json` e a versão mantida. O runner pode entrar no próximo ciclo previsto. A agenda desse ciclo segue as regras vigentes de impacto e ativação do M5. |
| No perfil AMKL com política matemática congelada, o schema da resposta limita as operações diretas dos 15 workers a `no_op`. | Encontrado também na main. Nesse perfil os workers ainda analisam e propõem dentro de seus contratos. Edições livres do texto por propostas ficam fora do perfil. A branch permite materializar o apêndice a partir da certificação, via M7. |
| A branch mudou a composição e a admissão de chamadas OmniRoute e a evidência financeira do recibo. | São ajustes operacionais dos perfis configurados. O schema do recibo passou a admitir custo e reserva desconhecidos quando o regime aplicável permite. Limites técnicos, ligação ao plano, identidade da tarefa, validação e reconciliação continuam sendo verificados. |
| O ADR-087 mudou a gramática Lean e o limite de heartbeats para a prova do P2520. O hash do verificador passou a divergir do registrado no corpus experimental. | O ensaio ADR-070 recusou a preparação em oito testes por incompatibilidade do ambiente fixado. O corpus e a validação congelada foram preservados. Uma tentativa avulsa usa um novo plano com o ambiente efetivo. |
| O apêndice certificado aceito na rodada anterior exige `amkl-cycles=1` e só é materializado no ciclo 0. | Limitação pendente para uma sequência de expansões no mesmo plano. A continuação geral com Champion está disponível. Repetir ou acumular apêndices exige definir como cada extensão é registrada, verificada e incorporada sem repetir material anterior. |
| A ação de refoco deixa um checkpoint auditado. O runner recebe o Champion e volta ao M5 pela agenda de impacto. | A ligação entre um alvo de refoco sugerido por M9 e a escolha de novos alvos formais de expansão fica aberta. Os alvos Lean de uma tentativa continuam congelados na configuração. |

### OmniRoute e o contrato do papel

O runner reúne o prompt congelado do papel e a tarefa da vista autorizada no `content` enviado. Preserva `stream: false`, autenticação por variável de ambiente e projeção do schema conforme o papel. Lê `choices[0].message.content` como conteúdo científico. O runtime repõe a identidade canônica usando a tarefa, verifica o schema de destino e liga os bytes ao recibo antes de publicar `agent-proposal.json` ou `department-packet.json` no workspace. Uma resposta inválida ou cuja execução ficou incerta segue a disposição de seu recibo. O modelo não escolhe o caminho de destino nem a identidade da tarefa.

### Destino da prova e do manuscrito

Na cooperação, W32 → Lean → W33 → Lean → W31 → Lean acontece dentro de S30. Auxílios aceitos preliminarmente vão a W31 com a identidade e o hash do recibo. A admissão final depende também da revisão de escopo por W21 e W22. Termo rejeitado sai do caminho certificado, continua registrado como evidência, e dependentes ficam inelegíveis até satisfazer os pré-requisitos. A revisão formal prevista no plano pode submeter uma nova proposta. A cooperação com entrega obrigatória ausente termina antes da construção do challenger. Fora da cooperação, extratos rejeitados podem coexistir com outros aceitos no mesmo ciclo.

M10 mantém A em caso de rejeição, Pareto ou continuação e passa a apontar para B quando há promoção. Depois do M13, o ciclo seguinte, quando previsto, inicia com a versão vigente, a raiz AMKL compatível e claims revalidadas. O original de M3 permanece rastreável. Júri e meta-revisão conservam os critérios existentes.

## Validação offline

- A bateria de 106 testes passou em ativação, contratos de escopo, transporte Luna, M8 roteado, revalidação e auditoria M13.
- Integrações com Lean 4.28.0 real e respostas de modelo simuladas comprovaram admissão cooperativa, preservação de recibo de rejeição, bloqueio por veto de escopo, replanejamento com Champion promovido ou mantido e o caminho do runner até a auditoria. Um teste dedicado também verificou o checkpoint de refoco e rejeitou sua adulteração.
- A bateria adicional teve 34 aprovações e oito erros de preparação no ensaio ADR-070, todos pelo mesmo desacordo entre o ambiente Lean atual e o fingerprint congelado do corpus. As falhas aconteceram antes do despacho. Nenhuma chamada real foi iniciada.

## Entrada para a revisão da próxima tentativa

Uma entrada adequada é uma nota curta com enunciado e demonstração já presentes. Uma opção é o fechamento da divisibilidade sob soma, com espaço para uma extensão verificável a somas finitas ou combinações lineares. A tarefa deve propor, avaliar e testar uma ampliação do manuscrito. O plano da tentativa deve identificar se o ensaio vai medir uma expansão certificada avulsa ou a continuação do Champion por vários ciclos sob um perfil compatível. Os limites do apêndice avulso impedem usar esse perfil como evidência de expansão cumulativa.

[Fluxo e destinos no README](../../README.md) · [Decisão e critérios de continuação](../../docs/decisions.md#adr-091--destino-das-provas-e-entrada-do-ciclo-seguinte)
