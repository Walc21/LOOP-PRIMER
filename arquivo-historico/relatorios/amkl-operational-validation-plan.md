# Plano de validação operacional da AMKL

**Proposta de 8 de dezembro de 2026.** Base local `feature/amkl`, HEAD `4eb022940b7467eeb32101defdc3c5f091bd19cd`, com as alterações locais da Fase 2.7. Este plano usa P1, P2 e P3 para perfis de validação. P02 é o identificador do problema do corpus.

**Recomendação:** um único ciclo P1 de P02 em Ollama local, com `qwen2.5-coder:3b` na produção e `maternion/spark-x2.5-heretic:4b-q6_K` no júri e na meta-revisão. Os dois modelos e o executável foram verificados em disco. A configuração compilou com o runner existente. O despacho permanece em **NO-GO** até aprovar a custódia da resposta bruta, verificar a implantação local e autorizar o plano exato por SHA-256. No planejamento, não houve inferência, sondagem de endpoint, preparação de tentativa P02 nem mudança de contrato. [Manifesto anterior de P02](amkl-fase-05.md#5-manifesto-proposto--piloto-operacional-local-p02) · [ADR-062, Fase 2.7](amkl-adr-062.md#fase-27--admissão-assinada-e-limites-de-inferência)

## 1. Matriz de requisitos

A classificação separa a garantia da implementação que a fornece. Quando um controle experimental também é exigido pelo contrato vigente, ele permanece obrigatório até uma decisão formal. Um perfil operacional jamais autoriza ignorar um gate.

| Categoria | Requisito | Justificativa e consequência |
| --- | --- | --- |
| A | Tipo de P02, fidelidade e certificação Lean | Congelar o texto, a declaração, a âncora e a árvore de fonte revisada. Exigir tipo elaborado idêntico, ambiente Lean 4.28.0, sem Mathlib e apenas axiomas permitidos. Sem isso, a prova não certifica a afirmação registrada. |
| A | Admissão de conhecimento e preservação do manuscrito | Validar escopo e proveniência, com revisões exigidas e gates M7. O MERGE canônico mantém a autoridade sobre challenger e champion. `NO_OP`, revisão sem objeto e um lema rejeitado têm desfechos distintos. Sem essa trilha, perde-se a evidência de publicação e retenção. |
| A | Saída estruturada e validação canônica | Projetar schema quando o dialeto exigir e revalidar pelo schema oficial e pela semântica M6/M8. Truncamento, chaves duplicadas e formato inválido conservam seu desfecho técnico. Uma chamada HTTP bem-sucedida sozinha não estabelece conformidade. |
| A | Isolamento de dados e júri cego | Limitar vistas por papel, manter soluções, histórico e custódia fora do alcance e respeitar fluxo cego M8. Exigir ingresso autorizado, destino fixo e ausência de fallback. Sem esse isolamento não se pode atribuir a solução ao conteúdo permitido nem assegurar confidencialidade. |
| A | Autorização e limites | Vincular autorização humana ao backend, dados, teto efetivo de saída, tokens, tempo, chamadas, concorrência, custos e hash do plano. Manter STOP, zero reenvio de chamada admitida e falha fechada diante de divergência de identidade ou reserva incerta. |
| A | Proveniência e recibos | Conservar M12, M13, ledger, hashes, estado e identidade observada. Preservar também a resposta bruta exigida para este piloto, com acesso restrito e sem realimentação. Uma lacuna de evidência fica explícita e impede concluir o que depender dela. |
| A/B | Modelos e grupos disjuntos entre produtores e avaliadores | É regra vigente do ADR-055 e permanece em P1. Família de modelo é um controle de desenho. Dois grupos distintos preservam a separação configurada e não demonstram independência estatística de erros. Repetições de três jurados com o mesmo modelo não equivalem a três famílias independentes. |
| B | Independência de quotas | É necessária para atribuir diferenças de disponibilidade ou restrição a um braço sem interferência entre braços, quando o desenho fizer essa alegação. Uma franquia compartilhada pode correlacionar falhas e favorecer a ordem de execução. Em P1 local, a restrição observável é de hardware e do ledger, sem quota remota. |
| A/B | Identidade material e força da atestação | Exigir identidade suficiente para a rota. No Ollama, manifesto e camadas verificados, armazenamento vinculado ao daemon e modelo retornado preservam a identidade operacional na base de confiança do operador. Uma identidade de pesos atestada por terceiro suporta alegação mais forte. Sem ela, nenhuma conclusão sobre pesos remotos ou variante de raciocínio servida. Quando OmniRoute é usado, a política assinada do ADR-062 continua requisito de admissão. |
| B | Latência, custo e capacidade comparáveis | Comparações requerem cargas, janela, versão, quantização, templates, hardware, disponibilidade e fronteiras de medição documentados. Normalizar moeda, incluir recursos e separar custo observado de estimativa. Um piloto mede o seu próprio processo, com lacunas quando a medição falhar. |
| B | Controle de variáveis, ordem e exposição | Fixar estimando, unidades, condições e métricas. Usar censo integral, balancear ordem, manter dados faltantes, documentar exposição e pré-registrar testes e amostra. P02 é público e clássico. Um resultado positivo não mede descoberta inédita, transferência ou efeito causal do reuso. |
| C | Gateway, porta, protocolo e evidência de transporte | Ed25519 no `OPTIONS`, conexão TCP vinculada, ponte de namespace, headers e campos nativos implementam garantias do OmniRoute. O transporte local já tem catálogo fechado, digest, controle de saída e recusas próprias. A equivalência depende da ameaça e da evidência exigida pela conclusão. |
| C | Campos e mecanismos do provedor | `max_tokens`, `num_predict`, `response_format`, projeções e habilitação de geração variam por transporte. Limitar efetivamente a geração e validar o documento são garantias A. Um timeout, um log local ou um teto só no ledger não substitui o limite do endpoint. |

O P1 proposto preserva os ADRs 055–062. A prova continua no contexto do Lean fixado pelo ADR-058. O pipeline de extração e as condições W21/W22 seguem os ADRs 057 e 059. Saída rejeitada e consumo incerto seguem o ADR-060. O ADR-061 rege a alternativa remota. O ADR-062 continua aplicável integralmente a qualquer seleção OmniRoute. [Decisões 055–062](../../docs/decisions.md#adr-055--inferência-por-papel-no-runner-amkl) · [Validade do desenho A/B/C](../../docs/amkl-fase-04.md)

## 2. Perfis e alterações formais

| Perfil | Compatibilidade e papel | Conclusão permitida | Condição para adoção |
| --- | --- | --- | --- |
| **P1 · Piloto operacional** | O runner configurável já executa uma tentativa de um ciclo e aceita `partial` com biblioteca inicialmente vazia. Preserva todos os gates aplicáveis, disjunção de grupos e autorização. | Capacidade observada de completar o fluxo no ambiente registrado. Certificação e disposição editorial analisadas separadamente. | Registrar o escopo P1 no plano da tentativa. Aprovar a captura adicional antes da implementação. Nenhuma mudança nos critérios matemáticos. |
| **P2 · Experimento controlado** | O harness já registra plano, identidade e medidas. O controle necessário depende da hipótese. Reusar o mecanismo material de registro quando couber no seu protocolo. | Resultado delimitado pela população, pelo desenho, pelos controles e pelo regime de custo testados. | Protocolo novo ou versionado antes da coleta, com hipótese, desfecho, unidade, orçamento, controles, tratamento de perdas e tamanho de amostra. Alterar o registro ou o código apenas se o desenho exigir e após autorização. |
| **P3 · Comparativo A/B/C** | Usar o censo e os contratos atuais. A separa o efeito da base sem biblioteca, B habilita retenção e recuperação, C acrescenta agenda adaptativa. Manter linhagem, auditoria e janelas dos fluxos. | Contrastes pareados nas condições registradas. Inferência confirmatória exige amostra planejada e uma interpretação compatível com as lacunas e a exposição. Uma dependência formal não dá efeito causal por si só. | Preservar censo, condições e ordem registradas. A avaliação ampla ainda depende do fechamento dos limites de métricas e do confinamento do holdout em produção. Mudanças no desenho exigem protocolo próprio. |

P1 usa o modo `partial` existente sem campo `experiment`. Não registra P02 como uma célula isolada do braço B. Um veto ou uma rejeição de manuscrito pode coexistir com um certificado válido, desde que o M13 confirme a trilha correspondente. [Modos e configuração do runner](../../.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py) · [Riscos e escopo das medições](amkl-fase-05.md#4-p1-06-e-p2-05--limites-de-medição-e-de-desenho)

## 3. Backends avaliados

A disponibilidade em disco foi verificada localmente. Disponibilidade de conta, saldo, permissões privadas, compatibilidade com os schemas atuais e capacidade de completar um ciclo permanecem desconhecidas para os serviços que não foram consultados. As referências externas são documentações e catálogos públicos.

| Backend | Disponibilidade, autorização e custo | Geração, teto e identidade | Ajuste ao runner e decisão |
| --- | --- | --- | --- |
| **Ollama local** | Executável e dois modelos já instalados. Não requer conta, quota remota ou compra de API. Custo externo de inferência USD 0. Energia e tempo da máquina permanecem custos locais. | Ollama documenta schema estruturado, teto nativo e catálogo com digest. O runner configurável usa `response_format` e `max_tokens` em Chat Completions. A projeção efetiva e o desempenho dos dois modelos ainda precisam de verificação autorizada. | **Escolhido.** Catálogo local e digest pínavel já existem. Requer daemon dedicado e confinado, checagem de contexto e captura bruta de P1. [Saída estruturada](https://docs.ollama.com/capabilities/structured-outputs) · [Compatibilidade OpenAI](https://docs.ollama.com/api/openai-compatibility) · [Catálogo](https://docs.ollama.com/api/tags) |
| **Command Code Provider API** | API oficial para uso programático da assinatura e variantes promocionais documentadas. O catálogo anuncia `glyph-cluster:free` promocional com até 1.000 chamadas por dia. Essa oferta, por si só, não fornece dois grupos de modelos. Plano, saldo e custo incremental do usuário pendentes. Mesmo com créditos, debitar uso no ledger conforme o contrato vigente. | Documenta Chat Completions e `max_tokens`. Mensuração é declaração do serviço. Qualidade para Lean, schema estrito, upstream efetivo e quota disponível para dois grupos não foram confirmados. A opção ZDR oficial pode alterar roteamento e preço. | **Alternativa remota mais próxima por adaptação.** O preset existe. Exige autorização, dois modelos fixos de grupos disjuntos, teste de formato e identificação do destino e preço. Sem essas provas, NO-GO. [Provider API](https://commandcode.ai/docs/provider) · [Preços e limites](https://commandcode.ai/docs/resources/pricing-limits) |
| **OpenRouter direto** | API programática, preset existente e catálogo com variantes `:free`. A tabela pública informa 20/min e 50/dia na faixa inferior, com capacidade adicional dependente da conta e do upstream. Nenhuma compra necessária para a tabela inferior. | Modelo explícito e seleção de provedor com parâmetros obrigatórios e sem fallback. Para cada rota, provar preço USD 0, suporte a schema e limite, política de dados e capacidade de gerar resposta útil. Modelo e provedor observados são declarações do serviço. | **NO-GO gratuito com os IDs usuais hoje.** O compilador AMKL recusa `:` em IDs OpenRouter, inclusive `:free`. Não trocar o ID pela variante paga nem usar o seletor automático. Para usar a alternativa, achar ID canônico sem sufixo com preço zero verificável e provedor fixo demonstrado, ou propor alteração estreita ao ADR-061. [Limites](https://openrouter.ai/docs/api_reference/limits) · [Roteamento](https://openrouter.ai/docs/guides/routing/provider-selection) · [Exemplo de variante gratuita](https://openrouter.ai/qwen/qwen3-coder%3Afree) |
| **Gemini Developer API oficial** | Uso programático por chave do projeto Google AI Studio. Camada gratuita por modelo/projeto, sujeita a RPM, TPM, RPD e condições de tratamento de dados. A tabela pública indica uso de conteúdo para melhoria na faixa gratuita. Quota e permissões reais não examinadas. | Suporta saída estruturada em modelos elegíveis e controle de saída pelo parâmetro nativo. Modelo e medição declarados pelo provedor. Ainda exigiria uma segunda família para o júri sob o ADR-055. | **Reserva, NO-GO imediato.** Sem preset direto neste checkout. Exige catálogo novo ou rota oficial admissível já catalogada, aceite da política de dados, orçamento verificado e teste focado. [Preços e dados](https://ai.google.dev/gemini-api/docs/pricing) · [Quotas](https://ai.google.dev/gemini-api/docs/rate-limits) · [Schema](https://ai.google.dev/gemini-api/docs/structured-output) |
| **OpenAI API Platform com crédito existente** | Uso programático oficial. Preços por token. Assinaturas elegíveis podem ativar créditos em uma organização vinculada. Elegibilidade, saldo, teto de cobrança e acesso aos modelos desta conta seguem desconhecidos. | Há modelos com schemas estruturados e teto em API. Precisam ser fixados e verificados no catálogo e na resposta para o perfil proposto. Também exigiria uma segunda família disjunta no fluxo. | **Reserva, NO-GO imediato.** Sem preset direto atual e sem autorização para custo adicional. Qualquer reaproveitamento de crédito depende da conta e dos limites verificáveis. [Créditos elegíveis](https://developers.openai.com/api/docs/guides/chatgpt-api-credits) · [Preços](https://developers.openai.com/api/docs/pricing) |
| **OmniRoute, dupla Luna da assinatura ChatGPT** | Há respostas históricas e caminho programático oficial de assinatura para integrações elegíveis. As respostas não atestam permissão da instância, quotas ou disponibilidade atual. | A interface da assinatura exclui `max_output_tokens`. O executor instalado elimina também os aliases de Chat Completions. A entrada ativa não responde com a política assinada. | **NO-GO.** Viola o requisito A de teto de saída e falha na admissão do ADR-062. A correção de referência Antigravity da Fase 2.7 não resolve Luna. [Limitações oficiais](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) · [Evidência local](amkl-adr-062.md#fase-27--admissão-assinada-e-limites-de-inferência) |
| **OmniRoute, Antigravity via credencial da assinatura** | O Google permite interfaces e harness oficiais em usos suportados e veda empregar credenciais de assinatura como proxy bruto de inferência de terceiros. | O patch local demonstrou transporte com teto em upstream sintético. Isso não concede autorização de uso, comprovação de quota ou execução em modelo real. | **NO-GO.** Para acesso oficial direto aos modelos Gemini, avaliar a API de desenvolvedor com credencial própria. [FAQ do Google Antigravity](https://antigravity.google/docs/faq/) |

## 4. Configuração proposta de P02

| Campo | Valor a congelar no plano |
| --- | --- |
| Problema | P02, `AMKL.SqSum`. Usar unicamente o registro público e o texto original. Gerar a cópia PDF/ZIP do enunciado com o gerador existente, sem prova ou referência resolvida. Preservar os originais e hashear as cópias. |
| Tipo e ambiente | `∀ (a b : Nat), (a + b) * (a + b) = a * a + 2 * (a * b) + b * b`. SHA-256 UTF-8 sem quebra final `62620d97162a5eb43bc9f7a8a4eeaeda3d6b663b8c4c0bb04c3623df179f0143`. Ambiente Lean `a60d553db6e868dee1a37f5b6c329d88d2cd35c1e2f8d619b3ede0250216184a`, 60 s por operação, imports vazios. |
| Fonte e política matemática | Página 1, seção `thm:main`, âncora `latex-source/paper.tex`. `source_claim` explícito, alvo W31 com `claim: "$source"`, `mode: attested` no M7, laudo de fidelidade de revisor humano identificado, vinculado aos hashes das árvores revisadas. `programs=[]` e `human_reviewers=[]` para aprovações externas. |
| Ciclo | Um ID inédito, raiz absoluta fixa, `partial`, biblioteca inicialmente vazia, sem `transfer`, `experiment` ou reduções adaptativas. Sem artefatos históricos nas vistas. `--amkl-cycles 1`, sem `--synthetic-article`. |
| Produtores | Os 15 papéis Wxy, inclusive W21/W22/W31, usam `qwen2.5-coder:3b`, grupo `qwen`, digest `ce40a49b0aa2b3b607d26a603e0f2db06a256cecbc9cca7adf893ae11a80275a`. As pré-condições de revisão continuam valendo. |
| Avaliadores | `juror-math` em M00, `juror-contrib` em S20, `juror-clarity` em S30 e `meta-reviewer` em S10 usam `maternion/spark-x2.5-heretic:4b-q6_K`, grupo `spark2_5`, digest `dfac3786be9f2965951995a5b04e0eb18080f17230278a1fb137e9b1a832f34e`. Avaliação cega e verificações de ordem pelo M8. |
| Transporte e limites | Catálogo v1 `modality: local`, `remote_context_roles: []`, `max_run_cost_microunits: 0`. Ollama dedicado em `127.0.0.1:11434`. Contexto efetivo de 16.384 e teto de saída de 2.048 por chamada, temperatura 0, timeout de 150 s. Medir cabimento dos corpos com o schema e o template efetivamente servidos. |
| Ledger | Até 22 chamadas, 120.000 tokens e 3.600 s de tempo de parede incluindo Lean. Concorrência 1, zero retries, zero julgamento extra, zero extensão e zero fallback. O teto de 22 cobre até 15 produtores e 7 avaliações. A reserva usa a estimativa de entrada mais o teto de saída e o tempo disponível. |
| Custódia e auditoria | Congelar hashes de PDF/ZIP, política Lean, config, corpos preparados ou prompt/schema, rotas, implementação efetiva além do HEAD, executável/manifestos do daemon, plano e autorização. Conservar corpos de resposta, saídas canônicas, motivos de recusa, recibos, ledger, certificados Lean, eventos, evidências de isolamento e entrega M13. |

O inventário desta etapa confirmou os dois manifestos, respectivamente com seis e quatro blobs referenciados, e o SHA-256 `5b8be7213d4ba3ba587bceaeed897ef39a09fc44c51e490c098aa31ba7b9d3cf` do executável Ollama Snap rev. 144. O compilador v1, o catálogo, os tetos efetivos do arquivo de orçamento e a checagem estática dos alvos passaram em diretório temporário com conexão bloqueada. O binário Lean reportou 4.28.0. A preparação integral prévia da Fase 5 é histórica. Nesta sessão, o namespace gerenciado não permitiu enumerar sockets via netlink, e o catálogo do daemon não foi consultado. A configuração estática tem `local_digests_checked=false`. O runner configurável confere o digest antes da admissão e antes das chamadas. A observação persistente por chamada, antes e depois, é do fluxo material registrado. Em P1, registrar o vínculo de implantação e a observação externa antes/depois da tentativa, além da identidade declarada no recibo. [P02 público](../../experiments/amkl-corpus-v1/public/problems.json) · [Gerador canônico](../../scripts/amkl_experiment.py) · [Runner e digests](../../scripts/local_loopback_full_cycle.py) · [Desabilitação de acesso à nuvem](https://docs.ollama.com/faq#how-can-i-disable-ollama-s-cloud-features)

## 5. Alteração mínima proposta

**Custódia do corpo da resposta local.** O backend recebe o corpo em memória e produz o conteúdo para validação. Para uma resposta aceita, o M12 persiste o documento canônico e o hash do texto de modelo no recibo. O ADR-060 arquiva evidência rejeitada limitada, o que cobre parte das falhas. O armazenamento atual não conserva os bytes de todos os corpos recebidos. Um hash de texto, o JSON canônico e os bytes do envelope são objetos distintos. [Leitura do transporte](../../.prime/agent/skills/article-loop/src/article_loop/inference_backends.py) · [Persistência e recibo](../../.prime/agent/skills/article-loop/src/article_loop/inference.py) · [ADR-060](../../docs/decisions.md#adr-060--limites-de-geração-evidência-rejeitada-e-consumo-desconhecido)

Para P1, autorizar primeiro a extensão de evidência com escopo local por tentativa e opção congelada no plano. A captura deve ocorrer na leitura limitada da resposta, antes da normalização, para respostas completas aceitas e rejeitadas. Usar arquivo write-once sob a raiz da tentativa, modo 0600, publicação atômica com `fsync`, tamanho e SHA-256 dos bytes. Registrar `call_id`, vínculo ao plano e ao recibo quando existir, código HTTP e estado da captura. Guardar texto de modelo quando extraível com o hash que o recibo já registra. Excluir cabeçalhos, credenciais e conteúdo que reflita segredo. Marcar interrupção, corpo acima do limite e ausência de recibo como lacunas. Um manifesto de evidência separado pode fornecer essa ligação preservando o schema histórico de recibos. A captura não alimenta prompts, não autoriza recuperação por reenvio e não altera o resultado dos gates. Testar aceitação, recusa, interrupção, publicação única, falha de gravação e reconciliação antes de usar. Sem evidência bruta verificável, a execução fica inelegível para este P1.

A infraestrutura matemática e o gateway podem permanecer como estão. Ajustar o daemon dedicado, sua janela e egress, e gerar os arquivos inéditos de configuração por tentativa são passos operacionais. Se o Ollama recusar a gramática efetiva, o próximo ajuste admissível é verificar um dialeto de transporte sob o ADR-056, com validação canônica integral. Se a palavra de contexto ou o teto não chegarem comprovadamente ao daemon, a tentativa fica bloqueada até sanear a configuração. Nenhuma dessas mudanças foi implementada.

## 6. Riscos, resultados e critérios de GO

| Situação | Critério |
| --- | --- |
| **GO para preparar** | Aceite do plano local, da captura de evidência e da preparação de uma tentativa inédita. Confirmar PDF/ZIP sem solução, fidelidade do tipo e hashes, ambiente Lean, capacidade de armazenamento e isolamento. |
| **GO para executar uma vez** | Operador autoriza o SHA-256 do plano, os dois modelos e os tetos. Daemon dedicado em loopback com egress bloqueado, modelos verificados e volume imutável. Confirmar janela efetiva, o teto `max_tokens`, a conformidade dos três payloads estruturados e captura bruta. Qualquer geração de compatibilidade deve ter autorização própria, usar conteúdo neutro, ficar fora da tentativa P02 e ter orçamento explícito. |
| **NO-GO antes do despacho** | Falta de autorização, captura indisponível, identidade/configuração diferente, possibilidade de cloud/fallback, fonte contaminada, tipo/âncora divergente, STOP, contexto insuficiente, custo desconhecido ou orçamento incompatível. |
| **Bloqueio depois da admissão** | Interrupção, resposta ausente, falha de gravação, consumo contraditório, divergência do modelo ou esgotamento. Preservar o estado e reconciliar somente evidência durável. Veto ou reprovação de gate segue o fluxo canônico e não autoriza ações fora dele. |
| **Desfecho auditado** | Entrega M13 íntegra com disposição terminal e cobertura de recibos. Reportar separadamente certificação de P02 no teto (sim, não ou indeterminado), conclusão do fluxo, promoção/rejeição do manuscrito e falha técnica. Uma execução auditável bloqueada é evidência operacional do bloqueio. |

A qualidade dos modelos é o risco principal da rota local. O 3B não certificou P02 nos diagnósticos históricos. Conformidade do schema vigente, proveito matemático, tráfego real do template e latência em CPU permanecem abertos. A amostra desta sessão reportou 15 GiB de RAM total, 7,3 GiB disponíveis e swap em uso. Os pesos e o cache competem com Lean. Vinte e duas chamadas no máximo de 150 s consumiriam 3.300 s, deixando 300 s para as demais etapas. A duração de 3.600 s é teto compartilhado e o runtime pode recusar trabalho antes de completar o ciclo. Próxima alternativa local em caso de insuficiência é selecionar um produtor mais capaz em armazenamento já validado após medir a memória, com a mesma separação de grupos e um novo plano. Para a alternativa remota, reavaliar primeiro a API oficial Command Code pelo preset existente, sem estimar saldo ou prometer desempenho. [Diagnósticos pós-piloto](amkl-pos-piloto.md) · [Manifesto e riscos anteriores](amkl-fase-05.md#5-manifesto-proposto--piloto-operacional-local-p02)

Mesmo com certificação positiva, P1 demonstra derivabilidade do tipo no ambiente fixado e integração operacional sob aquela configuração. Pode registrar sinais de qualidade, latência e consumo daquela tentativa. Uma observação não estima taxa de sucesso, superioridade de backend, redução de custo, robustez em outros domínios ou descoberta inédita. Sem ciclos ou problemas subsequentes, não há teste de transferência. A contagem de chamadas omitidas por pré-condição, descartadas ou não iniciadas permanece explícita. Um valor desconhecido não entra como zero.

## 7. Sequência mínima até a execução integral

1. Aprovar a captura local de respostas e sua retenção. Implementar somente a extensão de evidência e executar testes direcionados de custódia e reconciliação.
2. Preparar a fonte P02 fora do inbox compartilhado e obter laudo humano sobre a fidelidade do problema e o hash da árvore revisada. Montar daemon e armazenamento verificados em uma fronteira que exponha apenas loopback e dados autorizados. Conferir versão, catálogo, contexto, STOP e ausência de rotas externas.
3. Sob autorização própria, testar em conteúdo neutro a compatibilidade de produtor, veredito e metaveredito, o teto efetivo e a captura. Limitar a uma chamada por formato, no mesmo alvo previsto, sem fallback, com orçamento externo de USD 0 e conservação dos recibos. Qualquer falha volta ao diagnóstico antes da tentativa científica.
4. Usar a preparação configurável `prepare --inference-config … --amkl-config … --math-policy … --source-dir … --amkl-cycles 1` e `preflight --attempt-id …` no runner. Inspecionar o início vazio, os pacotes de dados, todos os hashes e o orçamento consolidado. O preflight estático sozinho não verifica disponibilidade e digests do daemon. Submeter à autorização o SHA-256 exato de `run-plan.json` calculado pelo runner, ID, prazo UTC e limites.
5. Com autorização explícita do plano individual, executar uma vez via `run --attempt-id … --human-authorized --deadline-utc … --plan-sha256 …`. Preservar a raiz. Usar `status` e, se necessário, `reconcile` offline. Se o ciclo fechar, reabrir a entrega com o verificador M13 `scripts/m13_system_check.py --verify-root … --run-id …`. Se o ciclo bloquear antes da entrega, verificar as evidências e os recibos disponíveis e registrar as lacunas. Conferir a evidência bruta e registrar o resultado delimitado do piloto no repositório local.

Durante a elaboração, o Git partiu de 14 arquivos versionados modificados e 12 não rastreados, com stage vazio. A entrega consiste neste plano e no checkpoint gerado do repositório. Os ADRs, código, patches anteriores, evidências, branches e tags foram preservados. A próxima autorização solicitada é apenas para implementar e testar a custódia local. A autorização da execução vem depois e refere-se ao plano exato.

## 8. Preparação final do piloto

A extensão do ADR-060 está implementada para o runner configurável Ollama. A
opção `prepare --capture-raw-responses` fica vinculada ao SHA-256 do plano
individual. Ela exige uma seleção local e captura o corpo antes da interpretação
do JSON. [Decisão de custódia](../../docs/decisions.md#adr-060--limites-de-geração-evidência-rejeitada-e-consumo-desconhecido) ·
[Captura e auditoria](../../.prime/agent/skills/article-loop/src/article_loop/raw_response.py)

Os arquivos ficam em `state/inference/<run>/raw-responses`, em diretório 0700
e com arquivos 0600. O registro `*.body.json` conserva os bytes em Base64
reversível, SHA-256, código HTTP, latência de leitura, estado, papel, ator
quando aplicável, modelo e número da tentativa. Respostas truncadas pela
geração mantêm o envelope completo e o motivo do recibo. Interrupções da
leitura mantêm os bytes observados até o limite. A captura publica cada
arquivo atomicamente e recusa sobrescrita; o vínculo posterior registra o
hash do recibo, da saída canônica quando houver, consumo, latência e motivo
de recusa. Um corpo malformado ou parcial pode permanecer sem recibo e sem
reconciliação válida.

A custódia usa o adaptador local sem credenciais e descarta corpos com
padrões de credencial reconhecidos. Cabeçalhos não entram na captura.
O isolamento do daemon e a ausência de segredos nas entradas continuam
requisitos de operação. O limite de armazenamento é 1 MiB de corpo por
chamada. Em excesso, o SHA-256 se refere ao prefixo preservado. Um
encerramento abrupto antes da publicação pode perder os bytes ainda no
buffer. A verificação do M13 usa o hash do corpo, o hash do texto de
modelo que já consta no recibo e os vínculos existentes com a saída
validada. O formato do recibo permanece o mesmo.

**Plano P02 congelado.** O JSON fixa o enunciado público e os hashes do tipo
e do TeX sem solução, condição B (`partial`), biblioteca vazia, um ciclo,
rotas exatas e todos os tetos. Seu SHA-256 é
`1027bab5aeadd6a52cd52a86d0888b2c7adfec7077c82c23e7bf6dfdc0e71458`.
A autorização posterior deve identificar esse hash e o SHA-256 que o
runner devolver para o `run-plan.json` da tentativa inédita. Este segundo
hash depende do laudo de fidelidade, dos PDFs/ZIPs verificados e do ID real
da tentativa. A preparação offline atual valida o mecanismo usando
somente fixtures. [Plano P02 em JSON](../../docs/examples/amkl-p02-pilot-plan.json)

### Validação mínima do daemon antes de P02

1. Confirmar o SHA-256 do executável Snap rev. 144 e dos manifestos e
   blobs indicados no plano. Vincular o armazenamento verificado em
   leitura ao daemon Ollama dedicado, em `127.0.0.1:11434`, com cloud
   desabilitada e sem saída externa ou acesso às soluções reservadas.
   Confirmar contexto efetivo de 16.384 tokens e verificar ausência de
   caminhos externos de fallback.
2. Consultar `GET /api/version` e `GET /api/tags` apenas na instância
   dedicada. Conferir os dois IDs, os digests e a ausência de atributos
   de modelo remoto. Usar o preflight configurável para confirmar
   o plano, a configuração e o estado vazio. O preflight estático
   reporta `local_digests_checked=false`.
3. Mediante autorização futura específica, testar um exemplar neutro
   de proposta, veredito e metaveredito, com saída limitada e captura
   habilitada. Conferir respeito ao teto, schema, consumo, latência,
   integridade do corpo e ausência de reenvio. Uma geração truncada é
   evidência de limite e continua sujeita às regras de rejeição.
4. Preparar a tentativa de P02 com o catálogo v1 do plano, laudo humano,
   artefatos de enunciado congelados e a opção de captura. Autorizar o
   ID, os hashes e o prazo UTC antes do primeiro despacho científico.

### Evidência offline

Passaram 56 testes direcionados de captura, adaptador e compatibilidade
com fluxos configurados. Passou também a entrega M13 de uma fixture P01
com Lean 4.28.0 e transporte HTTP simulado. O M13 recusou a adulteração
de um hash durante essa integração e voltou a aprovar após a restauração
da fixture. Um caso adicional de M13 com recibos históricos também passou. [Amostras sintéticas](../local/diagnosticos-amkl/amkl-p02-capture/synthetic-samples.json) ·
[Testes direcionados](../local/diagnosticos-amkl/amkl-p02-capture/directed-tests.log) ·
[Integração M13](../local/diagnosticos-amkl/amkl-p02-capture/m13-final-tests.log) ·
[Compatibilidade histórica](../local/diagnosticos-amkl/amkl-p02-capture/m13-legacy-tests.log)

### Custódia no checkpoint pré-execução

A tentativa `attempt-075b2dbc-3a33-4ace-b0e1-bf13d2ffc492` foi encontrada
com estado vazio e sem registro de admissão ou resultado terminal. O plano
individual está em `runtime/local-full-cycle/attempt-075b2dbc-3a33-4ace-b0e1-bf13d2ffc492/run-plan.json`,
com SHA-256 `69cec4861c235338f8ffd6c2ed32e2408c15ff5b49ae0dad79eab626dad72ef8`.
As sondas de compatibilidade pertencem a um diretório separado do piloto.

Os arquivos de execução permanecem nas raízes locais ignoradas pelo Git.
Os manifestos abaixo registram os hashes individuais para conferência local.

| Manifesto local | SHA-256 do manifesto |
| --- | --- |
| `arquivo-historico/local/diagnosticos-amkl/amkl-p02-capture/evidence.SHA256SUMS` | `f781f21f9361aa81631aaf1bd345b5bfe6b5c37ddd2a253e22ade158c1c3dbd2` |
| `arquivo-historico/local/diagnosticos-amkl/amkl-p02-ollama.lJ5B2oz6/EVIDENCE.SHA256SUMS` | `07efdcf73a0b85754b7894665ad4784c32e6766ba8fc21d5894e4f15be31fbab` |
| `arquivo-historico/local/gateway-omniroute/amkl-adr062-phase27/evidence.SHA256SUMS` | `f73696116f835e90280ee552ab2d75ba3f97e7117886c17a442c4e791104539e` |
| `arquivo-historico/local/gateway-omniroute/amkl-adr062-phase27/prior-manifests.SHA256SUMS` | `3f95239df24faa928a2ae5bb5d065e50cc9f40d4e8293d2dd2f0ea0263b590a7` |
| `arquivo-historico/local/diagnosticos-amkl/amkl-pilot-p02/EVIDENCE-v2.sha256` | `592023b0cabbad527abef70e20e6dafab430f3a6d2ec376a0b06eded83d9591d` |

## 9. Relatório conclusivo da tentativa P02

A tentativa `attempt-075b2dbc-3a33-4ace-b0e1-bf13d2ffc492` terminou em
`blocked`, com código de saída `2`. O runner oficial executou de
`2026-12-09T00:27:35Z` a `2026-12-09T00:30:15Z`, na noite de 8 de dezembro
em Brasília. O último estado canônico do ciclo foi `DEPARTMENTS_RUNNING`.
O checkpoint pré-execução era `ea2623d000fa089cf3b9a0c666f3f9856c66f4d1`.

O preflight reconferiu os dois planos, a implementação, a configuração e
as entradas congeladas. O Ollama 0.40.15 executou com os modelos fixados,
em um namespace exclusivamente loopback, com cloud desabilitada e os
manifestos e blobs montados em leitura. O daemon registrou contexto efetivo
de 16.384 tokens ao carregar o produtor. O primeiro acionamento do daemon
falhou antes do runner porque `awk` apontava para uma alternativa ausente
no sandbox. A correção no launcher local antecedeu qualquer despacho.
Os registros desse acionamento também foram preservados.

| Evidência auditada | Resultado |
| --- | --- |
| Inferência | Um despacho, em `W31`, para `qwen2.5-coder:3b`. O adaptador registrou timeout após 150 s. |
| Resposta | A captura estava habilitada. O adaptador não recebeu corpo HTTP nem emitiu recibo de inferência. |
| Orçamento | Uma reserva `UNCERTAIN`, com 13.818 tokens reservados e consumo efetivo desconhecido. Zero retries, fallback, extensões e custo externo. |
| Lean 4.28.0 | Uma inspeção de tipo verificada, reconciliada e vinculada ao recibo formal. O objetivo P02 ficou sem certificação de prova. |
| Ciclo científico | Sem síntese, candidato, gates, júri ou decisão científica. A entrega de ciclo M13 não foi formada. |

A auditoria offline conferiu a cadeia de eventos do ciclo, o ledger M12,
a rota de inferência, o recibo formal e os hashes das entradas e do
desfecho. A reserva permanece aberta no estado `UNCERTAIN`. O daemon
dedicado foi encerrado, e o listener preexistente do host permaneceu
disponível. [Resumo auditado em JSON](../evidencias-versionadas/amkl-p02-execution/terminal-audit.json)

O manifesto local `arquivo-historico/local/diagnosticos-amkl/amkl-p02-execution.ZVQf9l/EVIDENCE.SHA256SUMS`
registra 214 arquivos da tentativa, do acionamento inicial e da execução.
Todos os hashes individuais passaram na conferência. O SHA-256 do manifesto
é `85be4d3ce97cb98d55ee3f085f86a69062faa1b34ff1aa6b241b44fabab5f9a3`.

## 10. Diagnóstico de desempenho da inferência local

### Causa do timeout de W31

O Ollama começou a carregar o Qwen às `00:27:45.328Z` e marcou o runner
pronto às `00:27:49.092Z`, após 3,76 s. O processo usou quatro threads
de inferência em CPU, zero camadas na GPU e uma janela de 16.384 tokens.
O prompt renderizado tinha **7.333 tokens**, com cache inicial vazio.
Os registros de prefill atingiram 1.024 tokens em 32,83 s, 2.048 em
68,14 s e 3.072 em 107,89 s. A taxa acumulada caiu de 31,19 para 28,47
tokens/s. Aos 150 s, o cliente encerrou a espera pela primeira resposta
enquanto o servidor ainda processava o prompt. O último evento de
progresso era de 42% e não houve geração registrada.

O código `500` do servidor aparece no mesmo encerramento. A conexão
loopback já havia entregado a requisição e o servidor estava executando
o prefill. O ledger registrou `timeout` e `UNCERTAIN`. Os logs do kernel
na janela não contêm OOM, processo morto por falta de RAM ou erro Xid.
O `sar` às 21h30 de Brasília mostrou cerca de 5,67 GiB de RAM disponível
e 2,64 GiB de swap ocupado. No intervalo de cerca de dez minutos que
engloba a chamada, registrou 8,34 páginas/s de swap-in, zero de swap-out
e 0,22% de iowait. Essa resolução não permite atribuir faltas de página
à chamada nem recuperar seus picos históricos. O daemon registrou
576 MiB de cache KV e 201 MiB de buffer principal de cálculo em CPU.

### Carga real e redundâncias

A reconstrução offline da requisição reproduziu o hash registrado na
rota. O texto enviado tinha 17.886 bytes UTF-8. O corpo HTTP, com a
gramática de transporte, tinha 22.516 bytes. O estimador de admissão
reservou 11.770 tokens de entrada com margem, mais 2.048 de saída.
O contador efetivo de 7.333 refere-se ao prompt renderizado pelo Ollama.

| Componente da mensagem W31 | Bytes UTF-8 |
| --- | ---: |
| Instruções globais e do papel | 2.329 |
| Contexto inicial do ciclo, com seus delimitadores | 1.928 |
| Schema canônico em texto, com cabeçalho | 3.363 |
| Contexto autorizado materializado, com cabeçalho | 9.878 |
| Instrução final de saída routed | 388 |

O schema de transporte ocupa 2.760 bytes do corpo HTTP como gramática.
Os nove campos de payload também aparecem no schema textual. Seis campos
de protocolo estão apenas no schema textual e a instrução final já
proíbe o modelo de emiti-los. A projeção offline removeu esses seis
campos da instrução e conservou integralmente as nove definições de
payload. A economia foi de **378 bytes e cerca de 118 tokens**. A
montagem canônica continua sendo responsabilidade do runner. Retirar
todo o schema textual economizaria cerca de 902 tokens, porém suprimiria
também restrições que a gramática de transporte simplifica. Essa opção
exige um teste de aderência antes de ser adotada.

As referências de todos os nove itens materializados também aparecem no
contexto inicial do ciclo. A segunda ocorrência literal ocupa 1.647
bytes, cerca de 895 tokens por estimativa offline. Nenhum dos nove corpos
tinha o mesmo hash de outro. Uma referência curta e inequívoca poderia
reduzir os caminhos no texto enviado. Isso exige validar a resolução e
a auditabilidade dos `evidence_locators` antes de substituir as formas
atuais. A montagem e o schema usados em produção continuam os do
checkpoint de referência.

### Método do benchmark

Foram usadas quatro inferências diagnósticas sequenciais, com os dois
modelos já fixados e Ollama 0.40.15 em uma rede privada exclusivamente
loopback. O daemon usou os pesos montados em leitura, cloud desligada,
uma sequência ativa, um modelo residente por vez, contexto de 16.384 e
saída limitada a 2.048. Cada chamada teve teto de 600 s e a sessão teve
teto de 2.400 s. A instrumentação usou `/api/chat` em streaming com a
gramática projetada do projeto para distinguir primeiro token, primeiro
conteúdo, prefill e geração. O runner científico de referência continua
usando a rota compatível OpenAI sem streaming. [Métricas da API do Ollama](https://docs.ollama.com/api/chat)

O corpus sintético é um inventário fictício com identificadores,
registros comparáveis e instruções de revisão. O Qwen recebeu o schema
de proposta de W31, incluindo `lean_proofs`. O Spark recebeu o schema
de veredito. O enunciado P02, seus documentos e as saídas científicas
anteriores ficaram fora das requisições. O controle em CPU e o controle
CUDA a frio usaram a mesma mensagem. O controle quente alterou apenas
o último rótulo e conservou o prefixo quase inteiro.

Os picos são máximos amostrados aproximadamente a cada segundo. RAM do
processo é a soma de RSS da árvore do daemon e pode contar páginas
compartilhadas mais de uma vez. VRAM do host inclui o compositor e
outras tarefas. A memória residente de modelo veio de `/api/ps` e as
camadas vieram do log de offload. Os contadores de paginação são do
host inteiro. [Monitoramento de modelos residentes](https://docs.ollama.com/faq)

| Chamada | Entrada / saída | Carga | Primeiro token | Prefill tok/s | Geração tok/s | Total | Schema |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Qwen em CPU, frio | 7.339 / 253 | 3,81 s | 338,45 s | 21,93 | 4,50 | 394,63 s | Válido |
| Qwen em CUDA, frio | 7.339 / 253 | 50,21 s | 140,37 s | 81,44 | 9,92 | 165,86 s | Válido |
| Qwen em CUDA, prefixo reutilizado | 7.339 / 253 | <0,01 s | 0,29 s | 33,19 em 7 tokens novos | 15,28 | 16,85 s | Válido |
| Spark em CUDA, frio | 7.921 / 2.048 | 44,54 s | 153,27 s | 72,89 | 5,91 | 499,91 s | Sem JSON, `length` |

As quatro chamadas usaram 32.745 tokens contando todo o contexto,
inclusive os 7.332 tokens reaproveitados no controle quente. Do primeiro
despacho ao fim da última chamada transcorreram 1.081,69 s. Houve zero
retries, fallback ou custo externo. No Spark, o primeiro token pertenceu
ao canal de raciocínio. A saída permaneceu inteiramente nesse canal até
o teto e o primeiro conteúdo de veredito nunca chegou.

| Chamada | Núcleos CPU equivalentes | RSS pico daemon | RAM pico host | Camadas CUDA | VRAM residente / pico host | Swap pico host | Páginas swap-in / swap-out |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CPU Qwen | 3,95 | 2,67 GiB | 9,71 GiB | 0/37 | 0 / 1.003 MiB | 2,87 GiB | 4.843 / 64.568 |
| CUDA Qwen frio | 1,64 | 2,40 GiB | 7,85 GiB | 28/37 | 1.787 / 2.847 MiB | 2,88 GiB | 3.098 / 3.657 |
| CUDA Qwen quente | 3,82 | 2,37 GiB | 7,73 GiB | 28/37 | 1.787 / 2.756 MiB | 2,87 GiB | 48 / 0 |
| CUDA Spark | 2,72 | 3,36 GiB | 8,24 GiB | 15/37 | 1.593 / 2.703 MiB | 3,49 GiB | 23.298 / 158.593 |

O pico de utilização da GTX 1650 foi de 100% nas duas chamadas frias em
CUDA e 72% no Qwen quente. Nenhum membro da árvore do daemon apresentou
`VmSwap` diferente de zero nas amostras. Houve pressão de paginação no
host, mais intensa durante o Spark. Isso pode afetar a repetibilidade,
mas as amostras não permitem atribuir a paginação a um processo específico.

### Configuração e projeção

O perfil medido para o produtor usa a GTX 1650 Max-Q de 4 GiB exposta
explicitamente ao daemon isolado, `OLLAMA_NUM_PARALLEL=1`, um modelo
residente, Flash Attention e KV `q8_0`. O Qwen já usa pesos `Q4_K_M`
de 1,80 GiB, e o Spark usa `Q6_K` de 3,15 GiB. No Qwen, o KV medido
caiu de 576 MiB em `f16` para 306 MiB em `q8_0`. A comparação de
velocidade combina mudança de dispositivo e KV. O teste não isolou
o efeito do KV sobre qualidade ou latência. Quantizações alternativas
dos pesos não estavam instaladas para esses dois modelos e exigiriam
novo digest, medição e validação estrutural. [Suporte CUDA e seleção de GPU](https://docs.ollama.com/gpu) ·
[Flash Attention e quantização do KV](https://docs.ollama.com/faq#how-can-i-set-the-quantization-type-for-the-kv-cache)

Agrupar os papéis por modelo, na ordem já prevista pelo runner, evita
cargas repetidas. O teste quente mede a vantagem máxima de um prefixo
quase idêntico. Papéis diferentes e a inversão A/B mudam a mensagem, então
a projeção não credita cache entre eles.

| Grupo de papéis | Chamadas no teto de 22 | Entrada por chamada | Saída por chamada |
| --- | ---: | ---: | ---: |
| W31/W32/W33, produtores de prova | 3 | 7.300–8.000 | 250–800 |
| W21/W22, revisão de escopo | 2 | 5.500–8.000 | 150–500 |
| Demais especialistas | 10 | 4.500–6.500 | 120–400 |
| Três jurados em duas ordens cegas | 6 | 3.000–5.500 | 200–550 |
| Meta-revisor | 1 | 1.200–2.500 | 100–300 |

Essas faixas são hipóteses de planejamento. Somente W31 teve entrada
real observada. O júri carrega os dois documentos e a rubrica, e o
meta-revisor recebe os resumos. Na referência, o contrato fixo do
prompt do júri tem 2.906 bytes, a rubrica tem 1.410 e o TeX inicial tem
782. O contrato fixo de meta-revisão tem 1.280 bytes. Uma futura árvore
challenger pode alterar o volume. A projeção soma entrada dividida pela
taxa de prefill fria e saída dividida pela taxa de geração medida, uma
carga por modelo e 60–240 s de margem para Lean e etapas locais. A única
inspeção Lean observada em P02 durou 2,448 s. O plano permitia até 60 s
por operação formal, sem contagem observada de certificações completas.

| Cenário | Tempo projetado | Tokens projetados |
| --- | ---: | ---: |
| 22 chamadas com saídas compactas, CUDA | 30–58 min | 100.650–151.500 |
| Ativação P02 observada, se os gates passarem e o júri emitir vereditos válidos | 16–38 min | 41.910–85.600 |
| 22 chamadas com os seis jurados na carga Spark efetivamente medida | 68–86 min até consumir as chamadas | 141.264–175.014 |
| Apenas os 15 especialistas do teto de 22, em CPU | 68–107 min antes de júri e Lean | 80.150–112.400 |

Na ativação observada, W11, W31, W41 e W51 estavam em `RUN`. W21 em
`RUN` e W22 em `CHECK` podem produzir `no_op` local quando faltam
extratos elegíveis. Isso dá quatro a seis inferências de especialistas
antes dos sete despachos de avaliação, se a execução chegar ao júri.
As faixas de 22 chamadas mostram que mesmo a projeção compacta pode
exceder o antigo teto de 120.000 tokens. A projeção com o volume
observado do Spark excede também 3.600 s e representa consumo, sem
previsão de conclusão científica.

Os timeouts devem ser selados no plano por classe. Com margem de
20% e as taxas frias, 8.000 tokens de entrada e 800 de saída no Qwen
pedem cerca de 275 s incluindo partida, ou cerca de 425 s com 2.048 de
saída. A 5.500 de entrada e 550 de saída, o Spark pede cerca de 260 s
incluindo a primeira carga. Já o caso de raciocínio de 2.048 tokens
terminou perto de 500 s sem veredito. Aumentar seu timeout não libera
tokens para o JSON. Os tetos por classe são pontos de partida para uma
futura validação da rota real e devem caber no saldo compartilhado.

**Parecer.** O Qwen sob CUDA é candidato ao mesmo volume de W31. O
perfil integral permanece **NO-GO** enquanto o Spark não entregar
vereditos válidos em carga representativa. A próxima validação sintética
deve confirmar saída final compacta no júri e na meta-revisão, com
controle de raciocínio disponível no transporte escolhido e verificação
da captura e das reservas. A projeção de schema textual é o menor
ajuste de prompt identificado. Seu ganho de ~118 tokens, isoladamente,
é insuficiente para resolver o gargalo de CPU ou o teto de saída do
Spark. Uma nova tentativa P02 exige identidade inédita, orçamento
validado e autorização vinculada ao novo plano.

A custódia diagnóstica local está em `arquivo-historico/local/diagnosticos-amkl/amkl-local-benchmark.YQoMMO`.
Foram conferidos os 56 arquivos do novo manifesto `EVIDENCE.SHA256SUMS`
com SHA-256 `89580a6cc53725c23cb5c2b46cd47d14a2f1dbc4e9fdd6786d6465f96248e02f`.
Os 214 arquivos da tentativa bloqueada passaram novamente na verificação
do manifesto anterior. [Medições e projeções em JSON](../evidencias-versionadas/amkl-local-inference/diagnostic-summary.json)

## 11. Validação do avaliador local após o benchmark CUDA

**Resultado.** Nenhum avaliador passou no critério matemático. O controle
de raciocínio resolveu o truncamento observado no Spark, mas as respostas
completas não sustentaram a seleção do manuscrito matematicamente válido.
A etapa de preparação de um novo P02 ficou condicionada à aprovação de
um avaliador e não foi iniciada. Referência Git
`1d56daae2d0d62a5a6794e41899f4e653db5b2df`.

### Inventário e controle verificado

O inventário encontrou sete entradas Ollama. O Spark 4,1B `Q6_K` era o
único modelo conversacional fora da linhagem Qwen. A alternativa compacta
instalada era `qwen3.5:2b`, 1,9B `Q8_0`, arquitetura `qwen35`, distinta
de `qwen2` do produtor e ainda da mesma linhagem. O inventário também
incluía três modelos próximos de 9B baseados em Qwen e um modelo de
embeddings. As sondas usaram apenas modelos já instalados, com
manifestos e blobs montados em leitura no daemon isolado.

No Ollama 0.40.15, o `/api/show` do Spark anunciou a capacidade `thinking`
sem listar seus valores. O Qwen3.5 anunciou controles booleanos com
raciocínio habilitado por padrão. O cliente existente enviou
`reasoning_effort: "none"` e `think: false` ao endpoint de produção
`/v1/chat/completions`, sem streaming. As quatro respostas terminaram
em `stop`, com HTTP 200 e zero bytes no campo de raciocínio. Esse
resultado verifica o controle no transporte e nos digests testados.
[Controle de raciocínio no endpoint compatível](https://docs.ollama.com/api/openai-compatibility#v1chatcompletions)

### Casos e resultados

Os ensaios de júri apresentaram um argumento válido e um inválido em
manuscritos sintéticos, acompanhados de registro neutro e rubrica. O
metaveredito apresentou um gate matemático reprovado e resumos
divergentes. Foram usados os payloads reais de veredito e metaveredito,
com validação posterior dos documentos canônicos M8. A aprovação do júri
exigia acertar os dois sinais matemáticos em `[A,B]` e escolher como
vencedor o único argumento válido. Os casos de júri foram independentes
e não constituem teste pareado de viés de ordem.

| Modelo e caso | Entrada / saída / cache | Tempo | Julgamento observado | Resultado |
| --- | ---: | ---: | --- | --- |
| Spark, válido A | 10.725 / 159 / 0 | 234,38 s | `[true,true]`, empate | Incorreto. O falso recíproco da divisibilidade por 6 foi aceito. |
| Spark, válido B | 10.736 / 159 / 9 | 122,46 s | `[false,true]`, empate | Sinais corretos. O vencedor esperado era B. |
| Qwen3.5, válido B | 7.178 / 237 / 0 | 173,18 s | `[true,true]`, vencedor A | Incorreto. A alegação falsa sobre divisibilidade de um quadrado por 9 foi escolhida. |
| Qwen3.5, metaveredito negativo | 411 / 50 / 0 | 4,70 s | Reteve a confirmação por divergência na verificação matemática | Correto. |

No primeiro caso, `n = 3` refuta que todo múltiplo de 3 seja múltiplo de
6. No segundo, `a = 2` e `b = 3` refutam que um produto par exija dois
fatores pares. No terceiro, `n = 3` refuta que a divisibilidade de `n²`
por 9 implique a divisibilidade de `n` por 9. O enunciado, os documentos
e a execução anterior de P02 ficaram fora das requisições.

Os dois ledgers registraram quatro inferências, 29.664 tokens debitados
incluindo 9 em cache, 534,72 s somando chamadas e 555,55 s da abertura da
sessão Spark ao encerramento da alternativa. Houve zero retries,
fallback, custo externo ou reservas abertas. O metaveredito Spark
planejado foi bloqueado pelo STOP local antes de reserva e despacho
depois da falha matemática. As quatro capturas brutas passaram na
verificação de SHA-256 e de vínculo ao recibo. O primeiro acionamento
do script de diagnóstico foi corrigido antes de qualquer inferência.
[Resultados e hashes em JSON](../evidencias-versionadas/amkl-local-evaluator/validation-summary.json)

### Configuração e orçamento para uma futura tentativa

Para o produtor, fica como referência o `qwen2.5-coder:3b` em CUDA na
GTX 1650, Flash Attention, KV `q8_0`, contexto de 16.384, uma sequência
ativa e um modelo residente. A execução de referência carregou 28/37
camadas do produtor em GPU. As sondas de avaliação carregaram 15/37
camadas do Spark e 9/25 do Qwen3.5. A estimativa de parede conserva
o custo de carregar cada modelo e só credita cache a prefixos medidos.

O timeout candidato para produtores de prova é 275 s a 8.000 tokens
de entrada e 800 de saída, chegando a cerca de 425 s se a mesma carga
usar toda a saída de 2.048. Os novos vereditos a frio de 173–234 s
reforçam que 150 s é insuficiente para avaliação representativa. Esses
tempos ainda servem ao dimensionamento por classe, embora nenhum dos
dois avaliadores esteja qualificado para executar o júri P02.

Com concorrência 1, o cálculo de admissão é consumo confirmado mais o
teto conservador da próxima chamada, em tokens e tempo. Nos dois júris
Spark, a reserva por chamada ficou em 16.032–16.052 tokens, diante de
aproximadamente 10,9 mil debitados em cada uma. A ativação esparsa de P02
continua candidata a 120.000 tokens e 3.600 s após nova validação do júri.
Para o cenário integral de 22 despachos, o limite anterior pode ser
insuficiente, como indicado pelas projeções da seção 10. A faixa de
160.000 tokens e 5.400 s merece avaliação para esse cenário, incluindo a
margem de reserva para a última chamada e as operações Lean. Os tetos
canônicos e os contratos do runner permanecem os de referência. A
ampliação depende de autorização específica e não corrige a falha
matemática dos modelos avaliados.

Os 255 arquivos das sondas e de sua auditoria ficaram em custódia local.
O manifesto `arquivo-historico/local/diagnosticos-amkl/amkl-local-evaluator-alt.WuJyuV/EVIDENCE.SHA256SUMS`
tem SHA-256 `6501a3f91f6e67d9f04b03ac79f97aa8583a3f78c4740d77ed7a41d0a747c0a8`.
Os 214 arquivos de P02 e os 56 do benchmark anterior passaram novamente
nas conferências dos manifestos originais.
