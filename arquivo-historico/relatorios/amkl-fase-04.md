# AMKL Fase 4 — validade experimental de A/B/C

Base local `8e8f2d3ec57559795c9f8478218ace988df7192b`, branch `feature/amkl`.
Escopo dos achados nas seções 7 e 8 da auditoria independente. A validação usa
artefatos de teste e Lean real. Ela não estima a vantagem científica de nenhum
braço.

| Achado | Classificação | Evidência e limite |
| --- | --- | --- |
| P1-03 | **RESOLVIDO** | O caminho material local vincula os arquivos e a execução ao censo, reabre as evidências e rejeita alterações de entradas, controles e linhagem. A identidade disponível do serviço é a do catálogo Ollama, consultado antes e depois da resposta, junto com o modelo servido registrado no M12. |
| P1-06 | **PARCIAL** | O censo e as métricas têm reconstrução M12/M13, custos separados, proveniência formal e contrastes por fluxo. A adoção de composições atribuídas é observável. Para provas livres, a contribuição de uma dependência em relação ao que teria sido obtido sem ela permanece indeterminada. |
| P2-05 | **PARCIAL** | O corpus original foi preservado como corpus exposto. Há seis referências independentes certificadas fora do Git, e uma barreira real de leitura foi exercitada. Faltam integração do holdout ao censo executável, calibração empírica e validação do confinamento de uma instância de produção do provedor. |

## Protocolo experimental material

- O desenho usa A com certificação e memória desligada, B com retenção e
  recuperação e C com essas duas operações e agenda adaptativa. Todos usam
  o mesmo runner e o mesmo orçamento. As atribuições adaptativas de P03 e
  P10 permanecem as do protocolo v2.
- O registro toma um identificador novo de estudo, uma faixa do protocolo v2
  e seus rótulos de réplica. As faixas reduzida, intermediária e estendida
  inscrevem 15, 39 e 117 células, respectivamente. O registro nomeia todas
  as células de antemão, e o operador conserva o SHA-256 emitido em custódia
  própria. O relatório inclui células ausentes. Uma admissão preservada com
  tentativa ausente provoca erro de integridade.
- O registro congela PDF e ZIP **uma vez por problema**, bem como os bytes do
  corpus público, código de execução, configurações comuns, prompts e o
  catálogo por papel. O auditor reconstrói o YAML efetivo de orçamento e
  roteamento, o JSON AMKL e a política matemática de cada braço. A identidade
  Lean é calculada pelo verificador a partir do compilador, módulos, harness,
  política de axiomas e imports. Os hashes de variantes da árvore da fonte
  podem ser inscritos previamente pelo revisor humano de fidelidade. Eles
  valem igualmente em A, B e C.
- A configuração usa rotas fixas e digests locais do Ollama. O registro e a
  auditoria reabrem o manifesto por alvo e recalculam os hashes dos blobs
  de configuração e de todas as camadas, inclusive pesos e template quando
  presentes. O código fixado usa temperatura zero. O recibo M12 registra
  modelo servido, limite de saída, consumo e custo. O runner vincula a observação do digest
  anterior e posterior a uma resposta ao plano e ao hash do recibo. Uma
  interrupção entre a resposta e essa gravação conserva os custos observáveis
  e marca a lacuna de identidade. O catálogo não fornece uma atestação
  criptográfica dos pesos efetivamente carregados pelo processo durante cada
  chamada. O operador precisa confirmar que o armazenamento validado é o
  montado no daemon dedicado e que este o usa sem alterações. A custódia dos
  modelos e o binário do daemon são condições de implantação. Os
  adaptadores remotos e híbridos continuam disponíveis fora deste desenho
  material local, conforme a Fase 3.
- O estado começa vazio, com namespace e ledger próprios. B e C só podem
  encadear a publicação M13 final do predecessor imediato no mesmo braço e
  rótulo de réplica, inclusive quando a publicação conserva uma vista vazia.
  Uma falha que impede esse vínculo deixa os descendentes previstos no
  censo, sem readmissão nem substituição da origem. A não importa uma
  biblioteca. O pré-despacho confere o registro, o plano aprovado, o estado
  inicial e a ordem, e registra a admissão também fora da tentativa.
- O teto comum é de dois ciclos, 44 chamadas, 120.000 tokens, 3.600 segundos,
  concorrência um, zero retries e zero custo externo. A ordem topológica
  interna é fixa. A ordem dos braços gira por bloco de réplica e um lock
  serializa os despachos do estudo. O bloco único mantém A, B, C nessa
  ordem e, portanto, conserva o viés cronológico. Os rótulos de amostragem
  e ordem do júri estão registrados. O cliente não envia a semente ao Ollama
  e a ordem interna do júri segue fixa. Três blocos ainda são insuficientes
  para inferência confirmatória.

`scripts/amkl_experiment.py register` cria o registro, após informar a faixa,
o ID do estudo, os rótulos de réplica, o YAML de inferência local, a toolchain
Lean e o revisor. `--model-store` aponta ao armazenamento do Ollama e
`--model-manifests` fornece o mapa JSON de alvo para caminho sob
`manifests/`, relativo a esse armazenamento. `--fidelity-sources` associa o problema
a hashes adicionais de árvores de fonte já revisadas. `prepare-cell` prepara
a célula indicada por braço, problema e rótulo. `isolation` e `metrics`
reabrem o diretório do registro com `--registration-sha256` e percorrem o
censo. `metrics` exporta as linhas verificadas e os contrastes. A interface
histórica `plan` permanece disponível para fixtures. Quando houver autorização
humana externa e específica, a entrada do runner material exige também
`--experiment-directory`, `--registration-sha256` e o SHA-256 do plano
individual. Os modelos de exemplo são ilustrativos.

## Métricas e interpretação

| Medida | Evidência |
| --- | --- |
| Certificação no teto | Tipo Lean extraído da configuração registrada, certificado vinculado à publicação do ciclo e instante medido dentro do prazo registrado. Disposição do manuscrito e certificação são campos distintos. |
| Proveniência | Constantes diretas do termo, fecho transitivo e interseção com a vista no início do ciclo e com a vista transferida no início do problema. O fecho se divide entre aquisição no mesmo lote, ciclo anterior e problema anterior. |
| Reativação | Sondas de aplicação comprovadas por recibos Lean, atribuições canônicas e correspondência integral da composição atribuída com a prova certificada. Um termo com um `let` descartável pode conter formalmente uma constante anterior. O relatório não atribui efeito causal à ocorrência. |
| Custos | Chamadas, tokens de entrada, saída e cache, débito e custo externo confirmado em USD, inspeções/provas Lean e tempo de inferência. O relógio exclusivo separa planejamento, recuperação, geração, revisão, verificação e reativação. Os tempos de fase e de operação têm fronteiras diferentes e são apresentados nas unidades originais. |
| Interrupção | O relatório preserva resultados de M12 reconciliados, subtotais observados e lacunas por unidade, além dos compromissos do ledger e da cadeia de eventos. Cronometria ausente e reserva aberta têm valor desconhecido. Um zero confirmado tem valor numérico zero. |
| Pareamento | B−A, C−B e C−A são calculados dentro de cada fluxo. Cada fluxo agrega os mesmos problemas naquele rótulo, preservando as células sem início, rejeitadas, bloqueadas, paradas e interrompidas. Custos sem cobertura integral não geram diferença total. Os limites para a taxa de sucesso incluem resultados indeterminados e são limites de faltantes, sem interpretação de intervalo de confiança. |

## Custódia e vieses do corpus

O corpus histórico contém 13 problemas e 17 rotas previamente publicadas.
`reserved/reference-solutions.json` é material exposto pelo histórico Git.
Seus arquivos, manifesto e laudos anteriores permanecem preservados. Seu
papel nesta fase é integração verificável.

O novo conjunto cobre lógica proposicional construtiva, ordem em inteiros,
funções sobre conjuntos finitos, transformação de listas e decomposição de
quociente e resto. Os níveis são editoriais, com duas tarefas em cada nível.
O primeiro exige passos diretos ou uma normalização. O segundo combina uma
observação estrutural com uma transformação ou cancelamento. O terceiro
combina ramos lógicos ou duas componentes de uma decomposição. O laudo de
custódia guarda a justificativa por item. A seleção continua pequena,
condicionada à gramática e ao núcleo de Lean e sujeita a familiaridade
prévia com resultados de biblioteca. A dificuldade para um modelo continua
sem medição e os enunciados ainda não passaram por revisão independente.

A custódia está no diretório irmão `AMKL-holdout-f04-custody`, com modo
`0700`, arquivos `0600` e fora do checkout. Ela contém o compilador das
referências, os enunciados e o laudo privado com provas, tipos e axiomas.
O compromisso canônico salgado do laudo é
`481f4c92efa4c0bac9cc991e37692d925547241dad493a6cedeb2cbae0589660`.
O SHA-256 dos enunciados é
`256a4e35d203516812e8b194e14f23443a98772a0e1b60c18ae9275da1a405af`.
O ambiente do verificador é
`a60d553db6e868dee1a37f5b6c329d88d2cd35c1e2f8d619b3ede0250216184a`.
Lean 4.28.0 certificou seis tipos e provas, usando apenas `propext` e
`Quot.sound` onde necessários. As provas são fechadas e não dependem umas
das outras. A prova inválida de controle foi rejeitada.

O teste `scripts/amkl_holdout_boundary.py` montou somente os enunciados no
diretório público de um processo Bubblewrap sem rede externa e sem checkout.
O processo leu os seis itens públicos. As tentativas de abrir o laudo
privado, o compilador privado, `.git/HEAD` e as soluções históricas falharam,
inclusive pelas variantes de caminho via `/proc/self/root`. A conta de
custódia pode acessar os arquivos. A execução futura do holdout exige manter
essa fronteira para o produtor e deixar a custódia fora da montagem do
serviço. Os seis itens são uma reserva para uma coleta distinta. Um piloto
cego de transferência ainda precisa pré-registrar dependências e
intervenções adaptativas apropriadas ao novo conjunto.

## Validação direcionada

Os 18 testes direcionados passaram em 130,306 segundos. O comando abaixo
reúne a suíte desta fase e os contratos legados diretamente afetados. Os
testes Lean usam a instalação local canônica. A configuração dos modelos
nos testes aponta a um armazenamento sintético.

```bash
AMKL_TEST_LEAN_TOOLCHAIN=/caminho/canonico/lean-4.28.0 \
  .venv/bin/python -m unittest -v control.test_amkl_study \
  control.test_amkl_experiment \
  control.test_amkl_inference_configured.ConfiguredSelectionTests
```

- Preparação real dos três braços e censo reduzido com 15 células.
- Exercício da CLI com registro, censo integral de 15 células sem início e
  rejeição de um SHA-256 externo divergente.
- Adulterações de PDF, ZIP, política AMKL, orçamento, gates, prompt e plano
  com atualização também dos hashes autodeclarados. Casos de semente trocada,
  origem cruzada, origem sem entrega, estado inicial contaminado e censo
  truncado.
- Fluxo B com duas tarefas em cadeia, certificados pelo Lean real e HTTP
  simulado. A fixture introduz, na mesma prova, uma ocorrência de lema de
  problema anterior e outra de auxiliar do mesmo lote. O ledger e o
  resultado do manuscrito permanecem visíveis mesmo com rejeição.
- Interrupção após saída durável e antes da reconciliação. A reconciliação
  offline recupera uma chamada e 10 tokens de entrada. A cronometria de
  reativação permanece desconhecida e a falta da observação final do
  catálogo continua explícita.
- Adulteração de uma camada do modelo, da observação do catálogo, do custo
  informado no recibo e dos bytes da saída consolidada.
- Certificação privada e teste negativo com Lean 4.28.0, isolamento real do
  holdout, testes legados direcionados e verificação de whitespace.

A preparação e os testes mantiveram a rede de inferência fora de uso. Não
houve inferência real, experimento científico, auditoria integral ou
regressão global. A coleta confirmatória continua dependente de calibração,
mais fluxos, verificação do serviço e um plano de análise pré-registrado.

## Commits locais

- `559a3f2` — contrato experimental no plano e ADR-052.
- `426eb2b` — registro material, orçamento, artefatos do modelo e reconstrução M12/M13.
