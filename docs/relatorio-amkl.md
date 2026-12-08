# Relatório técnico da AMKL no Loop Primer

- **Data** 8 de dezembro de 2026
- **Branch local** `feature/amkl`
- **Base** `amkl-experimental-base` em `5e35ef966b1c004f2fcd6227632ced590d0ce6d7`
- **Prontidão** Integração operacional parcialmente validada offline; regressão com uma falha e protocolo experimental completo ainda não pronto.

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
| Três condições e métricas de ablação. Teoria §§7–8, Contratos §9 e matriz do usuário | `scripts/amkl.py` expõe `baseline`, `partial` e `complete`. `amkl/metrics.py` liga observações a recibos, calcula taxa de certificação sob orçamento, reuso direto ou transitivo, aproveitamento após rejeição, fechamento de lacunas, custo e duplicação. | Os três modos foram exercitados com Lean real e inferência simulada. As métricas de sucesso, reuso e aproveitamento foram verificadas em fixtures. O pareamento de contexto da condição D e a coleta integral de tempos por fase permanecem pendentes. |
| Evolução e revogação. Contratos §10.1 | Ambiente diferente produz espaço de armazenamento independente. Revogação gera nova raiz, remove descendentes dependentes, conserva a vista histórica e emite fila de revisão vinculada às origens. | Revogação e leitura histórica validadas offline. Ferramenta de migração entre ambientes e revisão automática de candidatos pendentes. |
| Preservação da trilha científica e compatibilidade de módulos. Teoria §3 e Contratos §§1–3 | A AMKL é aditiva. O leitor usa os esquemas de recibo existentes e o planejador usa o M5. O caso sintético usa os gates, o júri, o finalizador e o auditor existentes. | Validado em fixture M6–M13; regressão geral com uma falha de fixture M8 descrita abaixo. Sem demonstração em execução real. |

## Componentes e decisões

| Arquivos | Responsabilidade |
| --- | --- |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{Verify.lean,verification.py}` | Interface Lean, fingerprints de ambiente e tipo, isolamento e recibo formal. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{library.py,evidence.py}` | Certificação em lote, raiz ativa, recuperação, revogação e releitura dos recibos M6. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{search.py,metrics.py}` | Grafo de justificações, reduções independentes, prévia de impacto e métricas ligadas a recibos. |
| `.prime/agent/skills/article-loop/src/article_loop/amkl/{operational.py,formal_execution.py,formal_receipts.py}` | Coordenação de ciclos, reserva e recibos Lean. |
| `.prime/agent/skills/article-loop/src/article_loop/{budget.py,delivery.py,evaluation.py,execution.py,gates.py,orchestrator.py,synthesis.py}` | Ledger compartilhado, integração M5–M13 e verificação de champions promovidos. |
| `config/schemas/{budget-event.schema.json,formal-receipt.schema.json}` | Contratos de eventos e recibos formais. |
| `scripts/local_loopback_full_cycle.py` | Preparação e despacho local configuráveis para AMKL. |
| `.prime/agent/skills/article-loop/pyproject.toml` | Inclui `Verify.lean` nos dados do pacote existente. |
| `scripts/amkl.py` | CLI de inspeção e prévia de planejamento. |
| `control/test_amkl*.py`, `control/amkl_lean_integration.py`, `control/amkl_operational_integration.py`, demais testes M7/M13 alterados | Contratos, integração Lean e ciclos operacionais com dublês. |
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

A validação operacional empregou Lean 4.28.0, subprocesso isolado e backends
de inferência substituídos por fixtures. O comando local foi exercitado com um
backend substituído. O caminho Prime Agent e uma execução com modelos reais
ainda exigem validação em etapa autorizada.

O verificador aceita um subconjunto explícito da linguagem de termos Lean,
com até 16 KiB por termo e 32 declarações por invocação, incluindo o fecho
de dependências. A cobertura de Mathlib e o exemplo sobre vetores reais do
documento de contratos continuam sem validação. O isolamento foi exercitado
neste host Linux. A migração entre ambientes e a revisão automática de
candidatos afetados por revogação continuam pendentes.

A integração usa biblioteca própria por execução e política. A transferência
entre execuções independentes, a contagem integral de custos por fase e o
pareamento do contexto da condição D exigem trabalho adicional antes de
sustentarem o protocolo completo de ablação. A recuperação especializada de
saída estruturada do comando local continua restrita aos fluxos anteriores.
Essas limitações precisam ser consideradas na preparação do experimento.

O bloqueio de transferência tem uma dependência arquitetural concreta. A
revalidação M7/M13 de recibos M6 exige o caminho absoluto da raiz original.
Copiar apenas os lemas para outra raiz perderia essa ligação de proveniência.
Um pacote de transferência precisa manter a evidência verificável na origem
ou estabelecer um contrato auditado de exportação e importação. Até lá, o
reuso integrado verificado ocorre entre ciclos da mesma execução.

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

## Validação e commits

| Verificação | Resultado |
| --- | --- |
| Regressão da base M0–M14 | 590 casos em 378,238 s. 589 aprovados, 1 ignorado no M6 e 0 falhas. |
| Regressão da branch M0–M14 e AMKL | 595 casos em 360,906 s. 594 aprovados, 1 ignorado no M6 e 0 falhas. Inclui cinco testes unitários novos. |
| Regressão após integração operacional | 604 casos em 376,054 s: 602 aprovados, 1 ignorado e 1 erro no teste M8 `test_evaluation_uses_challenger_bound_champion_not_v0000`. Não aprovada. |
| Integração explícita com Lean 4.28.0 | 11 testes aprovados, 0 ignorados e 0 falhas. O caso M6–M13 também foi reexecutado com a comparação integral da auditoria antes e depois da admissão. |
| Integração operacional M5–M13 com Lean e inferência simulada | 5 testes aprovados em 265,563 s: três modos em dois ciclos, comando local com backend simulado e revalidação após promoção. |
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
AMKL_TEST_LEAN_TOOLCHAIN="$AMKL_LEAN" \
  .venv/bin/python -m unittest control.amkl_operational_integration -v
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

O erro M8 da última regressão ocorre antes da avaliação. A fixture copia
`v0000` para `v0001` e muda apenas seu identificador, mantendo no manifesto o
hash M3 de `v0000`. O merge agora exige que uma versão promovida corresponda
ao hash de árvore M7/M10; por isso rejeita a fixture como inconsistente. A
correção exige reconstruir esse cenário de teste com promoção real e ciclo
seguinte coerente, preservando a verificação original de escolha do champion.
Um teste operacional separado já passou por dois ciclos com promoção real,
mas não substitui a aprovação do teste M8 da regressão. A etapa afetada fica
interrompida com a falha registrada; os critérios não foram relaxados.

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

A comparação científica requer a conclusão das pendências metodológicas e autorização explícita para as chamadas reais.
