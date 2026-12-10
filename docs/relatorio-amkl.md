# Relatório técnico da AMKL no Loop Primer

- **Data** 8 de dezembro de 2026
- **Branch local** `feature/amkl`
- **Base** `amkl-experimental-base` em `5e35ef966b1c004f2fcd6227632ced590d0ce6d7`
- **Prontidão** Fluxo AMKL validado com Lean local e inferência simulada. A execução científica exige um corpus preparado e verificação matemática independente do challenger.

A branch, a tag e o objeto de referência foram conferidos antes das edições.
A árvore de trabalho começou limpa e a verificação local de conectividade Git
passou. A `main` e a tag conservam o commit de referência. A implementação é
local. O checkpoint intermediário `dd5902d55c547c775e9f91d31915af728a2a21e6` foi publicado na branch remota autorizada. A etapa de integração usa fixtures e permanece local.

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
**Pendente** identifica uma função ou cenário que ainda requer verificação.

| Requisito e origem | Implementação e evidência | Situação |
| --- | --- | --- |
| Contexto lógico identificado e certificação de enunciado fechado. Teoria §§4–5 e Contratos §4 | `amkl/Verify.lean` e `amkl/verification.py`. O kernel valida a declaração no ambiente identificado por hashes do compilador, dos imports, do verificador e da política. | Validado offline com Lean 4.28.0. |
| Rejeição de prova inválida, incompleta ou com axioma indevido. Contratos §4.1 | Elaborador com entrada restrita a termos, inspeção de incompletude, verificação explícita do kernel e coleta de axiomas alcançáveis. Testes incluem prova de tipo errado, lacuna, `sorry` transitivo, axioma transitivo, código fora da gramática e tentativa de introduzir comando em um termo. | Validado offline. |
| Correspondência do extrato com a afirmação científica e revisão independente. Contratos §§1.1, 3 e 4.1 | `amkl/evidence.py` vincula a revisão de W21/W22 consolidada por S20 ao hash do extrato, à afirmação e ao contexto. A troca do enunciado invalida o vínculo. | Validado offline no fluxo M6 roteado, com produtores e revisores simulados, evidências congeladas e consolidação S20. |
| Admissão de lema após `REJECT` e trilha independente. Teoria §4.2 e Corolário 5.6, Contratos §§3, 5 e 8 | `amkl/library.py` e teste `FrozenReceiptIntegration`. O finalizador M10 rejeita o challenger, o lema é certificado por Lean e publicado em raiz própria. O teste compara o manifesto do champion, os eventos originais e o resultado da auditoria M13. | Validado em fixture sintética e no despacho M6 com backend substituído por fixture. |
| Persistência, reabertura, dependências reais e integridade do grafo. Contratos §§4–6 | Núcleo e proveniência com identidades distintas. Ordem topológica com desempate determinístico. Dependências são extraídas do tipo e do termo elaborados, comparadas com as declaradas e revistas na reabertura. Um ramo com dependência ausente não bloqueia um ramo independente. | Validado offline. |
| Escrita concorrente, interrupção e recuperação. Contratos §5.1 | Lock exclusivo, objetos e recibos por hash, estágio recuperável, publicação atômica e sincronização durável. A troca da raiz ativa é o ponto de visibilidade. | Validados dois escritores concorrentes e uma interrupção antes da troca da raiz. Queda física de energia e ENOSPC não foram exercitados. |
| Reuso, memória de investigações e reduções conjuntivas. Teoria §§4.2 e 6, Contratos §7 | `amkl/search.py` recupera resultados por ambiente, tipo e relevância textual, mantém registros auxiliares e permite checar aplicações no Lean. O teste `test_impact_closure_plan_and_observed_transfer` compõe e certifica um resultado posterior com dependência real das duas premissas. | Validado offline para casamento de tipo elaborado e composição. Instanciações arbitrárias, varredura periódica e cobertura de domínios amplos permanecem sem validação. |
| Reativação adaptativa e orçamento. Teoria §6, Contratos §§7.1–7.3 | Índice reverso de formas elaboradas, seleção determinística e retorno ao planejador M5. Testes confirmam elegibilidade após completar as premissas e recusa abaixo do saldo ou do limite de papéis. | Validado offline em dois ciclos, com orçamento M12 compartilhado e reativação por impacto no modo completo. |
| Três condições e métricas de ablação. Teoria §§7–8, Contratos §9 e matriz do usuário | `scripts/amkl.py` expõe `baseline`, `partial` e `complete`. O M13 vincula resultados ao tipo elaborado do alvo e separa custos de inferência e Lean por ciclo. O comando local mede tempo exclusivo nas cinco fases. A métrica de reuso exige dependência da prova aceita. | Os três modos foram exercitados com Lean real e inferência simulada. O pareamento de contexto da condição D permanece pendente. |
| Transferência sob vista fixa. Contratos §9 | `amkl/transfer.py` valida um checkpoint de construção no M13. A rodada independente instala por hash a vista inicial autorizada e preserva o vínculo com a evidência original. | Exercitada no mesmo host, com um novo objetivo e dependência real de um lema transferido. A auditoria recusa a origem adulterada. |
| Evolução e revogação. Contratos §10.1 | Ambiente diferente produz espaço de armazenamento independente. Revogação gera nova raiz, remove descendentes dependentes, conserva a vista histórica e emite fila de revisão vinculada às origens. | Revogação e leitura histórica validadas offline. Ferramenta de migração entre ambientes e revisão automática de candidatos pendentes. |
| Preservação da trilha científica e compatibilidade de módulos. Teoria §3 e Contratos §§1–3 | A AMKL é aditiva. O leitor usa os esquemas de recibo existentes e o planejador usa o M5. O caso sintético usa os gates, o júri, o finalizador e o auditor existentes. | Validado em fixture M6–M13 e com promoção real M10 e reentrada M6 na regressão M8. Sem demonstração em execução real. |

## Componentes e decisões

| Arquivos | Responsabilidade |
| --- | --- |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{Verify.lean,verification.py}` | Interface Lean, fingerprints de ambiente e tipo, isolamento e recibo formal. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{library.py,evidence.py}` | Certificação em lote, raiz ativa, recuperação, revogação e releitura dos recibos M6. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{search.py,metrics.py}` | Grafo de justificações, reduções independentes, prévia de impacto e métricas ligadas a recibos. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{operational.py,formal_execution.py,formal_receipts.py,transfer.py}` | Coordenação de ciclos, reserva, recibos Lean e auditoria da vista de origem. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/timing.py` | Relógio por fase, subtotal até a publicação formal e leitura da medição vinculada aos eventos. |
| `.prime/agent/skills/article-loop/src/article_loop/{budget.py,delivery.py,evaluation.py,execution.py,gates.py,orchestrator.py,synthesis.py}` | Ledger compartilhado, integração M5–M13 e verificação de champions promovidos. |
| `config/schemas/{budget-event.schema.json,formal-receipt.schema.json}` | Contratos de eventos e recibos formais. |
| `scripts/local_loopback_full_cycle.py` | Preparação e despacho local configuráveis para AMKL. |
| `.prime/agent/skills/article-loop/pyproject.toml` | Inclui `Verify.lean` nos dados do pacote existente. |
| `scripts/amkl.py` | CLI de inspeção, prévia de planejamento e auditoria de um ciclo já concluído. |
| `control/test_amkl*.py`, `control/amkl_lean_integration.py`, `control/amkl_operational_integration.py`, `control/amkl_mathlib_example.py`, demais testes M7/M13 alterados | Contratos, integração Lean, ciclos operacionais com dublês e exemplo com Mathlib. |
| `PLANS.md`, `docs/decisions.md` | Plano incremental e ADRs 047–048. |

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

## Contratos operacionais e limites

O ADR-048 distingue reservas de inferência e de verificação formal no mesmo
ledger. Ambos os tipos consomem o saldo de tempo, obedecem ao deadline e
respeitam pausa, STOP e reservas incertas. O limite de chamadas continua
contando inferência. A operação Lean registra entrada e ambiente por hash,
resultado, duração observada, reserva e recibo. O auditor M13 confere a
cobertura de cada tipo, os vínculos de reconciliação e as evidências dos ciclos
anteriores. Quando o recibo foi publicado antes da interrupção, a reconciliação
reutiliza seus bytes. Uma operação admitida sem recibo permanece incerta.

O M6 fixa a raiz da biblioteca, o champion e o mapa de ativação em cada
ciclo. As propostas são recebidas pelo fluxo roteado existente. W21 e W22
revisam o escopo dos extratos produzidos por W31–W33 e S20 consolida as
revisões. A publicação local precede o evento de síntese, que registra o hash
do resultado. No ciclo seguinte, o modo completo usa as premissas
certificadas para reativar trabalhadores dentro dos limites do M5.

Nos planos AMKL versão 3, o histórico de cada especialista reúne até oito de
seus próprios recibos anteriores. O locator fixa o hash da vista, que é
conferido na materialização. Uma primeira tentativa da fixture genérica
excedeu o contexto padrão. Com a variante já prevista de 32 mil e a vista
local do papel, a fixture chegou ao M7 sob os limites existentes. Manuscritos
maiores ainda precisam caber no perfil de contexto autorizado.

A validação operacional empregou Lean 4.28.0, subprocesso isolado e backends
de inferência substituídos por fixtures. O comando local foi exercitado com um
backend substituído. O caminho Prime Agent e uma execução com modelos reais
ainda exigem validação em etapa autorizada.

O verificador aceita um subconjunto explícito da linguagem de termos Lean,
com até 16 KiB por termo e 32 declarações por invocação, incluindo o fecho
de dependências. A desigualdade escalar e a cota de somas finitas da seção 8
foram certificadas com Mathlib. A validação desse exemplo cobre as fórmulas
(7) e (8), com seus vínculos de prova, e usa uma instalação local específica.
O isolamento foi exercitado neste host Linux. A migração entre ambientes e a
revisão automática de candidatos afetados por revogação continuam pendentes.

A integração usa biblioteca própria por execução e política. A transferência
vincula uma tentativa irmã de construção e preserva nela os recibos M6. O
destino instala a vista por hash e o M13 revalida tanto a origem quanto o
destino. O protocolo validado pressupõe que o caminho original permaneça
disponível no mesmo host. Migração de uma tentativa e de suas evidências para
outro caminho continua fora dessa validação.

A medição por alvo exige compatibilidade de tipo Lean, afirmação e papel.
Cada condição elabora os alvos no mesmo ambiente e pode obter um certificado,
inclusive o baseline sem retenção. O auditor informa operações e tempos por
ciclo. `lean_budget_seconds` representa o débito arredondado das mesmas
operações listadas em milissegundos. Os dois valores não são parcelas aditivas.
O auditor informa separadamente tempos de inferência de geração e revisão,
tokens reportados e custos por moeda. O resultado da tentativa guarda também
as durações exclusivas do relógio monotônico em `phase_ns`. Some essas cinco
parcelas para obter o tempo de parede medido do ciclo, desde a preparação local
até a conclusão ou interrupção reconhecida. Compare os recibos M12 em suas
unidades originais. Eles medem operações que já estão dentro das fases.
Na versão 2, `formal_publication.phase_ns` mede o prefixo até `SYNTHESIS_READY`,
que fixa o hash da publicação formal antes da construção do challenger. Esse
subtotal está dentro do total. Ele pode ser associado aos certificados por alvo
para estimar certificação até um orçamento de tempo declarado previamente.
Medições versionadas anteriores conservam o total disponível, com subtotal
indisponível. Ciclos interrompidos antes da publicação também ficam sem subtotal.
O preflight operacional e a publicação do arquivo de medição ficam fora da
janela. Uma interrupção abrupta antes de publicar `outcome.json` deixa o
tempo de fase indisponível. O pareamento de contexto da condição D e a
recuperação especializada de saída estruturada com AMKL permanecem pendentes.

O gate matemático M7 requer aprovações independentes vinculadas aos bytes do
challenger e aos pedidos W22. A admissão de um lema AMKL certifica seu termo
Lean. A validação da relação de uma revisão matemática com o manuscrito ainda
exige evidência própria. Nos testes sintéticos essa evidência vem do verificador
da fixture. O comando genérico conserva o gate, que recusa um challenger sem
aprovações. O teste pelo caminho genérico certificou `AMKL.Premise`, preservou
a falha de `correctness_math` em `CANDIDATE_BUILT`, registrou as durações e
encerrou sem chamadas ao júri. Na caixa de entrada atual, o `paper.tex` do
ZIP coincide byte a byte com a fonte da fixture sintética. Preparar uma
execução científica completa exige selecionar os manuscritos e alvos reais e
estabelecer como será obtida a verificação independente de cada challenger.
Para cada caso, congele o PDF e suas fontes, a afirmação com localizador, o
enunciado Lean e seus imports. Fixe antes do ensaio as famílias pareadas, as
repetições, os limites de recursos e a regra de custo. A aprovação M7 precisa
se referir ao hash do challenger construído, à afirmação e ao recibo da
solicitação W22. O schema aceita evidência formal, simbólica, revisão manual
da prova e recálculo independente. A escolha do método e o modo de integrar
essa evidência à tentativa real ainda precisam ser definidos.

O backend local envia temperatura zero e não envia uma semente de amostragem.
A semente de ordenação do júri M8 controla a apresentação cega. O pareamento
de sementes da inferência pede confirmação de suporte do provedor e uma
política de execução que vincule essa semente à requisição auditada.

Após promoção de um novo champion, o claim precisa ser revisto e vinculado ao
novo conteúdo antes de outro ciclo AMKL. A execução local fecha nesse ponto
quando o hash do champion deixa de corresponder ao claim. Para ciclos com o
mesmo champion, o claim conserva a vinculação aos bytes e é atualizado no
blackboard antes das verificações subsequentes.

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
O comando operacional aceita um documento JSON de política com as chaves
`version`, `mode`, `lean_toolchain`, `environment_sha256`,
`timeout_seconds`, `imports`, `import_roots`, `targets` e `reductions`.
O modo é um dos três valores da tabela. O campo `environment_sha256` deve ser
o fingerprint obtido no status da CLI para o mesmo Lean e os mesmos imports.
Em um alvo, `claim: "$source"` referencia a única afirmação de entrada
registrada pelo comando local. Outras afirmações usam seus IDs canônicos.
Para um manuscrito não sintético com alvos, `source_claim` fornece os campos
`text`, `type`, `location` e `evidence`, vinculando o identificador
da afirmação ao champion efetivamente ingerido.

O esqueleto seguinte ilustra os campos. O texto, o localizador e o enunciado
devem corresponder ao manuscrito escolhido. O valor do fingerprint vem de
`scripts/amkl.py --lean-toolchain "$AMKL_LEAN" --library-id inspecao status`.

```json
{
  "version": 1,
  "mode": "complete",
  "lean_toolchain": "/caminho/canonico/para/lean",
  "environment_sha256": "substituir-pelo-fingerprint",
  "timeout_seconds": 30,
  "imports": [],
  "import_roots": [],
  "source_claim": {
    "text": "O enunciado científico apresentado na página indicada.",
    "type": "theorem",
    "location": {"page": 1, "section": "proof"},
    "evidence": ["page:1"]
  },
  "targets": [{"worker": "W31", "claim": "$source", "statement": "True"}],
  "reductions": [{
    "goal": "True ∧ True",
    "premises": ["True"],
    "conditional_proof": "fun h => And.intro h h",
    "claim": "$source",
    "worker": "W32",
    "family": "exemplo"
  }]
}
```

Para formar as três políticas sem editar o código, salve o objeto como
`politica-completa.json` e gere as outras duas com `jq`.

```bash
jq '.mode = "baseline"' politica-completa.json > politica-baseline.json
jq '.mode = "partial"' politica-completa.json > politica-parcial.json
```

Um operador pode preparar uma tentativa isolada com
`scripts/local_loopback_full_cycle.py prepare --producer-model ... --juror-model ... --amkl-config politica.json --amkl-cycles 2`.
A preparação congela o hash da política e os limites, incluindo um teto de
22 chamadas de modelo por ciclo e 3.600 segundos de tempo compartilhado.
A execução real requer autorização própria e deadline futuro. O argumento
`--amkl-config` seleciona a política sem alterar o código-fonte.

O comando abaixo inspeciona a disposição científica e os resultados por alvo
em uma tentativa concluída. A auditoria lê os recibos existentes.

```bash
.venv/bin/python scripts/amkl.py --project "$TENTATIVA" audit --run-id "$RUN_ID" --cycle "$CICLO"
.venv/bin/python scripts/amkl.py --project "$TENTATIVA" timing --run-id "$RUN_ID"
```

Se o ciclo encerrou com `gates_failed`, use a auditoria de checkpoint.

```bash
.venv/bin/python scripts/amkl.py --project "$TENTATIVA" audit --run-id "$RUN_ID" --cycle "$CICLO" --gate-checkpoint
```

O escopo `amkl_gate_checkpoint` revalida candidato, fonte, publicação e
recibos reconciliados, identifica os gates reprovados e inclui os certificados
por alvo e as duas janelas de custo disponíveis. Uma falha no M7 permanece em
`CANDIDATE_BUILT`, sem julgamento e sem disposição científica. Na comparação,
inclua o custo desses casos e relate separadamente qual alvo foi certificado e
qual foi a disposição do manuscrito. Uma interrupção anterior ao checkpoint
não produz essa evidência formal completa.

`timing` lê a medição de todos os ciclos da tentativa, inclusive um ciclo
encerrado por gate. O comando confere o hash do plano, a política e os eventos
canônicos. O M13 continua sendo a fonte para determinar quais alvos foram
certificados. Para comparar transferência, exporte a medição da construção
uma vez e as medições de cada rodada posterior. Declare o número de rodadas
antes do ensaio e informe o custo da construção separado, o custo por rodada
e o custo amortizado da construção por rodada. Declare também como tratar
tentativas interrompidas ou sem medição publicada.

Para transferência, selecione a saída M13 de uma tentativa de construção
concluída. Acrescente o objeto `transfer` à política `partial` ou `complete`
da tentativa seguinte. Use o nome do diretório irmão em `attempt`, os campos
`run_id`, `cycle_id` e `event_tip_sha256` do M13 em `run`, `cycle` e
`event_tip_sha256`, e a vista final `publication_root` em `root`. Se a
última publicação não gerou uma nova vista, use `input_root`. Cada tentativa
de transferência usa `--amkl-cycles 1`. Use alvos distintos dos avaliados
na construção e selecione previamente famílias e sementes pareadas. O baseline
usa a política sem o campo `transfer`. Preserve a origem no caminho original.

## Validação e commits

| Verificação | Resultado |
| --- | --- |
| Regressão da base M0–M14 | 590 casos em 378,238 s. 589 aprovados, 1 ignorado no M6 e 0 falhas. |
| Regressão da branch M0–M14 e AMKL | 595 casos em 360,906 s. 594 aprovados, 1 ignorado no M6 e 0 falhas. Inclui cinco testes unitários novos. |
| Regressão após a correção M8 | 604 casos em 400,775 s, com 603 aprovações, 1 exceção M6 e 0 falhas. |
| Regressão após medição por alvo e transferência | 604 casos em 427,832 s, com 603 aprovações, 1 exceção M6 e 0 falhas. |
| Regressão após medição por fase e histórico por papel | 606 casos em 483,611 s, com 605 aprovações, 1 exceção M6 e 0 falhas. |
| Regressão após auditoria de checkpoint e subtotal formal | 606 casos em 457,032 s, com 605 aprovações, 1 exceção M6 e 0 falhas. |
| Integração explícita com Lean 4.28.0 | 11 testes aprovados, 0 ignorados e 0 falhas. O caso M6–M13 também foi reexecutado com a comparação integral da auditoria antes e depois da admissão. |
| Integração operacional M5–M13 com Lean e inferência simulada | 5 testes aprovados em 265,563 s: três modos em dois ciclos, comando local com backend simulado e revalidação após promoção. |
| Integração final Lean e M5–M13 | 17 testes aprovados em 467,669 s, incluindo os três modos, métricas por alvo, auditoria sem subprocesso Lean e transferência com recusa após adulteração na origem. |
| Integração após medição por fase e histórico por papel | 18 testes aprovados em 530,186 s. Inclui os três modos, a transferência, a medição em ciclos completos e o encerramento genérico no M7 com lema Lean válido e sem aprovação independente. |
| Integração após auditoria de checkpoint e subtotal formal | 18 testes aprovados em 507,727 s. Inclui exportação da evidência em `CANDIDATE_BUILT`, recusa de recibo adulterado e recusa de subtotal incompatível com o ciclo. |
| Exemplo da seção 8 com Mathlib | 1 teste aprovado, com repetição em 68,174 s. O kernel aceitou três declarações e confirmou as dependências abaixo. |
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

No exemplo Mathlib, `AMKL.Finite` depende diretamente de `AMKL.Pointwise`,
que depende diretamente de `AMKL.Scalar`. O kernel registrou somente os três
axiomas da política padrão. Essa é uma verificação standalone do kernel.
Os ensaios operacionais acima cobrem a emissão de recibos M12. A Mathlib
já oferece `two_mul_le_add_sq` e `add_sq_le`. O protocolo deve registrar esses
equivalentes de base ao avaliar se o reuso trouxe ganho adicional.

| Identidade da checagem Mathlib | SHA-256 |
| --- | --- |
| Ambiente lógico | `f6dd3f3b4f1cb5c41fd72ca64701339cb21e06c3b718cc314c0423afab6269b9` |
| Tipo de `AMKL.Scalar` | `06e6f4a0b81f36c6b136f477a66520f23dd69cd3ccdf651006c76b1f29735585` |
| Tipo de `AMKL.Pointwise` | `ae0083d9d11dabb8b413777394ff5cfd11e59c50611fdf4d0eb80ff3ec8b17aa` |
| Tipo de `AMKL.Finite` | `48081652a540c91e61db714c9da54b832ae156a6cba446c28dc21439fcdfe572` |

Comandos de reprodução offline, a partir da raiz do repositório.

```bash
.venv/bin/python -m unittest discover -s control -p 'test_*.py' -q
PYTHONPATH=.prime/agent/skills/article-loop/src AMKL_TEST_LEAN_TOOLCHAIN="$AMKL_LEAN" \
  .venv/bin/python -m unittest control.amkl_lean_integration -v
AMKL_TEST_LEAN_TOOLCHAIN="$AMKL_LEAN" \
  .venv/bin/python -m unittest control.amkl_operational_integration -v
PYTHONPATH=.prime/agent/skills/article-loop/src AMKL_TEST_LEAN_TOOLCHAIN="$AMKL_LEAN" \
  AMKL_TEST_MATHLIB_PACKAGES="$PROJETO_MATHLIB/.lake/packages" \
  .venv/bin/python -m unittest control.amkl_mathlib_example -v
```

O caso ignorado continua sendo
`OfficialM6SmokeTests.test_frozen_real_attempts_remain_byte_for_byte_unchanged`.
Os dois diretórios de tentativas históricas exigidos estão ausentes no checkout.
O teste complementar de preservação passou. A preservação dos bytes daquelas
duas tentativas específicas segue sem verificação. Os testes preexistentes e
suas condições de aceitação foram mantidos. O catálogo exato de schemas passou
a incluir o novo recibo formal. Um teste de contagem de guardas foi atualizado
de 12 para 13 porque a execução agora verifica também o deadline depois da
auditoria de entrega; o novo teste continua exigindo a contagem exata.

O erro M8 anterior vinha de uma fixture que copiava `v0000` e alterava
somente seu identificador para `v0001`. O teste corrigido usa uma promoção
M10 e, no ciclo seguinte, verifica a retomada do planejamento após uma
interrupção entre o journal canônico e o espelho M6. Após os gates do segundo
ciclo, a fixture altera a cópia descartável do PDF de `v0000` para confirmar
que o júri usa o champion vinculado ao challenger. O teste preserva a
condição original de aceitação e a regressão foi aprovada.

| Commit local | Entrega |
| --- | --- |
| `48a902a4ee203d1429102ea3e10d82f189e39505` | Verificador Lean isolado e testes formais iniciais. |
| `ced8a67e41c2a2f7047ffcbe320a2fdec07f30cb` | Biblioteca transacional, recibos, revogação e recuperação. |
| `888ee911bf28217946f6199a14f8b0ab20ac849e` | Vínculo M6, planejamento M5, composição, métricas e prévias. |
| `dd5902d55c547c775e9f91d31915af728a2a21e6` | Relatório intermediário e diagnóstico operacional, publicado na branch remota autorizada. |
| `fe8b7fde56ca5c7656690d2d800f8f1d637747b2` | Reservas formais no M12 e recibos Lean reconciliáveis. |
| `e173a968b033542d98cce1d58bb6bf01fb4436f9` | Proteção contra dublês não autorizados na verificação formal. |
| `08a8471cebc10f38cf756252ddeb9ef1eb591022` | Atualização do catálogo exato de schemas para o recibo formal. |
| `30f74dccbbcb26233331768aa893576d40d67ffd` | Integração dos ciclos roteados, auditoria histórica e testes operacionais. |
| `2511157459e862bf3e4bea0ce15252d3f8ad4a17` | Checkpoint local da primeira integração e diagnóstico M8. |
| `f6ead30531494034a9899f04844fbca9288d2ecf` | Vínculo do ciclo M6 ao champion promovido e regressão M8 com promoção real. |
| `6b5286aa107598d173a8b135fedbb9c59f3b776b` | Identidade formal dos alvos e custos de operações verificados por ciclo. |
| `a61b226f93e909abb53f94cb5e0d7cc018f2834a` | Transferência entre tentativas irmãs com auditoria de origem. |
| `e1b2ac2a8ea84bdb40f65a32bed76e6ce8587f2e` | Certificação do exemplo de somas finitas com Mathlib e reuso transitivo. |
| `f77ec58ec8d18248b81002c57624b9916c340961` | Histórico enxuto e vinculado aos recibos de cada especialista. |
| `ee49374ecb98c8a504c54be810f3660d467a9e8b` | Medição exclusiva por fase e prova offline da fronteira M7. |
| `1544fd04731db95aa6720bce0f1fd035cf4d7ea5` | Auditoria de evidência formal em tentativa encerrada no M7. |
| `ed78e4f473f0dbba40eff29482d1a7698839c119` | Medição até a publicação formal, vinculada ao evento de síntese. |

A comparação científica requer a conclusão das pendências metodológicas e autorização explícita para as chamadas reais.
