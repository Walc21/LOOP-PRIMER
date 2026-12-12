# AMKL · Fase 5/5 · Revalidação e prontidão operacional

8 de dezembro de 2026 · `Walc21/LOOP-PRIMER` · `feature/amkl`

**Candidato à publicação** `5be7ea28e92249c16448a173200a913a0a5565c8`, árvore `fd965542d55b65f1b625ebd81bae32023d159eb2`. O parecer reúne a auditoria original, a revalidação anterior em `4bc488a` e a verificação final da correção M10. As simulações usaram termos e propostas determinísticos. A capacidade dos modelos em serviço, a qualidade das provas que produziriam e o efeito científico da memória continuam sem medição.

| Modalidade | Parecer para uso real | Condições e bloqueios |
| --- | --- | --- |
| Local | **CONDITIONAL GO** | Piloto operacional único de P02. Há dois modelos locais materialmente identificados e a preparação offline aceitou a configuração proposta. A partida depende do laudo humano de fidelidade, da confirmação do daemon e do armazenamento montado sem rota para a nuvem, da janela efetiva e do plano autorizado por hash. A raiz absoluta da tentativa precisa permanecer fixa para recuperação e auditoria. A primeira inferência autorizada aferiria conformidade do schema, latência e viabilidade em CPU. |
| Remota, com Lean local | **NO-GO** | O caminho M5–M13 passou com transporte simulado. Ainda faltam modelos, conta, upstreams, escopo de dados e tetos aprovados, além de evidência em serviço para schema, identidade e custo comercial. O teto do cliente pode bloquear chamadas futuras após um preço excedente já informado pelo serviço. |
| Híbrida, com Lean local | **NO-GO** | O roteamento por papel e o ledger compartilhado passaram com simulação dos três provedores. Permanecem as condições de implantação local e de serviço remoto, incluindo autorização de envio por papel, identidade dos modelos e independência entre produção e avaliação na combinação escolhida. |
| Experimento A/B/C | **NO-GO** | A infraestrutura material é adequada à simulação e aos testes de integração. Uma comparação científica cega continua bloqueada pelo uso do corpus exposto, pelo holdout fora do censo executável, pela falta de calibração e pelo desenho com até três fluxos pareados. Adoção registrada e ocorrência formal de dependências têm interpretação descritiva. |

## Validação final de `5be7ea2`

A regressão integral M0–M14 terminou com código zero em **794,663 s**. Foram **682 testes**, com **681 aprovados**, **uma exceção histórica M6**, zero falhas e zero erros. O teste oficial M10 passou nos nove pontos de interrupção. A suíte também aprovou a releitura M7 após restauro e os dois casos materiais do censo com Lean real. A exceção foi `OfficialM6SmokeTests.test_frozen_real_attempts_remain_byte_for_byte_unchanged`, com motivo `local frozen operational evidence is not present`. O teste é idêntico ao da tag histórica e o checkout isolado não continha as tentativas congeladas.

A execução usou o commit exato, CPython 3.14.8, Lean 4.28.0 e pdfLaTeX, com ambiente limpo, inferência simulada e sockets Python limitados a loopback. Os comandos de sintaxe Python, shell e JavaScript e o `bin/check.sh` retornaram zero. O SHA-256 do log final da regressão é `cce23f774a9be399e1e1347070c4ad90a1769246ebbcae20682b183b336f2fcd`.

| Verificação complementar | Aprovados | Ignorados | Tempo |
| --- | ---: | ---: | ---: |
| M10 e atestação M7 focados | 12 | 0 | 33,077 s |
| Kernel, biblioteca, recuperação e retenção | 16 | 0 | 197,960 s |
| Operação M5–M13 | 7 | 0 | 201,050 s |
| Atestação M7 com Lean | 4 | 0 | 67,931 s |
| Continuidade após promoção | 1 | 0 | 55,755 s |
| Corpus Lean | 1 | 0 | 61,490 s |
| Cadeias cumulativas com backend simulado e catálogo configurável | 2 | 0 | 1.735,452 s |
| Exemplo Mathlib | 1 | 0 | 64,277 s |

As duas cadeias totalizaram 12 células e 24 ciclos, com as 12 entregas M13 aprovadas. O teste de catálogo registrou 138 chamadas HTTP simuladas nas seis células completas e verificou a reconciliação de uma interrupção sem novo despacho. O `scripts/amkl_corpus.py check` confirmou a estrutura dos 13 problemas e 17 rotas e o vínculo entre manifesto e validação. A validação final usou zero inferências reais e zero créditos de provedor. O piloto permanece sujeito às condições da seção 5.

## 1. Integridade Git e escopo

`git fsck --full --strict --no-dangling` e `git diff --check amkl-experimental-base HEAD` concluíram com código zero no candidato. A tag histórica `amkl-experimental-base` em `5e35ef966b1c004f2fcd6227632ced590d0ce6d7` é ancestral de `0fb21d471d089a25eea5e7a24d0cc71bb89154b0`, objeto da auditoria inicial e ponta remota na inspeção antes da publicação. Esse commit é ancestral do candidato, com 28 commits e 60 arquivos alterados no intervalo. `config/system.yaml` e `control/test_m6_official_smoke.py` têm os mesmos bytes na tag histórica e no candidato. `control/test_m10_policy_finalization.py` permanece idêntico ao commit da auditoria inicial. Os hashes da matriz podem ser conferidos com `git log --oneline 0fb21d4..5be7ea2` e `git show <commit>`.

O arquivo original da auditoria independente, preservado localmente, tem SHA-256 `1f588bc9ee13443a3782afaa2539799c4fe48ca8c301881ec12bcd8cb533f062`, igual ao registrado nas fases anteriores. A edição versionada conserva conteúdo técnico, achados, hashes e resultados. Os dois relatórios foram revisados para publicação e tiveram referências a caminhos pessoais e temporários removidas. A revalidação compara a auditoria e os relatórios das quatro fases com os contratos, os testes e o comportamento observado. O escopo matemático é a certificação formal e sua ligação com as fontes. [Auditoria independente](auditoria-independente-amkl.md) · [Fase 1](amkl-fase-01.md) · [Fase 2](amkl-fase-02.md) · [Fase 3](amkl-fase-03.md) · [Fase 4](../../docs/amkl-fase-04.md)

## 2. Matriz dos onze achados

| Achado | Revisão rastreável | Parecer e evidência reproduzida |
| --- | --- | --- |
| **P1-01** · Tratamento adaptativo ausente | `a5a8d30`, `34afd95`, `e3629fd` · F2 | **Resolvido para as rotas pré-registradas.** A sonda gerou 39 planos por braço em cada revisão. C passou de zero rotas a seis células com rota para W31, em P03/P10 sob os três rótulos. Lean certificou as duas implicações. A cadeia em P03 exercitou atribuição a W31 já em RUN, cobertura no ciclo seguinte e controle B com a mesma vista sem atribuição. Uma aplicação reprovada manteve a premissa pendente. |
| **P1-02** · Transferência incompatível com a cadeia | `34afd95`, `e3629fd`, `9e8c6e3`, `426eb2b` · F2/F4 | **Resolvido.** O mesmo teste de preparação com dois ciclos e origem de fixture ausente devolveu código 2 na base auditada e 0 no candidato. A preparação atual aceita o plano e a origem efetiva é auditada antes da transferência. O runner atual completou P01 → P02 → P03 em B e C, dois ciclos por célula, com reabertura M13 das origens sem novo Lean. O certificado de P03 vincula a dependência de P02. Cruzamento de condição ou semente, raiz ou evento adulterado e corrupção do recibo de P01 foram recusados. No caminho material, a origem é o predecessor imediato e a ausência de entrega bloqueia a célula dependente. |
| **P1-03** · Isolamento sem revalidação dos bytes | `559a3f2`, `426eb2b` · F4 | **Resolvido no caminho material local.** Em censo reduzido de 15 células, foram recusados PDF, ZIP, AMKL, orçamento, gates e prompt alterados, mesmo com hashes autodeclarados recalculados. A suíte recusou mudança de modelo, cota, semente, linhagem, camada de modelo, observação Ollama e saída. A sonda de adulteração ainda passa pela função antiga `check_isolation(plans, protocol)` em v1 e v2, pois valida a projeção de metadados. Para A/B/C, a evidência vem da entrada material `register` / `prepare-cell` / `isolation` com SHA-256 custodiado. O digest do catálogo não atesta criptograficamente os pesos em uso pelo daemon. |
| **P1-04** · Modalidades e identidade efetiva | `e1501bd`, `65775bf`, `9634f7a` · F3 | **Resolvido no contrato offline.** O runner produziu entregas M13 nas três modalidades simuladas. Divergência de modelo ou upstream ficou visível e bloqueou saída científica, sem novo envio. Esquema inválido contabilizável, uso ambíguo, autorização de contexto, overrun e replay foram exercitados. Preço e identidade efetiva em serviços reais continuam sujeitos a validação operacional. |
| **P1-05** · Programa aprovava com hashes declarados | `8f77a66`, `1852c8b` · F1 | **Resolvido no gate.** O teste original confirmou que a versão auditada aceitava dois hashes sem artefatos de execução. No candidato, apenas a execução bem-sucedida com entrada vinculada, saída positiva e recibo Ed25519 autenticado passou. Entrada/saída ausente, erro, conclusão falsa, assinatura trocada e mudança de programa, challenger ou recibo W22 foram recusados. A via Lean foi auditada separadamente. |
| **P1-06** · Reuso, custos e cobertura do censo | `559a3f2`, `426eb2b` · F4 | **Parcial.** O caminho material reconstruiu custos e certificações por M12/M13 e separou um lema do mesmo lote de um lema transferido numa mesma prova. O censo rejeitou exclusão de células. Uma interrupção conservou os desconhecidos e recuperou uma chamada e dez tokens de entrada pela reconciliação. O efeito do reuso em prova livre segue indeterminado, enquanto a avaliação inferencial e certas métricas derivadas ainda não fazem parte do exportador. |
| **P2-01** · Expressividade aritmética Lean | `8f77a66`, `c7bbb20` · F1 | **Resolvido no fragmento ampliado.** Em sonda independente, o harness anterior recusou `omega`, `rw [← h]`, existencial com ligador explícito, `%` e `∣`; o candidato aceitou os cinco. A suíte de Lean real preservou as recusas de falsidade, metavariáveis, `sorry` e axiomas transitivos fora da política. O certificado publicado do corpus foi reproduzido. |
| **P2-02** · Memória auxiliar e recuperação | `a5a8d30`, `34afd95`, `e3629fd` · F2 | **Resolvido para a política implementada.** A cadeia registrou cinco desfechos auxiliares e expôs histórico limitado na tarefa seguinte. A busca controlada mostrou aplicação por instância checada pelo Lean e cobertura periódica, com orçamento e ausência de disparo antes das premissas. Anotações e certificados ficam em coleções distintas. Recall em matemática aberta e efeitos de exploração continuam sem aferição. |
| **P2-03** · Continuidade sem conferência do texto | `1852c8b`, `0ffc8ab` · F1 | **Resolvido para âncoras e correspondências revisadas.** Os casos com troca de hipótese, enunciado alterado, remoção e deslocamento omitido bloquearam transferência. A revisão humana vinculou um deslocamento legítimo ao local efetivo. A integração com promoção e M13 validou a linhagem entre ciclos. A equivalência semântica do TeX ainda depende da revisão humana. |
| **P2-04** · Recuperação e diagnóstico de grafo | `9cff638`, `970b64d`, `34afd95` · F2 | **Resolvido na matriz de falhas exercitada.** Os testes injetaram falhas de espaço antes de manifesto/recibo e ao redor da troca de ponteiro. O estágio foi reaberto por hash, com nova execução do Lean bloqueada e publicação idempotente. A suíte formal fechou a reserva uma vez. Diagnósticos distinguem dependência faltante, rejeição, ciclo e bloqueio por outra dependência. Queda física de energia ficou fora do ensaio. |
| **P2-05** · Corpus estreito e provas expostas | `559a3f2`, `426eb2b`, `f780563` e custódia da F4 | **Parcial.** O corpus de 13 problemas e 17 rotas continua público e serve ao teste operacional. A sonda Bubblewrap permitiu ler os seis enunciados de uma reserva fora do Git e negou os quatro caminhos reservados, incluindo alias por `/proc/self/root`. O censo executável ainda usa o corpus v1, e calibração, revisão independente dos enunciados novos e confinamento do daemon real continuam pendentes. |

### Certificação, M7 e M13

O Lean 4.28.0 real, build `7e01a1bf5c70fc6167d49c345d3bf80596e9a79b`, executou no isolamento do verificador. A identidade do ambiente do corpus foi `a60d553db6e868dee1a37f5b6c329d88d2cd35c1e2f8d619b3ede0250216184a`. A revalidação reproduziu as 17 rotas dos 13 problemas e o vínculo do manifesto ao relatório de recertificação. No exemplo Mathlib, o kernel verificou `Scalar → Pointwise → Finite` com as dependências diretas esperadas. O ambiente Mathlib desta rodada foi `5b17fcd464b756775d812a60006ccbc40936fc0cfffd205515cb53ed5f920139`, distinto do hash publicado na auditoria anterior. A cadeia matemática foi revalidada com as dependências compiladas locais e o harness do candidato. [Recertificação versionada](../../experiments/amkl-corpus-v1/validation/lean-core-v4.28.0-phase-01.json)

A atestação M7 exigiu correspondência entre afirmação, árvores de fonte revisadas, parecer W22 e a declaração final do certificado do alvo. Foram exercitados dois desfechos separados. Uma prova local válida permaneceu disponível após bloqueio ou rejeição do challenger. Uma promoção com âncora válida preservou a linhagem no ciclo seguinte. O M13 vinculou a entrega à publicação formal, aos recibos Lean e de inferência, ao ledger e à cadeia de eventos. Alterar o custo registrado e recalcular os hashes internos do recibo e manifesto de saída ainda quebrou o vínculo aceito pelo M13. Atestação formal demonstra derivabilidade no ambiente fixado. Fidelidade do texto e cobertura da revisão W22 continuam sob responsabilidade do revisor humano.

## 3. Histórico da revalidação em `4bc488a`

As suítes correram em checkout separado do commit exato, com Python 3.14.8, Git 2.55.0, Bubblewrap 0.12.0 e pdfTeX 1.40.29. O ambiente dos testes tinha HOME temporário e variáveis de provedores ausentes. A regressão usou uma guarda de auditoria de sockets Python que só permitia loopback. O teste de socket também correu isoladamente num namespace de rede sem interfaces externas. As integrações Lean usaram o Bubblewrap interno do produto após a constatação de que o host recusava aninhar namespaces. Os transportes de inferência das integrações são dublês determinísticos. O checkout excluiu evidência histórica e o diretório reservado do holdout.

| Verificação | Aprovados | Ignorados | Tempo |
| --- | ---: | ---: | ---: |
| Regressão `unittest discover -s control -p 'test_*.py'` | 678 | 1 M6 | 838,141 s |
| Kernel, biblioteca, recuperação e retenção `amkl_lean_integration` | 16 | 0 | 247,884 s |
| Operação M5–M13 `amkl_operational_integration` | 7 | 0 | 179,269 s |
| Atestação M7 `amkl_attestation_integration` | 4 | 0 | 62,568 s |
| Promoção e continuidade `amkl_continuity_integration` | 1 | 0 | 50,807 s |
| Corpus `amkl_corpus_integration` | 1 | 0 | 55,828 s |
| Cadeias com transportes simulado e configurável `amkl_cumulative_integration` | 2 | 0 | 1514,394 s |
| Exemplo `amkl_mathlib_example` | 1 | 0 | 105,762 s |
| Socket real em loopback `M125LoopbackBackendTests` | 3 | 0 | 2,017 s |

A regressão terminou com código 1 em **680 testes**. Foram **678 testes aprovados**, **um teste M10 com nove subcasos em falha** e **uma exceção histórica M6**. Nenhum erro de execução, novo teste ignorado ou `ResourceWarning` foi registrado. O aviso de entrada ZIP duplicada veio do caso negativo de ingestão. As nove falhas têm causa comum e reprodução diferencial. A exceção histórica é `OfficialM6SmokeTests.test_frozen_real_attempts_remain_byte_for_byte_unchanged`. Sua razão foi `local frozen operational evidence is not present`, característica do checkout de teste. A lógica do teste permanece idêntica à base. A preparação do teste evitou ler ou repetir aquelas tentativas congeladas. Os três casos do socket cobriram POST e uso reportado, uso ausente e os seis subcasos negativos de corpo inválido, corpo excessivo, erro HTTP, redirecionamento, timeout e conexão fechada.

A integração pelo catálogo executou **seis células, doze ciclos e 138 chamadas HTTP simuladas**, todas as células com disposição `REJECT` e entrega M13 aprovada. O ensaio da cadeia isolada com backend simulado repetiu o desenho de seis células sem o transporte configurável. Nos dois ensaios, P03 teve 23 chamadas em B e em C, com quatro operações Lean em B e oito em C. São resultados operacionais de fixture. Os braços da suíte configurável exercitam modalidades distintas. A comparação por tratamento material usa controles comuns.

| Modalidade simulada | Células | Recibos por célula | Débito simulado por célula |
| --- | --- | --- | ---: |
| Local · Ollama | B/P01 | 23 de débito local zero | 0 µUSD |
| Remota · OpenRouter e Command Code | B/P02 e B/P03 | 7 com custo informado e 16 com estimativa | 2.360.157 µUSD |
| Híbrida · três provedores | C/P01, C/P02 e C/P03 | 12 com custo informado, 4 com estimativa e 7 de débito local zero | 591.300 µUSD |

Um teste adicional interrompeu a célula híbrida após saída durável e antes do recibo. A reconciliação fechou a reserva, a segunda passagem foi idempotente e a fixture manteve uma única chamada. O censo material reabriu uma interrupção local análoga, recuperou os dez tokens de entrada observados e preservou como desconhecidas a cronometria de reativação e a observação final do catálogo. Regressão completa (`regression.log`) · Cadeias e modalidades (`cumulative.log`)

### Diagnóstico histórico e correção da regressão M10

`M10IntegrationTests.test_every_durable_fault_boundary_recovers_exactly_once` passou em `0fb21d4` e em `c7bbb20`, pai imediato de `1852c8b`. Falhou nos nove subcasos em `1852c8b` e em `4bc488a`. O caminho de `verify_gate_report` recompõe a síntese para revalidar aprovações matemáticas. O fixture restaura uma cópia da árvore, e os recibos M6 retêm o caminho absoluto da raiz de gravação. A guarda canônica recusava a raiz deslocada antes de a exceção de I/O simulada ser disparada.

Uma sonda anterior construiu nove estados sintéticos, cada um na própria raiz definitiva, com os mesmos pontos de interrupção. Os nove alcançaram a falha injetada, recuperaram `CYCLE_COMPLETE` com um único novo champion e devolveram o mesmo recibo na repetição. Logs históricos `m10-c7bbb20.log`, `m10-1852c8b.log` e `m10-in-place.log`.

O commit `29172b8` permite uma única raiz absoluta de gravação para reler os caminhos canônicos de recibos M6 já vinculados por hash a um relatório M7 aprovado. Os objetos são relidos no armazenamento canônico da raiz atual e conferidos com contenção, `lstat` e SHA-256 exato. O teste oficial M10 passou nos nove pontos de interrupção após o restauro em outra raiz, e a suíte M7 exercitou a releitura e a rejeição de caminhos incompatíveis. O commit `5be7ea2` documenta esse limite no ADR-049.

**Portabilidade M13.** O restauro exercitado cobre a releitura do relatório M7 durante a recuperação M10. Síntese, publicação, avaliação inicial dos gates, atestação e entrega M13 ainda exigem a raiz de gravação. A identidade da raiz anterior após o restauro não é verificável. A releitura depende da cadeia de hashes congelada. Preserve a raiz absoluta do piloto do primeiro recibo à auditoria M13.

### Reprodução e trilha

Execute em cópia Git isolada do candidato, com as dependências Python já instaladas, sem credenciais e com o diretório da toolchain apontando para a instalação local que contém `bin/lean`. A regressão precisa permitir os servidores HTTP de fixture em loopback. Para as suítes que chamam o verificador, o host precisa permitir que o Bubblewrap do produto crie seu namespace.

```bash
export PYTHONPATH=".prime/agent/skills/article-loop/src"
export AMKL_TEST_LEAN_TOOLCHAIN="/caminho/da/toolchain/lean-4.28.0"
export AMKL_TEST_MATHLIB_PACKAGES="/caminho/dos/pacotes/.lake/packages"
.venv/bin/python -W default::ResourceWarning -m unittest discover -s control -p 'test_*.py' -v
for suite in lean operational attestation continuity corpus cumulative; do
  .venv/bin/python -W default::ResourceWarning -m unittest -v "control.amkl_${suite}_integration"
done
.venv/bin/python -m unittest -v control.amkl_mathlib_example
.venv/bin/python scripts/amkl_corpus.py check
.venv/bin/python -m unittest -v control.test_m125_inference_routing.M125LoopbackBackendTests
```

Os casos específicos de adulteração material estão em `MaterialStudyTests.test_reopens_actual_files_and_rejects_self_consistent_tampering` e `test_m12_m13_and_interrupted_census_with_real_lean`. Chame `scripts/amkl_holdout_boundary.py` com o arquivo de enunciados e quatro opções `--deny` para o laudo, o compilador privado, `.git/HEAD` e o arquivo público de soluções históricas. A sonda registrou o mesmo SHA-256 público da Fase 4, `256a4e35d203516812e8b194e14f23443a98772a0e1b60c18ae9275da1a405af`. A certificação privada dos seis itens permanece a registrada na Fase 4. Nesta rodada foram verificados a vista pública, seu hash e o confinamento da sonda.

Logs históricos e manifesto de checksums preservados localmente · Comparação de planos v1/v2 (`plan-probe.log`) · Sonda Lean diferencial (`lean-probe.log`) · Implicações de P03 e P10 (`route-probe.log`) · Socket loopback (`socket.log`)

## 4. P1-06 e P2-05 · Limites de medição e de desenho

**P1-06.** O exportador material define o desfecho primário como certificação do alvo registrado dentro da janela e do teto, sujeito a evidência de publicação. Reconstrói consumo a partir do ledger, dos recibos e do M13, conserva lacunas e compara B−A, C−B e C−A por fluxo. A origem da dependência é observável pelos hashes das vistas, com separação entre o mesmo lote, um ciclo anterior e um problema anterior. Uma sonda diferencial confirmou que a projeção antiga classificava uma dependência do mesmo lote como reuso e preenchia com zero o tempo Lean ausente. A projeção material separou o lema do lote do anterior e registrou o tempo de verificação como desconhecido diante de uma reserva formal aberta. A adoção computada de uma rota exige correspondência do núcleo da prova certificada com a composição atribuída. Formulações equivalentes ou rearranjos podem escapar a essa contagem. O exportador entrega os eventos e custos necessários a métricas adicionais, mas ainda faltam uma taxa pré-definida de resolução de lacunas e um estimador inferencial com tamanho de amostra justificado. Os limites de faltantes do censo medem incerteza por dados indisponíveis, sem interpretação de intervalo de confiança.

Em uma sonda real de kernel, duas provas do mesmo tipo `True` foram aceitas. A variante `let unused : True := AMKL.Previous; True.intro` registrou a constante anterior. A variante `True.intro` provou o mesmo tipo com dependências vazias. O caso reproduz a diferença entre presença da constante no termo e sua contribuição. O valor científico da recuperação depende de comparação empírica sob um desenho controlado. Para atribuir efeito à relevância do contexto, seria preciso o braço D com volume equivalente e recuperação de controle, que continua fora do estudo executável. Sonda diferencial de métricas (`metric-probe.log`)

**P2-05.** O desenho material preserva certificação comum. A usa biblioteca e recuperação desabilitadas, B habilita retenção e recuperação e C acrescenta agenda adaptativa. A reserva sob custódia externa reduz exposição pelo Git e amplia a variedade de domínios. A barreira reproduzida envolve um processo de sonda com vista pública mínima. Integrar novos enunciados, linhagens e rotas adaptativas ao censo e montar a mesma fronteira na implantação são tarefas de engenharia e protocolo. Calibrar dificuldade, medir exposição prévia, obter mais fluxos e avaliar validade externa requer coleta e revisão. O desenho material reduz efeito de ordem com rotação por réplica. Com um bloco, a ordem A/B/C permanece fixa. Os rótulos de réplica não chegam como seed ao Ollama, e a ordem interna do júri é fixa. Nenhuma dessas limitações impede usar P02 para testar a operação local.

## 5. Manifesto proposto · Piloto operacional local P02

**Unidade** Uma tentativa inédita, um ciclo de AMKL `partial`, biblioteca inicialmente vazia, sem transferência nem agenda adaptativa. O objetivo é medir a capacidade de concluir um ciclo sob os limites e produzir evidência auditável por M12/M13. O desfecho formal é certificar o tipo registrado de P02 dentro do teto, independentemente da disposição do manuscrito. P02 é uma identidade clássica do corpus exposto. O piloto tem finalidade operacional.

**Problema P02** Para quaisquer naturais `a` e `b`, o quadrado da soma é `a² + 2ab + b²`. Tipo Lean fixado abaixo. SHA-256 do texto Lean `62620d97162a5eb43bc9f7a8a4eeaeda3d6b663b8c4c0bb04c3623df179f0143`. Escopo `thm:main`, página 1, âncora no `latex-source/paper.tex`, produtor de alvo W31. Política M7 exclusivamente Lean, com `programs=[]` e `human_reviewers=[]` para aprovações externas. Um revisor humano identificado precisa conferir a fidelidade do tipo, a localização e os hashes das árvores de fonte que poderão receber atestação.

```lean
∀ (a b : Nat), (a + b) * (a + b) = a * a + 2 * (a * b) + b * b
```

| Papel | Modelo e grupo proposto | SHA-256 do manifesto Ollama |
| --- | --- | --- |
| Quinze produtores M6, incluindo W21/W22/W31 | `qwen2.5-coder:3b` · Q4_K_M · grupo `qwen` | `ce40a49b0aa2b3b607d26a603e0f2db06a256cecbc9cca7adf893ae11a80275a` |
| Três jurados e meta-revisor | `maternion/spark-x2.5-heretic:4b-q6_K` · Q6_K · grupo `spark2_5` | `dfac3786be9f2965951995a5b04e0eb18080f17230278a1fb137e9b1a832f34e` |

Os dois manifestos e os dez blobs referenciados passaram na verificação de SHA-256 pelo código de inventário material. Os GGUF declaram contextos de 32.768 e 1.048.576 tokens, respectivamente. A janela **proposta** de serviço e cliente é 16.384 tokens por chamada, com no máximo 2.048 de saída e timeout de 150 s por chamada. A capacidade declarada no GGUF deixa em aberto a janela montada no daemon, a renderização do template, a latência e a aderência ao schema. O arquivo Ollama do Snap rev. 144 tem SHA-256 `5b8be7213d4ba3ba587bceaeed897ef39a09fc44c51e490c098aa31ba7b9d3cf`. No host, `nvidia-smi` não conseguiu acessar o driver. CPU é a hipótese de execução a verificar, com 15 GiB de RAM total, cerca de 8,6 GiB disponíveis na amostra e pesos de aproximadamente 1,80 e 3,15 GiB antes do cache e demais alocações. A disponibilidade de GPU, RAM efetiva e a duração de geração seguem em aberto. Os grupos conferem diversidade de arquitetura observada, com modelos compartilhados dentro de cada grupo. Isso não garante independência estatística de erros.

| Campo | Valor proposto |
| --- | --- |
| Teto comum | **22 chamadas**, **120.000 tokens**, **3.600 s** de tempo de parede compartilhado com Lean, **USD 0**, concorrência **1**, até **60 s** por operação Lean, temperatura **0**, zero retries, zero extensões, sem fallback. As 22 chamadas cobrem até 15 produtores e até sete avaliações. |
| Ambiente de inferência | Catálogo `local`, `remote_context_roles=[]`, Ollama dedicado em `127.0.0.1:11434`, sem saída para a Internet. Montar em leitura o armazenamento validado e apenas os arquivos públicos necessários nas vistas produtoras. Manter custódia e histórico fora dessa vista. Confirmar os digests pelo catálogo e conservar a observação do daemon antes e após a tentativa. O runner do piloto verifica os digests antes dos despachos e vincula o modelo servido ao recibo. O registro após cada chamada é do fluxo A/B/C material. |
| Condições de partida | Gerar nova identidade e congelar commit, PDF e ZIP, tipo, âncora, laudo de fidelidade, ambiente Lean, prompts, políticas, rotas e configuração de serviço. Conferir que o maior corpo serializado com schema e margem do template respeita a janela efetiva. Fixar prazo UTC e autorizar explicitamente o SHA-256 do plano e os tetos. Manter o armazenamento e a raiz absoluta da tentativa fixos durante a execução e a auditoria. |
| Métrica primária | Certificação de P02 no teto, 0/1 ou 1/1, com desconhecido explícito quando evidência e cronometria forem insuficientes. Preservar certificado, tipo, axiomas, recibo e evento de publicação. |
| Métricas operacionais | Estado terminal e disposição separados da certificação. Registrar lemas admitidos e retenção após rejeição ou veto, gates/M7, aderência a schema, divergências de júri, chamadas, tokens de entrada/saída/cache, latência, operações Lean, tempos por fase, reservas, custo externo e auditoria aplicável M13. Conservar subtotais observados e lacunas de medição. |
| Interrupção | STOP ou sinal do operador, prazo, teto alcançado, falta de contexto, indisponibilidade, saída inválida/truncada, divergência de modelo/digest, reserva incerta ou aberta sem prova durável, falha de integridade ou veto matemático. Registrar a causa e o estado terminal. Reconciliar offline apenas por evidência durável, sem novo despacho. Um veto M7 encerra o caminho do manuscrito e mantém a publicação formal válida se existente. |
| Êxito operacional | Evidências íntegras e auditáveis do estado terminal e do consumo, inclusive quando não surgir prova. Uma certificação positiva requer sucesso do kernel, fidelidade aprovada e vínculo ao alvo. Um eventual `REJECT` pode coexistir com retenção formal válida. |

A viabilidade estática foi exercitada com `prepare` seguido de `preflight` em uma área descartável. O teste compilou o PDF e ZIP do enunciado, validou as políticas e o amarramento do Lean, confirmou os limites da tabela, retornou `configuration_ready=true` e encontrou o estado vazio. `local_digests_checked=false` delimita o preflight do runner. O hash do plano real fica pendente da revisão humana e das condições de partida. O identificador e o revisor da simulação não autorizam execução. Inventário e preparação offline (`pilot-preparation.log`)

## 6. Referências verificadas antes da publicação

| Referência | Local | GitHub |
| --- | --- | --- |
| `refs/heads/feature/amkl` | `5be7ea28e92249c16448a173200a913a0a5565c8` | `0fb21d471d089a25eea5e7a24d0cc71bb89154b0` |
| `refs/heads/main` | `5e35ef966b1c004f2fcd6227632ced590d0ce6d7` | `5e35ef966b1c004f2fcd6227632ced590d0ce6d7` |
| `refs/tags/amkl-experimental-base` | `5e35ef966b1c004f2fcd6227632ced590d0ce6d7` | `5e35ef966b1c004f2fcd6227632ced590d0ce6d7` |
| `refs/tags/amkl-pilot-v1` | Ausente | Ausente |

A autorização de publicação cobre a atualização fast-forward de `feature/amkl` e a tag anotada `amkl-pilot-v1` no commit final, condicionadas à regressão integral. O alvo da tag pode ser conferido em `refs/tags/amkl-pilot-v1^{commit}` no Git local e em `refs/tags/amkl-pilot-v1^{}` com `git ls-remote`. A autorização do piloto exige o plano próprio, após satisfação das condições da seção 5.
