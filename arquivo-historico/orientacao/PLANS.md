# ExecPlan vivo — article-loop

## Objetivo

Construir uma integração verificável para revisão iterativa de artigo matemático
sem alterar o núcleo do Prime Agent. A arquitetura canônica possui 21 papéis,
execução esparsa, estado durável próprio, júri cego, gates determinísticos,
champion, challengers e arquivo Pareto.

A fonte normativa de arquitetura é `docs/architecture.md`; a autoridade da
integração Prime Agent continua sendo `docs/compatibility.md`.

## ADR-099 — Seleção de modelos Luna por papel

- Aceitar um JSON de 19 IDs explícitos no runner, validar a seleção offline e
  usar os limites do perfil Luna de início direto na preparação da tentativa.
- Aplicar a política de rota, catálogo, identidade e independência aos alvos
  congelados. Conferir assinaturas, reservas, evidência e limites pelas
  mesmas fronteiras do ciclo, mantendo a leitura dos formatos anteriores.
- Exercitar seleção distinta por papel, recusas e despacho com transporte
  simulado. Preparação e validação não iniciam o ciclo.

## ADR-100 — Terminal interativo e parada ao concluir ciclos

- Instalar um launcher de usuário para o checkout e conduzir seleção de chave,
  modelos, fontes e configuração na mesma tela do terminal.
- Congelar os critérios de parada e os limites técnicos revisados no plano;
  acionar a parada entre ciclos a partir da conclusão auditada M13.
- Exibir o progresso pelo checkpoint de ciclo, sem usar a interface como
  autoridade de parada. Validar a interface, o preparo e as transições offline.
- Reaproveitar a credencial configurada por escolha do operador, lembrar somente
  modelos e limites, e devolver o foco ao campo recusado sem retomar a tentativa.

## ADR-101 — Formalização pelo ALBERT

- Integrar o compilador local do ALBERT à verificação matemática da candidata.
- Fixar a instalação e o ambiente, gerar artefatos em área isolada e vincular
  a evidência ao mesmo `.tex` que o ciclo avalia.
- Exigir cobertura e certificação Lean antes da aprovação. Validar a geração
  real offline e a rejeição de resultados incompletos ou adulterados.
- Compilar as dependências localmente em um grupo com memória e CPU limitadas.
  Testar o ciclo com o ALBERT e o kernel reais, com transporte de modelos simulado.
  Registrar separadamente falhas de memória, prazo e prova sem expor a saída bruta.
  Monitorar a RAM residente separadamente do contador interno usado pelo Lean
  na carga e elaboração das bibliotecas de semântica e provas.
- Vincular o escopo ALBERT ao pedido canônico de W22 quando o AMKL registra
  localmente a conclusão de uma revisão sem extratos. Usar o esquema de
  propostas sobre o manuscrito para os autores no modo ALBERT.

## ADR-102 — Continuidade da síntese após falta de parecer técnico

- Registrar no pacote M6 os IDs de propostas técnicas sem aprovação de S20.
  Preservar os recibos e a ordem do despacho.
- No M7, verificar a lista contra as propostas e os pareceres congelados,
  recusar as operações afetadas e suas dependentes e aproveitar as demais.
- Cobrir em teste offline a consolidação após S20, o descarte no merge e o
  bloqueio de pacotes sem motivo verificável.

## ADR-103 — Parecer S20 antes do fechamento coletivo

- Executar a produção dos workers routed antes de publicar qualquer
  DepartmentPacket. Verificar a condição no orquestrador e no recebimento.
- Entregar a W21 e W22 solicitações técnicas com identidade e material
  exato, além da revisão de escopo AMKL quando aplicável. Selar a
  disposição de S20 enquanto os departamentos ainda estão abertos.
- Manter a exigência de aprovação por proposta para operações técnicas,
  usando a exclusão individual do ADR-102 no merge.
- Exercitar localmente a ordem de despacho, aprovação, ausência de
  parecer e tentativa de publicação antecipada.

## ADR-104 — Inferência dimensionada pelo contexto

- Retirar cotas de gasto, de chamadas e de tokens da admissão de novas
  tentativas do terminal. Dimensionar a geração pela janela de contexto.
- Descartar respostas conciliadas recusadas no mesmo ciclo e manter
  independentes os demais workers e gates.
- Validar offline e executar uma tentativa autorizada com OmniRoute.

## ADR-105 — Dependências entre propostas e encaminhamento a S20

- Reservar o campo `dependencies` do payload dos workers ao LOOP. Explicitar
  no prompt a flag de risco usada para encaminhar mudanças técnicas a S20.
- Excluir na síntese propostas com dependências ausentes, cíclicas ou
  rejeitadas, preservando os recibos e o processamento das independentes.
- Testar o caso `dependencies: ["S20"]` e executar um ciclo com OmniRoute e
  certificação ALBERT.

## ADR-106 — Devolução de insumos antes do júri

- Dar aos workers um retorno estruturado de tarefa com motivo e pedido
  de esclarecimento. A devolução fica pendente até o LOOP receber a resposta.
- Fazer W21/W22 devolverem pareceres negativos ao autor da proposta para
  esclarecimento antes de entregar o parecer final do ciclo.
- Vincular devoluções e respostas aos recibos, manter o contexto autorizado
  e testar o fluxo com backend simulado. Preservar o júri e as etapas seguintes.

## ADR-107 — Agente de manutenção após parada

- Instrumentar o ciclo com uma janela móvel de cinco minutos de eventos
  operacionais estruturados. Preservar o resultado canônico da parada.
- Usar um único agente `chatgpt/gpt-6.1-terra` no OmniRoute isolado para
  diagnosticar paradas inesperadas em etapas locais ou a partir do júri.
- Vincular atribuições e devoluções à evidência do ciclo interrompido.
  Validar a integração offline com transporte simulado.

## ADR-108 — Fonte LaTeX e cópias vinculadas

- Trocar a entrada operacional para um único TeX. Identificar e verificar
  no início o original congelado, a cópia de contexto e a cópia de edição.
- Extrair as evidências diretamente do TeX por linhas e manter a compilação
  local como gate de apresentação. Manter os destinos canônicos para o TeX.
- Preservar leitura das evidências PDF antigas e testar o novo ciclo offline.

## Piloto operacional P02 — custódia local de respostas

- Persistir o corpo recebido pelo adaptador Ollama antes da normalização, sob
  opção do plano individual, com limite de leitura e arquivo lateral imutável.
- Auditar o vínculo com a chamada, o texto do modelo, a saída canônica e o
  recibo. Preservar o tratamento histórico de falhas e a reconciliação offline.
- Validar com transportes sintéticos e entrega M13. Separar a especificação
  congelada de P02 do futuro plano individual sujeito a autorização.

## ADR-062 — rota OmniRoute (sem execução científica)

1. Rota remota em loopback no catálogo fechado, com IDs explícitos
   `provedor/modelo` e identidade pelos cabeçalhos. A seleção desta execução
   fixa os dois IDs sob `agy/`.
2. Exigir o namespace da ponte no preflight e no despacho. Bloquear o envio
   enquanto a política efetiva do gateway contra substituições for desconhecida.
3. Reservar Hydrogen Low para os quinze especialistas e avaliar Sonnet Low
   para os três jurados e o meta-revisor. Confirmar o catálogo da conta,
   as quotas, a identidade efetiva e os limites antes do despacho.
4. Validar offline as superfícies alteradas. A sondagem e a run ficam sujeitas
   às autorizações e limites do projeto.
5. Preparar para revisão uma variante isolada do OmniRoute que vincula o
   destino à requisição e confere o modelo do envelope final. O teste
   simulado da rota, o build backend-only 3.8.55 e as recusas HTTP no
   standalone passaram em isolamento. A aplicação no serviço e a
   admissão live dependem de validação própria.

### Fase 2.1 — identidade na fronteira upstream

- Verificar `response.modelVersion` antes da tradução, no modo dedicado.
  Divergência, metadado ausente e resposta não verificável encerram a chamada.
- Vincular a chave de idempotência a uma reserva durável antes do envio. O
  recibo do gateway registra identidade upstream, status e hashes de corpo.
- Validar as recusas, os status upstream e a política após reiniciar o
  standalone isolado. A integração e a admissão live seguem fora desta fase.

### Fase 2.3 — política verificável e orçamento por assinatura

- Verificar na ponte isolada uma prova de posse da chave de assinatura,
  vinculada à instância e à política carregada. Exigir a mesma política
  na admissão do despacho e verificar a assinatura do recibo do gateway.
- Vincular destinos HTTPS e modelos exatos antes do envio. Manter
  idempotência e registrar a proveniência disponível para auditoria M13.
- Separar o teto monetário conservador por chamada e tentativa das
  observações de custo, das quotas da conta e dos limites operacionais.
- Validar com standalone isolado, upstream sintético e Lean local.
  A fase não autoriza novo despacho real nem preparação de uma run.
- Encaminhar o desafio assinado até a rota dedicada, limitar a validade da
  prova e usar o cliente e o dispatcher da mesma versão do Undici com TLS.

### Candidato ChatGPT Luna pelo OmniRoute

- Compilar em configuração própria `chatgpt/gpt-6-luna` para os produtores
  e `chatgpt/gpt-5.6-luna-low` para júri e meta-revisão, vinculados ao mesmo
  endpoint local. Validar a atribuição de papéis e o provedor exato.
- Registrar grupos de quota desconhecidos. As famílias de modelo distintas
  identificam a seleção, mas a conta pode compartilhar franquia.
- Recusar a rota ChatGPT antes da reserva e de qualquer acesso de rede.
  A rota da assinatura não aplica o teto de saída. Ela também carece de
  prova de independência das quotas e de política assinada para os IDs.
- Testar a seleção, a recusa e a regressão da variante Antigravity offline.

### Fase 2.7 — Prova assinada e teto no transporte

- Confirmar a diferença entre o middleware CORS da instância ativa e a
  rota de desafio da variante dedicada. Preservar o gateway ativo.
- Exigir no despacho uma política assinada que identifique o campo de teto
  aplicado no transporte. Vincular o desafio fresco à conexão do chat.
- Validar `max_tokens` e `max_completion_tokens` no ingresso e comparar o
  teto solicitado com o campo final antes de reservar ou enviar.
- Vincular o teto e o hash da requisição upstream ao recibo assinado.
  Manter a leitura dos recibos anteriores e testar a reconciliação.
- Preservar a recusa da rota da assinatura ChatGPT, que não aceita o
  parâmetro de saída. Validar o transporte compatível somente com upstream
  sintético, sem alterar papéis, quotas ou contratos matemáticos.

## AMKL — implementação incremental

1. Delimitar a entrada do Lean 4, verificar o enunciado e a prova com o kernel,
   extrair axiomas e dependências e emitir evidência formal.
2. Publicar registros imutáveis por ambiente com revisão de escopo, vínculo aos
   recibos, ordenação por dependências e recuperação após interrupção.
3. Recuperar lemas de uma vista fixada, verificar aplicações e reduções, e
   alimentar o M5 com impacto auditável dentro dos limites existentes.
4. Selecionar baseline, AMKL parcial ou completa por configuração explícita e
   instrumentar os contrastes propostos, sem iniciar o estudo.
5. Testar o núcleo Lean, os caminhos adversariais, a recuperação, a composição
   com M5–M10 e a regressão M0–M14.

O manuscrito teórico e o documento de contratos definem o escopo. O ADR-047
registra as fronteiras de certificação, publicação e integração.

A integração operacional usa reservas Lean tipadas no ledger M12 e verifica
a cobertura dos recibos de inferência e de Lean no M13. O ADR-048 registra
o contrato compartilhado e a validação de histórico para ciclos sucessivos.

### Integração operacional M12–M13

1. Tipar reservas Lean no ledger existente. Aplicar tempo, prazo, STOP e
   incerteza em comum, e preservar a contagem histórica de inferência.
2. Publicar recibos de verificação formal e ligar solicitação, reserva,
   resultado, tempo medido, raízes e reconciliação por hash.
3. Vincular M5 e M6 à condição experimental, à vista certificada e à revisão
   do extrato. Exercitar o despacho e o impacto entre ciclos com dublês nas
   fronteiras de inferência e Lean real.
4. Auditar os dois tipos de evidência no M13, repetir a regressão e atualizar
   o relatório técnico.
5. Na reutilização de champion promovido, verificar o hash de árvore publicado
   pelo M10 no merge, nos gates M7 e no M8. O baseline M3 conserva seu hash próprio.
   Vincular novos ciclos M6 ao champion publicado antes de admitir tarefas e
   exercitar uma promoção M10 real na regressão M8 sem depender da AMKL.
6. Elaborar os mesmos alvos configurados nas três condições e expor resultados
   por alvo a partir da publicação de ciclo verificada pelo auditor M13.
7. Permitir uma rodada de transferência em uma nova tentativa, fixando a
   vista de uma tentativa de construção encerrada e auditando a origem local.
8. Medir tempo de parede exclusivo em planejamento, recuperação, geração,
   revisão e verificação para os três modos no comando local. Preservar os
   custos das tentativas encerradas por gate ou erro e expor a medição junto
   aos compromissos de eventos, sem debitá-la novamente no M12.
9. Vincular o histórico entregue a um especialista AMKL aos próprios recibos
   anteriores. Medir o fluxo de manuscrito genérico sem afrouxar o limite de
   contexto nem trocar a verificação matemática independente por um certificado local.
10. Auditar a publicação AMKL de uma tentativa encerrada no M7, preservando
    a distinção entre certificação formal, custo observado e disposição do
    manuscrito. Usar os mesmos verificadores de recibos e orçamento.
11. Registrar um subtotal da medição no evento que vincula a publicação
    formal, antes da construção do challenger, para comparar custo até a
    certificação e custo integral do ciclo em separado.

### Fase 4 — validade experimental da AMKL

1. Registrar antes do despacho o censo A/B/C, os bytes comuns de entrada,
   o ambiente Lean e o catálogo local por papel. Preparar cada célula com o
   runner configurável e exigir o mesmo compromisso no início e na auditoria.
2. Conferir a origem imediata do fluxo B/C, preservar o estado vazio em A e
   no primeiro problema de cada fluxo e reabrir as evidências M12 e M13.
3. Exportar o censo com custos observados, faltantes explícitos e ocorrências
   formais por tempo de aquisição. Agregar contrastes por fluxo pareado.
4. Preservar o corpus histórico público e certificar um conjunto independente
   sob custódia local, com acesso dos produtores restrito a arquivos públicos.

### Fase 3 — inferência configurável da AMKL

1. Ampliar a entrada do runner com uma política congelada que escolhe Ollama,
   OpenRouter ou Command Code por papel, com seleção única e autorização
   explícita por tentativa. Manter a execução e a certificação Lean locais.
2. Vincular identidade observada, consumo e custo ao recibo M12 e ao ledger.
   O teto comum cobre reservas e débitos. Custos sem valor confirmado em moeda
   compatível conservam o débito conservador. Rejeitar identidade divergente,
   resposta inválida e extrapolação da reserva antes da publicação científica.
3. Conservar o contexto fechado do M6, a vista cega do M8, a transferência e a
   agenda adaptativa. Auditar a relação entre papel, rota, recibo e ledger no
   M13 e demonstrar as três modalidades com HTTP simulado e Lean real.
4. Permitir reconciliação contábil por evidência durável após interrupção,
   sem novo despacho nem reabertura de tentativa congelada. ADR-055.

### Prontidão experimental — inventário de 2026-12-08

Estado inicial conferido: `feature/amkl` em `afadd9d`, remoto em `ed78e4f`,
`main` e `amkl-experimental-base` em `5e35ef9`, árvore limpa, regressão com
606 casos, 1 exceção M6 documentada e 0 falhas.

| ID | Pendência observada no código | Etapa |
| --- | --- | --- |
| A1 | `record_math_verification` aceita qualquer `method` e um resumo textual. Uma aprovação `formal` não exige recibo Lean. | Atestação M7 |
| A2 | Nada impede que um identificador de modelo ou papel conste como verificador. | Atestação M7 |
| A3 | Não há vínculo entre a afirmação, sua formalização pré-registrada e o certificado do alvo. | Atestação M7 |
| B1 | Após `PROMOTE`, o ID do claim muda com o hash do champion. A continuidade foi testada com um claim regravado no teste, sem função de produto. | Revalidação |
| B2 | O comando local encerra o ciclo seguinte quando o champion muda. | Revalidação |
| C1 | O adaptador remoto exige o caminho exato `/v1/chat/completions` e recusa o endpoint do OpenRouter. | Provedores |
| C2 | A ausência de credencial é detectada depois da admissão M12, deixando a reserva incerta. | Provedores |
| C3 | HTTP 429, 401/403 e 5xx recebem a mesma classificação. Modelo servido e custo informado pelo provedor não são registrados. | Provedores |
| C4 | O comando local aceita apenas o serviço Ollama em loopback. | Provedores |
| D1 | Não há corpus. O verificador rejeita provas com `omega` e a gramática não contém `%`, `∣`, `∃` e `←`. | Corpus |
| E1 | As três políticas são montadas manualmente e o isolamento entre condições não é verificado. | Condições |
| F1 | Não há exportação consolidada nem contrastes B−A, C−B e C−A. | Métricas |

Plano incremental, com um commit por etapa.

1. Atestação M7 versão 1.1.0. Uma política de evidência por tentativa ativa o
   modo atestado. A evidência formal referencia o recibo Lean do alvo
   registrado para a afirmação e o recibo de inspeção do enunciado. O modo
   legado recusa `formal` sem recibo. Revisão humana e programas exigem
   identidades pré-registradas. Identidades de modelos ou papéis não podem
   aprovar (ADR-049).
2. Revalidação após promoção vinculada ao ponteiro do champion, ao recibo
   M10, ao challenger e ao relatório M7. Afirmações não afetadas são
   transportadas, as aprovadas no M7 são revalidadas e as demais ficam
   bloqueadas. O registro é imutável e a operação pode ser repetida (ADR-050).
3. Catálogo fechado de provedores, sufixo `/v1/chat/completions` para
   endpoints remotos, checagem de credencial antes da reserva,
   classificação de erros HTTP e registro do modelo servido. O comando local
   seleciona o provedor por nome (ADR-051).
4. Corpus congelado com área pública e área reservada, enunciados Lean
   elaborados e soluções de referência certificadas com o verificador real.
5. Protocolo das condições A, B e C, geração de políticas isoladas,
   exportação de métricas e contrastes pareados.
6. Regressão integral, relatório de prontidão e checkpoint de contexto.

Estado ao fim da sessão de 2026-12-08 (commits locais, sem publicação):

| ID | Estado | Onde |
| --- | --- | --- |
| A1–A3 | Resolvido e validado offline e com Lean real | `6c26c26`, ADR-049 |
| B1–B2 | Resolvido e validado com Lean real | `719e6b0`, ADR-050 |
| C1–C3 | Resolvido e validado offline com HTTP simulado | `7a1d44a`, ADR-051 |
| C4 | Parcial: catálogo pronto; o comando local continua só com Ollama em loopback | ADR-051 |
| D1 | Corpus de 13 problemas certificado; as limitações do verificador continuam abertas | `88eb6c9` |
| E1, F1 | Resolvido e validado offline; integração com auditoria M13 real | `44851fa`, ADR-052 |

Pendências para depois da autorização: escolher modelos e provedor, ligar o
catálogo remoto ao comando local se o provedor escolhido não for o Ollama,
ampliar o fragmento aceito pelo verificador (ambiente do núcleo para
`omega`, `←`, `∃`) e confirmar com uma run piloto o número real de chamadas
por ciclo. Relatório: `docs/relatorio-prontidao-experimental-amkl.md`.

## Integridade matemática AMKL — fase 1

- P1-05: autenticar recibos externos de programa com uma chave pública
  pré-registrada, bytes de entrada e saída e conclusão positiva. O gate
  verifica localmente e nunca despacha o programa.
- P2-01: validar as quatro formas pela AST e conferir no kernel apenas os
  teoremas auxiliares elaborados que a prova usa. Recertificar as 17 rotas
  com a identidade resultante do harness.
- P2-03: conferir âncoras literais e os bytes do contexto efetivo nas duas
  versões. Mover ou alterar a afirmação requer correspondência explícita.
  Bloquear a continuidade ambígua e preservar o registro histórico.

## Agência matemática cumulativa AMKL — fase 2

- P1-01: registrar reduções públicas derivadas dos enunciados, processar
  premissas certificadas ou instanciadas pelo Lean e atribuir uma obrigação
  executável no contexto M6, inclusive para um produtor que já está ativo.
- P1-02: manter dois ciclos nas três condições do protocolo novo e auditar
  recursivamente as transferências por célula, publicação e disposição final.
- P2-02: registrar investigações locais fora da vista certificada e limitar
  exploração e checagem de instanciações pelo saldo.
- P2-04: persistir o resultado por submissão antes da montagem da publicação,
  preservar o ponteiro atômico e distinguir as causas de bloqueio do grafo.

## Auditoria de segurança e privacidade — 2026-11-18

Retirar o contato pessoal e caminhos de estação de trabalho da documentação
ativa e usar os relatos privados de vulnerabilidade do GitHub. Ampliar as
regras de exclusão de credenciais e estado de execução. A Central exige
origem exata nos POSTs, redige subárvores sensíveis em diffs e guarda apenas
o hash de chaves de idempotência em novos eventos de auditoria. Leituras
de rascunhos, idempotência e o lock de auditoria rejeitam symlinks. Os
verificadores M7 resolvem executáveis por caminhos absolutos, recebem um
ambiente mínimo e emitem diagnósticos sem reproduzir a saída dos subprocessos.
A fronteira dos backends valida novamente a URL e fecha respostas HTTP de erro.
A CI fixa a ação de publicação SARIF por commit. Validar esses contratos
offline com fixtures e a suíte de regressão.

## Proposta de MVP local — 2026-11-17

**Entrega.** Um comando da CLI deve processar um manuscrito matemático sintético
de uma página, usar inferência local real e chegar uma vez a `CYCLE_COMPLETE`.
A entrega inclui a diferença entre a fonte inicial e o challenger, os treze
gates, a avaliação cega, a decisão aplicada e o resultado do auditor. `PROMOTE`,
`ARCHIVE_PARETO` e `REJECT` são resultados válidos quando a evidência sustenta a
ação. `PAUSED` e `TECHNICAL_FAILURE` devem aparecer como paradas. O pacote
terminal `FINALIZE` fica para uma etapa posterior.

### Diagnóstico do checkout

| Área | Evidência atual | Lacuna para o MVP |
|---|---|---|
| Entrada, estado e ciclo | A ingestão M3 preserva o PDF e aceita fonte LaTeX inspecionada. A CLI copia e vincula o PDF e o ZIP opcional. A aceitação M13 compõe as etapas até a disposição com entrada sintética e dublês nas fronteiras. | A caixa de entrada deste checkout está vazia. Falta exercitar a ingestão da CLI com o caso sintético completo. |
| Inferência M6/M12.5 | O backend loopback, as rotas e o ledger existem. O smoke oficial aceita uma tarefa. A execução sintética atual aceitou cinco respostas de workers com os aliases configurados para 16.384 tokens de contexto. O plano passa a declarar variantes locais 16k e 32k para o roteamento determinístico antes da reserva. | Demonstrar respostas estruturadas válidas para os avaliadores M8 na execução local e confirmar que a variante maior só é escolhida quando necessária. |
| Gates M7 | O modo `--synthetic-article` verifica integralmente a fonte sintética conhecida, a afirmação W22 e o cálculo antes de registrar a evidência para os treze gates. | Validar o caminho completo da CLI com um modelo local e uma resposta W22 compatível. |
| Júri e disposição M8–M10 | A CLI compõe adaptadores routed, diagnóstico, política, finalizador e auditoria. A continuação após os gates foi exercitada com a fixture M13.1 e sete chamadas simuladas. Cinco receipts locais reconciliados do júri terminaram `schema_invalid`, todos com 4.096 tokens de saída e entre 553–590 s de duração; limitar o schema/prompt e as opções de reasoning não reduziu o teto. Não são falhas de contexto. A recuperação v6 usou a API nativa Ollama `/api/chat` com `think=false`, no mesmo host/porta/modelo loopback, mas expirou após 600 s sem receipt. O ledger registrou a reserva como `UNCERTAIN`; a tentativa permanece em `GATES_PASSED`, sem veredito M8, disposição ou auditoria final. | Não repetir nem retomar esta tentativa sem prova de não consumo. Targets de júri em tentativas novas passam a ter timeout de 900 s, com base nas durações observadas; para completar o ciclo, iniciar uma execução nova com identidade e raiz isoladas e autorização própria. |
| Auditoria | A fixture M13.1 aplica `PROMOTE` e passa na auditoria independente com três receipts de papéis e sete de avaliadores. Cada receipt de avaliador fica vinculado ao veredito M8, conforme o ADR-035. | Repetir a auditoria na futura execução real pela CLI local. |
| Operação local | `bin/check.sh` retorna `live_ready: false`. A invocação `run` exige autorização e prazo UTC e os vincula à tentativa e ao ledger. O plano original limita a uma hora, 12 chamadas, 120.000 tokens, concorrência um e custo externo zero. Duas extensões autorizadas de runtime já foram registradas; o último despacho expirou após 600 s e deixou uma reserva `UNCERTAIN`. | Preservar a reserva e a evidência. Nenhuma inferência pode ser repetida nesta tentativa até haver prova de não consumo. |

### Ordem de implementação

**Júri do próximo ciclo sintético.** Usar Qwen2.5 1.5B Instruct Q4_K_M
para os pareceres do M8 e a meta-revisão. O modelo não tem modo de raciocínio
separado e suporta 32.768 tokens de contexto. Usar 16k como janela principal
e 32k para requisições que excedam a primeira. Manter o produtor e o mesmo
artigo sintético em uma tentativa nova. A primeira execução com Qwen passou
nos 13 gates e gerou os seis pareceres do júri. A meta-revisão recebeu 536
tokens e gerou 87 em três segundos, mas o runtime registrou `schema_invalid`.
As 12 chamadas foram reconciliadas e o estado permaneceu em `GATES_PASSED`.
A próxima tentativa usará instruções próprias para a meta-revisão e o log
registrará a categoria de rejeição sem guardar a resposta inválida. A
aceitação ainda exige meta-veredito válido, disposição e auditoria reais.
Os totais e hashes da execução estão no [registro do MVP local](../relatorios/local-qwen-mvp-run.md).
A repetição com o prompt próprio produziu seis pareceres válidos, mas a
meta-revisão retornou `OUTPUT_SCHEMA_INVALID` com 61 tokens de saída. Para a
demonstração, a saída pedida ao meta-revisor passa a ter três campos simples.
O adaptador traduz o veredito em confirmação, retenção ou veto e valida o
meta-parecer completo pelo mesmo schema canônico.
O formato v8 produziu um meta-parecer válido e o ciclo registrou
`REQUEST_EXTRA_JUDGMENT` após duas divergências do júri nas ordens A/B e B/A.
A auditoria dessa ação verifica o pedido persistido em modo separado da
auditoria de disposição científica. Para a apresentação com disposição,
reforçar no prompt dos jurados a avaliação por identidade neutra, a prova
no manuscrito e a coerência entre pontuação e preferência.
A tentativa com o prompt revisado do júri chegou a `CYCLE_COMPLETE` e aplicou
`REJECT` pelo critério de matemática do júri. A auditoria foi reproduzida em
processo separado. O [roteiro da demonstração](../../docs/demo-mvp-local.md) reúne a
prova revisada, os pareceres, a decisão e os comandos de reprodução.

**Compatibilidade Ollama 0.40.2.** O serviço local reporta versão 0.40.2 e o
Snap instalado contém os mesmos marcadores estáticos de rota e schema exigidos
pelo smoke. Registrar o SHA-256 do executável regular da revisão instalada como
perfil adicional, preservando o perfil anterior e a rejeição de links. O smoke
usará o executável regular explícito por descoberta no PATH e será validado
offline antes de uma única chamada local delimitada.

**Ciclo sintético limitado.** Na entrada local, reduzir o teto a 12 chamadas,
concorrência um e zero retries. Para cada requisição, construir o corpo HTTP
estruturado exato e aplicar a mesma admissão conservadora do smoke antes da
reserva. O target produtor reserva 2.048 tokens; o target de júri reserva 4.096.
Cada target possui variantes locais 16k e 32k do mesmo peso, registradas na
política imutável. A admissão congela a requisição corrente, mede o corpo para
as variantes e o roteador escolhe a menor janela que a comporta antes de criar
reserva ou chamar o modelo. Isso corrige overflow determinístico sem repetir
inferência nem alterar a política durante o run. A janela operacional máxima é
32k para respeitar memória local. Erro de contexto vindo do serviço depois da
admissão permanece `UNCERTAIN` até que haja prova de que o modelo não processou
a requisição. Saída `schema_invalid` é recuperável na mesma tentativa quando o
receipt está reconciliado, o uso atingiu o teto de saída, todas as reservas
estão fechadas e a recuperação cabe nos limites autorizados; um evento
append-only pode acrescentar uma chamada por falha corrigida sem aumentar
tokens, prazo, custo ou concorrência. Plano e receipt originais permanecem
imutáveis. Evidência insuficiente, falha de integridade ou consumo incerto
continuam bloqueando continuação.
O catálogo loopback pode incluir nomes fora da gramática aceita para a tentativa.
Ignorar esses registros na descoberta e exigir que os modelos selecionados tenham
nomes válidos e apareçam no conjunto filtrado.
Na tentativa sintética inicial, M3 chegou a `SOURCE_READY`, mas a ativação
buscou `base_hash` em um campo ausente do evento. Ela passará a usar a projeção
do orquestrador após bootstrap, que já valida a identidade do champion M3. A
tentativa bloqueada permanece intacta e o teste é repetido em raiz nova.
Após corrigir a ativação, a tentativa alcançou `DEPARTMENTS_RUNNING` e parou
antes da primeira chamada. O snapshot integral da orquestração fez o contexto
de W11 exceder o teto. No modo sintético, as tarefas dos workers vão usar a
fonte LaTeX, a rubrica e a afirmação registrada no blackboard. O protocolo de
saída autoriza apenas a revisão editorial de W11 e notas de texto dos demais
workers, com pedido de verificação matemática de W22.
O primeiro teste offline com esse recorte estimou 8.603 tokens para W11,
incluindo saída e margem. O operador autorizou uma janela maior. Usar 16.384
tokens nos aliases locais do Ollama e nos targets da tentativa nova, com o
mesmo orçamento total e a mesma margem de admissão.
Na tentativa `attempt-b4fce040-6051-4390-bcbd-896cf78e7d25`, cinco workers
locais produziram recibos válidos e M7 alcançou `GATES_PASSED`. A primeira
chamada M8 foi reconciliada com `finish_reason=schema_invalid`, 1.000 tokens de
saída e entrada estimada de 1.554 tokens. O target permitia 2.048, mas o
adaptador routed conservava seu padrão de 1.000. Propagar o teto do target ao
adaptador e cobrir a correspondência na regressão offline. A tentativa bloqueada
e seus seis recibos permanecem preservados; qualquer nova execução usa raiz e
autorização próprias.
Usar um relógio de execução no ledger local para validar a autorização e o
prazo com a mesma fonte de tempo UTC durante o ciclo.
A admissão de M8 ajusta a estimativa antes de fixar a identidade da
requisição do avaliador, usada para derivar o identificador do veredito.
O produtor local devolveu a revisão esperada sem a quebra de linha final.
Permitir somente essa variante no merge e na verificação matemática, mantendo
a proposta e os bytes efetivamente entregues vinculados aos seus hashes.

**Resultado operacional.** A tentativa
`attempt-8bf6db79-835e-4655-ac32-2449ac7aee70` concluiu cinco chamadas reais
dos workers com recibos reconciliados. A comparação literal de W11 bloqueou
o merge antes do júri. A checagem atualizada aceitou as cinco propostas em
leitura e a regressão offline chegou a `CYCLE_COMPLETE` com a mesma variante
de LaTeX. O ciclo real completo continua pendente em uma tentativa nova.

**Verificação da fixture matemática.** O artigo sintético terá uma única fonte
LaTeX e uma afirmação aritmética fixa. A verificação aceitará apenas as duas
versões integrais conhecidas da fonte, confirmará o pedido W22 associado à
afirmação e recalculará a igualdade antes de registrar evidência. Alterações no
enunciado ou na prova serão rejeitadas. A cobertura negativa será executada em
árvores temporárias e não usará artefatos científicos existentes.

**Integração M8–M10 em andamento.** A CLI chamará os adaptadores routed,
diagnóstico, decisão, finalizador e auditoria após `GATES_PASSED`. A autorização
para iniciar uma tentativa deve ser informada na invocação `run`, junto com um
prazo UTC absoluto. STOP, prazo e interrupção serão conferidos antes de cada
chamada do júri e antes das mutações posteriores. O caso de teste usa a fixture
M13.1 existente e evidência matemática sintética da própria fixture.

1. **Fechar o ciclo offline pela CLI.** Reutilizar a composição de M13 e o
   runner `scripts/local_loopback_full_cycle.py`. Preparar um `artigo.pdf` de
   uma página derivado do `source.zip`, com uma correção editorial identificável
   e uma afirmação aritmética simples. Vincular PDF, ZIP, configuração e rota à
   raiz nova da tentativa. Usar a ativação focal existente para manter M00 e os
   cinco departamentos no ciclo zero com o mínimo de workers exigido pelo
   contrato. Com impacto W22, o planejador já produz cinco focais (`W11`,
   `W22`, `W31`, `W41` e `W51`). W22 fica em `CHECK` para pedir a verificação.
2. **Integrar a verificação matemática e a disposição.** Limitar as alterações
   do caso inicial a um trecho editorial identificável. Conferir o trecho
   matemático do challenger e recalcular a afirmação fixada pela fixture.
   Vincular essa evidência independente à proposta de W22 e ao hash do
   candidato antes de `run_gates()`. Depois de `GATES_PASSED`, chamar
   `evaluate_candidate()` com os adaptadores routed, `diagnose_cycle()`,
   `decide()` e `TransactionalFinalizer`. Testar que evidência ausente ou
   alteração da afirmação impedem a passagem para o júri.
3. **Auditoria M13.1 validada offline.** `verify_delivery` passou em processo
   separado com seis vereditos em duas ordens e uma meta-revisão. Os testes
   confirmaram a rejeição de receipt ausente, output alterado e veredito que
   pertence a outra comparação. Usar o mesmo verificador para auditar a entrega
   na CLI local.
4. **Qualificar a inferência local.** Usar um único serviço Ollama em
   `127.0.0.1`, com um modelo produtor e outro de pesos distintos para as três
   identidades de jurado e a meta-revisão. Registrar a diversidade reduzida do
   júri em M8. Confirmar a versão do runtime, os IDs, os pesos e os limites
   efetivos. Reaproveitar a admissão do smoke para conferir schema, tamanho do
   corpo estruturado, saída reservada e margem aplicáveis a cada tarefa.
   Preparar uma nova raiz `SOURCE_READY` no caminho `runtime/m3-real-attempts/`
   aceito pelo smoke e criar um manifesto de segmentos para o caso sintético.
   Rodar `m6_official_smoke.py --preflight-only` com os argumentos do runbook M6.
   Depois, em tentativa autorizada, executar o smoke W11 e exigir output
   válido, receipt e reserva reconciliados. O histórico de W11 indica que
   tamanho do contexto e espaço para saída são os primeiros pontos a validar.
5. **Executar e auditar um único ciclo local.** Exigir autorização nova para
   a tentativa, vinculada ao hash da configuração e das rotas, entrada, modelos,
   teto de chamadas e tokens, prazo UTC absoluto e custo externo zero. Passar
   esse prazo ao `BudgetLedger` antes da primeira reserva. Derivar o teto de
   chamadas dos workers ativos mais sete do M8, totalizando doze no plano focal
   inicial. Usar concorrência um, zero retry, zero fallback e `deny_remote`.
   Exercitar STOP e prazo antes de cada
   nova admissão, inclusive no júri. Se houver `UNCERTAIN`, preservar a reserva e
   parar novas chamadas. No final, emitir o estado canônico, o locator da
   diferença de fonte, a ação, o locator da disposição e os hashes necessários
   para a auditoria local. O comando `run` deve retornar sucesso somente quando
   a entrega tiver sido aplicada e auditada.

### Aceitação e próximos ciclos

- A regressão offline passa da ingestão até a auditoria pela mesma composição da
  CLI. Cobrir bloqueio por autorização ausente, STOP, overflow, schema inválido,
  falta de evidência matemática e `UNCERTAIN`.
- A primeira execução local autorizada termina com um único `CYCLE_COMPLETE`,
  decisão aplicada e recibos reais de produtor e avaliadores. O auditor valida
  a entrega sem fazer outra chamada. O SHA-256 do PDF original coincide antes
  e depois, as reservas estão reconciliadas e a fonte revisada pode ser inspecionada.
- Para a versão final do produto, validar depois um manuscrito real autorizado,
  evidência matemática adequada às suas afirmações, diversidade real de júri,
  ciclos de diagnóstico e refoco e o pacote terminal `FINALIZE`. A primeira prova
  operacional usa a CLI e a Central como visualização da evidência disponível.

## Segurança da CI — 2026-09-27

O Scorecard público no commit `bdcc873` identificou permissões implícitas no
workflow de CI, três ações GitHub sem SHA fixo, ausência de atualização
automatizada de dependências e ausência de SAST em cada mudança. Definir
permissões de leitura na CI, fixar ações por commit verificado, abrir PRs semanais
de atualização pelo Dependabot e executar CodeQL para Python em
push e pull request. O job CodeQL recebe somente as permissões necessárias para
publicar resultados. Revisar os PRs de dependências e os alertas gerados antes
de promover qualquer alteração. Métricas sobre idade, contribuidores, revisão,
badge, fuzzing e proteção da branch requerem decisões ou configuração próprias;
não representam automaticamente defeitos no runtime científico.
O JavaScript da UI em `.prime` não foi descoberto pelo extrator CodeQL mesmo
com `paths` explícitos; sua cobertura SAST permanece pendente de solução própria.
Para a CI, manter um lock Python com hashes de todos os pacotes diretos e
transitivos; instalar com `--require-hashes` e sem atualizar pip implicitamente.
A matriz 3.11--3.14 deve validar o mesmo lock antes do merge.

## Manutenção multiagente, runtime Python e saneamento — 2026-09-18

Criar uma equipe operacional de manutenção separada dos 21 papéis científicos.
A equipe será recriada por tarefa, no namespace `maint-*`, com uma sessão raiz
coordenadora, um único filho escritor por rodada e um verificador independente
somente leitura. Ela usará apenas `rlm.spawn`, handles de admissão,
`rlm.list_subagents`, `rlm.delete_subagent` e `agent_message.send` já observados
no Prime Agent local; não haverá manifesto de agentes permanentes, múltiplos
escritores, netos, seleção implícita de modelo ou estado científico novo.

Unificar a execução operacional no ambiente local `.venv`, com CPython 3.14
como linha canônica declarada em `.python-version`. O piso sintático e de pacote
permanece Python 3.11, e a CI passa a provar 3.11, 3.12, 3.13 e 3.14 em ambientes
virtuais isolados; a matriz de compatibilidade não autoriza launchers locais a
misturar o Python do sistema com a `.venv`. Bootstrap, launchers, documentação
e testes devem falhar fechados quando o ambiente canônico estiver ausente ou
for de outra linha minor.

Atualizar a integração Prime para o contrato local 0.9.5: criação usa
`rlm.spawn`, listagem possui forma própria e paths de skill/template são paths
reais, não nomes. Declarar PyYAML e jsonschema como dependências runtime da
skill, alinhar metadata e versão, centralizar a validação estrita de
`format: date-time` e atualizar os pins apenas para versões já observadas
localmente. Frescor remoto não será alegado nem consultado sem autorização de
rede.

Remover somente imports, constantes e funções privadas sem referência e de alta
confiança, além do fetch redundante da UI M14. APIs públicas, scripts numerados,
endpoints dinâmicos, hooks, schemas e papéis científicos serão preservados.
Testes novos cobrirão política Python, pacote, equipe de manutenção, contrato
Prime 0.9.5, datas inválidas e a requisição única da topologia. A validação será
offline, sem Prime live, modelo, endpoint, PDF real ou ciclo científico.

## Contexto enxuto para agentes — 2026-09-07

Reduzir o custo de início de Codex, Copilot e Prime sem perder contratos ou
evidência. `AI_CONTEXT.md` continuará gerado e versionado, mas passará a
conter somente identidade/frescor, estado operacional, fronteiras de
autorização, sessões recentes e roteamento para fontes autoritativas. Inventário
completo, APIs, schemas, matriz de papéis, cobertura e histórico detalhado
continuarão em seus arquivos próprios e serão carregados apenas pelo escopo da
tarefa.

`AGENTS.md` ficará restrito a regras globais e ciclo de checkpoint; detalhes de
Prime e APIs permanecerão na skill e em documentação específica. Checkpoint
continuará obrigatório para mudança material de código, contrato, decisão,
evidência durável ou handoff solicitado, mas não para conversa, inspeção pura,
troca de branch ou outro diagnóstico sem resultado a preservar. Os adaptadores
não utilizados de Claude e Gemini serão removidos a pedido do operador; o
adaptador Copilot e a superfície Prime serão curtos e apontarão à política
canônica. Nenhum estado científico, PDF original, evidência congelada, schema,
ADR ou histórico será descartado.

## Endurecimento de prontidão M12/M12.5 — 2026-09-07

Corrigir as lacunas de contrato identificadas antes de qualquer nova autorização
de inferência, sem mudar os defaults inertes, criar uma tentativa, consultar um
endpoint ou iniciar M6. Uma reserva `UNCERTAIN` passa a congelar novas rotas e
reservas da inferência até reconciliação explícita; isso não autoriza retry,
liberação, reembolso ou alteração da evidência ambígua. A garantia será provada
com saldo remanescente, para que não dependa acidentalmente de um teto de tokens
já esgotado.

O runtime routed contabilizará uma unidade concorrente por chamada de inferência.
Uma chamada live exigirá deadline UTC absoluto; ele será publicado no primeiro
evento de reserva antes do backend, preservado ao reabrir o ledger e rejeitará
uma chamada cujo timeout reservado não caiba no tempo restante. A configuração
de projeto continuará sem deadline e sem perfil ativo: a futura entrada
autorizada deverá fornecer o valor por run, nunca reutilizar uma data embutida.

O materializador deixará de percorrer diretórios arbitrários: os pacotes M3 já
canônicos poderão expor somente `manifest.json` e `text.txt`, em ordem fixa e
sob um teto total de bytes, e um arquivo que certamente excede o orçamento de
contexto será rejeitado antes de ser lido. Assim, locators M6 permanecem
contidos e hash-bound; a seleção de excertos do primeiro smoke continuará uma
decisão posterior, vinculada à evidência M3 escolhida. O relatório de readiness
separará configuração estática de autorização por run e exigirá targets/preços
apenas para modalidades efetivamente habilitadas. Testes cobrirão todas essas
fronteiras sem rede, modelo, Prime, PDF real ou alteração em `runtime/`.

Validação local concluída: 85 testes focados M12/M12.5/M12.5.1 e a regressão
integral de 514 testes aprovaram; `bin/check.sh`, `py_compile` dos três módulos
alterados e `git diff --check` também aprovaram. Nenhum modelo, Prime Agent,
endpoint, rede, PDF real ou run foi iniciado.

## Smoke oficial M6 de uma tarefa routed — 2026-09-07

Criar uma entrada project-local exclusiva para uma futura chamada M6 inicial,
sem acionar o ciclo completo. O operador deverá fornecer explicitamente a raiz
M3 somente leitura, o `ingest-<sha256>` esperado, uma raiz de tentativa nova e
ausente, o papel `S10` ou `W11`, o modelo, o endpoint HTTP com host literal
`127.0.0.1` e um deadline UTC absoluto. A preparação não terá hashes, paths,
modelo ou endpoint reais embutidos e não constituirá autorização de execução.

O contrato imporá `max_calls=1`, `max_concurrency=1`, `max_retries=0`,
`max_cycles=1`, custo local máximo zero, `deny_remote=true`, ausência de
fallback e dois consentimentos booleanos novos na invocação live: habilitação
da operação e autorização humana. Dublês continuarão acessíveis somente por
parâmetro estritamente booleano da API de testes; a CLI não exporá esse bypass.
Deadline ausente, inválido, expirado ou menor que o timeout reservado falhará
antes de route, reserve ou backend.

Uma validação M3 pública e somente leitura reaproveitará o event store, os
manifests e os verificadores canônicos de artefato/champion. Ela rejeitará run
diferente, `SOURCE_READY` ausente, symlink, path fora da raiz, arquivo ausente
ou hash divergente. O smoke a executará antes de construir contexto e de novo
imediatamente antes de qualquer rota/efeito externo. Task, view, prompt,
binding M3, configuração e resultado serão write-once na tentativa isolada.

A chamada reutilizará `ContextMaterializer`, `ModelRouter`, `BudgetLedger`,
`InferenceRuntime`, `InferenceStore`, schemas e prompts atuais, preservando a
ordem `route -> reserve -> admit -> backend -> receipt -> reconcile`. Depois
de uma tarefa, o smoke gravará STOP explícito e não chamará M7, júri,
continuação, ciclo adicional, retry, fallback ou refund. Ambiguidade
pós-envio permanecerá `UNCERTAIN`, com a evidência e reserva intactas.
Testes serão sintéticos, determinísticos e sem rede/modelo/PDF real.

Implementação e validação offline concluídas: 11 testes novos cobrem os
13 comportamentos obrigatórios agrupados; 68 testes focados finais aprovaram
com 1 skip preexistente; a regressão integral final aprovou 525 testes fora do
sandbox para permitir somente os sockets loopback efêmeros de M14.
`bin/check.sh`, compilação dos módulos Python alterados e `git diff --check`
também aprovaram. A CLI foi exercitada apenas no default inerte, retornando
`DISABLED` com zero chamadas. Nenhum modelo, Prime Agent, endpoint, rede
externa, PDF real ou run científica foi iniciado.

### Endurecimento da seleção e admissão de contexto M6 — 2026-09-07

Corrigir o P1 observado no preflight da evidência M3 real: o agregado
`text.txt` possui 316.739 bytes, enquanto `context_limit=8192`, saída reservada
de 512 tokens e overhead de 512 tokens deixam no máximo 28.672 bytes para a
materialização preliminar. Aumentar o limite do target não será a correção
padrão e nenhum conteúdo será truncado implicitamente. O smoke passará a exigir
uma seleção explícita, vazia por padrão, sobre os blocos de página já
declarados por M3 em `normalized.json`; não escolherá primeiras páginas,
intervalos por bytes, OCR, aproximação semântica ou fallback.

Uma ferramenta offline e create-only produzirá um manifesto canônico sob a
raiz allowlisted de seleções. Cada unidade registrará o locator estrutural do
bloco, página e intervalo integral de linhas, tamanho e SHA-256 dos bytes
canônicos derivados. O manifesto também vinculará run M3, binding integral,
hash do artefato extraído e hash de `normalized.json`; não aceitará texto do
operador, paths de conteúdo ou unidades fora dos blocos M3. A execução relerá a
fonte canônica somente leitura e reconstruirá exatamente os fragmentos antes de
aceitar o manifesto.

Task, view, prompt compilado, wrapper de contexto, saída reservada e overhead
serão materializados e contabilizados integralmente em memória antes de criar
`runtime/m6-official-smokes/attempt-*`. Seleção ausente, inválida, adulterada,
insegura ou excessiva retornará `BLOCKED` estruturado e não poderá produzir
attempt, route, reserva, ledger, receipt, backend ou custo. Somente depois desse
preflight a raiz create-only poderá nascer e conservará a cópia exata do
manifesto, seus hashes, o prompt e a decomposição da admissão. A revalidação M3
e da seleção continuará imediatamente adjacente a route/reserve/backend; falhas
posteriores à criação receberão outcome terminal quando a publicação permitir,
sem esconder falha real de I/O. Pós-envio permanece `UNCERTAIN`, sem retry,
release ou refund.

Os testes são inteiramente sintéticos e provam a regressão do agregado grande,
seleção explícita válida, adulteração/hash/path/symlink, identidade
entre seleção persistida e prompt, cálculo completo da admissão e preservação
dos limites de uma chamada sem M7. Esta alteração prepara uma decisão humana
futura sobre quais blocos documentais são pertinentes; não escolhe conteúdo
científico e não autoriza modelo, endpoint, Ollama, Prime, rede, PDF real ou
run científica.

Validação concluída: 19 testes focados M6, 36 testes conjuntos de
smoke/materialização, 52 testes contratuais e a regressão integral de 533 testes
aprovaram. Um preflight read-only adicional selecionou explicitamente os 77
blocos da evidência M3 indicada e retornou `BLOCKED` por excesso de contexto;
a raiz M6 permaneceu ausente e a árvore M3 conservou o mesmo SHA-256 agregado
`8f78b8b8cb34835dd75302d1907e0b35af57666c599b9656a470c43a90e0aeb7`.
Essa inspeção não construiu backend, não acessou endpoint e não iniciou modelo,
Ollama, Prime, rede ou run científica.

### Correção do relógio da autorização M6 — 2026-09-08

A primeira tentativa autorizada do smoke W11, isolada em
`runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67`,
terminou `FAILED_CLOSED` antes de reserva, admissão ou backend. A rota foi
persistida, mas não houve chamada ao modelo ou endpoint, receipt, custo,
refund, release ou início de M7. A tentativa é evidência congelada e não será
retomada, alterada ou repetida; qualquer smoke futura exigirá nova identidade
e nova autorização humana.

A causa foi um desacoplamento local de relógios: com o relógio padrão, o
`BudgetLedger` capturava sua hora no construtor, enquanto `m6_smoke.py` emitia
`approved_at` microssegundos depois por uma segunda leitura independente do
relógio de parede. A reserva comparava essa autorização nova com a hora
anterior congelada no ledger e a rejeitava como futura.

A correção será estritamente localizada no M6: depois de criar o ledger, a
autorização live derivará `approved_at` da própria fonte canônica de tempo do
ledger que executará `reserve`. Não haverá tolerância, margem temporal ou
alteração global de `BudgetLedger`; autorizações realmente futuras, expiradas
ou divergentes continuarão falhando fechadas. Testes sem rede reproduzirão a
captura anterior seguida da emissão posterior, atravessarão
`route -> reserve -> admit` com backend de teste explicitamente autorizado e
preservarão zero retry, zero fallback e a evidência histórica byte a byte.

### Admissão da requisição estruturada M6 e contrato W11 — 2026-09-08

A tentativa W11 autorizada
`attempt-ac648a70-42b6-4560-a01b-58402edcdb4d` alcançou backend, receipt e
reconciliação, mas a única resposta terminou `schema_invalid` após usar 7.198
tokens de entrada e exatamente os 512 tokens de saída reservados. A tentativa
fica congelada, assim como a tentativa anterior
`attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67`: não haverá retomada, retry,
fallback, refund, reescrita ou inferência diagnóstica. A resposta inválida não
foi persistida, portanto sua causa interna específica não será inventada.

O preflight oficial deixará de estimar somente os bytes do prompt. Uma função
pura e determinística construirá o corpo HTTP estruturado que o backend também
usará byte a byte, incluindo mensagem materializada, modelo, teto de saída,
`temperature=0` e o schema científico projetado. A admissão registrará hashes
e tamanhos do prompt, mensagens, schema, `response_format`, envelope e corpo
total. Como não há tokenizer local comprovadamente equivalente ao runner, o
limite de entrada será o teto explícito `ceil(bytes_do_corpo / 4 * 2)`, seguido
da saída reservada e de 512 tokens de margem fixa. Overflow ou contrato de
compatibilidade ausente falhará antes de criar tentativa, rota, reserva,
backend ou receipt; uso observado depois da chamada nunca recalibrará outra
tentativa.

O único dialeto desta superfície será
`openai_chat_completions_json_schema`, coerente com o endpoint exato
`/v1/chat/completions` e com `response_format.type=json_schema`, `strict=true`.
A auditoria local do Ollama 0.33.2, binário SHA-256
`20cca6e293efd5bbed05b26abba891df7dec75ac3edc640caa5f60eed95c6292`,
encontrou estaticamente a rota, o tipo OpenAI `ResponseFormat` e os campos
`json_schema`, `strict` e `schema`, sem iniciar servidor ou consultar endpoint.
O preflight verificará offline o hash, os marcadores e a versão vinculada ao
hash desse perfil auditado;
mudança do binário ou ausência dessa prova bloqueará a execução até nova
auditoria. Essa prova cobre a compatibilidade do envelope, não a obediência do
modelo, que continuará sujeita ao parser JSON e ao schema fechado após a única
resposta. API nativa e fallback entre dialetos não serão implementados.

Para W11, 2.048 tokens serão simultaneamente recomendação e mínimo contratual;
o contexto operacional continuará em 8.192. Se a requisição conservadora com
2.048 não couber para as páginas 1 e 3, uma execução futura dependerá de nova
seleção M3 mais compacta, create-only e escolhida pelo operador. Esta tarefa
não cria nem altera manifesto em `runtime/`, não modifica o schema canônico nem
o `BudgetLedger` e não autoriza Ollama, endpoint, modelo, Prime, rede ou ciência.

Implementação e validação offline concluídas: 114 testes focados M6/M12/
M12.5/M12.5.1 e a regressão integral de 543 testes aprovaram. `py_compile` dos
módulos, scripts e testes alterados, `bin/check.sh` e `git diff --check` também
aprovaram; o check manteve `live_ready=false`, execução de modelo e APIs pagas
desabilitadas. O preflight read-only da seleção existente das páginas 1 e 3,
com W11 em 2.048, bloqueou antes da tentativa: 12.010 tokens conservadores de
entrada + 2.048 de saída + 512 de margem = 14.570, acima de 8.192. A tentativa
de diagnóstico permaneceu ausente, os dois manifests congelados conservaram
seus 16 e 15 arquivos e seus hashes agregados anteriores, e não houve chamada
ao endpoint nem inferência.

### Seleção M6 por segmentos canônicos de linhas — 2026-09-08

Evoluir offline a granularidade da seleção explícita sem alterar o M3 ou
qualquer evidência runtime. O manifesto `1.0.0` de páginas inteiras permanecerá
legível e imutável; um manifesto `2.0.0` distinto representará exclusivamente
segmentos inclusivos delimitados por linhas já existentes em
`normalized.json`. A interface aceitará somente a tripla numérica
`página:linha_inicial:linha_final`; texto, bytes, hashes, paths de conteúdo,
intervalos por byte e instruções semânticas não serão entradas do operador.

Cada segmento registrará página, limites, locator estrutural, tamanho e SHA-256
dos bytes reconstruídos. O manifesto também registrará tamanho e hash agregado
da sequência canônica exata dos fragmentos. Criação e leitura revalidarão raiz
M3 allowlisted, run `SOURCE_READY`, artefato extraído, `normalized.json`,
existência e associação de cada linha à página, ordem `(página, início, fim)`,
unicidade e ausência de sobreposição. Não haverá ordenação científica, merge,
expansão, preenchimento de lacunas ou contexto adicional implícito.

O mesmo carregador/materializador versionado alimentará preflight e futura
execução. A inspeção offline continuará sem exibir conteúdo e acrescentará
versão/tipo de seleção, segmentos, limites, hashes, tamanhos, bytes de contexto,
corpo HTTP completo, estimativa conservadora, saída, margem, total e headroom.
Overflow permanecerá `BLOCKED` antes de attempt, route, ledger, reserva,
receipt ou backend, com `context_limit=8192`, saída W11 mínima de 2.048 e fórmula
`ceil(bytes_do_corpo_HTTP / 4 * 2) + saída_reservada + 512` inalterados.

Testes sintéticos cobrirão segmento parcial exato, ordem, duplicação,
sobreposição, limites inválidos, página ausente, adulteração, mudança M3,
fronteiras de path e arquivo, compatibilidade `1.0.0`, admissão compacta,
overflow sem efeitos e identidade entre materialização, hashes e corpo usado
por preflight/execução. Nenhum teste ou ferramenta deste escopo iniciará PDF
real, modelo, Ollama, Prime Agent, endpoint, rede, API paga ou smoke real.

Implementação offline concluída: o schema aceita por `oneOf` os contratos
`1.0.0` e `2.0.0`; o gerador cria segmentos somente pela tripla numérica; o
carregador compartilhado reconstrói e revalida unidades e agregado; e preflight
e execução passam pelo mesmo `_prepare_smoke`, corpo estruturado e fórmula de
admissão. Os 58 testes M6 oficial/M3 diretamente afetados aprovaram, incluindo
uma página sintética excessiva recusada e um segmento curto da mesma página
admitido, sem endpoint ou modelo. Nenhum arquivo em `runtime/` foi alterado.

## Execução local autorizada — 2026-09-06

Implementar uma única CLI project-local para compor M3/M5/M6 routed/M7/M8
routed/M9/M10, sem Prime Agent. Configuração e evidências ficarão em uma raiz
canônica nova em `runtime/local-full-cycle/`, preservando os defaults e todo
estado anterior. M3 exige `ingest-<sha256>`; a identidade da tentativa inclui a
raiz nova, sem mudar esse contrato. PDF regular original: `input/inbox/artigo.pdf`,
876312 bytes, SHA-256
`7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d`.

A autorização `user-authorized-local-loopback-full-cycle-2026-09-06` permite
somente modelos já instalados via OpenAI-compatible loopback, zero custo
externo, um ciclo, até 18000 segundos, 1500000 tokens, 96 chamadas e cinco
chamadas concorrentes. Nenhuma instalação, download, segredo, proxy, redirect,
fallback remoto, Prime, commit, push ou PR. Pré-envio comprovado pode ter no
máximo uma tentativa adicional; resultado pós-envio incerto conserva reserva.

Sequência: descoberta de metadados local sem inferência; validação fechada de
configuração/independência; publicação create-only e hashes; testes offline
focados, regressão integral, check, compilação e preflight; resumo antes da
primeira inferência; execução com deadline, STOP/SIGINT e checkpoint canônicos;
inspeção canônica/Central; encerramento factual uma vez.

Incertezas: disponibilidade de modelo não prova contexto efetivo ou schema;
nenhuma evidência matemática será inventada. Reprovação de M7 conserva candidato
em CANDIDATE_BUILT (ou pausa com esse estado de retomada); o contrato proíbe
fabricar EVALUATED/Decision M10 antes de GATES_PASSED. Timeout, UNCERTAIN,
payload inválido, evidência ausente e falhas de ingestão são resultados explícitos.
Testes novos cobrem allowlists, loopback, independência, STOP e inspeção sem
retomada; a regressão M12/M12.5 existente cobre timeout, `UNCERTAIN`, fronteiras
de retry e recuperação. A única tentativa real preparada em
`runtime/local-full-cycle/attempt-55081d47-a57f-4d21-846c-54f0aaa5ef0e` parou
em M3: `reconstructed.tex` não compilou com segurança. O estado canônico
permanece `INGESTED`, com PDF congelado e hash preservado; nenhum modelo, reserva,
receipt, gate, júri ou decisão foi produzido.

## Correção estrutural M3 — 2026-09-07

Endurecer somente a reconstrução auxiliar `reconstructed.tex` e seu diagnóstico
local. `normalized.json` continua sendo a transcrição textual exata; o TeX deve
ser ASCII-safe, escapar metacaracteres, representar Unicode e controles por
marcadores visíveis determinísticos e quebrar linhas em limite fixo. A execução
de `pdflatex` manterá `-no-shell-escape`, limites de tempo/saída e uma exceção
classificada, sem incluir texto do artigo em mensagem pública.

Um diagnóstico offline create-only poderá reproduzir a extração para o PDF
allowlisted e guardar apenas identidade, hashes, tamanho limitado da saída,
código de retorno, duração e classificação sob `runtime/m3-diagnostics/`.
Ele não retoma nem altera a tentativa congelada, seus journals, o PDF ou o
estado canônico. A correção exigirá testes de caracteres, controles, linhas
longas, falha de compilador, diagnóstico hash-bound e descoberta do run pelo
status mesmo com `outcome.json` histórico incompleto. A fixture da entrada
local deve criar seus próprios bytes sintéticos e não depender do PDF ignorado
do checkout, para que a mesma aceitação rode na CI sem publicar o original.

Na primeira nova tentativa M3 autorizada, a reconstrução compilou, mas o gate
falhou deterministicamente em `reference_coverage`: o detector classificava
linhas autor--ano como candidatas sem incorporá-las ao inventário de
referências, e o `re.I` compartilhado tornava o marcador `[A-Z]` também
insensível a caixa. A correção deve reconhecer no inventário o formato
capitalizado autor--ano já declarado pelo detector e limitar a insensibilidade
a caixa aos marcadores `doi:`/`arXiv:`. O limiar de cobertura, os demais gates
e o comportamento fail-closed não mudam. Uma regressão de ingestão deve provar
que uma fonte autor--ano alcança o gate por classificação coerente, sem forçar
`SOURCE_READY` ou aceitar texto minúsculo genérico como referência.

Resultado da validação real: a tentativa
`attempt-c133a0f9-2ada-4717-87c7-b4103f79fc74` preservou a falha em
`INGESTED`, com `LATEX_OK` confirmado pelo diagnóstico create-only
`diagnostic-0ec899ae-1279-4a3f-af41-58469325fb22`. Após a correção e seus
testes, a raiz nova `attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211`
alcançou `SOURCE_READY` para o run canônico
`ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d`.
O gate observou 77/77 páginas, cobertura textual 1,0, cobertura de equações
0,9649507119386638, cobertura de referências 1,0 (133/133) e três amostras
visuais acima do limiar. A validação foi estritamente M3: não criou reservas,
receipts, inferência, challengers ou qualquer estado M6+.

As tentativas reais M3 em `runtime/m3-real-attempts/` são evidência local
create-only: devem permanecer no checkout, mas nunca entrar em commit, push ou
PR. O inventário de handoff deve percorrê-las somente para tamanho e SHA-256,
classificando-as como runtime sem ler, resumir ou publicar seus conteúdos. O
`.gitignore` deve cobrir a raiz inteira para impedir inclusão acidental por
`git add -A`; nenhuma correção dessa fronteira move, apaga ou reescreve a
evidência existente.

## Contratos de interação harness–modelo — 2026-12-08 (IMPLEMENTADO OFFLINE)

Origem: piloto P02 bloqueado e diagnósticos local e remoto. Em 2026-12-08 o
usuário autorizou implementar os ADRs 056 a 061, na ordem 058, 056, 057, 059,
060, 061, com um commit por ADR, somente validação offline, sem inferência, push,
merge ou novo congelamento. O estado de cada um está em `docs/decisions.md`; o
relatório final fica em `docs/amkl-pos-piloto.md`. A versão `amkl-pilot-v1` e as
evidências em `arquivo-historico/local/diagnosticos-amkl/amkl-pilot-p02/` ficam intactas.

| Ordem | ADR | Entrega | Depende de | Aceitação resumida |
| --- | --- | --- | --- | --- |
| 1 | 058 | regras do verificador nas vistas | — | lista coerente com `Verify.lean`, sem solução |
| 2 | 056 | schema de transporte por provedor | 061 (declaração) | oficial segue rejeitando o inválido |
| 3 | 059 | despacho condicionado e `NO_OP` | 056 | sem extract, sem revisão e sem aprovação |
| 4 | 060 | limites, evidência rejeitada, consumo | 056 | uso desconhecido debita o teto |
| 5 | 057 | campo dedicado da prova | 056, 058, 059 | mesmo hash de extract; ganho demonstrado |
| 6 | 061 | rota remota completa | 056, 060 | preço zero real, sem caminhos locais |

A dependência 056–061 é só da declaração do dialeto no alvo: a função de
projeção pode ser feita antes. Um novo piloto exige, além disso, ensaio avulso
autorizado com prova certificada pelo contrato de papel, nova versão de
protocolo e novo plano. Nenhum modelo remoto está aprovado: o testado é um
preview com expiração anunciada em 2026-12-08.

## Estado atual

- M13.2 concluída e validada localmente, limitada a quatro lacunas estruturais:
  (1) a
  fronteira de dublês do M6 recusa execução não-dry-run sem Prime ou
  autorização booleana explícita para um dublê marcado, inclusive quando ele
  é injetado no adaptador dual; (2) a execução routed
  revalida os bytes hash-bound de `task.json`, `view.json` e `prompt.txt`
  antes de qualquer roteamento ou admissão; (3) a publicação durável só tolera
  `fsync` de diretório comprovadamente não suportado e propaga erro real de
  I/O; e (4) a apresentação cega remove ou rejeita comandos LaTeX
  potencialmente identitários de forma integral. Não adiciona configuração,
  execução local ou escopo fora dessas quatro fronteiras. A regressão completa
  aprovou 474 testes, com 1 skip e sem falhas; os checks permanecem offline.
- Redesenho do ciclo de contexto de IA em `chore/ai-context-lifecycle`:
  início lê o checkpoint `AI_CONTEXT.md` e pode executar somente a inspeção
  read-only `ai_context.py --check`; trabalho normal não publica artefatos;
  checkpoint explícito executa histórico uma vez e contexto uma vez. O check
  mantém stale como exit 1 detectável por máquina, com fingerprint/delta
  determinísticos, sem escrever arquivos ou locks. O preview Git vivo foi
  removido para que um commit sem mutação de fontes não deixe o contexto stale.
  Validação focada inicial: 28 testes handoff/M11, `py_compile` e diff check.
- M13.1 concluído e validado no checkpoint local `ac49084`:
  adaptadores routed de júri e meta-review usam o runtime existente sem criar
  papéis RLM. Avaliadores têm `role_id: null`, identidade explícita de ator e
  `routing_role_id` como autoridade de política; o payload científico continua
  pertencendo ao modelo e o protocolo ao LOOP (ADR-035). Receipts de
  avaliador usam o contrato fechado 1.2.0; 1.0/1.1 e suas identidades legadas
  permanecem byte-compatíveis. Replay durável não reinfere. Validação offline:
  14 testes dedicados, 135 adjacentes, check M13 com 25 testes e regressão
  completa com 465 testes, sem falhas, erros ou skips.
- Atualizado em 2026-09-05.
- M13 concluído na aceitação offline: 25 testes de sistema, 82 testes adjacentes
  de M9/M10/handoff e 445 testes na regressão completa passaram sem skips em
  Python 3.14.4. A CLI conservou uma execução sintética e a auditoria independente
  confirmou a mesma entrega sem modificar seus arquivos. Provedores live e júri
  routed operacional permanecem separados desta aceitação.
- M0 — compatibilidade, segurança e documentação-base: concluído.
- M0.5 — alinhamento da arquitetura canônica: concluído.
- M2 — máquina de estados, event log e recuperação: concluído após correção contratual final.
- M0.6 — completude de caminhos e ordem transacional: concluído nesta etapa.
- M1 — scaffold e contratos canônicos: concluído.
- M1.1 — correção dos contratos condicionais: concluído; 46 testes cobrem
  exemplos positivos e negativos dos 12 schemas e invariantes de M00.
- Não houve instalação de dependências, início do Prime Agent, subagente,
  `/autonomous`, `/refine` ou chamada de modelo.
- Versão instalada auditada: `prime-agent 0.7.1`.
- M3 correção final de identidade concluída: vincula `source.zip` aos eventos,
  à recuperação e ao champion; M4 concluído, sujeito a endurecimento
  contratual pontual.
- M4 concluído: contratos de prompt content-addressed, overlays versionados e
  compilação local cobrem os 21 papéis sem iniciar agentes nem alterar o catálogo.
- M5 corrigido cirurgicamente: memória operacional append-only, grafo de impacto, views
  fechadas e planejador determinístico foram validados sem chamada a agentes ou
  modelos.
- M9 concluído; M10.1 concluído localmente como endurecimento de cobertura de
  M10. A rodada valida os nove efeitos da tabela fechada, todas as fases de
  recuperação, concorrência real, Pareto completo e o gate de finalização
  vinculado a PDF, manifesto, hashes e relatório final. M11--M13 permanecem
  fora de escopo.
- M11 concluído localmente nesta sessão: ponte CLI JSON-in/JSON-out para as
  nove APIs existentes, nove templates planos descobríveis, guardrails
  aditivos, `check.sh`, launcher dry-run por padrão e runbook. O launcher live
  exige autorização/configuração fail-closed, preflight M3 e `prime-agent` no
  `PATH`; como o binário não foi encontrado e o orçamento atual é zero, nenhum
  processo Prime foi iniciado. M12--M13 permanecem fora de escopo.
- M12 concluído e publicado no checkpoint de referência `e5eb78f`. M12.5 está
  concluído como camada aditiva de routing/backend entre tarefas canônicas e o
  ledger, sem alterar M6, estados, ações, papéis ou iniciar M13. O fixture HTTP
  loopback real passou na matriz GitHub Actions Python 3.11–3.13.
- M12.5.1 Phase A concluída localmente sobre o checkpoint inicial `ba316b5`:
  execução dual por departamento converge no contrato M6, contexto autorizado
  é materializado e hash-bound, saída científica precede o receipt, privacidade
  é vinculada ao run e o ledger impõe teto inteiro de USD 10. A promoção limpa
  mantém o modelo restrito ao payload científico e o LOOP como único emissor do
  envelope de protocolo/identidade antes da validação canônica; o W41 foi
  aceito por M6 e o S40 consolidado no caminho local comprovado. A configuração
  final permanece desabilitada, sem targets, rotas, modelos ou credenciais;
  configuração humana e qualquer smoke live continuam fora desta fase.
- Ferramentas auxiliares de handoff para IA concluídas: um gerador local de
  contexto compacto e um registrador local de histórico de sessões. Elas não
  alteram a máquina de estados, candidatos, gates ou a autoridade dos scripts
  científicos M0--M13.
- Reparo de integração Git/GitHub e separação de audiências documentais
  concluído: a árvore validada foi preservada, o merge artificial entre
  históricos independentes saiu de `main`, a branch ficou como descendente
  linear de `origin/main` e o protocolo de IA saiu do `README.md` público.

## Contratos já decididos

- O catálogo de 21 papéis, os caminhos canônicos, os estados, as ações e as
  dimensões de avaliação já são definidos em `docs/architecture.md`; M1 não
  inventará nem renomeará esses contratos.
- A hierarquia RLM autorizada no futuro é profundidade 2: M00 na profundidade
  0, S10–S50 na 1 e W11–W53 na 2. A sessão raiz deverá usar
  `/rlm-max-depth 2`, sem `--global`, somente após autorização específica.
- `rlm(...)` devolve apenas handle de admissão. Propostas detalhadas chegam por
  arquivo canônico e resumo ou referência por `agent_message` compatível.
- Agentes propõem; somente o merge escreve no challenger; nenhum agente escreve
  diretamente no champion.
- O pipeline canônico é: propostas estruturadas → consolidação departamental →
  síntese do gerente → merge em workspace isolado → challenger imutável → gates
  determinísticos → júri cego → diagnóstico → decisão canônica → finalizador
  transacional → promoção, arquivo Pareto ou rejeição. A decisão só opera sobre
  candidato construído e avaliado.
- O finalizador apenas revalida hashes e aplica atomicamente ação autorizada;
  não reconstrói nem modifica o conteúdo avaliado. `SHIFT` explora uma
  alternativa motivada por plateau, oscilação ou diagnóstico e não é mera
  repetição de `RUN`.
- Dependências futuras só podem ser locais, declaradas pelo projeto, necessárias
  ao marco corrente e registradas neste plano. Instalações globais são proibidas.
- O bootstrap de ambiente para a ingestão M3 cobre somente Debian/Ubuntu:
  instala ferramentas locais de sistema quando ausentes e cria `.venv` no
  repositório. O Prime Agent permanece uma dependência opcional externa e não
  é instalado por esse mecanismo.

## Marcos canônicos

| Marco | Entrega | Estado | Critério de aceitação |
|---|---|---|---|
| M0 | compatibilidade, segurança e documentação-base | concluído | versão, superfícies e incompatibilidades registradas sem runtime |
| M0.5 | alinhamento da arquitetura | concluído | catálogo, estados, ações, dimensões, scripts e árvore canônica verificados |
| M0.6 | completude de paths e ordem transacional | concluído | caminhos adicionais, ordem merge → gates → júri → decisão → finalizador e SHIFT verificados |
| M1 | scaffold e contratos canônicos | concluído | árvore materializada, 21 papéis, 8 dimensões e 12 schemas validados localmente |
| M2 | máquina de estados, event log e recuperação | concluído após correção contratual final | API e replay aplicam integralmente `event.schema.json`; 30 testes M2 e 76 testes locais aprovados |
| M3 | ingestão PDF e baseline editável | concluído | original publicado e registrado em `INGESTED` antes das derivações; PDF, presença/hash/tamanho de ZIP e modo de fonte são imutáveis até `v0000`, com contenção de caminhos e falha fechada |
| M4 | papéis, prompts imutáveis e compilador | concluído | os 21 papéis canônicos compilam deterministicamente a partir de núcleos verificados, contexto fechado, overlay registrado e schema de saída |
| M5 | blackboard, grafo de claims e ativação esparsa | concluído (corrigido) | localizadores estruturados, lock, limites e regras de ativação corrigidos; M6 permanece não iniciado |
| M6 | integração RLM hierárquica | concluído | adapters Prime/Fake, receipts validados, árvore esparsa e retomada local aprovados sem modelo |
| M7 | síntese, merge, gates e arquivos de versões | concluído após correção final restrita | publica um único challenger integralmente read-only, verifica o `GateReport` canônico persistido antes de `GATES_PASSED` e executa os 13 gates locais de modo fail-closed; júri, decisão e M8 continuam fora do escopo |
| M8 | avaliador externo cego em júri | concluído | avaliação cega externa por júri e meta-revisão com separação de test doubles e publicação transacional write-once |
| M9 | detecção de progresso e refoco | concluído | diagnóstico determinístico em 7 classificações canônicas, transição EVALUATED -> DIAGNOSED e refoco reversível com overlays imutáveis sob CAS |
| M10 | política de compensação e finalizador | concluído localmente | política pura emite uma `Decision` fechada; finalizador revalida hashes e aplica a disposição atômica sem modificar o challenger avaliado |
| M10.1 | endurecimento de cobertura e gate final de M10 | concluído localmente | pacote final hash-bound, rederivação de decisão, recuperação por fase, concorrência e Pareto verificados sem iniciar M11 |
| M11 | comandos e configuração do Prime Agent | concluído localmente | ponte CLI, templates planos, guardrails aditivos, runbook e launcher fail-closed; `settings.json` omitido sem schema instalado confirmado |
| M12 | orçamento, observabilidade e execução prolongada | concluído localmente | ledger hash-bound, reservas atômicas, reconciliação conservadora, perfis opt-in, status/logs/alertas e retomada fail-closed; sem modelo, rede ou execução real |
| M12.5 | routing de inferência e integração de backends | concluído localmente e na CI | registry/router determinísticos, política hash-bound, autorização multi-target compatível, receipts write-once e backend loopback validado na matriz Python 3.11–3.13, sem bypass de M6 nem target pago implícito |
| M12.5.1 | ligação end-to-end de execução dual — Phase A | concluído localmente | seleção Prime/Routed por departamento, ator de controle routed persistente, contexto mínimo hash-bound, privacidade fail-closed, teto monetário inteiro, saída científica durável e retomada sem reinferência; defaults disabled e nenhum smoke live |
| M13 | testes de sistema e entrega | concluído | 25 testes offline cobrem A–T: ingestão até promoção/Pareto/rejeição, original imutável, cadeia auditável, veto, cegueira, replay, recuperação e auditoria independente; regressão de 445 testes sem skips |
| M13.1 | identidade de avaliador para júri/meta routed | concluído localmente | identidade de avaliador separada dos 21 papéis RLM, autoridade explícita de routing, receipt 1.2.0 fechado e replay durável sem reinferência; 14 testes dedicados, 135 adjacentes, check M13 de 25 testes e regressão completa de 465 testes aprovados offline |
| M13.2 | hardening estrutural | concluído localmente | fecha somente a fronteira de dublês M6, a revalidação pré-inferência de workspace hash-bound, a política de erro de `fsync` e a anonimização adversarial do júri; 474 testes locais aprovados, 1 skip |
| M14 | Central de Controle local | concluído localmente | control plane HTTP versionado estritamente em loopback, leitores canônicos sem efeitos colaterais, SSE recuperável, UI estática offline, rascunhos tipados de configuração, controles canônicos idempotentes e ledger de auditoria separado; 497 testes locais aprovados, nenhuma inferência ou Prime Agent é iniciada |

### Plano M14 — Central de Controle local

**Objetivo.** Materializar uma superfície de observação e controle estritamente
local sobre os contratos já publicados, sem criar um segundo estado científico,
um executor de shell ou um caminho que contorne M2, M6, M7, M8, M10, M12,
M12.5 ou M13.2.

**Sequência.** Primeiro definir schemas próprios da Central, o contrato HTTP
`/api/v1` e projeções read-only de status, execuções, timeline, orçamento,
configuração e erros. Em seguida acrescentar cursor de eventos/SSE com backfill
e polling de contingência, servir HTML/CSS/JavaScript local sem CDN e criar as
telas de visão geral, execuções, topologia, gates/júri/decisão, orçamento,
configuração e auditoria. Só então expor os seis controles existentes
(`preflight`, `checkpoint`, `pause`, `resume`, `stop`, `finalize`) como POSTs
idempotentes e os rascunhos tipados de configuração.

**Limites e hipóteses.** O servidor aceita somente `127.0.0.1`, Host/Origin
loopback e CSRF local; nunca possui endpoint para `bootstrap`, `run_cycle`,
inferência, terminal ou arquivo arbitrário. As leituras de orçamento não podem
emitir alertas ou criar diretórios. Configurações são apresentadas como valores
tipados, nunca como YAML editável, e só podem ser aplicadas para execuções
futuras. Como snapshots legados não vinculam um hash global para cada arquivo
de configuração, a aplicação falha fechada enquanto qualquer run não terminal
existir; isso é deliberadamente mais restritivo que tentar inferir uma
vinculação ausente. O ledger separado em `state/control-center/` terá hash
encadeado, escrita staging+fsync+rename+fsync-dir e não altera o journal
científico.

**Hardening de concorrência.** A aplicação de um rascunho e a reserva de uma
chave de idempotência são seções críticas entre processos, não apenas entre
threads HTTP. A Central mantém locks locais dedicados durante cada operação
inteira: a primeira aplicação de um hash-base vence e toda concorrente falha
como versão stale; requisições simultâneas com a mesma chave observam a mesma
resposta persistida e não voltam a chamar a operação canônica.

**Aceitação prevista.** Testes offline devem cobrir estado vazio, replay após
reinício, paginação, SSE/cursor/backfill/deduplicação, CSRF/Host/Origin,
traversal/symlink, redaction, orçamento read-only incluindo `UNCERTAIN`,
conflitos de hash, idempotência, bloqueio por run ativa, dublês e a delegação
dos controles exclusivamente às APIs públicas. Validação final: suítes
focadas, regressão integral proporcional, `bin/check.sh`, `py_compile` e
`git diff --check`, sem iniciar Prime Agent, modelo, provedor ou pipeline.

### Ajuste M14 — Inicialização local canônica

**Objetivo.** Remover a ambiguidade da abertura direta de
`control_center_static/index.html` sem criar uma segunda Central incompleta.
O único caminho oficial será `bin/start-control-center.sh`: ele resolve e
valida a raiz do projeto, aceita apenas uma porta local explícita e executa o
módulo canônico `article_loop.control_center` em `127.0.0.1`. A página continua
a usar caminhos absolutos de assets e `/api/v1`, pois estes pertencem à mesma
origem HTTP local, não a `file://`.

**Limites e aceitação.** O launcher não instala dependências nem inicia Prime
Agent, modelo, provedor, rede externa ou pipeline científico. Argumentos fora
da allowlist e portas ausentes, não numéricas ou fora da faixa segura falham
antes de iniciar Python. Testes offline iniciarão `LocalControlHTTPServer` em
porta efêmera e verificarão HTML, CSS e JavaScript servidos, ausência de URLs
externas, rejeição de bind não-loopback e que o launcher contém somente a
invocação do servidor canônico, sem comandos de modelo ou Prime Agent.

### Aceitação M13

Compor APIs reais M2–M12.5.1 em fixtures temporárias; dublês somente nas
fronteiras Prime, inferência e júri. Acrescentar auditoria local da entrega,
veto matemático, cegueira/inversão, adulteração, replay e recuperação concorrente.
Nenhuma dependência nova, relaxamento de schema ou configuração live.
O adaptador operacional routed M8 permanece posterior; a independência por
modelo foi testada no router e o júri offline nas interfaces M8 existentes.

Aceitação executada por `python3 scripts/m13_system_check.py`; matriz e limites
em `docs/m13-system-acceptance.md`. `--verify-root` recompõe a evidência local
de uma disposição concluída. O pacote promovido contém a fonte revisada e
preserva `baseline.pdf` como proveniência; não substitui o pacote terminal
`FINALIZE` de M10.1. Nenhuma dependência foi instalada, nenhum modelo foi
chamado e nenhum push foi realizado. A matriz CI 3.11–3.13 fica configurada
para a futura publicação; somente a gramática 3.11 foi verificada adicionalmente
no host, pois esse interpretador não tem `jsonschema` instalado.

## Sequência canônica dos Prompts 01–13

1. M1 materializa o scaffold e os contratos canônicos já documentados.
2. M2 implementa a máquina de estados, o event log e a recuperação.
3. M3 processa a entrada canônica e produz baseline editável com preservação do
   PDF original.
4. M4 introduz papéis, prompts imutáveis e compilador, sem mudar seu catálogo.
5. M5 implementa blackboard, grafo de claims e ativação esparsa.
6. M6 integra a hierarquia RLM somente em execução autorizada.
7. M7 constrói síntese, merge, gates e arquivos de versões.
8. M8 integra o avaliador externo cego como júri.
9. M9 integra detecção de progresso e refoco.
10. M10 integra compensação e finalização transacional.
11. M11 configura comandos e recursos locais do Prime Agent.
12. M12 acrescenta orçamento, observabilidade e execução prolongada autorizada.
13. M13 executa testes sistêmicos e prepara a entrega.

M12.5 e M12.5.1 são hardenings aditivos surgidos depois de M12 e antes de M13;
eles não renumeram nem substituem nenhum dos Prompts canônicos 01--13. A Phase
A de M12.5.1 entrega código e validação offline; configuração humana e smoke
live exigem uma fase posterior e autorização específica.

## Critérios de aceitação do produto

- Há exatamente 21 papéis lógicos com os IDs canônicos e a execução nunca
  ultrapassa profundidade RLM 2.
- O gerente geral executa sempre; o primeiro ciclo auditável envolve os cinco
  departamentos; ciclos posteriores obedecem ao grafo de impacto.
- Os 16 estados e as 9 ações canônicas são persistidos e as transições são
  recuperáveis por event log.
- `correctness_math` é gate duro e não pode ser compensado por clareza, estilo
  ou outra dimensão.
- O PDF em `input/inbox/artigo.pdf` é preservado por SHA-256; `source.zip`, se
  existente e aprovado em inspeção segura, é a fonte preferencial.
- Apenas merge escreve challenger e nenhuma rotina de agente escreve champion.
- Merge constrói challenger imutável antes de gates e julgamento cego; decisão e
  finalização só ocorrem após essa avaliação e deixam evidência suficiente para
  reconstituir champion, challengers, rejeitados e fronteira Pareto.
- O projeto não altera instalação/configuração global do Prime Agent e não faz
  chamadas pagas sem autorização específica.

## Riscos e bloqueadores

| Risco ou bloqueador | Mitigação/decisão |
|---|---|
| versão instalada `0.7.1` diverge de exemplos em `main` | adaptador usa somente contratos registrados em `docs/compatibility.md` |
| contrato de `agent_message.mode` é conflitante | não usar `mode`; persistir resultado canônico em arquivo |
| PDF e `source.zip` reais não foram fornecidos | M3 usa fixture local nos testes; uma execução real exige entrada do usuário |
| runtime Prime Agent pode gerar custo | M6 e M11 requerem autorização específica de provedor e orçamento |
| ativação excessiva multiplica custo/ruído | grafo de impacto e FREEZE impedem chamadas não justificadas |

## Registro de progresso

- 2026-09-03 — A validação pré-publicação da M12.5.1 revelou uma
  divergência de contrato: a Phase A e a CI executam literalmente
  `bin/check.sh`, portanto o arquivo precisa ser executável, mas o teste de
  scaffold M1 ainda exigia bit executável ausente para `check.sh`. A correção
  planejada é atualizar somente essa asserção legada, preservando
  `start-prime.sh` não executável e `preflight.sh` executável, e repetir a
  regressão integral antes de qualquer commit ou push.

- 2026-09-03 — M12.5.1 Phase A concluída localmente. A prova end-to-end usa
  S10 routed com W11 local, W12 remoto simulado e W13 local, publica outputs
  científicos duráveis, chama receipts M6 e reutiliza a consolidação
  `DepartmentPacket`; S20 permanece no caminho Prime simulado. Cobertura
  dedicada validou privacidade `deny_remote`/`scoped_remote`/`full_remote`,
  marcador de não exfiltração, contenção/symlink/overflow, preço inteiro, teto
  exato de 10.000.000 microunits e rejeição de +1, concorrência, autorização,
  independência por modelo, backend HTTPS mockado sem proxy/redirect e todos os
  cortes de recuperação sem chamada adicional. As suítes dedicadas executaram
  63 testes com sucesso e 1 skip histórico; a regressão integral final executou
  410 testes com sucesso em 268,029 s e 1 skip histórico do fixture loopback.
  `py_compile`, `bash -n`, `git diff --check` e o check JSON passaram. A
  configuração final reporta `implementation_ready=true`,
  `configuration_ready=false`, `live_ready=false`, sem targets/rotas e com
  `deny_remote`; nenhum Prime Agent, modelo, rede real, API paga, credencial,
  artigo real, instalação, M13, commit ou push foi executado.

- 2026-09-03 — M12.5.1 Phase A iniciada sobre HEAD limpo
  `ba316b50a707d490348192d528046b6eec567250`. A decisão é preservar
  `PrimeRLMAdapter.spawn(prompt, name)` e adicionar seleção por departamento:
  departamentos Prime mantêm a hierarquia M6, enquanto departamentos routed
  usam um ator de controle local persistente e trabalhadores via
  `InferenceRuntime`, sempre publicando o mesmo `agent-proposal.json` e usando
  `Orchestrator.receipt()`. O contexto virá apenas de locators autorizados e
  texto M3, com contenção/symlink checks, hash e limite fail-closed. A política
  de privacidade por run inicia em `deny_remote`; o teto monetário será
  10.000.000 microunits USD, com reserva antes da chamada e reconciliação
  conservadora. Incertezas explícitas: a instalação observada hoje informa
  somente `prime-agent 0.9.1`, portanto seleção de modelo por filho é
  `unknown_on_current_version`; não há configuração real de target, preço,
  rota, modelo ou credencial. Não haverá Prime Agent, modelo, rede, API paga,
  artigo real, instalação, M13, commit ou push nesta fase.

- 2026-09-03 — Correção CI M12.5 confirmada no GitHub Actions pelo run
  `33807419247` do commit `49fad01`: os três jobs passaram, cada um com 399
  testes (`3.11`: 213.130s; `3.12`: 248.472s; `3.13`: 233.922s). O fixture
  loopback real cobriu o caso de conexão fechada e encerrou o critério J sem
  ativar modelo, target pago, Prime Agent ou M13.

- 2026-09-03 — Correção local da CI M12.5 concluída. O backend passou a
  normalizar `RemoteDisconnected`, `ConnectionResetError` e `BrokenPipeError`
  diretos como `BACKEND_FAILURE` pós-envio; o runtime continua marcando a
  reserva `UNCERTAIN`. O teste socketless reproduz exatamente a exceção dos
  runners, e o check M11 agora testa deterministicamente Prime presente e
  ausente sem depender do host. A suíte completa executou 396 testes com
  sucesso e 1 skip local do fixture loopback; as suítes M12.5/M12/M11/
  contratos executaram 117 testes com sucesso e 1 skip. A revalidação foi
  posteriormente concluída no run `33807419247` da matriz Python 3.11–3.13.

- 2026-09-03 — Correção CI M12.5 iniciada após os runs GitHub Actions
  `33802406129`, `33802521340` e `33802584988` falharem igualmente em Python
  3.11, 3.12 e 3.13. A causa observada é
  `http.client.RemoteDisconnected` escapar do backend local no caso de conexão
  fechada sem resposta. A menor correção deve normalizar essa falha pós-envio
  como `BACKEND_FAILURE`, adicionar reprodução socketless e preservar
  `UNCERTAIN`, sem ampliar rede, targets, custo, M13 ou contrato M6.
  A validação local também encontrou `prime-agent 0.9.1` no PATH; o teste M11
  será isolado do estado do host e verificará presença/ausência simuladas sem
  iniciar sessão ou adotar APIs novas.

- 2026-09-03 — A implementação M12.5 foi commitada como `dbf411c`
  (`feat(m12.5): add deterministic inference routing`) e publicada por
  fast-forward em `origin/main` (`e5eb78f..dbf411c`). O status técnico não foi
  inflado: o critério J continua pendente por bloqueio de socket loopback, M13
  não foi iniciado e inferência/targets pagos continuam desabilitados.

- 2026-09-03 — M12.5 implementado e validado localmente, exceto pelo smoke
  HTTP real do fixture loopback: o sandbox recusou a abertura do socket e a
  tentativa de elevação foi negada, portanto o critério J permanece
  explicitamente não provado. A suíte completa executou 395 testes com sucesso
  e 1 skip; as suítes dedicadas M12.5/M12/M11/contratos executaram 116 testes
  com sucesso e 1 skip. `py_compile`, `bash -n`, `bin/check.sh` e
  `git diff --check` passaram; `shellcheck` não está instalado. Foram
  preservados defaults fechados, M6 e autorização legacy. Não houve Prime
  Agent, modelo, rede externa, segredo, instalação, M13, commit ou push.

- 2026-09-03 — M12.5 iniciado sobre o checkpoint M12 `e5eb78f`. O escopo é a
  menor camada project-local e content-addressed que transforma `AgentTask` em
  pedido de inferência, escolhe target deterministicamente e obriga a ordem
  route → reserve → admit → backend → receipt → reconcile. A autorização M12
  ganhará modo routed sem invalidar ledgers legacy. A auditoria estática não
  encontrou o executável/pacote Prime anteriormente registrado, portanto a
  seleção de modelo per-child fica `unsupported_verified` e
  `PrimeRLMAdapter.spawn()` permanece inalterado. Targets pagos ficarão
  bloqueados porque os tetos monetários atuais não têm enforcement no ledger.
  Não haverá Prime Agent, modelo, rede externa, segredo, instalação, M13,
  commit ou push nesta sessão.

- 2026-09-03 — M11 planejado para esta sessão sobre árvore limpa e checkpoint
  M10 ancestral. O escopo é estritamente expor as APIs locais existentes por
  uma ponte JSON-in/JSON-out, nove templates Markdown planos, `check.sh`, um
  `start-prime.sh` fail-closed, guardrails aditivos e runbook. A configuração
  `.prime/agent/settings.json` será omitida porque o executável Prime Agent não
  está disponível nesta sessão e `docs/compatibility.md` não confirma o
  formato/chaves instalados. Não haverá sessão Prime, modelo, rede, segredo,
  instalação, commit ou publicação. O `README.md` será apenas sincronizado
  com o status e a referência dos comandos M11.

- 2026-09-03 — M11 concluído localmente sem iniciar Prime Agent, modelo, rede,
  credencial, instalação, commit ou publicação. A ponte
  `scripts/article_loop_command.py` valida envelopes e IDs, rejeita campos de
  test double, e delega bootstrap/preflight/run/status/checkpoint/pause/resume/
  stop/finalize às APIs existentes; `run` permanece dry-run por padrão. Os
  nove templates planos foram descobertos e validados por frontmatter; o
  launcher verifica STOP, profundidade 2, configuração/orçamento e
  autorização antes de encaminhar somente `--skill` e `--prompt-template`.
  `bin/check.sh` e o launcher dry-run passaram; o caminho live parou no
  orçamento fail-closed antes do binário ausente. Passaram `python3 -m
  unittest -q control.test_m11_commands` (15 testes), `python3 -m unittest -q
  control.test_ai_handoff control.test_m11_commands` (23 testes),
  `python3 -m unittest discover -s control -q` (346 testes em 249.459s),
  `python3 -m py_compile scripts/article_loop_command.py
  control/test_m11_commands.py`, `bash -n` nos dois scripts e `git diff
  --check`. `shellcheck` não está disponível nesta máquina. O formato de
  `.prime/agent/settings.json` continua deliberadamente não inventado; smoke
  test live permanece pendente até uma instalação compatível e autorização
  separada.

- 2026-09-03 — M12 iniciado sobre a base M11 validada. O escopo é somente
  orçamento durável, observabilidade e operação prolongada limitada, com
  `BudgetLedger` append-only/content-addressed, reservas atômicas,
  reconciliação conservadora, perfis opt-in e status/logs/alertas redigidos.
  Os defaults de modelo, API paga, rede e execução live permanecem
  desabilitados; não haverá M13, Prime Agent ou modelo nesta sessão.

- 2026-09-03 — M12 concluído localmente. `BudgetLedger` e
  `StructuredLogger` passaram a cobrir reserva sob lock, reconciliação
  idempotente, `UNCERTAIN`, limites hierárquicos, binding de configuração,
  deadlines/duração retomáveis, status por limite, alertas idempotentes e
  redaction/rotação com fsync. Foram adicionados os schemas M12, testes
  adversariais e o handoff `12_para_13.md`. A suíte dedicada M12/M11/contratos
  aprovou 87 testes; a regressão integral aprovou 366 testes em 246.975s, com
  apenas o warning esperado do fixture negativo de ZIP. A configuração live e
  os perfis continuam desabilitados; não houve commit, publicação ou M13.

- 2026-09-03 — M10.1 concluído localmente. Foram adicionados os schemas de
  relatório de gate final e relatório final; `FINALIZE` agora exige as
  atestações imutáveis W22/W51/W53, GateReport vigente, manifesto completo,
  PDF em `artifacts/rendered/` e relatório final, todos vinculados por SHA-256.
  O finalizador rederiva a disposição fechada e, se a queda ocorre depois do
  recibo, revalida o recibo antes de registrar somente o evento/checkpoint
  pendente. A cobertura inclui Pareto real, rejeição, refoco, julgamento extra,
  pausa, promoção, finalização, nove fronteiras de crash/retry, CAS adversarial
  e duas finalizações concorrentes. `python3 -m unittest discover -s control
  -q` aprovou 331 testes em 245.441s; o único aviso foi `Duplicate name:
  'a.tex'` da fixture negativa. Não houve artigo, modelo, Prime Agent, rede,
  instalação, commit ou GitHub; M11--M13 continuam fora de escopo.

- 2026-09-02 — M10.1 iniciado sobre árvore limpa e checkpoint M9 ancestral.
  A regressão integral pré-alteração foi executada localmente, sem artigo,
  modelo, Prime Agent, rede, instalação ou GitHub. O escopo é estritamente
  complementar a M10: validar os nove efeitos, cada fase transacional e a
  recuperação idempotente, concorrência por processo, CAS adversarial, Pareto
  em fluxo real, limites de julgamento/técnicos/orçamento e o pacote completo
  de evidência para `FINALIZE`. M11--M13 continuam explicitamente excluídos.

- 2026-09-02 — M10 concluído localmente: `policy.py` revalida os artefatos
  M7--M9 e deriva uma `Decision` content-addressed com tabela fechada em
  `config/decision-policy.yaml`; `finalization.py` aplica a ação sob lock,
  journal persistido, `fsync`, rename atômico e CAS do pointer de champion.
  Promoção cria um novo envelope de champion para os mesmos bytes avaliados;
  Pareto e rejected preservam referências imutáveis. Foram adicionadas as CLIs
  JSON-in/JSON-out 04 e 05, testes de tabela, idempotência, mutação e crashes
  antes/depois do pointer. A regressão completa aprovou 316 testes em 214.956s.
  Não houve modelo, rede, execução do artigo, instalação, commit ou GitHub;
  M11--M13 não foram iniciados.

- 2026-09-02 — Revisão pré-publicação de M10 identificou três lacunas de
  integração a corrigir antes do commit: a disposição Pareto deve comparar a
  fronteira já publicada e tornar essa relação verificável pelo finalizador;
  o limite técnico configurado precisa produzir checkpoint/contador durável;
  e `article_loop.finalize()` deve delegar ao finalizador M10, não ao atalho
  histórico do `Orchestrator`. A atualização também sincronizará README,
  arquitetura, skill e snapshot de contexto. Nenhum runtime Prime, artigo ou
  modelo será iniciado.

- 2026-09-02 — M10 iniciado após contexto obrigatório atual, árvore Git limpa,
  validação local do checkpoint M9 `fd23224` como ancestral de `HEAD` e suíte
  integral M0--M9 aprovada (307 testes). O escopo autorizado é estritamente a
  política de decisão determinística, publicação de `Decision`, journal de
  finalização e disposições transacionais para champion, Pareto e rejected.
  Não haverá execução do artigo, modelo, rede, instalação, commit ou acesso ao
  GitHub; M11--M13 não seriam iniciados sem nova autorização.

- 2026-09-02 — Concluído reparo estritamente infraestrutural da integração
  Git/GitHub e das superfícies Markdown. Foram diagnosticados dois diretórios
  `.git` aninhados, um merge `ours` entre históricos sem ancestral comum e um
  `AI_CONTEXT.md` que incorporava caminho absoluto/HEAD do checkout. A mudança
  preservou um backup local, manteve a árvore funcional, tornou `main`
  publicável por fast-forward e separou o `README.md` humano dos gatilhos
  auto-descobertos em `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, instruções do
  GitHub Copilot e integração Prime. Nenhum marco M10+ será iniciado.

- 2026-09-01 — Reconciliação da camada de handoff com a publicação no GitHub
  concluída. Os sete arquivos comunitários foram preservados; o README mantém a
  apresentação nova, mas recupera o gatilho obrigatório e declara M10 como
  pendente. O gerador agora limita o README extenso, normaliza previews e exclui
  seus quatro artefatos gerados do diff, permanecendo idempotente mesmo quando
  `AI_CONTEXT.md` é rastreado. O CI instala TeX/Poppler e executa a descoberta
  integral. Passaram 59 testes direcionados/contratuais e 306 testes completos,
  além de `py_compile`, duas gerações idênticas e `git diff --check`.

- 2026-09-01 — Iniciada a reconciliação da camada de handoff para IA com o
  commit posterior de publicação no GitHub. O snapshot content-addressed da
  sessão original comprovou que os três utilitários, os gatilhos, os testes e a
  documentação normativa permaneceram byte a byte; a mudança posterior
  acrescentou sete arquivos comunitários e substituiu somente `README.md`.
  Serão preservadas as adições do GitHub, restaurado o aviso obrigatório de
  entrada para IAs e corrigidas descrições/CI que antecipam M10 como concluído.

- 2026-09-01 — Camada auxiliar de contexto/handoff concluída. O gerador
  content-addressed inventaria fontes e estado/runtime canônico (este último
  somente por metadata/hash), extrai arquitetura/APIs/schemas/testes, incorpora
  o histórico e publica `AI_CONTEXT.md` idempotentemente. O registrador
  reconstrói 35 commits e 26 ADRs, recebe resumo estruturado de encerramento,
  mantém ledger/snapshot e renderiza `docs/AI_HISTORY.md`. Gatilhos foram
  adicionados a `AGENTS.md`, `CLAUDE.md` e `APPEND_SYSTEM.md`. Passaram 4 testes
  novos e os 52 testes contratuais existentes, além de `py_compile` e
  `git diff --check`. A regressão integral iniciou 303 testes, mas terminou com
  12 falhas e 181 erros ambientais porque `pdflatex` não está instalado;
  nenhuma dependência global foi instalada e esse limite foi registrado sem
  atribuí-lo às ferramentas novas.

- 2026-09-01 — Iniciada a camada auxiliar de contexto/handoff para IA. A
  hipótese é que inventário content-addressed, introspecção estrutural,
  histórico Git/ADR e deltas desde a última sessão fornecem contexto suficiente
  sem concatenar aproximadamente 0,9 MB de fontes e testes. A incerteza
  inevitável é semântica: nenhuma ferramenta determinística consegue substituir
  uma descrição humana de decisões; por isso o encerramento de sessão exigirá
  resumo estruturado da IA e manterá um fallback automático apenas factual.
  Não haverá rede, chamada de modelo, alteração do Prime Agent global nem
  execução do pipeline científico.

- 2026-08-14 — Correção final restrita de M7 concluída: publicação atômica
  integralmente read-only, verificação canônica do `GateReport`, contratos de
  evidência matemática e os 13 gates locais foram cobertos por ataques e pela
  suíte completa de 192 testes. Champion, Pareto e rejected foram conferidos
  por hash e permaneceram inalterados; M8 não foi iniciado.

- 2026-08-14 — Correção final restrita de M7 iniciada: o mesmo verificador
  operacional do `GateReport` será aplicado após a execução e imediatamente
  antes da transição; a publicação não fará `chmod` após o `rename`; evidência
  matemática será um contrato canônico ligado a run/ciclo/base/candidato,
  claim e receipt; e os gates reconstruirão estado, proveniência,
  dependências, assets, referências e entrypoint LaTeX. Hipóteses: contratos
  locais fechados podem representar aprovação matemática auditável sem chamar
  modelos; ausência ou ambiguidade de evidência reprova. Incerteza: ferramentas
  LaTeX locais podem faltar, caso em que o gate falha fechadamente. M8,
  champion, Pareto e rejected não serão alterados.

- 2026-08-14 — Correção final de M7 em curso: a hipótese de trabalho é que o
  contrato publicado por M6 (recibo absoluto em
  `state/orchestration/<run>/receipts/<sha256>/artifact.json`, inclusive bytes
  com quebra final) é a única origem aceitável para pacotes e propostas. A
  incerteza remanescente é a disponibilidade dos executáveis locais de
  compilação/renderização; sua ausência deverá reprovar o gate, nunca ser
  mascarada por adapter. O escopo não inclui M8, promoção, Pareto persistido ou
  disposição de versões.

- 2026-08-14 — Correção cirúrgica de M7 iniciada sobre `6f9e8b2`, após
  precheck limpo, leitura dos handoffs M6/M7 e suíte local. O escopo corrige
  somente integridade da árvore, receipts/síntese, publicação write-once,
  gates locais e a ponte mínima de estado; nenhum trabalho de M8 é autorizado.
- 2026-08-14 — Complemento corretivo de M7: a síntese agora exige os bytes
  canônicos das propostas aceitas e os compromete (hash, dependências,
  validações e ordem) no recibo congelado. A inspeção/cópia de árvore aceita
  diretórios reais e alvos aninhados, mas recusa raiz ou componente symlink,
  hardlink, FIFO, tipos especiais e colisões normalizadas. Gates recusam
  evidência por link, timeout/duração inválida e saída excessiva. Foram
  adicionadas regressões locais para essas fronteiras; M8 não foi iniciado.
- 2026-08-14 — Fechamento da correção M7: dependências precisam pertencer ao
  conjunto aceito, o recibo de síntese é relido por contenção antes de um retry
  e fault injection cobre as fronteiras antes/depois do rename. A verificação
  local segmentada executou 183 testes M0–M7 sem skips novos; M8 permanece
  fora de escopo.

- 2026-08-14 — M7 iniciado após precheck limpo do checkpoint M6 `f5ec8ae`,
  seu ancestralidade em `HEAD` e suíte local aprovada. O escopo é estritamente
  síntese dos cinco pacotes, merge isolado, challenger write-once e gates
  locais; não inclui júri, diagnóstico, decisão ou disposição de versões.
- 2026-08-14 — M7 concluído: `M7Pipeline` congela cinco pacotes canônicos,
  constrói challenger isolado por operações estruturadas e publica somente em
  `versions/challengers/`; `run_gates` revalida a árvore e mantém matemática
  inconclusiva sem evidência. Champion, Pareto e rejected não são escritores
  M7.

- 2026-08-12 — M0: diretório validado, Git inicializado, versão e superfícies
  públicas do Prime Agent auditadas sem credenciais ou runtime.
- 2026-08-12 — M0.5 iniciado: documentação integralmente relida e comparada à
  sequência canônica dos Prompts 01–13.
- 2026-08-12 — M0.5 concluído: arquitetura, marcos, decisões e política de
  dependências alinhados; verificações textuais de cardinalidade registradas.
- 2026-08-12 — M0.6 concluído: paths canônicos completados, ordem merge → gates
  → júri → decisão → finalizador fixada e `SHIFT` diferenciado de `RUN`; nenhum
  artefato de implementação foi criado.
- 2026-08-12 — M1 iniciado: adotados YAML declarativo para configuração, JSON
  Schema Draft 2020-12 para contratos de dados e testes locais sem rede ou
  chamadas de modelo.
- 2026-08-12 — M1 concluído: scaffold canônico materializado; configurações,
  papéis, rubrica e schemas validados; 12 testes locais passaram sem rede,
  instalação, Prime Agent ou chamadas de modelo.
- 2026-08-13 — M2 corretivo iniciado: a implementação parcial será auditada
  contra recuperação, atomicidade, locks, integridade e contenção; nenhum
  marco posterior será iniciado.
- 2026-08-13 — M1.1 iniciado: revisão contratual anterior ao estado durável,
  sem implementar transições, ingestão, orquestração, merge ou júri.
- 2026-08-13 — M1.1 concluído: M00 fixado em `RUN`; contratos condicionais de
  tarefas, candidatos, departamentos, diagnóstico, júri, decisão, run, evento e
  snapshot validados com 46 testes no `.venv/bin/python`.
- 2026-08-13 — M2 iniciado: será implementado exclusivamente o núcleo local de
  estado durável, sem chamadas de modelo, agentes, rede ou dependências novas.
- 2026-08-13 — M2 concluído: log JSONL append-only encadeado, snapshots
  derivados, checkpoint, lock por execução, STOP, recuperação conservadora e
  idempotência foram validados por 13 testes dedicados e 59 testes locais no
  total; M3 não foi iniciado.
- 2026-08-13 — M2 correção final iniciada: auditoria encontrou replay
  semântico incompleto e append direto não recuperável; a correção permanece
  limitada ao M2, sem iniciar M3.
- 2026-08-13 — M2 correção final concluída: replay reaplica as regras de
  transição, ciclo, pausa e terminalidade; o JSONL usa commit por temporário,
  `fsync`, rename, sincronização de diretório quando suportada e verificação.
  Os 46 testes contratuais, 18 testes M2 e 64 testes locais passaram; M3 não
  foi iniciado.
- 2026-08-13 — M2 correção contratual final iniciada: a auditoria demonstrou
  que a API aceitava campos estruturais inválidos e que replay aceitava versão
  de schema forjada. A correção validará integralmente o evento antes do
  commit e durante replay, sem dependência nova e sem iniciar M3.
- 2026-08-13 — M2 correção contratual final concluída: `record()` rejeita
  parâmetros inválidos antes do lock/commit, e replay aplica todos os campos
  fechados e limites de `event.schema.json` mesmo para cadeias recalculadas.
  Os 46 testes contratuais, 30 testes M2 e 76 testes locais passaram; M3 não
  foi iniciado.
- 2026-08-13 — M3 concluído: preflight offline valida entrada e ZIP seguro,
  preserva o original por SHA-256, extrai baseline rastreável e publica v0000
  só após `SOURCE_READY`. Cinco testes M3 usam fixture local e a suíte completa
  passou com 81 testes; sem rede, modelo, OCR automático, dependência nova ou
  Prime Agent.
- 2026-08-13 — M3 correção final iniciada: auditoria independente demonstrou
  TOCTOU de PDF/ZIP, publicação parcialmente irrecuperável, idempotência sem
  verificação de integridade, ausência de transições M2 e métricas SOURCE_READY
  tautológicas. A correção fica estritamente no M3, com staging congelado,
  recuperação conservadora, event log canônico e testes adversariais locais;
  M4 continua bloqueado.
- 2026-08-13 — M3 correção final concluída: PDF e ZIP são congelados e
  revalidados antes de qualquer ferramenta; publicação por estágio/rename é
  recuperável e o log registra NEW → INGESTED → SOURCE_READY com chaves
  determinísticas. Idempotência agora revalida árvores, manifests, hashes e
  ausência de symlinks. SOURCE_READY mede cobertura, inventários e amostra
  visual; LaTeX reconstruído é escapado e compilado isoladamente. M4 não foi
  iniciado.
- 2026-08-13 — M3 correção cirúrgica anterior concluída: o manifesto de `v0000`
  satisfaz o schema de candidato; o original é publicado e o evento `INGESTED`
  é persistido antes de extração, renderização e gate. Todos os oito diretórios
  gerenciados rejeitam symlinks, LaTeX só é aceito após inspeção estática
  conservadora, e cada árvore de staging sofre `fsync` integral antes do
  rename. Passaram 46 testes contratuais, 30 testes M2, 14 testes M3 e 90 na
  suíte completa; M4 não foi iniciado.
- 2026-08-13 — M3 correção final de identidade iniciada: a identidade imutável
  passará a incluir PDF, presença/ausência e hash/tamanho de `source.zip`, e o
  modo de fonte. Eventos, retomada, retorno idempotente e champion serão
  confrontados contra essa mesma identidade; ZIP com qualquer `.tex` truncado
  cairá em `PDF_ONLY_RECONSTRUCTION`. A contagem final será registrada após a
  suíte completa; M4 não será iniciado.
- 2026-08-13 — M3 correção final de identidade concluída: `INGESTED` e
  `SOURCE_READY` registram a identidade integral; toda retomada, idempotência e
  champion a confere. Inclusão, remoção ou troca de `source.zip` falha fechada,
  e qualquer membro `.tex` inválido impede `SOURCE_ZIP`. Passaram 46 testes de
  contratos, 30 de M2 e 22 de M3: 98 na suíte completa; M4 não foi iniciado.
- 2026-08-13 — M3 correção de proveniência de fallback concluída: quando LaTeX
  inválido força `PDF_ONLY_RECONSTRUCTION`, o `ingestion-manifest.json` ainda
  preserva SHA-256 e tamanho do `source.zip` recebido, sem publicar
  `latex-source`. A suíte completa manteve 98 testes aprovados; M4 não foi
  iniciado.
- 2026-08-13 — Portabilidade M3: será incluído um bootstrap explícito para
  Debian/Ubuntu que verifica Python 3.11+, Poppler e LaTeX, instala somente os
  pacotes de sistema ausentes mediante `sudo`, e cria o ambiente virtual local
  com as versões de `requirements-dev.txt`. Prime Agent continua fora do
  escopo, por ser opcional e uma instalação global.
- 2026-08-13 — M4 concluído: os 21 prompts compilam deterministicamente de
  núcleos Markdown verificados por SHA-256; contexto é fechado pelo
  `AgentTask`, overlay YAML é versionado e registrado, e `AgentProposal` e
  `DepartmentPacket` são validados pelos schemas existentes. Seis testes M4 e
  a suíte completa de 104 testes passaram localmente, sem modelos, Prime
  Agent, rede ou dependências novas.
- 2026-08-13 — Correção contratual M4 concluída: catálogo, caminho e papel
  são vinculados rigidamente; overlays têm escopo contido, grafo acíclico e
  listas válidas; `prompt_version` identifica o conteúdo composto; e schemas
  validam formatos. Onze testes M4 e a suíte completa de 109 testes passaram,
  sem modelos, Prime Agent, rede ou dependências novas.
- 2026-08-13 — Correção contratual M4 adicional concluída: a API pública de
  identidade aceita apenas schemas de saída canônicos e rejeita escapes,
  aliases e symlinks nas raízes e arquivos de prompts e schemas. Treze testes
  M4 e a suíte completa de 111 testes passaram localmente.
- 2026-08-13 — M5 concluído: blackboard JSONL append-only com claims
  content-addressed, grafo de impacto e planejador puro de RUN/CHECK/SHIFT/
  FREEZE foram implementados. Cobertura obrigatória para prova (W22),
  finalização (W51/W53), dependências envelhecidas e checkpoint de orçamento
  são locais e determinísticos. Oito testes M5 e 119 testes na suíte completa
  passaram, sem rede, modelos, Prime Agent ou dependências novas.
- 2026-08-14 — Segunda correção cirúrgica de M5 concluída: `manager_view`
  aceita exclusivamente os cinco `DepartmentPacket` canônicos, em ordem,
  validados integralmente pelo schema com `FormatChecker`; W22 só é coberto
  quando o impacto matemático o exigir; e o ciclo 0 mantém gerentes e focais
  em `RUN`, preservando verificadores críticos em `CHECK`. Os 15 testes M5 e
  os 126 testes da suíte completa passaram localmente, sem dependências novas,
  chamadas a modelos, Prime Agent, rede ou início de M6.
- 2026-08-14 — Terceira correção cirúrgica de M5 concluída: o ciclo 0 une
  impactos e cobertura obrigatória aos focais mínimos, preservando W22/W51/W53
  e demais trabalhadores atingidos; verificadores críticos têm precedência
  sobre o fallback `RUN`; checkpoints declaram obrigatórios ausentes; e M00
  recusa DepartmentPackets de execução, ciclo, base ou `packet_id`
  incompatíveis. Os 17 testes M5 e os 128 testes da suíte completa passaram
  localmente, sem dependências novas, chamadas a modelos, Prime Agent, rede ou
  início de M6.
- 2026-08-14 — M6 iniciado: a integração será limitada a adaptadores locais e
  simulação determinística. O adaptador real somente encapsula as superfícies
  documentadas (`rlm`, `agent_message` e profundidade por sessão); nenhum
  runtime, modelo ou agente real será iniciado nesta etapa.
- 2026-08-14 — M6 concluído: a prova offline cobriu admissão idempotente,
  receipts fora de ordem/duplicados, falha, silêncio, cancelamento, isolamento
  raiz/neto e consolidação de `DepartmentPacket`; a suíte completa aprovou 136
  testes.
- 2026-08-14 — Correção cirúrgica de M6 iniciada: a integração será vinculada
  exclusivamente ao `ingest-<sha256>` canônico em `SOURCE_READY`. O plano M5
  content-addressed, journal append-only por execução, workspaces sem symlink,
  contexto RLM por ator e receipts com matriz de parentesco serão a única fonte
  de continuidade. Não haverá chamadas ao Prime Agent, modelos ou M7.
- 2026-08-14 — Correção cirúrgica de M6 concluída localmente: bootstrap
  revalida o baseline M3 e usa o hash do champion; o journal M6 encadeado
  projeta snapshots por ciclo; a árvore M00→Sxx→Wxx é contextual e reentrante;
  planos, tarefas, views, prompts e receipts são validados e duráveis. A
  cobertura adversarial permanece offline; M7 não foi iniciado.
- 2026-08-14 — Segunda correção cirúrgica de M6 iniciada: corrigir contratos
  Prime, ciclo/PLAN particionado, pausa/stop canônicos, receipts imutáveis,
  dependência S20, contexto real e admissão concorrente; M7 permanece fora de
  escopo e não haverá runtime, rede ou chamadas de modelo.
- 2026-08-14 — Segunda correção cirúrgica de M6 concluída: handles Prime são
  estritamente `rlm_child_id`/`name`/`session_dir`/`model`; PLAN, activation e
  projeções são imutáveis e particionados por ciclo; intent de spawn é
  journalizado antes da admissão. Receipts congelam bytes content-addressed e
  pacotes departamentais são write-once/reenviáveis. Pausa/retomada têm IDs de
  passagem, stop cancela antes de remover, e S30/S40 técnicos ficam bloqueados
  sem revisão S20 válida. Passaram 24 testes M6 locais e 152 testes na suíte
  completa; M7 não foi iniciado.
- 2026-08-14 — Terceira correção cirúrgica de M6 concluída: o checkpoint
  pausado do M5 é aceito somente no formato fechado realmente emitido pelo
  planejador, sem admissão de filhos; `receipt()` faz uma única leitura dos
  bytes, valida e congela exatamente essa leitura antes de journalizar, e toda
  consolidação usa exclusivamente a cópia imutável verificada. Transições de
  pausa, retomada, parada e ciclo confirmam primeiro o DurableStore canônico e
  reconciliam retries sem eventos duplicados. Passaram 31 testes M6 e 159 na
  suíte completa com `jsonschema` real, além de `py_compile`; M7 não foi
  iniciado.
- 2026-08-14 — Quarta e última correção cirúrgica de M6 iniciada: validar o
  checkpoint pausado por recálculo exato das constraints M5 e tornar retries
  de receipts e `DepartmentPacket` independentes do workspace mutável, sempre
  a partir da cópia congelada autoritativa. Não haverá Prime, modelos, rede ou
  trabalho de M7.
- 2026-08-14 — Quarta e última correção cirúrgica de M6 concluída: o
  checkpoint pausado recalcula e compara exatamente as sete constraints e o
  `reason` do M5; retries de receipt e `DepartmentPacket` validam e restauram
  somente bytes congelados autoritativos. Passaram 34 testes M6, 162 na suíte
  completa com `jsonschema` real e `py_compile` em `src` e `control`; M7 não
  foi iniciado.
- 2026-08-14 — Quinta correção cirúrgica de M6 iniciada: fechar antes de toda
  persistência ou admissão a validação do `ActivationPlan` contra o subconjunto
  exato emitível pelo planejador M5, incluindo ordem, entradas, custos, saídas,
  modos, cobertura obrigatória e checkpoints pausados. Runtime, receipts,
  retries, reconciliação e `DurableStore` permanecem fora de escopo; M7 não
  será iniciado.
- 2026-08-14 — Quinta correção cirúrgica de M6 concluída: `_plan()` agora
  aceita apenas a forma canônica publicamente emitível pelo M5, antes de
  `PLAN`, DurableStore, workspace ou spawn: 21 papéis ordenados, entradas
  compartilhadas e determinísticas, custos/saídas/modos emitidos e os únicos
  grupos obrigatórios válidos. Planos pausados são recalculados sem permitir
  ausência obrigatória inventada. Passaram 36 testes M6 e 164 na suíte
  completa com `jsonschema` real, além de `py_compile`; M7 não foi iniciado.
- 2026-08-14 — Sexta correção cirúrgica de M6 concluída: a validação do
  checkpoint pausado não infere finalização apenas porque W53 está ativo; o
  artefato M5 permanece o vínculo de proveniência. W22 continua exigindo o
  grupo de prova, e os únicos grupos declarados continuam vazio, prova,
  finalização ou união. A matriz pública M5 aprovou 966 planos (ciclos 0/1/3,
  todos os papéis, combinações críticas, ambos estados de finalização e todos
  os limites restritivos). Passaram 43 testes M6 e 171 na suíte completa com
  `jsonschema` real, além de `py_compile`; M7 não foi iniciado.
- 2026-08-28 — Milestone 08 (M8) concluído e endurecido com sucesso:
  avaliação cega externa por júri e meta-revisão implementadas com estrita
  separação operacional (adapters de teste `FakeJurorAdapter` e `FakeMetaReviewerAdapter`
  declarados `is_test_double=True`, e `evaluate_candidate()` impondo
  `allow_test_doubles=False` por padrão, falhando fechado com `EvaluationError`
  caso dublês de teste sejam injetados sem autorização explícita; CLI
  `scripts/01_external_evaluator.py` repassa autorização somente via `--test-mode`),
  vinculação semântica estrita dos vereditos à apresentação enviada (anti-replay,
  ordem bijetiva, matching de `comparison_id`, `order_seed`, `rubric_version` e
  `content_hashes`), verificação canônica de `GateReport` (`verify_gate_report`) e
  vinculação estrita com o evento ativo `GATES_PASSED` (exigindo `candidate_hash`
  idêntico sem fallback), publicação transacional write-once em staging com fsync
  individual de arquivos e diretórios antes e após `_harden_read_only`, rename atômico,
  fsync pós-rename do diretório pai, limpeza segura de staging read-only (`_cleanup_staging`),
  recuperação auditável preservando todos os 9 hashes de evidência, e manifesto de
  avaliação (`manifest.json`) com inventário de hashes. Novos schemas Draft 2020-12
  formalizados (`meta-verdict.schema.json`, `evaluation-report.schema.json`,
  `evaluation-manifest.schema.json`). Aprovados testes em `control/test_m8_evaluation.py`,
  `control/test_contracts.py` e na suíte de regressão (M0–M8) com 100% de sucesso.

- 2026-08-28 — Milestone 09 (M9) concluído com sucesso:
  detecção determinística de estagnação e refoco implementados através de módulos puros
  `article_loop.diagnosis` e `article_loop.refocus`, e CLIs finas `scripts/02_stagnation_detector.py`
  e `scripts/03_refocus_generator.py` (JSON-in / JSON-out).
  Reconstituição de séries históricas exclusivamente com ciclos fechados e artefatos válidos
  (GateReport, EvaluationReport, manifestos, claims e issues), com isolamento estrito anti-lookahead
  e verificação de integridade de hashes.
  Classificação determinística sob 7 estados canônicos (`EVOLVING`, `LOCAL_PLATEAU`, `GLOBAL_PLATEAU`,
  `OSCILLATING`, `REGRESSING`, `INCONCLUSIVE`, `TECHNICAL_FAILURE`) com precedência fechada,
  precedência intransponível do hard gate matemático (`correctness_math_pass == False`), janela móvel
  configurável (default 3 ciclos; janelas incompletas nunca inventam plateau) e normalização de papéis
  em `FREEZE` via denominador do activation map.
  Publicação transacional write-once de `Diagnosis` content-addressed (`diag-<sha256>`) em
  `state/diagnosis/<run_id>/c<cycle:04d>/` com permissões `0444`/`0555` e sincronização `fsync`.
  Transição de estado durável exclusivamente de `EVALUATED -> DIAGNOSED` registrada no `DurableStore`.
  Refoco autorizado exclusivamente para `LOCAL_PLATEAU`, `GLOBAL_PLATEAU` e `OSCILLATING`, gerando
  overlays filhos imutáveis e acíclicos em `prompts/overlays/<role_id>/<new_version>.yaml` e `RefocusPlan`
  em `state/refocus/<run_id>/c<cycle:04d>/`. No plateau global, são gerados exatamente dois ramos
  distintos (`exploitation` e `exploration`) com orçamentos e critérios de falsificação.
  Gravação atômica em `prompts/registry.json` com lock exclusivo de arquivo (`prompts/.registry.lock`),
  CAS, fsync e validação de grafo `PromptRegistry`. Proibição absoluta de edição de prompts imutáveis,
  overlays de `M00` ou ampliação de privilégios.
  Novos schemas Draft 2020-12 formalizados (`diagnosis-manifest.schema.json`, `refocus-plan.schema.json`).
  Aprovados 50 testes em `control/test_m9_diagnosis.py`, 51 testes M8, 52 testes
  de contrato e 299 testes na suíte integral de regressão (M0–M9), executada
  em 566.531s. O verificador M9 recompõe a classificação a partir do histórico
  comprometido e rejeita diagnósticos semanticamente forjados mesmo quando
  artefato, manifesto e evento são re-hashados. M10 permanece não iniciado.

## Orçamento de geração por chamada — ADR-063

- Auditar a cadeia de limites de configuração, transporte, M12 e M13. Preservar perfis, tentativas e recibos anteriores.
- Vincular os novos planos ao contrato Markdown e aos tetos explícitos da run, do papel e do alvo. Reservar a entrada estimada e a saída efetiva, com preflight cumulativo para todos os ciclos.
- Verificar o transporte e o término antes de publicar evidência científica. Validar offline a configuração, os recibos e as rejeições. Preservar o NO-GO do ADR-062 para ChatGPT Luna.

## Seleção OmniRoute Luna na porta 20128

- Compilar uma seleção fechada para os dois IDs Luna, mantendo a autoridade e a
  privacidade dos papéis do ADR-055 e a leitura dos planos v2.
- Conferir o catálogo autenticado por GET explícito no loopback autorizado.
  Manter o despacho fechado enquanto o teto upstream e a política do destino
  não puderem ser demonstrados.
- Projetar as 66 chamadas e congelar orçamentos explícitos de tempo e tokens
  para a nova seleção. Validar offline e publicar o checkpoint.

## Perfil experimental OmniRoute Luna — ADR-065

- Acrescentar seleção explícita v4 para a dupla Luna exata na porta 20128. Fixar o Markdown experimental e distinguir orientação, recebimento HTTP, validação local e ausência de teto upstream.
- Manter isolamento, autorização por papel, STOP e despacho único. Exigir política efetiva assinada no canal de despacho para limite financeiro verificável na assinatura, destino fixo e sem substituição, fallback ou retry.
- Conservar a projeção v3 para três ciclos da Condição C. Verificar identidade, uso e custo nos recibos M12/M13, inclusive saída acima do limite e uso desconhecido. Bloquear a tentativa científica enquanto faltar evidência operacional.
- Aplicar teto global de USD 10 à revisão financeira v4. Exigir teto efetivo por chamada coberto pela reserva M12 e conferir a soma do plano antes do congelamento.

### Perfil exploratório Luna — ADR-066

- Acrescentar a seleção `version: 5` (`luna_exploratory_unattested`) sem alterar o perfil v4. Reusar o transporte, os tetos, o isolamento, STOP e a agenda de 66 chamadas.
- Substituir a política e os recibos assinados por identidade somente reportada, custo `null` e a declaração financeira do operador no plano. Separar `identity_attestation` e `cost_attestation` nos recibos.
- Bloquear o preflight sem a declaração. Não apresentar a reserva M12 nem os USD 10 como limite imposto pelo provedor.

### Transporte canônico de OmniRoute Luna v4

- Fazer o construtor HTTP existente serializar os mesmos quatro campos para
  produtores, jurados e meta-revisão. Preservar a fiscalização de política
  assinada, identidade do modelo, uso reportado e orçamento M12/M13.
- Carregar a credencial no ambiente do runner autorizado a partir do caminho
  absoluto do checkout operacional. Verificar o fluxo e a herança com fixture
  fictícia, inclusive a partir de outro checkout.
- Registrar o protocolo e os quatro diagnósticos manuais em
  `docs/contracts/omniroute-luna-transport.md` e validar offline a igualdade
  dos corpos HTTP e as rejeições do perfil v4.

### Triagem de propostas — ADR-067

- Rejeitar por proposta, com motivo, alvos que não sejam caminho existente e
  compatível com a operação no champion; preservar recibo e hash; excluir da
  ordem de aplicação; propagar a dependentes.
- `build` repete a triagem; integridade real continua terminal; montagem atômica.
- Validar com `control/test_adr067_proposal_screening.py` (fixture W41
  sanitizada), regressão completa e `bin/check.sh`. Prompts e papéis não mudam.

### Alinhamento científico e contratos de produção — ADR-068

- Propagar objetivo, responsabilidade, estado e contrato de `target` ao prompt
  roteado por função pura (`scientific_brief.py`); ativar W31–W33/W21/W22 desde
  o ciclo 0 em tentativa AMKL real; `annotate` sem destruição.
- Validar com `control/test_adr068_scientific_alignment.py`, regressão completa
  e `bin/check.sh`. Nova tentativa, preflight e hash para autorização humana.

### Conformidade estrutural e falhas individuais — ADR-069

- Derivar o contrato de saída do schema do validador; conter `schema_invalid`
  por papel (receipt reconciliado, bytes preservados, sem retry); liquidar
  papéis `FAILED` na consolidação e na revisão AMKL; explicitar que a
  certificação decorre da produção formal.
- Validar com `control/test_adr069_failure_containment.py`, regressão completa
  e `bin/check.sh`. Nova tentativa, preflight e hash para autorização humana.

### Admissibilidade formal e validação da entrada — ADR-070

- Entrada normalizada (`paper.tex`) validada pelos mecanismos efetivos dos gates;
  restrições relacionais de `lean_proofs` derivadas de `LINKED_FIELDS`;
  vinculação da certificação à árvore revisada comunicada ao brief; ensaio
  operacional integral offline com problema fictício; nova tentativa e hash
  somente após regressão (com Lean) e verificador.

## ADR-071 — Orçamento de entrada
Compactação sem perda do bloco de schema duplicado no prompt de geração
gerenciada; teste em `control/test_adr071_input_budget.py`. `max_input_tokens` 49.152 autorizado; reservas recalculadas; plano passa a vincular
`implementation_sha256` (código executado).

## ADR-072 — Disponibilidade do gateway
Preflight autenticado do catálogo `/v1/models` e verificação antes de cada
reserva (`gateway_unavailable`, sem reserva, sem despacho, sem retry).

- Permitir que o operador congele `--skip-luna-catalog` em uma nova
  tentativa Luna de início direto. Nesse plano, preparar e admitir a
  chamada pelos controles locais e enviar o POST ao modelo fixado pelo
  papel sem consultar o catálogo.
- Verificar offline o POST único, a reconciliação e a recusa dessa opção
  em perfis históricos. Manter o catálogo obrigatório por padrão.

## ADR-073 — Papéis editoriais respondem somente `no_op`

Causa: bloqueio determinístico do M6 (proposta técnica sem revisão do S20) em
S20/S30 na tentativa 9efcad9c. Correção mínima: projeção do schema do modelo
para `no_op` nos papéis W11, W21, W22, W33, W41 e W51 sob política matemática
congelada, e brief correspondente. W31/W32 e `lean_proofs` inalterados. Nova
tentativa exige novo hash e autorização humana; nenhuma inferência foi feita.

## ADR-074 — Separação entre produção formal e edição de arquivos

Causa: W32 propôs operação de arquivo técnica e bloqueou S30 (M6) na
tentativa 28c72eb5. Correção mínima: `_NO_OP_ONLY_ROLES` cobre todos os
trabalhadores, incluindo W31/W32/W33, mantendo `lean_proofs`; brief
correspondente. Nova tentativa exige novo hash e autorização humana.

## ADR-075 — Dependências e contrato de revisão estruturais

Causas: `dependencies=["S20"]` (d3a6e3fe) e W21 sem decisão de escopo em três
tentativas. Campos relacionais passam ao protocolo; revisores respondem em
`scope_reviews`. M6, síntese, certificação e concordância inalterados. Nova
tentativa exige novo hash e autorização humana.

## ADR-076 — Leitura segura dos journals M2 e M6

- Recuperar do PR 55 a validação de arquivo regular, de caminhos sem symlinks
  e de registros corrompidos. Preservar os hashes, o formato JSONL e as
  validações de replay atuais. Recuperar a leitura em fluxo no M12 e nos
  logs estruturados. Validar com unidades locais de M2, M6 e M12.

## ADR-077 — Prazo e orçamento efetivos no runner configurado

- Vincular o prazo do plano de geração ao orçamento efetivo e conferir os
  limites declarados antes de verificar o backend.
- Aceitar uma redução explícita de prazo onde já há orçamento de geração.
  Conferir a soma de timeouts para essa redução. Preservar os tetos padrão
  e a autorização explícita dos perfis Luna.
- Aplicar a menor janela entre prazo humano e prazo efetivo da tentativa.
  Manter admissão material, recuperação e auditoria de entrega sob seus
  contratos atuais.

## ADR-078 — Adaptação local das respostas às etapas

- Decodificar o conteúdo textual retornado pelo backend uma única vez. Aceitar
  um objeto JSON direto ou em um único bloco JSON, e validar o contrato da tarefa.
- No smoke M6 de S10, projetar o conteúdo departamental e compor o pacote a
  partir da tarefa validada, com listas de filhos vazias. Preservar a leitura
  do pacote canônico nas chamadas que já o solicitam.
- Antes da entrega ao workspace ou ao avaliador, vincular documento, schema e
  receipt. Testar propostas comuns e AMKL, pacote de S10, júri e meta-revisão
  com respostas simuladas, incluindo rejeições que não publicam artefatos.

## ADR-079 — Início direto e remoção dos tetos financeiros

- Aplicar a admissão direta a novas tentativas, independentemente do
  provedor, sem teto por chamada ou teto financeiro global. Na rota
  OmniRoute Luna, remover também a exigência de política e recibo assinados.
- Usar o comando explícito de início como consentimento operacional para o
  plano congelado da tentativa. O runner vincula o plano, a configuração e a
  janela técnica ao registro de auditoria, inclusive em execuções locais.
- Registrar custo desconhecido separadamente do uso confirmado. Verificar
  offline a configuração, a admissão, a reconciliação e a auditoria.

## ADR-080 — Esforço formal e submissão do alvo antes da revisão

- Orientar W31–W33 a trabalhar até uma prova completa ou um subobjetivo
  identificado, deixando em `scope` uma síntese verificável do bloqueio
  e da próxima tentativa. Aproveitar o histórico formal já registrado.
- Nas novas tentativas AMKL avulsas com política matemática e sem teto
  financeiro, conferir após S30 se cada alvo registrado recebeu uma prova
  candidata do papel responsável, antes de despachar S20 e os demais
  departamentos. Preservar as propostas, os recibos e o motivo de parada.
- Cobrir entregas completas, parciais e com enunciados equivalentes em
  testes offline. A certificação e os estudos registrados seguem suas
  regras próprias.

## ADR-081 — Contexto da revisão de escopo

- Limitar a vista de W21 e W22 aos campos de escopo dos extratos, mantendo
  a identidade calculada sobre o extrato completo. Validar offline a
  passagem de uma prova longa de S30 para S20 e a verificação Lean posterior.

## ADR-082 — Revisão das entregas de W31–W33

- Admitir no M6 a entrega formal somente após a checagem Lean da obrigação
  do papel. Devolver entregas incompletas ao mesmo papel em novas chamadas
  limitadas e autorizadas pelo plano.
- Validar a identidade dos rascunhos reconciliados e o vínculo com a entrega
  final na auditoria M13. Exercitar o caminho offline antes de um novo P2520.
- No modo cooperativo com três revisões congeladas, retirar a proposta
  inicial inelegível da seleção e produzir três propostas independentes
  para o mesmo alvo. Verificar cada uma e publicar a primeira que passar
  integralmente, após completar o lote. Preservar os quatro recibos e
  auditar a seleção no M13.

## ADR-083 — Composição de provas em S30

- Dividir o P2520 em enumeração, maximização e prova do alvo completo.
- Executar W32 e W33 primeiro. Passar os resultados certificados pelo Lean
  ao W31 e exigir que a prova final use as duas dependências.
- Reproduzir o caminho offline com Lean real e executar uma tentativa nova.

## ADR-084 — Apoio local para a enumeração do W32

- Separar limites, construção da lista finita e aplicação ao P2520.
- Congelar o lema de limites verificado e a construção finita para W32.
  Validar o termo composto com Lean, reproduzir o ciclo e executar uma
  tentativa real nova.

## ADR-085 — Apoio local para máximo e empates no W33

- Separar máximo atingido e filtro de empates. Verificar os dois termos e
  a composição do W33 no Lean.
- Congelar o apoio por papel, reproduzir a entrega a W31 offline e iniciar
  uma nova tentativa real do P2520.

## ADR-086 — Apoio local para a composição do W31

- Provar que a enumeração contém um testemunho admissível e usar a lista
  não vazia para compor a classificação, o máximo e todos os empates.
- Vincular os passos ao plano e usar os nomes e IDs certificados na execução.
  Validar o enunciado integral no Lean, reproduzir o ciclo offline e executar
  uma nova tentativa real até a conclusão ou o primeiro bloqueio registrado.

## ADR-087 — Solução explícita e prova na avaliação cega de P2520

- Certificar os doze triplos, o máximo e a igualdade no Lean. Fixar a
  revisão do manuscrito no plano e publicá-la pelo merge canônico.
- Projetar para o júri a prova e a certificação em dados vinculados ao
  candidato neutro. Conferir o fluxo offline antes da tentativa real.

## ADR-088 — Revisão inicial antes da produção formal

Experimento encerrado para novas tentativas. A ordem vigente está no ADR-090.

- Disponibilizar uma opção congelada por tentativa para iniciar pela leitura
  de S10, S40 e S50. Em seguida, executar W32, W33 e W31 em S30, com as
  verificações entre as entregas, e passar os resultados a S20.
- Usar a opção para manuscritos com resultado demonstrado. Dar aos papéis
  formais apenas os apontamentos de escopo das leituras anteriores e as
  obrigações registradas para o manuscrito, sem os apoios de P2520.
- Conferir separadamente a admissão de uma nova fonte editada: os contratos
  de integridade e vinculação integral de fonte continuam em vigor.

## ADR-089 — Apêndice reproduzível a partir de provas certificadas

- Congelar a opção de apêndice somente na tentativa editorial de um ciclo.
  Fixar a fonte de entrada e a âncora literal do enunciado formal.
- Reproduzir no merge o apêndice a partir do fecho Lean auditado de W31,
  incluindo as duas dependências admitidas. Conferir novamente os bytes e
  o inventário nos gates de proveniência e matemática. Enviar a projeção
  cega ao júri Luna.
- Exercitar a comparação de fonte antes do despacho e registrar a
  disposição efetiva do ciclo, qualquer que seja.
- Na revisão S20, comparar o teorema de base com a fonte e cada auxílio
  com sua obrigação de expansão registrada, preservando rejeição e
  abstenção fundamentadas.

## ADR-090 — Agenda M5 e despacho canônico M6

- Retirar a opção experimental `editorial_first` de novas tentativas e
  preservar as tentativas que a registraram como evidência.
- No runner AMKL, alimentar M5 com o impacto do blackboard. Incluir alvos
  formais e dependências de revisão por meio do planejador. M6 confere o
  mapa congelado e admite apenas os papéis ativos da hierarquia.
- Despachar S30, S20, S10, S40 e S50 conforme a ativação de cada ciclo.
  Manter W32 e W33 antes de W31 em cooperação e concluir a consolidação
  de S30 após o tratamento de S20. Um departamento congelado fornece
  somente o recibo de ausência de mudanças. O apêndice certificado usa
  esse mesmo fluxo.

## ADR-091 — Destino das provas e entrada do ciclo seguinte

- Manter o caminho cooperativo dentro de S30 e fazer a orientação geral
  partir dos alvos registrados. Usar instruções do P2520 somente quando
  a tentativa inclui o apoio congelado do papel.
- Preservar o recibo do termo rejeitado pelo Lean. Impedir que uma
  entrega cooperativa sem os três alvos admitidos chegue à construção
  do challenger. Registrar a disposição dos extratos na publicação AMKL.
- Explicitar o retorno do Champion ao planejamento em ciclos autorizados
  pelo plano. Auditar `CONTINUE_UNCHANGED` e `REFOCUS_AND_CONTINUE` no M13
  antes de o runner prosseguir. Registrar a limitação do perfil de
  apêndice certificado.
- Verificar offline os contratos de transporte, a rejeição formal, o
  bloqueio de escopo e o reaproveitamento do Champion. Parar no checkpoint
  de revisão antes de qualquer nova execução real.

## ADR-092 — Mensagens Luna e nova entrega formal

- Usar `system` seguido de `user` no início direto Luna. Vincular as duas
  mensagens à identidade da requisição e contabilizar ambas antes da
  admissão. Manter o formato dos perfis históricos e dos demais backends.
- Encaminhar ao mesmo worker a obrigação ainda aberta e orientação sobre
  a gramática Lean. Manter os rascunhos rejeitados exclusivamente na
  evidência de execução. Cada nova entrega usa a revisão prevista no plano,
  os limites técnicos e uma reserva própria. STOP e incerteza interrompem
  o despacho.
- Verificar a serialização e a separação de conteúdo em produtores e
  avaliadores, inclusive quando a entrada contém cabeçalhos que imitam
  instruções. Verificar a revisão com uma primeira entrega rejeitada.
- Distinguir o aviso tipado de argumentos redundantes de `simp` de uma
  rejeição formal. Conferir no Lean real que o termo continua sujeito à
  mesma gramática e às verificações de tipo, completude e axiomas.
- Nas tarefas de apêndice, orientar cada produtor sobre a própria entrega.
  Distinguir a submissão do termo candidato da certificação posterior e
  exigir dependências na revisão somente quando a tarefa as vincula.
- Repetir no suplemento de cada produtor de apêndice o alvo exato e o
  claim de origem, a partir do plano congelado. Nas revisões, pedir uma
  proposta científica completa com todos os campos exigidos pelo schema.

## ADR-093 — Verificador Lean do corpus histórico

- Distribuir a implementação Lean do PR 81 com os bytes exatos para
  aceitar o fingerprint já registrado no corpus.
- Selecionar a implementação e suas regras pela identidade completa do
  ambiente. Preservar os recibos e a certificação do corpus existentes.
- Revalidar offline o corpus congelado, o ensaio ADR-070 e o champion
  restaurado com o mesmo hash de entrega.

## ADR-094 — Diagnósticos Lean estruturados e orientação de revisão em S30

- Preservar `Verify.lean` e `VerifyPR81.lean` sem alteração de bytes,
  mantendo o fingerprint do ambiente Lean e a compatibilidade com o
  corpus histórico.
- Extrair da saída `--json` do Lean diagnósticos estruturados, limitados
  e sanitizados (`category` e `detail`), sem ecoar texto livre ou termos
  brutos de propostas não confiáveis.
- Adicionar `diagnostics` como campo opcional em
  `config/schemas/formal-receipt.schema.json`, permitido apenas em
  recibos com `outcome: "rejected"`, preservando a validade de todos os
  recibos históricos e propagando os diagnósticos inclusive na
  recuperação determinística de `FormalExecution`.
- Diferenciar no retorno de revisão de S30 (`_formal_feedback` e
  `_refine_producer`) rejeição Lean tipada, ausência de `lean_proofs`,
  dependências incompletas e prova certificada para enunciado diferente
  do alvo atribuído, acumulando apenas o resumo estruturado das rodadas
  rejeitadas sem repetir o termo bruto anterior.
- Explicitar em `verifier_rules` (sem dicas específicas de problema) e
  nos contextos de W31–W33 as restrições da allowlist fechada (`rw`
  apenas no alvo com `←`, rejeição de `rw ... at ...`, `calc`, `simpa`,
  `induction`, `cases` e `match`, limites de heartbeats/recursão e
  tratamento de avisos).
- Validar offline nos testes unitários e na integração Lean real (sem
  iniciar modelos ou rede) a classificação de diagnósticos, a
  persistência e recuperação em recibos, a higiene contra eco de termo
  bruto e a preservação dos recibos históricos.

## ADR-095 — Tolerância de apresentação na promoção e julgamento adicional auditável

- Adicionar o campo opcional `promotion_presentation_tolerance: 0.35` em
  `config/decision-policy.yaml` (padrão `0.0` quando ausente para
  preservar a revalidação de tentativas históricas), mantendo tolerância
  zero em todas as seis dimensões técnicas/científicas, exigindo ganho
  técnico estrito, piso mínimo `4.0` em `clarity`/`format_integrity` e
  ganho líquido positivo nas oito dimensões. Manter `pareto_relation`
  sobre `versions/pareto/` em dominância Pareto pura.
- Clarificar nos contratos de prompt de `routed_evaluation.py` que
  `correctness_math_pass` avalia correção matemática absoluta por
  manuscrito, que um apêndice formal bem estruturado não penaliza
  `format_integrity` por extensão e que a meta-revisão confirma quando
  há quórum consistente (`>= 2`) com gates aprovados e sem defeito para
  veto.
- Permitir em `evaluation.py` até `extra_judgment_limit` rodadas
  adicionais cegas com `order_seed` incrementado quando uma rodada
  retorna `inconclusive`, preservando a rodada inconclusiva anterior de
  forma imutável e somente leitura em
  `state/evaluations/<run_id>/c{cycle:04d}-inconclusive-r{k}/` e
  revalidando-a integralmente no M13 (`delivery.py`) com vínculo 1:1 de
  recibos e bloqueio fail-closed contra re-rolagem de rodadas decisivas.
- Alinhar `scripts/local_loopback_full_cycle.py` (`max_extra_judgments: 1`
  no perfil configurado, guarda fail-closed de orçamento para 7 chamadas
  antes da rodada extra e auditoria de checkpoint quando permanecer em
  `REQUEST_EXTRA_JUDGMENT`).
- Validar offline nos testes de M8, M10, M13 e M13.1 todos os limites
  de tolerância, preservação histórica, execução de julgamento adicional,
  rejeição de tentativa de re-rolar rodada decisiva e recuperação após
  falha.

## ADR-097 — Acervo histórico local

- Reunir em `arquivo-historico/` as evidências documentais e os pacotes
  diagnósticos portáteis. Mapear a origem e o destino de cada lote.
- Indexar no acervo as tentativas com locators absolutos e os checkouts
  históricos que precisam conservar a raiz. Preservar os diretórios
  operacionais, o corpus e as fixtures no lugar.
- Conferir a integridade dos itens transferidos, os links documentais e
  a aceitação offline M13 com um ciclo completo conservado no acervo.

## ADR-098 — Operação independente do acervo

- Arquivar o plano, o contexto do agente, o inventário de checkpoint e
  os handoffs e diagnósticos históricos. Manter os guias de operação,
  exemplos executáveis, contratos e histórico de sessões acessíveis
  pelo README.
- Desvincular os checks operacionais de documentos arquivados e
  atualizar os caminhos das ferramentas de checkpoint.
- Verificar o preflight e um ciclo M13 em uma cópia de validação sem
  acervo. Preservar a evidência offline e conferir também M11 e M14.

## ADR-109 — Contratos dos workers e edição localizada

- Integrar os prompts expandidos à árvore imutável e recomputar os hashes
  do registro e os snapshots de compilação.
- Adicionar uma operação de substituição literal única, preservar os
  formatos legados e validar a integridade estrutural de substituições
  integrais do TeX principal na admissão de respostas de modelo.
- Exercitar offline a compilação dos prompts, a projeção do schema,
  a triagem e a aplicação em staging, incluindo o caso observado no W41.
- Substituir os arquivos imutáveis byte a byte pelos fornecidos. Ajustar
  as verificações de layout e os cenários com janelas simuladas, mantendo
  a guarda de contexto de produção.

## ADR-110 — Enxugar chamadas roteadas

- Usar o schema de transporte uma vez nas chamadas OmniRoute e preservar
  instruções que o schema não expressa.
- Exercitar primeiro W41 com recorte determinístico e identidade de contexto
  auditável. Manter as entradas matemáticas e os limites do plano.
- Validar offline o payload, o vínculo com a fonte congelada e a execução
  com ALBERT e respostas simuladas.

## ADR-111 — Continuação após rejeição auditável

- Tratar relatórios de cobertura parcial do ALBERT como leitura incompleta,
  com artefato local, sem reduzir o critério de certificação.
- Compilar novamente quando o TeX pedir resolução de referências.
- Registrar rejeições recuperáveis separadamente de ciclos aprovados.
  Conferir saldo, idempotência, reinício no champion e limites do plano.
- Identificar a ativação de W43, manter o schema estrito e testar a
  instrução de saída mínima com os nomes exigidos pela fase.

## ADR-112 — Corrigir o formato de saída dos workers

- Normalizar a lista vazia no compositor, sem criar edição nem modificar
  recibos ou propostas congeladas.
- Projetar o schema de edição localizada e passar ao W31 instruções do
  Leanify e o diagnóstico verificável de leitura anterior.
- Validar offline os contratos e monitorar dez novos ciclos OmniRoute
  com o manuscrito integral.

## ADR-113 — Enunciados e provas de W31 em inglês controlado

- Fixar o idioma e a gramática no contrato de despacho de W31 com ALBERT.
- Entregar o TeX da base atual ao worker por locator verificado.
- Validar um enunciado e uma prova em inglês com o ALBERT local,
  testar a integração offline e acompanhar dez ciclos pela API real.

## ADR-114 — Operações `replace_text` disjuntas, testemunhos ALBERT e diagnóstico de leitura

- Permitir múltiplas operações `replace_text` disjuntas no mesmo arquivo
  dentro de uma mesma proposta em `synthesis.py` (triagem e aplicação
  simultânea determinística com validação estrutural do LaTeX), mantendo
  o bloqueio contra sobreposição entre propostas distintas ou mistura com
  outras operações mutantes no mesmo arquivo.
- Ampliar o portfólio determinístico de testemunhos em `_fill_standard_tactics`
  de `albert.py` para metas `satisfiableK` com múltiplas variáveis, sempre
  certificadas pelo kernel Lean sem relaxar axiomas ou cobertura.
- Enriquecer `reading_feedback` em `albert.py` com categorias estruturadas
  de diagnóstico do Leanify e cobertura de provas/resultados sem copiar
  prosa bruta da candidata, e cobrir também `open_or_rejected_proof`.
- Atualizar o contrato de despacho de W31 em `execution.py` e
  `scientific_brief.py` para orientar operações `replace_text` disjuntas
  (preâmbulo + todos os blocos de resultados/provas não lidos) e incluir
  regras concretas da gramática Leanify; adicionar lembrete curto de
  `requested_validations` para todos os workers no perfil Luna.
- Validar offline (incluindo `affine-v2.tex` certificado no kernel Lean e
  `AlbertFullCycleTests`) e executar dez ciclos pela API OmniRoute.

## ADR-115 — Reduzir o trabalho por chamada de W31 e instruir S20

- Vincular o diagnóstico ao ledger e aos pareceres W21/W22 originais.
- Enxugar o briefing e explicitar a parada após blocos completos. Proibir
  a redefinição de `proof` quando `amsthm` já o oferece. Corrigir o limite
  de uma operação no schema de transporte de W31.
- Materializar uma prévia LaTeX local e limitada do efeito exato da edição
  de W31 para S20. Explicitar que a adaptação deve preservar a matemática
  válida e reservar o pedido do gate matemático ao W22.
- Testar a aprovação técnica com revisão sintética e ALBERT local, então
  monitorar uma nova tentativa autorizada de dez ciclos.

## ADR-116 — Entrada em inglês antes de M3

- Congelar a seleção de Luna 6 e o contrato de tradução sem despachar no prepare.
- Proteger fórmulas, estrutura e locators, validar e publicar o derivado
  com recibo antes do bootstrap. Ligar original e derivado a M3/M7/M13.
- Preservar a interface de verificação exata do ALBERT e retirar a
  responsabilidade de tradução integral da tarefa de W31.
- Validar localmente a montagem, o bloqueio e a propagação da fonte, com
  respostas simuladas e sem registrar credenciais ou o payload bruto da API.

## ADR-117 — Feedback técnico sanitizado do ALBERT, cola de gramática Leanify e leitura inicial

- Enriquecer `reading_feedback` em `albert.py` com projeção estruturada e
  sanitizada do `reading.json` (contagem por ambiente, incluindo `example` e
  falhas no texto corrido, intervalos de linhas de provas incompletas e
  tokens técnicos permitidos como substantivo/símbolo/notação rejeitados),
  sempre bloqueando cópia de prosa bruta da candidata.
- Adicionar `baseline_reading_feedback` em `albert.py` e conectá-lo ao início
  da execução ALBERT em `scripts/local_loopback_full_cycle.py` para que o
  ciclo 1 já receba o diagnóstico estruturado da base traduzida (somente
  `leanify check`, sem certificação Lean).
- Incorporar uma cola compacta e hash-bound da gramática Leanify
  (`LEANIFY_GRAMMAR_GUIDE`) no briefing de W31 em `execution.py`, alinhando
  a instrução de escopo ao gate integral do manuscrito sem alterar os
  prompts imutáveis, o tradutor do ADR-116 nem o contrato tudo-ou-nada do
  gate ALBERT.
- Validar com testes unitários offline (incluindo proteção contra prompt
  injection no feedback e verificação da cola/escopo) e atualizar o
  checkpoint de histórico e contexto.

## ADR-118 — Retirar cotas individuais de escrita

- Retirar o teto de W31 e as cotas por worker do perfil Luna direto.
- Conferir que o prompt é dimensionado pela janela efetiva e que os
  limites técnicos do plano continuam aplicados.
- Corrigir a projeção dos termos técnicos e o modo de leitura inicial
  observados na revisão do ADR-117, com regressões offline.

## ADR-119 — Serializar chamadas e medir o contexto de revisão

- Reproduzir offline a chamada bloqueada a partir da evidência congelada.
- Serializar por modelo antes da reserva e registrar dimensões do contexto.
- Eliminar a cópia idêntica do manuscrito no pacote de W21/W22. Testar a
  concorrência e a reprodução dos dois pedidos sem chamar a API.
- Inventariar outros componentes duplicados antes de propor remoções.

## ADR-120 — Reduzir redundância sem cortar instruções

- Materializar as vistas de revisão como objetos e deduplicar bases
  idênticas entre solicitações, mantendo as operações e suas linhas.
- Retirar entradas de histórico e blackboard que não tragam evidência.
- Conferir a igualdade das instruções, da base e das operações no replay
  da candidatura anterior e executar um ciclo real com o TeX integral.

## ADR-121 — Devolver leitura incompleta ao tradutor Luna

- Projetar linhas, ambientes e categorias do diagnóstico do ALBERT,
  vinculadas aos bytes efetivamente lidos.
- Congelar a chamada corretiva no plano Luna. Reaproveitar a fila,
  proteção do TeX e o transporte do tradutor. Registrar a tentativa e a
  correção separadamente da tradução inicial.
- Dar a W31 os apontamentos e a prévia da correção, com instruções para
  propor reparos parciais completos sobre a base atual. Continuar em
  `incomplete_reading` dentro do plano, preservando champion e gates.
- Cobrir offline a chamada, preservação do TeX e encaminhamento no loop.

## ADR-122 — Loop de revisão direto no TeX

- Retirar ALBERT, tradução Luna e correção de leitura da preparação,
  da execução e das instruções dos workers no ciclo padrão.
- Aplicar a revisão S20 aos trechos matemáticos aceitos no merge e
  encaminhar a candidata aos gates e ao júri existentes, sem exigir Lean.
- Verificar offline que o TeX original chega aos workers, que o loop
  pode continuar e que os perfis AMKL explícitos continuam isolados.

## ADR-123 — Janela mínima para platô global

- Exigir 50 ciclos avaliados consecutivos com ganho abaixo do MDE antes
  de classificar o platô global. Registrar a fase de observação sem
  acionar a política de encerramento por platô.
- Verificar os limites de 49 e 50 ciclos, a interrupção por rejeição,
  ganhos anteriores dentro da janela e a compatibilidade de auditoria.

## ADR-124 — Continuidade multiciclo, isolamento AppArmor e entrada PDF+ZIP

- Adicionar fallback `bwrap` em `scripts/amkl_gateway_isolation.py` quando
  `unshare --user --map-current-user` for bloqueado por
  `kernel.apparmor_restrict_unprivileged_userns=1`, preservando intactas todas
  as invariantes verificadas por `gateway_network_isolated()`.
- Propagar `versions/champion/<champion>/latex-source/paper.tex` como contexto
  somente leitura para todos os workers após promoção (`champion != v0000`) e
  na revisão direta com entrada `PDF + ZIP`, mantendo a deduplicação técnica de
  `W21`/`W22`, o histórico limitado por worker (`task_history`) em
  `manuscript_review` (evitando crescimento ilimitado de `snapshot.json` no
  prompt) e a severidade de impacto para que os produtores permaneçam em `RUN`
  nos ciclos subsequentes.
- Ajustar `max_extra_judgments` em modo `--context-only` (`None`, sujeito ao
  limite de política `extra_judgment_limit: 1` por ciclo) e escalar em planos
  multiciclo com cota.
- Restringir `pareto_relation()` na revalidação histórica de `delivery.py` aos
  elementos Pareto publicados antes do ciclo auditado, impedindo que ciclos
  futuros contaminem a auditoria de ciclos anteriores.
- Aceitar `artigo.pdf` (+ `source.zip`) além de `paper.tex` em
  `local_loopback_full_cycle.py prepare`, mantendo `ingest_tex` inalterado para
  entradas puramente LaTeX, preservando o PDF original imutável via M3 e
  omitindo em `evaluation.py` os artefatos imutáveis `source/*` extraídos do
  PDF inicial quando `latex-source/*.tex` existir no candidato (evitando
  duplicação de 4x no pacote cego e estouro de contexto nos jurados).
- Explicitar no briefing de revisão direta (`scientific_brief.py`) que
  `latex-source/paper.tex` é a entrada autorizada completa do manuscrito (sem
  lista separada de claims além da proveniência no blackboard) e que o worker
  não deve emitir `input_return` apenas por essa ausência, evitando travamentos
  interativos em execuções autônomas multiciclo.
- Em `inference.py`, restringir `affected_claims.items` aos `claim_id`s
  registrados no blackboard (e vigentes no ciclo em `manuscript_review`)
  também para os papéis produtores em `manuscript_review` (evitando texto livre
  ou claim de ciclo anterior que invalida `claim_dependencies`), estender o
  schema simplificado de `replace_text` sobre `latex-source/paper.tex` a
  `W11`/`W51` em `manuscript_review` (evitando `op: replace` com `value: null`),
  atualizar/reemitir o claim de proveniência no blackboard a cada ciclo
  subsequente em `manuscript_review` (`local_loopback_full_cycle.py`) e proteger
  `math_critical_issues` em `gates.py` contra `KeyError` caso
  `claim_dependencies` falhe.
- Validar com regressões offline e executar ciclos completos reais auditados
  com `chatgpt/gpt-6-luna` e `chatgpt/gpt-5.6-luna`.

## ADR-125 — Liberdade de modelos explícitos no OmniRoute 20128 e variantes de esforço

- Remover a restrição exclusiva ao prefixo `chatgpt/` e aos dois modelos
  GPT-Luna em `gateway_evidence.py`, `inference.py`, `inference_providers.py` e
  `scripts/local_loopback_full_cycle.py`, permitindo qualquer modelo explícito
  `<provider>/<model>` listado no OmniRoute `localhost:20128` (mantendo a
  rejeição fail-closed de aliases dinâmicos `auto`/`default`/`latest` e a
  separação de `independence_group` entre produção e avaliação).
- Preservar variantes explícitas de esforço (ex.: `chatgpt/gpt-6.1-terra` vs
  `chatgpt/gpt-6.1-terra-low`) como grupos distintos de seleção, mantendo
  compatibilidade com perfis históricos (`v2`) e aceitando em
  `provider_failure()` a identidade nativa reportada pelo OmniRoute quando o
  upstream omite o sufixo de esforço (ex.: `gpt-6.1-terra` para
  `chatgpt/gpt-6.1-terra-low`) sem relaxar a rejeição de outros modelos ou
  provedores.
- Atualizar o catálogo do terminal (`docs/examples/omniroute-terminal-models.json`),
  permitir informar modelo personalizado em `scripts/loop_primer_terminal.py` e
  validar com testes offline + 1 execução real auditada usando
  `chatgpt/gpt-6.1-terra` e `chatgpt/gpt-6.1-terra-low`.

## ADR-126 — Contexto de revisão em PDF+ZIP e janela declarada em `--context-only`

- Em `orchestrator.py` (`_task()`), quando `manuscript_review` estiver ativo em
  uma entrada `PDF + ZIP` (`source_copies` ausente, mas
  `versions/champion/<champion>/latex-source/paper.tex` presente), entregar aos
  workers apenas `latex-source/paper.tex` (com hash-binding `readonly:amkl:`
  para `W31`), omitindo `baseline.pdf`, `artifacts/extracted/` e
  `artifacts/rendered/` do prompt dos workers, espelhando o que o ADR-124 já
  faz no pacote cego do júri (`evaluation.py`) e preservando o PDF original
  imutável nos gates `source_provenance`.
- Em `scripts/local_loopback_full_cycle.py` (`prepare`), aceitar o parâmetro
  opcional `--context-limit` (inteiro positivo até `2_000_000`) exclusivamente
  junto com `--context-only`, congelando a janela declarada (e
  `max_output_tokens`) de cada alvo em `config/budgets.yaml` sob o mesmo
  `routing_policy_sha256` e `plan_sha256`, para comportar manuscritos longos
  (como pares A/B de 18 páginas no júri) em modelos de janela ampla no
  OmniRoute 20128 sem alterar os perfis legados de `82.768` tokens.

## ADR-127 — Centro de Controle CLI: catálogo completo de modelos e esquema animado persistente

- Expandir `docs/examples/omniroute-terminal-models.json` com as 62 variantes
  explícitas de modelos e níveis de esforço (`gpt-6.3-astra`, `gpt-6.2-astra`,
  `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol`,
  `gpt-6-luna`, `gpt-5.6-luna` e seus sufixos `-low`, `-medium`, `-high`,
  `-xhigh`, `-max`, `-ultra` e `-persistent`), atualizando `_LUNA_EFFORT` em
  `gateway_evidence.py` para reconhecer também `-persistent` em
  `omniroute_served_models()`.
- Aprimorar a seleção de modelos por papel em `scripts/loop_primer_terminal.py`
  com seletor interativo filtrável e rolável (`Espaço`/`L`) sobre todas as
  opções do catálogo, preservando os atalhos existentes (`↑↓`, `←→`, `M`, `P`,
  `A`, `Enter`, `Esc`) e a verificação de independência entre produção e júri,
  além de repassar `--context-limit` opcional ao `prepare`.
- Criar o módulo read-only `scripts/loop_primer_visualizer.py` e integrá-lo a
  `scripts/loop_primer_terminal.py` (na tela `06 Execução` e via `--watch`) e
  `scripts/watch_loop_cycles.py` (`--animate`), exibindo em tempo real toda a
  estrutura do sistema (Ingestão M3 -> M00/Blackboard -> 5 departamentos / 15
  workers S10..S50 -> Síntese -> Merge Canônico -> Gates Locais -> Júri Cego
  A/B + B/A & Meta-Revisor -> Diagnóstico M9 -> Decisão & Finalização M10 ->
  seta animada de retorno para o próximo ciclo), com o documento percorrendo o
  fluxo em tempo real e trilha persistente loop a loop.
- Validar com testes offline e executar teste real autorizado de 3 ciclos com
  `chatgpt/gpt-6-luna-xhigh` nos 15 workers e `chatgpt/gpt-6.1-terra-medium`
  nos juízes e meta-revisor.


## ADR-128 — Catálogo vivo do OmniRoute e substituição automática

- Ler `GET /v1/models` na porta 20128 em vez do JSON de 62 IDs, classificando
  selecionáveis, apelidos e excluídos em `omniroute_catalog.py`.
- Aceitar IDs de múltiplos segmentos e `no-think/`, com o provedor reportado
  derivado por uma única função.
- No terminal, converter apelidos e substituir modelos perdidos antes de
  congelar o plano, preservando a independência entre produção e avaliação.
- Expor `list-models` no runner e `--maintenance-model` no `prepare`.
- Validar offline e com um GET autenticado, sem inferência.

## ADR-129 — Escolha de arquivos pela janela do gerenciador de arquivos

- Abrir a janela do desktop em cada pedido de arquivo do `loop-primer`,
  mantendo o caminho digitado como alternativa e as validações atuais.
- Validar offline e com a janela real, sem iniciar tentativa.

## ADR-130 — Tentativas encerradas no acervo histórico

- Mover tentativas, replays, ensaios e checkouts encerrados de `runtime/` para
  `arquivo-historico/local/`, com conferência de integridade.
- Mover relatórios datados e exemplos sem uso no código e corrigir os links.
- Validar com a suíte e com a auditoria M13 de uma tentativa arquivada.

## ADR-131 — Navegação do terminal: busca, volta e menu ao fim da run

- Transformar o assistente em páginas com volta e incluir busca com barra de rolagem.
- Substituir o encerramento por um menu que abre a página correspondente, sempre com
  nova tentativa e novo `INICIAR`.
- Validar offline e na CLI real por pseudoterminal, sem iniciar inferência.

## ADR-132 — Prefixo e nome reportado do mesmo provedor no OmniRoute

- Congelar em `reported_upstream` o nome que o gateway informa: `agy` →
  `antigravity`, `fb` → `freebuff`, `gld` → `gitlab-duo`. Os demais prefixos e a
  conferência exata do modelo servido não mudam.
- Usar o mesmo nome no grupo de independência, para que `agy/x` e
  `antigravity/x` não ocupem produção e avaliação, e na substituição do ADR-128.
- Manter legíveis os planos congelados com o prefixo, sem mudar a recusa registrada.
- Validar offline, sem inferência. Falta confirmar em uma run nova, autorizada
  pelo usuário, que a resposta de `agy/` é aceita.

## ADR-133 — Janela de contexto real de cada modelo

- Congelar no plano a janela que o catálogo informa para cada modelo, no lugar do valor
  único do perfil.
- Medir a dois bytes por token quando a conta conservadora não couber, e explicar o
  bloqueio no terminal quando nem assim couber.
- Validar offline com o artigo que bloqueou, sem inferência.

## ADR-134 — Resposta estruturada sem recusas por defeito de forma

- Enviar o schema na mensagem de sistema aos modelos Claude do Antigravity, que recusam
  o schema no transporte.
- Informar aos workers os limites do schema e acertar, com registro e original preservado,
  só defeitos de forma sem conteúdo científico.
- Mostrar a causa original de uma parada no júri e corrigir a conferência do ADR-133.
- Validar offline com as respostas recusadas reais, sem inferência. Falta confirmar em uma
  run nova, autorizada pelo usuário.

## ADR-135 — Ciclo mais rápido e com menos tokens

- Medir runs reais e separar espera por modelo, trabalho local e tokens por chamada.
- Despachar ao mesmo tempo os produtores de um ciclo e, depois, os três jurados, com
  as mesmas mensagens e a mesma ordem de entrega. O limite fica congelado no plano, e
  `--concurrency 1` conserva a execução em série.
- Eliminar trabalho local repetido sem relaxar hash, `fsync` ou releitura de arquivos.
- Escrever o texto do manuscrito em UTF-8 literal nas mensagens, com hashes inalterados.
- Comparado offline: mensagens, decisões e auditoria iguais antes e depois. Reverter o que
  mudar o funcionamento. Falta medir em uma run nova, autorizada pelo usuário.

## ADR-136 — Gemini pelo Antigravity recebe todas as opções de edição

- Enviar na mensagem de sistema o schema com união de ramos, que o OmniRoute reduz a um só
  (`no_op`) para os modelos Gemini de `agy/` e `antigravity/`, e manter no pedido o modo JSON.
- Deixar no transporte os schemas sem essa união, como os do júri, e não mudar outras rotas
  nem a validação da resposta.
- Validar offline com a função do OmniRoute instalado e com gateway simulado, sem inferência.
  Falta confirmar em uma run nova, autorizada pelo usuário.

## ADR-137 — Harness dos contratos, constatações do júri e fusão por trecho

- Calcular localmente os fatos que cada contrato de worker pede e que o gateway não fornece, e
  acrescentá-los ao prompt na revisão direta de TeX.
- Devolver a S20 e S30 os erros matemáticos que o júri citou no texto-base atual.
- Unir edições disjuntas de propostas diferentes no mesmo arquivo e dar prioridade fixa por
  departamento nos conflitos.
- Manter o relay de isolamento vivo no Ctrl+C para que as chamadas em voo terminem.
- Validar offline com as tentativas guardadas e um ciclo simulado, sem inferência. Falta
  confirmar em uma run nova, autorizada pelo usuário.

## ADR-138 — Tarefas dinâmicas (S70) e expansão por assuntos relacionados (S60)

- Acrescentar S70 e S60 como departamentos de extensão, presentes só no mapa dos ciclos que os usam.
- Validar e congelar tarefas pedidas pelos workers, entregá-las ao papel certo e registrar o fechamento.
- Detectar texto saturado por evidência congelada e abrir um ciclo de expansão com pesquisa pelo
  `/v1/search` do OmniRoute, citações conferidas e revisão obrigatória do S20.
- Ligar ao runner, ao terminal, ao painel e ao acompanhamento, com opção de desligar.
- Validar offline com backends simulados e a suíte completa. Depois, rodar com o OmniRoute no
  manuscrito indicado pelo usuário, que autorizou essas chamadas, até uma promoção.
