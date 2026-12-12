# Auditoria independente de conformidade e prontidão experimental da AMKL

**Repositório:** `Walc21/LOOP-PRIMER` · **Branch:** `feature/amkl` · **Data:** 8 de dezembro de 2026
**Objeto:** `0fb21d471d089a25eea5e7a24d0cc71bb89154b0` · **Base:** `amkl-experimental-base`, em `5e35ef966b1c004f2fcd6227632ced590d0ce6d7`

Esta edição preserva os achados e o parecer do objeto auditado. Os vínculos para arquivos locais foram retirados na preparação para versionamento. As correções posteriores e o parecer atualizado constam no [relatório da Fase 5](amkl-fase-05.md).

| Decisão | Parecer |
| --- | --- |
| Primeiro piloto operacional local, com Ollama e escopo de certificação delimitado | **CONDITIONAL GO** |
| Piloto com inferência integralmente remota | **NO-GO** |
| Piloto com execução híbrida | **NO-GO** |
| Experimento comparativo A/B/C do protocolo v1 | **NO-GO** |

O caminho local demonstra derivabilidade de proposições fechadas, preserva lemas sob rejeição do manuscrito e audita os custos formais em ciclos simulados. O plano comparativo tem dois bloqueios independentes. Nenhuma célula C contém uma redução que possa disparar a reativação. A cadeia de transferência que daria memória às condições B e C é recusada na preparação com os parâmetros gerados pelo próprio planejador. A aprovação condicionada do piloto local vale para uma tentativa operacional sem transferência nem comparação.

## 1. Identificação, fontes e método

Li integralmente as duas fontes normativas, pela extração das 19 páginas com Poppler e conferência visual de fórmulas e tabelas. As duas cópias locais têm os hashes publicados no relatório anterior. A comparação deriva dos documentos originais, da execução e da inspeção do commit auditado. As provas abstratas foram avaliadas com suas hipóteses explícitas, incluindo o limite de alcançabilidade sob orçamento finito.

| Fonte primária | Edição | SHA-256 |
| --- | --- | --- |
| LOOP-PRIMER: um modelo abstrato de agência científica cumulativa | v0.1, oito páginas | `430b06ca877ae50aaef56b8a753320dc7be3e2d4d23757d17095f6a25888166c` |
| Loop Primer com Biblioteca Adaptativa de Lemas | 25/11/2026, onze páginas | `5a5e5ae8f5cb30f2330e1e6254a84dce5cbf935c20e91151af1f1f48d4e28216` |

O [README original](https://github.com/Walc21/LOOP-PRIMER/blob/5e35ef966b1c004f2fcd6227632ced590d0ce6d7/README.md) tem o blob `587ceafd687cca857259f6aafa49bd336a2b55a9` citado nos dois PDFs. Na implementação, conferi `AGENTS.md`, `AI_CONTEXT.md`, as seções AMKL de `PLANS.md`, o checkpoint de prontidão, os contratos de arquitetura e M13, os ADRs 021–024, 028, 031–033, 034 de aceitação M13, 035–036 e 047–052, e os relatórios anteriores como alegações verificáveis. Para localizar módulos na matriz, `amkl/` e os módulos Python do núcleo são relativos a `.prime/agent/skills/article-loop/src/article_loop/`.

**Integridade Git.** `git fsck --full --no-dangling` retornou zero. A base é ancestral do objeto auditado, e a tag local e remota resolve ao commit de referência. HEAD, a branch local, a referência remota local e `git ls-remote origin refs/heads/feature/amkl` apontaram ao objeto auditado. A árvore inicial estava limpa. A branch local não declara upstream, então a correspondência foi verificada pelo nome explícito da referência remota. O diff da base cobre **29 commits e 71 arquivos**, sendo 44 novos e 27 modificados, com 12.071 adições e 298 remoções de linhas. Abrange o pacote AMKL, pontos de integração do núcleo, três schemas, scripts operacionais e experimentais, corpus/protocolo, testes, ADRs e checkpoints. O delta `15d1648..0fb21d4` contém somente o relatório de prontidão e quatro arquivos de contexto/histórico. `config/system.yaml` tem o mesmo blob na base e no objeto. O inventário integral, inclusive alterações de testes, sai de:

```bash
git diff --name-status 5e35ef966b1c004f2fcd6227632ced590d0ce6d7 0fb21d471d089a25eea5e7a24d0cc71bb89154b0
git log --format='%h %s' 5e35ef9..0fb21d4
git diff --check 5e35ef9..0fb21d4
```

**Ambiente.** Linux x86-64, Git 2.55.0, Python 3.14.8 (PyYAML 6.0.3 e jsonschema 4.26.0), Lean 4.28.0 (commit do compilador `7e01a1bf5c70fc6167d49c345d3bf80596e9a79b`), Lake 5.0.0, Bubblewrap 0.12.0, Poppler 26.07.0 e pdfTeX 1.40.29. Usei uma cópia Git isolada do objeto exato, dependências Python já instaladas, diretórios temporários novos e ambiente limpo. Na regressão, o namespace de rede só comporta os servidores de teste em loopback. Nas integrações formais, os adaptadores de inferência são dublês explícitos e cada subprocesso Lean usa o Bubblewrap do produto, com imports locais somente leitura. A consulta ao GitHub verificou referências. As consultas públicas aos manuais dos provedores não executaram seus endpoints de API.

**Limites.** A auditoria verifica a topologia lógica e o caminho routed offline, além da certificação local. Disponibilidade, latência, contabilização comercial, comportamento de modelos reais, acesso do operador à infraestrutura e efeitos científicos permanecem sem medição. A exceção M6 depende de evidência operacional congelada ausente do checkout isolado. Não houve simulação de queda física de energia nem certificação de todas as possíveis formalizações de um manuscrito arbitrário.

## 2. Matriz de conformidade

**I** = integralmente implementado e verificado no escopo indicado. **P** = parcialmente implementado. **D** = implementado com divergência conceitual. **N** = não implementado. **NV** = não verificável com a evidência disponível. As seções `T` e `C` abaixo referem-se, respectivamente, ao manuscrito teórico e ao documento de contratos.

| Norma | Implementação e evidência independente | Avaliação |
| --- | --- | --- |
| T §§2–3, C §§1–2. Árvore 1+5+15, modos RUN/CHECK/SHIFT/FREEZE, produção sem escrita no champion | `config/system.yaml` idêntico à base. M5 mantém o planejador canônico, M6 congela tarefas/recibos, M7 constrói e M10 aplica a disposição. Regressão M5–M10 e integração operacional exercitam o caminho. | **I**, no fluxo routed offline |
| T §3 e Def. 3.2, C §2. Treze gates, rubrica de oito dimensões, júri invertido, diagnóstico e Pareto com veto matemático | `gates.py`, `evaluation.py`, `diagnosis.py` e finalização M10. Testes discriminam inversão de apresentações, voto inconsistente, veto e dominância. A métrica numérica de discordância proposta no PDF não é idêntica ao critério de consistência do código. | **I** para a arquitetura canônica. **P** para a métrica proposta |
| T Def. 4.1 e Teo. 5.1, C §4 e Prop. 6.1. Tipo fechado e derivabilidade em ambiente fixado | `Verify.lean:77–128`, `verification.py:139–177,280–313`. Lean real recusa tipo errado, lacunas, axiomas extras e `sorryAx` transitivo. A conclusão é relativa ao ambiente e à política de axiomas. | **I**, no fragmento aceito |
| T Def. 4.1, C §§4–4.1. Identidade de núcleo, prova, dependências, contexto e origem independentes | `Proof.core`, `Candidate.document`, `bind_extract`, `Library.view` e auditoria M13. Compromissos vinculam recibos, tipos e provas congeladas. O núcleo inclui também o nome Lean, de modo que renomear ou reformatar uma prova pode mudar seu ID. Tipos elaborados agrupam α-equivalentes. | **I** para integridade do fluxo. **P** para deduplicação matemática |
| T §4.2, C §3. Hipóteses e tentativas sem êxito fora da biblioteca | O admissor só retém certificados. `record_investigation` escreve em coleção separada e não tem chamador no fluxo de produção. Registro longitudinal de hipóteses, estratégias e refutações ligadas ao enunciado continua incompleto. | **P** |
| T §4.2 e Cor. 5.6, C §§3, 5 e 8. Rejeição global com progresso local | A publicação formal é vinculada em `SYNTHESIS_READY` e tem raiz própria. Fixtures com Lean real verificam `REJECT`, champion e evidências preservados, e checkpoint M7 barrado apesar de lema válido. A promoção exige o caminho de gates, júri e política. | **I**, para os caminhos executados |
| C §§4.1 e 10. Conexão semântica entre extrato, texto científico e alvo do challenger | W21/W22 e S20 aprovam o mesmo extrato por hash. M7 atestado exige política, solicitação W22 e tipo Lean correspondente, ou método externo previsto. A formalização é uma decisão humana. A fidelidade do extrato e a cobertura do manuscrito inteiro dependem também da qualidade da revisão e dos pedidos W22. | **P**, ver P1-05 |
| T Props. 5.3 e 5.5, C Prop. 6.1. Crescimento por união e DAG sob ambiente fixo | `library.py:290–326,379–450` valida fecho, ordem e dependências diretas. Ramos com dependências faltantes são bloqueados. O laço só libera itens cujas arestas apontam para elementos já elegíveis, então um componente sem entrada resolvida não avança. A razão agregada também não distingue ciclo de ausência. O teste de dependência ausente exerce a guarda, mas um ciclo de IDs genuinamente endereçados por hash não foi construído. Revogação retira descendentes e preserva visões antigas, fora da hipótese de monotonicidade. | **I** para fecho e monotonicidade sob hipóteses. **P** para diagnóstico |
| C §5 e Prop. 6.2. Lote determinístico e saturação | Desempate por ID e bloqueio de nomes conflitantes. A saturação independente da ordem vale no modelo para o conjunto com validade local fixa. No produto, colisão de nome, janela de tempo ou limite do fecho podem selecionar subconjuntos diferentes de uma semântica de admissão ilimitada. | **P**, política operacional determinística para entradas e limites fixos |
| C §§5.1 e 10. Concorrência, idempotência e recuperação | `Library.admit` serializa e publica ponteiro depois dos objetos. Testes interrompem antes da ativação e exercitam concorrência. Injeção ENOSPC antes do manifesto deixou a vista intacta e refez Lean na variante direta sem dispatcher. No fluxo integrado, `FormalExecution` consulta recibo e reserva antes de novo despacho. | **I** para visibilidade atômica observada e reconciliação integrada. **P** para custo de reexecução direta |
| C §3. Saldo único, prova/inspeção com reserva e recibo | `budget.py`, `formal_execution.py` e `formal_receipts.py`. Lean consome tempo comum, sem gastar cota de chamadas de inferência. Replays com recibos são reconciliados, e admissão ambígua sem recibo bloqueia despacho. | **I**, para teto e operações medidas do ledger |
| T §6, C §7. Hipergrafo conjuntivo e rotas alternativas, prova condicional | `Reduction` e `CheckedReduction` representam vários antecedentes, provam a implicação e distinguem rotas. A CLI principal usa reduções preconfiguradas. Não há descoberta e atualização do hipergrafo por investigações produzidas no ciclo. | **P** |
| C §7.1. Recuperação, aplicação, instanciação e impacto | `retrieve` ordena por igualdade do hash do tipo e sobreposição lexical. `check_application` e `composition` verificam composições explícitas, exercitadas em testes. `impacted` casa premissas por tipo exato, sem unificação em produção, sem ativação periódica do caminho de cobertura e sem registro de substituições no fluxo. | **P** |
| T §6, C §§7.1–7.2. Reativação, priorização, orçamento e exploração | `plan_cycle` pondera ganho, estimativa de sucesso/exploração e tempo, limita família/custo e entrega impacto ao M5. A configuração de teste Complete injeta uma redução válida. O gerador de planos usa `reductions=[]` para todos os problemas e condições. Uma rota do trabalhador-alvo W31 já incluído no impacto também é descartada por `plan_cycle`. | **D** no protocolo v1, ver P1-01 |
| T Teo. 6.1 e Prop. 7.1, C §§6.1 e 7.3. Alcançabilidade e valor da memória condicionais | As provas analíticas dependem de seleção justa, probabilidade condicional e horizonte ou reprodução sem custo adicional. Limite finito, busca exata e custo de contexto não estabelecem essas hipóteses. A auditoria não encontrou garantia de ganho nem de oportunidade mínima por rota. | **NV** como propriedade de execução. São resultados condicionais dos modelos |
| C §8. Exemplo real de soma finita e dependência escalar | O exemplo Mathlib reproduziu `Scalar → Pointwise → Finite`, com a desigualdade universal de constante 2 e dependências observadas. O teste de kernel é separado da trajetória operacional de rejeição, que usa fixture sintética. | **P** para o traço matemático-operacional integral |
| C §§3 e 10, ADR-050. Continuidade depois de promover | `claim_revalidation.py` reabre M10, manifesto e gate M7, cria IDs da nova base, guarda linhagem e bloqueia obsoletas e dependentes. A classificação segue vínculos declarados nas propostas, sem reextrair semanticamente o TeX. K permanece vinculada ao ambiente e ao planejamento. | **P**, preservação e religação verificadas no cenário auditado |
| C §§4–5, 9–10. Auditoria M13 | `delivery.py` e `verify_publication` reconstroem inputs Lean a partir da origem, comparam saída, reserva, recibo, eventos e aprovação. Os testes adulteram recibos e origem, verificam preços calculados no ledger e reabrem evidência sem novo Lean. Metadados efetivos do provedor remoto ficam fora desse vínculo. | **I** para a cadeia local verificada. **P** para custo e origem remotos |
| T §8, C §9. Isolamento A/B/C, história independente e transferência | O estado material fica por tentativa. A importação isolada de uma vista irmã auditada funciona na fixture. O plano v1 não executa a cadeia prevista e a CLI de isolamento compara metadados declarados. | **D**, ver P1-02 e P1-03 |
| T Def. 7.2 e §8, C §9. Progresso observável, custo, reuso e contrastes | `row_from_audit` e `summarize` computam taxas, somas e contrastes pareados. As perdas de medição em interrupções, o reuso anterior à tarefa, as lacunas e os resultados locais pós-rejeição não são medidos no sentido normativo completo. D está ausente e recebeu outra definição no protocolo. | **P** para A/B/C. **N** para o controle D especificado |
| C §10.1. Revogação e migração | Revogação mantém histórico, remove descendentes e emite fila de revisão por origem. Novo ambiente usa outra namespace. Falta fluxo de migração com mapeamento, nova prova e consumo auditável da fila. | **P** |

## 3. Regressão, Lean real e discriminação dos testes

### Regressão e integrações concluídas

| Verificação | Aprovados | Ignorados | Segundos | Log local |
| --- | ---: | ---: | ---: | --- |
| Regressão integral M0–M14 e AMKL | 651 | 1 | 512,976 | `regression-final.log` |
| Kernel, biblioteca e retenção após REJECT | 11 | 0 | 80,618 | `audit-lean.log` |
| Integração operacional M5–M13 nos três modos | 7 | 0 | 431,800 | `audit-operational.log` |
| Atestação formal M7 | 3 | 0 | 74,020 | `audit-attestation.log` |
| Continuidade e revalidação após promoção | 1 | 0 | 57,015 | `audit-continuity.log` |
| Reprodução do corpus pelo Lean | 1 | 0 | 33,088 | `audit-corpus.log` |
| Exemplo Mathlib de soma finita | 1 | 0 | 94,230 | `lean-mathlib.log` |

A regressão registrou **652 casos**, com **651 aprovações**, **um skip histórico**, zero falhas e zero avisos `ResourceWarning`. Essa é a mesma contagem total do relatório de `15d1648`. A auditoria adicional executou **24 testes de integração com Lean real**, incluindo a reprodução dos 13 problemas e das 17 rotas certificadas. Todos passaram. O exemplo Mathlib reproduziu o ambiente `f6dd3f3b4f1cb5c41fd72ca64701339cb21e06c3b718cc314c0423afab6269b9`. O núcleo usado no corpus reproduziu `6619d5c152538e438d36c198ba7d229176be3f94439b59625d981446e6da6a9d`. A checagem estrutural do corpus também confirmou o manifesto e o vínculo da validação.

A regressão e as integrações são conjuntos diferentes. O nome do teste histórico preservado é `OfficialM6SmokeTests.test_frozen_real_attempts_remain_byte_for_byte_unchanged`. O teste só pode comparar bytes quando o checkout tem a evidência congelada fora do Git. O arquivo do teste coincide com a base. Nenhum teste foi desabilitado. A primeira montagem por `git archive` não tinha metadados Git. Um primeiro clone sem a montagem de `.venv` completou 652 casos com quatro falhas de ambiente, três em M11 e uma na política de Python. A regressão conclusiva usa clone isolado e dependências montadas somente leitura. A primeira tentativa de execução Lean apontou para o binário em lugar da raiz da toolchain. Uma segunda montagem, com namespaces de usuário aninhados, bloqueou o Bubblewrap interno. Uma execução em lote foi interrompida antes do resumo e foi refeita por módulo. Esses ensaios de ambiente não contam como evidência de produto.

**Comandos de reprodução.** Em clone isolado no objeto exato, providencie o ambiente Python com as dependências do projeto em `.venv` e aponte `AMKL_TEST_LEAN_TOOLCHAIN` para a raiz canônica da toolchain, que contém `bin/lean`. Reproduza a barreira de rede na regressão e deixe o verificador executar seu próprio Bubblewrap nos testes Lean. O exemplo Mathlib também usa `AMKL_TEST_MATHLIB_PACKAGES` apontando aos pacotes compilados da mesma versão.

```bash
.venv/bin/python -W default::ResourceWarning -m unittest discover -s control -p 'test_*.py' -v
export PYTHONPATH=.prime/agent/skills/article-loop/src
for suite in lean operational attestation continuity corpus; do
  .venv/bin/python -m unittest -v "control.amkl_${suite}_integration"
done
.venv/bin/python -m unittest -v control.amkl_mathlib_example
.venv/bin/python scripts/amkl_corpus.py check
```

| Prova adversarial ou controle | Resultado e alcance |
| --- | --- |
| Tipos inválidos, lacunas, táticas fora da gramática, `sorry` e axioma transitivos | `LeanKernelIntegration` testa falsos positivos com Lean real. O resultado não depende de resumo de agente nem de substituto da verificação. |
| Escopo, independência e promoção | `test_m7_math_attestation` e `amkl_attestation_integration` separam lema local, alvo correto e recibo de inspeção. `amkl_continuity_integration` verifica promoção, nova identidade e reuso. A regressão de programa registrado apenas verifica o hash do programa, e por isso aceita atestação com hashes de entrada e saída sem artefatos correspondentes. |
| Dependências, publicação e orçamento | Integrações incluem dependência ausente ou falsa, reabertura, concorrência, raiz após interrupção e revisão congelada. Em sonda real de biblioteca isolada, ENOSPC antes de staging do manifesto deixou raiz ativa vazia e uma nova chamada repetiu o Lean direto. A suite formal exercita replay sem retransmissão, overrun e ausência de recibo. O caso isolado de ENOSPC não mede queda de energia nem transfere essa repetição ao dispatcher M12. |
| Reuso projetado vs. conteúdo do termo | Lean aceitou `let unused : True := AMKL.AuditFirst\nTrue.intro` e registrou a constante como dependência. Isso valida ocorrência no termo armazenado. Uma prova independente do lema já está no corpo. A sonda de métricas também contou dependência do mesmo lote como reuso anterior. |
| Condição C e isolamento | Compilação dos **13** manuscritos em planos C para a semente 101. Todos tiveram zero reduções. A configuração não usa a semente, portanto as 39 células C herdam a mesma ausência. Em chamada direta do planejador, uma rota pronta para W31 já ativo produziu zero decisões adaptativas, enquanto a mesma rota atribuída ao W32 desativado no impacto produziu uma. O verificador `isolation` aceitou trio com comando de modelo alterado e `amkl.json` substituído na cópia. Ao substituir em memória o verificador por um retorno de sucesso, o teste existente falhou como esperado. Ele discrimina os campos declarados que testa. |
| Transferência da condição B | `plan` produziu `--amkl-cycles 2` mesmo para célula com transferência. `prepare` terminou com código 2. A guarda em `local_loopback_full_cycle.py:460–461` recusa transferências que não tenham um ciclo, antes de abrir a origem. A sonda usou uma referência intencionalmente inexistente e não gerou certificado. |
| Perturbação controlada do ambiente de `omega` | Uma cópia temporária do harness, com a captura de ambiente deslocada para depois da elaboração, admitiu a prova simples que a versão auditada rejeitou. O resultado original e o contrafactual são discriminados abaixo. A cópia nunca foi usada em uma admissão de produto. |
| HTTP controlado | M125 testa socket loopback, timeout, conexão cortada, corpos delimitados e respostas malformadas. Uma sonda com servidor simulado em namespace isolado recebeu o JSON dos adaptadores OpenRouter e Command Code, devolveu uso/modelo controlados e observou `RECONCILED`. O transporte da sonda interceptou o destino antes da rede e nunca abriu conexão com os hosts externos. |
| Invisibilidade do material reservado | `producer_view` consulta apenas o JSON público, e a preparação gera fonte isolada. `git ls-files experiments/amkl-corpus-v1/reserved` confirma que as soluções continuam no objeto publicado. Acesso ao checkout ou histórico dá acesso às respostas. |

Os logs detalhados e os inventários originais foram preservados junto à auditoria local.

## 4. Diagnóstico da integração M5–M13

1. **M5 e M6.** O planejador lê o par champion/vista certificada e converte reduções prontas em impacto sujeito ao saldo. M6 fixa tarefas, base, condição, vista e histórico limitado dos próprios papéis. Produtores W31–W33 emitem extratos. W21/W22 e S20 validam o escopo e os localizadores ficam ligados aos recibos aceitos. A criação de novas reduções pelos papéis ainda não chega ao índice operacional.
2. **Entre M6 e M7.** A aplicação do conhecimento local ocorre antes da construção e dos gates do challenger. Assim, um manuscrito travado em M7 pode deixar um resultado formal íntegro. O checkpoint de falha de gate reabre essa evidência para auditoria, mas não vira finalização científica nem origem de transferência. Esse comportamento preserva os freios do ciclo e limita a recuperação interproblemas.
3. **M7, M8 e M10.** A atestação Lean identifica o challenger avaliado, a afirmação e o pedido W22. O juiz tem veto e meta-revisão em ordem invertida; os relatórios e decisões são revalidados antes da atuação do finalizador. Compartilhar família de modelos pode correlacionar erros. O caminho local usa rótulos de modelo distintos para produção e júri, com revisores W21/W22 compartilhando a rota de produção. A revalidação do champion promove a evidência por identidade e usa os campos declarados pelos papéis para decidir quais afirmações transportar ou bloquear.
4. **M12 e M13.** Operações Lean e de inferência têm identidades tipadas distintas e compartilham tempo e parada. A composição dos custos não debita duas vezes a duração observada. M13 confere cobertura de tarefas, rotas, recibos, ledger, comandos formais e publicação. `verify_delivery` é auditoria de integridade das evidências locais. Identidade e consumo informados pelo servidor remoto precisam entrar no recibo canônico para ter a mesma garantia.
5. **Persistência e continuidade.** Visões só se tornam ativas por troca atômica da raiz depois de staging. Um mesmo ID de requisição formal reconciliado é recuperado pelo recibo. `transfer.py:40–54` limita a origem a tentativas auditadas de construção com lemas, proíbe transferências encadeadas e exige a origem ainda disponível. Essa política atende à transferência única do ADR-048. A sequência de acúmulo declarada pelo protocolo posterior exige uma política de cadeia.

## 5. Inferência, privacidade e orçamento

| Provedor/modalidade | O que foi verificado offline | Lacunas para uso real |
| --- | --- | --- |
| **Ollama local** | Cliente OpenAI-compatible em loopback, JSON Schema, limites conservadores de contexto e saída, cliente nativo para cenário local de recuperação, testes M12.5 em servidor simulado. Runner local usa rota e orçamento congelados e checa a lista de modelos no preflight. | Preflight e chamadas de modelo reais não foram executados. Exige pesos locais identificados por digest, renderização do template/saída aceitável e serviço sem encaminhamento à nuvem, pois Ollama também disponibiliza modelos de nuvem via loopback. [Documentação Ollama](https://docs.ollama.com/api/openai-compatibility) |
| **OpenRouter** | Endereço e formato bearer, roteamento com escopo remoto, request JSON Schema, reconciliação simulada e tratamento de falhas. | Compatibilidade estrita depende de modelo e upstream. O cliente não amarra `provider.require_parameters`, seleção/fallback de upstream ou identidade efetivamente servida ao recibo. [Structured Outputs](https://openrouter.ai/docs/guides/features/structured-outputs) |
| **Command Code Provider API** | Catálogo, prefixo oficial de Chat Completions e transporte/JSON simulados. Ativar capacidade estruturada exige reconhecimento explícito por configuração. | O manual confirma Chat Completions para os modelos compatíveis e descreve famílias atendidas por outra API. A conformidade estrita com cada schema, o modelo desejado e os campos reais de custo precisam de evidência própria. [Provider API](https://commandcode.ai/docs/provider) |
| **Integralmente local** | Caminho de ponta a ponta do runner com Lean real e inferência substituída, STOP/replay e nenhuma rota remota/monetária autorizada. | Escopo de piloto de uma tentativa conforme §9. |
| **Inferência integralmente remota + Lean local** | Componentes aceitam registry remoto e há exercícios offline do transporte, privacidade e orçamento. | O runner de AMKL recusa endpoint remoto e cobrança. Nenhuma entrada suportada levanta e audita o mesmo fluxo experimental com roteamento remoto autorizado. |
| **Híbrida** | `ModelRegistry`, `role_routes` e seleção por papel permitem alvos distintos. As APIs separam papéis produtores e jurados. | No runner publicado, papéis produtores/revisores compartilham um modelo e jurados/meta outro. A troca de provedor por configuração existe no núcleo de roteamento, mas não no entry point experimental. Independência do modelo servido e segregação do contexto por papel ainda precisam de teste ponta a ponta. |

`inference.py:1503–1659` valida schema antes da reserva para alvo estruturado, exige contexto materializado/hash-bound para remoto e credencial presente antes do despacho. `inference_backends.py` desabilita proxy e redirecionamento do cliente, limita o corpo, classifica 401/403, 408, 429, 5xx e envelope de erro. Timeout, queda de conexão, envelope inválido ou falha de persistência depois da admissão deixam a operação incerta. Saída lida e incompatível com o schema pode gerar recibo `schema_invalid` com uso reconciliado. Não há retry silencioso no mesmo ID e o catálogo põe `fallback_target=None`. Escalonamento de rota explícito tem autoridade própria. A detecção de contexto é ancorada em estimativas do cliente e não substitui contagem pelo tokenizer/renderização efetiva do provedor.

Os recibos carregam modelo **solicitado**, tokens, tempo e custo canônico. O custo com preço configurado vem da tabela local aplicada aos tokens, e `usage.cost` fica em log auxiliar quando o servidor o fornece. A mesma distinção vale para `served_model`, que fica fora do recibo. No teste simulado, ambos os provedores reconciliaram uma chamada bem formada com mudança no campo `model` informado, sem mudança no modelo do recibo. Isso demonstra compatibilidade do adaptador e insuficiência da trilha para verificar a identidade e o custo efetivos. A reconciliação de cobrança precisa explicitar valores desconhecidos e limites superiores conservadores.

**Complemento de implementação necessário para remoto e híbrido.** Usar uma entrada operacional comum que congele, via configuração, catálogo, rota por papel, contexto permitido, identidade imutável do modelo, comportamento de fallback, autorização e teto monetário. Arquivos de partida são `scripts/local_loopback_full_cycle.py`, `scripts/amkl_experiment.py`, `execution.py`, `inference.py`, `inference_backends.py`, `inference_providers.py`, `budget.py`, `delivery.py` e schemas de receipt/output. Contratos devem cobrir custo cotado, informado e reconciliado com moeda ou indisponibilidade, identidade efetiva de modelo/upstream, privacidade de contexto, recusa de dialeto incompatível antes do envio quando detectável e ambiguidade sem retry. Critério de aceitação offline: execução completa M5–M13 com upstreams simulados, combinações só remota e híbrida, cancelamento, 429, 401/403, timeout, mismatch de modelo, schema truncado, estouro monetário e recuperação sem duplicar. A validação operacional de um provedor e modelo concretos ficará sujeita a outro escopo autorizado.

## 6. Lean 4.28.0 e fidelidade matemática

| Construção | Lean direto com `import Lean` | Harness original | Formulação equivalente verificada |
| --- | --- | --- | --- |
| `by intro n; omega`, para `n ≤ n + 1`, com duas táticas em linhas distintas no teste | Aceita | A sintaxe inclui `omega`, mas a declaração é checada contra o ambiente capturado antes de elaborar, que não contém os auxiliares gerados nesta prova. O kernel reporta rejeição. Mover a captura na cópia experimental fez o mesmo caso passar, com `propext` e `Quot.sound`. | `fun n => Nat.le_succ n` |
| Reescrita `rw [← h]`, com `h : a = b` e alvo `b = a` | Aceita | A árvore inclui `token.«← »`, ausente da lista de sintaxe | `fun a b h => Eq.symm h` |
| `∃ (n : Nat), n = 0` | Aceita | A lista não inclui o nó `term∃_,_` | `Exists (fun n : Nat => n = 0)` |
| `5 % 2 = 1` e `2 ∣ (4 : Nat)` | Aceitas | Nós de notação não admitidos | `Nat.mod 5 2 = 1` e `Dvd.dvd (2 : Nat) 4` |

A lista branca de sintaxe, com parsing de **termos** escapados pelo Python, é uma fronteira justificável. Ela exclui comandos, metaprogramação fornecida pelo candidato, `run_tac`, `native_decide`, opções arbitrárias e imports vindos da proposta. Rejeitar as três notações testadas por forma de AST é conservador e deixa equivalentes expressáveis. A rejeição de `omega` tem causa operacional verificável no harness, com impacto sobre aritmética Presburger, recompensas de prova curta e comparabilidade entre modelos. Alterar genericamente para o ambiente pós-elaboração exige analisar quais declarações novas, macros e extensões de elaborador entram na superfície de confiança. O sucesso do caso simples não valida essa ampliação para todas as táticas.

O kernel verifica proposição fechada com `addDeclCore` em modo de checagem, após recusar metavariáveis, variáveis livres e `sorry` explícito. A coleta transitiva e o pós-processamento rejeitam `sorryAx` e axiomas fora de `{Classical.choice, Quot.sound, propext}`. A TCB inclui binário e runtime Lean, bibliotecas compiladas/imports fixados pelo operador, macros e táticas permitidas desse ambiente, harness, isolamento do host e os validadores Python. Sandbox nega rede, limita árvore visível, CPU, memória, recursão, heartbeats, tempo e saída. Fixar hashes e verificar metadata antes/depois reforça reprodutibilidade. A confiança do host e dos bytes importados continua uma premissa.

**O que cada vínculo prova.** `Proof.core` vincula texto formal, termo e dependências por SHA-256. O recibo formal liga exatamente os comandos, nomes, ambiente, política, versão do ciclo e reserva. M13 recompõe a entrada usando a prova do lote congelado e a ordem das dependências. O recibo M7 ainda vincula versão-base, árvore do challenger, afirmação, recibo W22, política e tipo elaborado. A via automática `attest_formal_claims` procura certificados do alvo auditado. A validação de baixo nível `_verify_lean` aceita recibos de ciclo anterior do mesmo run se ambiente, política e tipo coincidirem, e não reconstrói sozinha a escolha do certificado na publicação do alvo. Reuso de proposição idêntica pode ser válido. Se um recibo contém mais de uma declaração do mesmo tipo, a via automática escolhe a primeira e a trilha deveria apontar exatamente à declaração final que o M13 vinculou ao extrato. As garantias de origem exata e cobertura de texto dependem do chamador canônico e da revisão independente.

O kernel não julga equivalência com linguagem natural, completude da demonstração em TeX, novidade ou validade sob interpretação externa. O campo `fidelity_reviewer` é um identificador, e o código não prova que seu titular revisou o texto. A concordância de W21/W22/S20 vincula a decisão registrada sobre o escopo. Papéis distintos podem compartilhar o mesmo modelo. A decisão humana deve registrar enunciado, hipóteses, tipo elaborado e localização no manuscrito que de fato foi julgado. Em especial, uma mudança de hipóteses no challenger exige novo vínculo explícito. Um programa verificador ainda precisa de saída verificável conforme P1-05; seu hash sozinho atesta a identidade do arquivo.

## 7. Validade experimental

### Corpus e exposição

| Dimensão | Observação |
| --- | --- |
| Dificuldade declarada | 4 problemas de nível 1 (P01, P02, P05, P07), 5 de nível 2 (P03, P04, P06, P10, P13) e 4 de nível 3 (P08, P09, P11, P12). Os níveis são editoriais, sem calibração por custo ou taxa de solução do modelo. |
| Cobertura | 4 identidades algébricas, 3 problemas de potências e 6 de somas. Todos usam naturais/listas e o mesmo núcleo Lean. As 17 rotas de referência cobrem 13 alvos e podem repetir declarações auxiliares. Incluem alternativas P03/P04/P08/P13, conjunção de antecedentes P06 e sequências envolvendo P09. São suficientes para um smoke de integração e estreitas para estimar eficiência em matemática mais ampla. |
| Revisão dos enunciados | Comparei os 13 textos com os tipos Lean. Os limites das somas e a multiplicação por 2 estão corretos para P09–P13, incluindo divisão inteira explícita em P11. P08 depende da convenção de soma vazia para `n=0`, que `List.range 0` expressa. Registre a convenção no laudo de fidelidade. P12 inclui soma vazia para zero. A prova de uma identidade clássica no contexto fixado não demonstra novidade. |
| Viés do fragmento | O corpus condiciona elegibilidade ao fragmento do verificador. O README do corpus registra duas exclusões após tentativas de somas quadrática e cúbica e o recorte favorece termos bibliotecários conhecidos, provas pequenas e manipulação elementar. Separe, em nova versão, dificuldade matemática, dificuldade de formalização, restrição de gramática e custo computacional. |
| Vazamento | A preparação e `view` deixam as provas fora dos prompts gerados. As 17 soluções são rastreadas em Git em `reserved/reference-solutions.json`. O prefixo `reserved` não implementa controle de acesso. A exposição prévia de identidades clássicas nos dados dos modelos é plausível e não mensurável neste ensaio. Excluir o arquivo do ambiente produtor é condição de um piloto cego. Para transferência, usar novos alvos guardados fora do Git dos produtores. |

### Intervenções, réplicas e desfechos

- **A** mantém certificação Lean sem leitura ou retenção de lemas. É uma referência adequada para separar a aferição formal da memória. Usar a tag antiga como A removeria também mudanças de controle e auditoria.
- **B** retém e recupera lemas dentro da tentativa. O recurso de transferência funciona entre duas tentativas isoladas auditadas em fixture. O protocolo publicado não estabelece uma cadeia B entre problemas. **C** configura o modo adaptativo sem premissas a reativar. Após corrigir esses dois bloqueios, a comparação C−B deve verificar um evento de ativação com mudança observável de agenda que B não recebeu. O conjunto público já descreve famílias e dependências e deve permanecer igualmente disponível nos braços.
- **Contexto e custo.** Contexto recuperado extra é parte do tratamento B ou C e deve ter custo medido, inclusive elaboração de reduções, recuperação, tamanho e truncamento do prompt. `D` nos PDFs fixa quantidade de contexto, usa lemas válidos escolhidos sem relevância e conserva agenda e vista. O rótulo reservado no JSON descreve biblioteca externa e outro desenho. A/B/C pode estimar os efeitos totais definidos quando as intervenções funcionarem. A contribuição da relevância, descontado o volume, exige o D especificado.
- **Pareamento e ordem.** 101/102/103 e 7001/7002/7003 são rótulos pareados. Os adaptadores não transmitem `seed` e a ordem efetiva do júri começa sempre por A/B e depois B/A para cada uma das três especialidades. Os modelos dos papéis e do júri são placeholders no plano. Fixe pesos/versões, template, tokenizer, parâmetros de amostragem e limites e confirme os valores enviados/servidos em cada chamada. Quando a semente não for suportada, registre essa limitação e contrabalanceie a ordem cronológica dos braços/famílias entre blocos sem quebrar a topologia interna de dependências. A apresentação invertida controla parte do viés posicional. Ela não controla efeitos de sessão, cache, sequência ou correlação dos erros dos avaliadores.
- **Unidade e inferência estatística.** Uma série de problemas que compartilha K constitui um fluxo de descoberta, e os seus problemas não são réplicas independentes. Trate fluxos pareados como unidade de inferência, reporte os números por família e faça intervalos pareados com agrupamento por fluxo ou família compatível com o desenho. Pré-registre um tamanho de amostra para o tamanho de efeito pertinente. O desenho estendido gera 117 células, com apenas três rótulos de fluxo por condição. Esse número não sustenta sozinho um teste de superioridade. Separe construção e transferência, preserve resultados nulos e reporte as exclusões e falhas por motivo.
- **Contagem de chamadas.** O §14.7 do relatório anterior sugere cerca de nove chamadas por ciclo. No caminho que chega ao júri com W21, W22 e W31 despachados, os três jurados em duas ordens consomem seis chamadas e a meta-revisão consome outra. São ao menos dez nesse cenário, antes dos outros especialistas. Use o teto de preparação e registre separadamente previsão e consumo observado.
- **Medição e interrupções.** Fixe um desfecho primário, como certificação do tipo registrado dentro do teto de tempo da tentativa, com custos de todas as fases incluídos. Preserve também taxa de alvos, número de novos tipos certificados, reuso direto/transitivo de lemas admitidos antes da tarefa e ausentes de K inicial, lacunas reativadas/resolvidas, retenção após cada rejeição, custo por alvo e por fase, taxa de divergência de escopo, falhas e desacordo no júri. Os denominadores devem incluir todas as células planejadas para a análise por intenção de executar, com controles de elegibilidade e uma visão secundária de falhas operacionais. Recurso observado desconhecido deve aparecer como desconhecido. Curvas de custo acumulado precisam respeitar a fronteira entre construção e uso.
- **Lacuna de implementação das métricas.** `row_from_audit` marca reuso se a lista de dependências estiver preenchida. A norma exige tempo de aquisição e diferença de K inicial. Uma dependência do mesmo lote ou uma ocorrência descartável no termo é suficiente para inflar a interpretação de eficiência. A CLI `metrics` recebe linhas JSON, sem reconciliação com o censo de células, tentativas e auditorias. Interrupção sem auditoria projeta somente chamadas e tokens e inicializa os outros campos com zero. Contrastes de pares presentes são descritivos, sem intervalo e sem garantia de inclusão das células previstas. Conservar os recibos e atestar os IDs e as visões anteriores permite calcular a métrica normativa.

## 8. Registro de problemas e critérios de correção

P0 identificaria falha crítica bloqueante. A evidência reunida não mostrou admissão pelo kernel de uma demonstração inválida no ambiente auditado, nem corrupção da vista ativa nas falhas exercitadas. Os bloqueios encontrados são P1 nas modalidades abaixo.

| ID e prioridade | Local e reprodução | Impacto | Proposta e aceitação |
| --- | --- | --- | --- |
| **P1-01 — Tratamento adaptativo ausente** | `scripts/amkl_experiment.py:137–150`, `amkl/operational.py:371–401`. Gerar planos C para os 13 problemas e inspecionar `amkl.json`. O vetor de reduções é vazio em todos. | O contraste C−B não testa o efeito de reativar a agenda. | Pré-registrar reduções condicionais executáveis e apropriadas ao corpus, controlar sua exposição aos produtores e registrar origem. Definir como uma rota pronta modifica o trabalho de um papel já ativo ou atribuí-la a um papel cuja ativação possa mudar. Exigir fixture C que resolve todas as premissas, publica evento e muda agenda em relação a B, com controle de orçamento e nenhuma reativação prematura. |
| **P1-02 — Transferência e cadeia incompatíveis** | `scripts/amkl_experiment.py:226–232` sempre envia dois ciclos, `scripts/local_loopback_full_cycle.py:460–461` exige um para transferência, e `amkl/transfer.py:36–54` recusa origem que já importou outra. Sonda com configuração de transferência retorna 2 antes de abrir a origem. | O acúmulo interproblemas fica interrompido e ignorar a origem altera o tratamento. | Escolher entre construção auditada seguida de transferência única e cadeia auditada. Fixar cronograma/ciclos equivalentes para A/B/C. Exercitar três tarefas no runner, incluindo falta de lema, rejeição global, origem adulterada e impossibilidade de importação cruzada. |
| **P1-03 — Isolamento material sem verificação dos bytes do tratamento** | `scripts/amkl_experiment.py:239–270,372–410`. Alterações no modelo do comando e nos bytes de `amkl.json` preservam o resultado de `isolation` quando os campos declarados permanecem iguais. | Configuração, corpus, pesos, cotas e fontes diferentes podem produzir comparação declarada como pareada. O run local congela seus hashes, mas o auditor experimental não os compara entre braços. | Identificar modelo/artefatos/rotas reais pré e pós-despacho, reabrir planos e tentativas, confirmar hashes e conciliar o censo das células. Testar alterações separadas em PDF, configuração, saída, custo, semente e origem. |
| **P1-04 — Runner remoto/híbrido e identidade efetiva** | `scripts/local_loopback_full_cycle.py:585–595,1268–1286` e `inference.py:1596–1643`. O runner recusa remoto. Sondas HTTP com modelo servido diferente fecharam `RECONCILED` retendo no recibo só o solicitado. | Remoto e híbrido não têm caminho experimental suportado com controle de custo, identidade e privacidade do modelo efetivo. | Implementar os contratos do §5 e exercitar com servidores simulados antes de solicitar qualquer inferência real. Confirmar privacidade, nenhum fallback indevido e custo auditável em cada modalidade. |
| **P1-05 — Método de recálculo atestado por identificação de arquivo** | `math_attestation.py:208–221`, ADR-049 item 4, `test_m7_math_attestation.py::test_registered_program_is_rehashed_by_the_gate`. O teste aprovado fornece dois hashes constantes sem artefatos de entrada e saída. O código apenas relê o programa e confere seu digest. | Método de programa anunciado como verificação independente pode aprovar sem cálculo observável. Fora do caminho Lean estrito, a política de qualidade precisa de execução/evidência independente verificável. | Para o piloto local, congelar política exclusiva de Lean para a afirmação, com programa e revisores genéricos vazios e laudo humano de fidelidade. Para habilitar programas, exigir execução isolada/autorizada ou recibo autenticado com bytes, saída, conclusão e vínculo ao challenger e W22. Teste negativo obrigatório para ausência de entrada, erro, resultado falso e troca de candidato. |
| **P1-06 — Evidência de reuso e custos insuficiente para a comparação** | `scripts/amkl_experiment.py:273–309,318–369`, `amkl/operational.py:743–753`. Reuso do mesmo lote e custo parcial na interrupção são reproduzíveis. Consolidação aceita o subconjunto fornecido. | Estimadores do protocolo podem favorecer retenção nominal, omitir falhas ou subestimar custos. | Exportar a partir de registros M13/M12 e plano, distinguir prova, ocorrência no termo e aquisição anterior, incluir tempo real e faltantes, e exigir cobertura pareada do censo. Testar reuso dentro do lote, dependência anterior e interrupção antes/depois da reconciliação. |
| **P2-01 — Restrição desnecessária de expressividade para parte da matemática** | `amkl/Verify.lean:16–54,106–124`. Sondas de AST e ambiente em §6. | Exclui provas usuais, condiciona a seleção do corpus e desperdiça orçamento com rejeição de notações. | Permitir formas específicas após ensaios de AST, preservar checagem de novos auxiliares pelo kernel, testar caso positivo e negativos com axiomas/sorry, congelar nova identidade do ambiente e recertificar corpus. |
| **P2-02 — Memória auxiliar e busca de aplicação incompletas** | `amkl/search.py:114–209`. `record_investigation` sem chamador operacional. Busca exata pode perder uma premissa instanciável. `coverage=True` não é usado pela agenda. | Cobre somente uma subseção do hipergrafo teórico, com priorização declarada e sem garantia de exploração. | Medir recall em rotas de fixture, preservar falhas e refutações com orçamento e contexto, validar instanciações pelo kernel e estabelecer cobertura periódica limitada. |
| **P2-03 — Continuidade sem conferência semântica do texto** | `claim_revalidation.py:119–135,154–198` e `math_attestation.py:231–265`. O código usa efeitos declarados, carrega texto e localizador anteriores e revalida os vínculos de promoção. | Uma mudança de texto, escopo, seção ou hipótese omitida na proposta pode deixar o catálogo desatualizado ou insuficiente. | Identificar as afirmações de cada árvore efetiva, registrar correspondência e mudanças revisadas, recusar aprovação herdada se o tipo do novo enunciado ou a base de hipóteses mudar. Testar alteração e remoção no TeX. |
| **P2-04 — Lacunas de recuperação direta e diagnóstico de grafo** | `amkl/library.py:328–403,413–420`. ENOSPC antes da preparação do manifesto deixou o ponteiro intacto, com repetição do Lean direto. Falta de dependência, ciclo ou rejeição podem convergir no mesmo motivo. | Visibilidade consistente observada, com custo de nova checagem em uso direto sem ledger e triagem limitada das pendências. | Persistir estado de estágio recuperável com identidade formal e autoridade, distinguir causas no grafo e cobrir os dois lados da troca de raiz com falha injetada. |
| **P2-05 — Corpus estreito e soluções acessíveis pelo Git** | `experiments/amkl-corpus-v1/`, manifesto e `git ls-files`. | Ameaça validade externa e cegueira em ambiente que monte checkout completo. Torna-se bloqueante para reivindicar transferência cega neste corpus com acesso dos produtores ao histórico. | Ambiente de produção com somente material público e holdout independente fora do histórico acessível. Pré-calibrar classes de dificuldade e incluir problemas com estrutura e dependências diversas. |
| **P3-01 — Controle de relevância e migração** | `protocol.json:64–70`; `amkl/library.py:453–503`. | D é opcional para o piloto operacional. É necessário para atribuir efeito à seleção por relevância sob contexto igual. Migração entre ambientes segue como trabalho separado. | Especificar D de acordo com T §8 e C §9. Para migração, provar mapeamento explícito, revalidar no destino e preservar histórico e fila de revisão. |

## 9. Parecer e plano de piloto

### Resultado dos critérios de aceitação

| # | Critério | Resultado |
| --- | --- | --- |
| 1 | Fidelidade normativa suficiente | Satisfeito no núcleo de admissão local delimitado. Divergências de adaptação, cadeia e métrica bloqueiam o protocolo comparativo. |
| 2 | Regressão integral | 651 aprovados, uma exceção histórica M6, zero falhas no HEAD publicado. |
| 3 | Integrações Lean real | 24 aprovados em Lean 4.28.0, com reprodução do corpus e do exemplo Mathlib. |
| 4 | Contratos críticos AMKL | Validade formal, raízes, orçamento e preservação local com evidência positiva. Reuso longitudinal, cadeia e revisão semântica ainda parciais. |
| 5 | Independência formal e produção/júri | Satisfeito para kernel com ambiente fixado e política atestada Lean. Métodos de programa e cobertura semântica têm limites. |
| 6 | Reconciliação | Satisfeito para os recibos formais e de inferência simulada auditados. Cobrança comercial, modelo servido e métricas de tentativas interrompidas ainda parciais. |
| 7 | Isolamento | Raízes independentes observadas. Isolamento dos tratamentos A/B/C permanece aquém do critério. |
| 8 | Persistência e continuidade | Publicação transacional e continuidade no mesmo run exercitadas; cadeia planejada e certos cenários de queda permanecem bloqueados ou não medidos. |
| 9 | Provedores offline | Transporte e contratos controlados exercitados. JSON Schema estrito real e cobertura ponta a ponta remota/híbrida continuam pendentes. |
| 10 | Viés aceitável ao objetivo específico | Corpus serve a um ensaio operacional estreito. Protocolo v1 tem fatores de confusão para comparação científica. |
| 11 | Fronteira Lean identificada | Satisfeito no ambiente auditado com restrições e equivalentes reproduzidos. |
| 12 | Rastreabilidade | Matriz, sondas, testes, referências e inventário desta auditoria. |

**Ollama local — CONDITIONAL GO.** Um piloto de operação pode testar se um resultado fechado é certificado, preservado e auditado sob limites reais em um ciclo. A aprovação técnica fica condicionada a manifesto novo e congelado, confirmação de modelos e pesos locais sem acesso à nuvem, revisão humana da formalização e dos limites de intervenção, material reservado fora da vista do produtor, verificador Lean como única certificação matemática e autorização específica do mantenedor. Produção e júri devem usar modelos distintos. O escopo exclui transferência e a mensuração do efeito de reativação.

**Remoto — NO-GO.** O cliente HTTP está exercitado offline em dois endpoints de catálogo, mas o caminho operacional publicado recusa inferência remota. Modos estruturados, identidade efetiva e custo auditável precisam dos contratos e testes do §5.

**Híbrido — NO-GO.** A especificação de rotas por papel é possível no núcleo. A combinação de provedores com verificação local e a matriz de independência/privacidade não foram incorporadas ao runner experimental auditado.

**A/B/C — NO-GO.** P1-01 a P1-03 e P1-06 impedem atribuir os resultados aos tratamentos. Fixar apenas o número de réplicas não resolve as intervenções ausentes, a incompatibilidade de ciclos e a cobertura incompleta das métricas.

### Piloto operacional proposto, sujeito à autorização

| Item | Protocolo proposto |
| --- | --- |
| Objetivo | Uma tentativa local no modo parcial, com P02, identidade do quadrado de uma soma de naturais, ou uma formalização pública equivalente revisada antes de congelar. P02 tem um enunciado único verificável e domínio pequeno. O piloto mede certificação e registro de uma admissão, com ou sem aprovação do challenger. |
| Preparação | Checkout isolado, fontes públicas, identidade inédita, biblioteca vazia, sem transferência, modo atestado com uma única formalização revisada e revisor humano responsável pela correspondência. Confira se o material reservado e histórico de outras tentativas estão fora das vistas dos produtores. |
| Seleção dos modelos | Um modelo local que respeite JSON Schema e gere termos no fragmento aceito, outro modelo local distinto para júri/meta. Fixar versão/digest, template, quantização, tokenizer e janelas. Verificar que a janela comporta o maior corpo serializado, schema e saída sem truncamento. Registrar precedência entre capacidades e desempenho de custos. |
| Orçamento e ciclos | 1 tentativa e 1 ciclo, concorrência 1, até 22 chamadas, 120.000 tokens descontados do mesmo teto e 3.600 s de tempo com Lean orçado em comum, limite de 60 s por operação Lean na configuração do corpus e custo externo zero. São tetos conservadores compatíveis com o runner, a serem autorizados explicitamente. Sem retries ou extensões. |
| Sucesso operacional | O status e a disposição ficam íntegros, as decisões correspondem aos bytes julgados, os recibos Ledger/M13 fecham e o resultado do kernel para P02 é reproduzível se houver prova bem sucedida. Um desfecho científico negativo é registrável. Retenção de lema com `REJECT` ou gate fechado é um sucesso do canal local quando os vínculos forem íntegros. |
| Interrupção | STOP, deadline, orçamento, reserva incerta/admitida sem recibo, erro de integridade, modelo efetivo inesperado, evidência matemática faltante ou contexto sem capacidade encerram ou congelam a tentativa conforme o estado. Preservar evidência parcial e classificar a causa. |
| Evidências | Hashes do commit, fontes, configuração, toolchain, modelos e views, política de escopo revisada, alvos e termos Lean, raízes/recibos formais, ledger, decisões de rota, recibos de inferência, resultados de gates, W22 e júri, evento terminal, auditoria M13 e tempo por fase. Relatar taxa de sucesso de 0/1 ou 1/1, custo observado e desconhecidos. A representatividade e a superioridade científica serão objeto de outro desenho. |

## 10. Estado final e reprodução dos achados

HEAD e `feature/amkl` local/remota em `0fb21d471d089a25eea5e7a24d0cc71bb89154b0`. `main` local/remota e a tag `amkl-experimental-base` em `5e35ef966b1c004f2fcd6227632ced590d0ce6d7`. A única mudança no checkout principal é este arquivo Markdown local, sem stage, commit ou publicação. Histórico, backups, fontes originais e evidências anteriores foram preservados. Nenhuma inferência real, chamada paga ou execução piloto ocorreu.

Para reproduzir C vazio, execute `scripts/amkl_experiment.py plan --condition C` com uma célula de cada problema em diretórios distintos e confira `reductions` em cada `amkl.json`. Para testar os metadados de isolamento, altere só o comando de preparação no `plan.json` ou os bytes do `amkl.json` de uma célula descartável, mantendo os hashes declarados. Compare o resultado de `isolation` com a árvore efetiva. Para reproduzir a incompatibilidade de ciclos, gere uma célula com semente de transferência de fixture válida ou passe uma referência sintética deliberadamente ausente em `plan(…, transfer=…)`. Inspecione `prepare_command` e invoque apenas `prepare` na cópia isolada. Essa fase precede preflight e despacho de inferência.

Para reproduzir os casos Lean, use as proposições da tabela da seção 6 em arquivos temporários com `import Lean` e compare com `LeanVerifier.verify([Proof(...)])` na mesma toolchain. Qualquer variante do harness para confirmar a causa de `omega` é um contrafactual isolado, fora da política certificadora do commit. O inventário e as saídas completas destes exercícios são locais à auditoria.

<details>
<summary>Inventário dos 71 arquivos entre a tag e o commit auditado</summary>

A marca arquivo adicionado. M marca arquivo modificado.

```text
A  .env.example
M  .prime/agent/skills/article-loop/pyproject.toml
A  .prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean
A  .prime/agent/skills/article-loop/src/article_loop/amkl/__init__.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/formal_execution.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/formal_receipts.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/library.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/metrics.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/operational.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/search.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/timing.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/transfer.py
A  .prime/agent/skills/article-loop/src/article_loop/amkl/verification.py
M  .prime/agent/skills/article-loop/src/article_loop/budget.py
A  .prime/agent/skills/article-loop/src/article_loop/claim_revalidation.py
M  .prime/agent/skills/article-loop/src/article_loop/delivery.py
M  .prime/agent/skills/article-loop/src/article_loop/evaluation.py
M  .prime/agent/skills/article-loop/src/article_loop/execution.py
M  .prime/agent/skills/article-loop/src/article_loop/gates.py
M  .prime/agent/skills/article-loop/src/article_loop/inference.py
M  .prime/agent/skills/article-loop/src/article_loop/inference_backends.py
A  .prime/agent/skills/article-loop/src/article_loop/inference_providers.py
A  .prime/agent/skills/article-loop/src/article_loop/math_attestation.py
M  .prime/agent/skills/article-loop/src/article_loop/observability.py
M  .prime/agent/skills/article-loop/src/article_loop/orchestrator.py
M  .prime/agent/skills/article-loop/src/article_loop/synthesis.py
M  AI_CONTEXT.md
M  PLANS.md
M  config/schemas/budget-event.schema.json
A  config/schemas/formal-receipt.schema.json
A  config/schemas/math-evidence-attested.schema.json
A  control/amkl_attestation_integration.py
A  control/amkl_continuity_integration.py
A  control/amkl_corpus_integration.py
A  control/amkl_lean_integration.py
A  control/amkl_mathlib_example.py
A  control/amkl_operational_integration.py
M  control/m13_fixture.py
A  control/test_amkl.py
A  control/test_amkl_corpus.py
A  control/test_amkl_experiment.py
A  control/test_amkl_formal_budget.py
A  control/test_claim_revalidation.py
M  control/test_contracts.py
A  control/test_inference_providers.py
M  control/test_local_loopback_full_cycle.py
M  control/test_m1251_dual_execution.py
M  control/test_m131_routed_evaluation.py
M  control/test_m13_system_delivery.py
A  control/test_m7_math_attestation.py
M  control/test_m7_synthesis_gates.py
M  control/test_m8_evaluation.py
M  docs/AI_HISTORY.md
M  docs/ai_sessions.jsonl
M  docs/ai_snapshot.json
M  docs/decisions.md
A  docs/relatorio-amkl.md
A  docs/relatorio-prontidao-experimental-amkl.md
A  experiments/amkl-corpus-v1/MANIFEST.json
A  experiments/amkl-corpus-v1/README.md
A  experiments/amkl-corpus-v1/public/problems.json
A  experiments/amkl-corpus-v1/reserved/reference-solutions.json
A  experiments/amkl-corpus-v1/schemas/problems.schema.json
A  experiments/amkl-corpus-v1/schemas/reference-solutions.schema.json
A  experiments/amkl-corpus-v1/validation/lean-core-v4.28.0.json
A  experiments/amkl-protocol-v1/protocol.json
A  scripts/amkl.py
A  scripts/amkl_corpus.py
A  scripts/amkl_experiment.py
M  scripts/local_loopback_full_cycle.py
```

</details>
