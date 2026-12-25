# AMKL — retomada do ADR-062 e preflight OmniRoute

**8 de dezembro de 2026 · `feature/amkl` · Preflight bloqueado antes do despacho**

## Estado recuperado

O HEAD é `4eb022940b7467eeb32101defdc3c5f091bd19cd`, o checkpoint dos ADRs
056–061. O commit imediatamente anterior, `996a538`, já contém a atualização das
fixtures M4. `main` e `amkl-experimental-base` apontam para
`5e35ef966b1c004f2fcd6227632ced590d0ce6d7`. `amkl-pilot-v1` aponta para
`3ee3636d9afda462e3c3ef1c9d8ef96fc3b2ec05`.

A árvore já estava suja, com sete arquivos modificados fora do stage
(`.env.example`, `inference.py`, `inference_backends.py`,
`inference_providers.py`, `PLANS.md`, `control/test_inference_providers.py` e
`docs/decisions.md`) e dois arquivos novos (`control/test_amkl_gateway.py` e
`scripts/amkl_gateway_isolation.py`). O stage estava vazio. O trabalho parcial
segue preservado e o Git local não permite atribuir a autoria dessas edições.

O diretório ignorado `arquivo-historico/local/gateway-omniroute/amkl-omniroute-preflight/` continha somente
`probe_adr062.py`. A leitura estática identificou uma consulta de catálogo e
requisições estruturadas preparadas para os dois modelos. O destino padrão de
saída estava ausente. Nenhum resultado ou recibo dessa sondagem foi localizado
no runtime inspecionado. A autenticação anterior em `/v1/models`, relatada no
handoff, cobre a consulta de catálogo. O script admite um destino de saída
alternativo e sua presença sozinha não permite concluir se já foi executado.

## Separação dos modelos e papéis

| Modelo solicitado | Rota declarada no pacote OmniRoute 3.8.55 | Escopo de quota calculado pelo gateway |
| --- | --- | --- |
| `agy/gemini-4-hydrogen-low` | Antigravity, Gemini 4 Hydrogen | `family:gemini` |
| `agy/gemini-4-neon-high` | Antigravity, Gemini 4 Neon | `family:gemini` |

A função `getQuotaScopedModelForProvider` do pacote instalado foi executada
isoladamente com os dois IDs. Fonte `open-sse/services/antigravityQuotaFamily.ts`
na instalação 3.8.55, SHA-256
`f661cdc0250d97acffc845caa1ef75970bcbdfe943b4019850004cfc40f74e7e`.
As entradas do catálogo e a família de quota são observações do código local.
A identidade efetivamente servida, a arquitetura dos pesos e os limites da
assinatura não foram medidos.

A configuração proposta também colide no nome do modelo. Os 15 papéis
`Wxy`, incluindo `W21` e `W22`, compõem o conjunto de produção para o
ADR-055. Os avaliadores formais são os três jurados (`M00`, `S20`, `S30`)
e o meta-revisor (`S10`). Atribuir Neon High aos dois conjuntos infringe a
disjunção de modelos. Atribuí-lo somente aos avaliadores ainda deixa ambos os
conjuntos na família `gemini`. A compilação da configuração AMKL recusou os
dois mapeamentos. [ADR-055 e ADR-062](../../docs/decisions.md)

## Implementação encontrada e pendências do preflight

| Verificação | Resultado |
| --- | --- |
| Transporte | O catálogo já classifica OmniRoute como remoto em `scoped_remote` e fixa a exceção HTTP em `127.0.0.1:20128/v1/chat/completions`. |
| Autenticação e identidade | Com HTTP simulado, a credencial vem do ambiente, os cabeçalhos determinam as identidades servidas e a divergência bloqueia sem nova tentativa do LOOP-PRIMER. A credencial e a identidade reais continuam sem verificação nesta sessão. |
| Schema e contabilização | A projeção segue o ADR-056, com validação local, hash de transporte, recibos e ledger nos testes. O M13 verifica a presença do hash e suas demais evidências, mas ainda não recompõe esse hash a partir do schema de transporte. A aceitação do schema pelos modelos e os limites efetivos da assinatura continuam pendentes. |
| Fallback e retries | A configuração AMKL desativa a escalada do harness. O adaptador rejeita sinais de cache, fallback e compressão na resposta. O código instalado do gateway possui caminhos de fallback e retry. Falta comprovar que a rota real os impede antes do envio. |
| Isolamento | A ponte sintética funcionou em namespaces aninhados com apenas `lo`, sem rotas e sem acesso a outra porta no namespace externo. O launcher ainda é separado do preflight e da admissão do runner. A ponte restringe tráfego IP do runner e mantém o acesso ao filesystem e aos sockets Unix nomeados. |

## Validação executada

- 49 execuções de teste em `control.test_amkl_gateway`,
  `control.test_inference_providers` e `control.test_amkl_inference_configured`
  passaram. Os testes exercitaram endpoint, privacidade, autenticação simulada,
  identidade, resposta estruturada, timeout, contabilização e separação.
- 88 execuções de teste em `control.test_amkl_contracts_postpilot`,
  `control.test_m12_budget_observability` e `control.test_m125_inference_routing`
  passaram.
- 24 testes em `control.amkl_lean_integration` e
  `control.amkl_operational_integration` passaram com o kernel Lean 4.28.0
  real, incluindo certificação, biblioteca, transferência e o percurso
  operacional com inferência simulada.
- A reprodução do isolamento usou um servidor sintético e uma segunda porta
  acessível no namespace externo. O processo interno recebeu a resposta pela
  ponte e a conexão à segunda porta foi recusada. Nenhum gateway real foi
  acessado no ensaio.

## Encerramento

O preflight de configuração terminou com bloqueio pelos contratos de separação.
A etapa de implementação foi interrompida nesse ponto, conforme o handoff.
O preflight integral do runner depende de uma seleção admissível e de fechar
as pendências de isolamento, fallback, identidade, schema e orçamento.

Nesta retomada houve zero chamadas a modelos, zero inferências científicas e
zero tentativas novas. O patch encontrado ficou intacto. Esta sessão acrescenta
este relatório e atualiza `AI_CONTEXT.md`, `docs/AI_HISTORY.md`,
`docs/ai_sessions.jsonl` e `docs/ai_snapshot.json` pelo checkpoint. HEAD, branch
e refs foram preservados, com a árvore suja e o stage vazio.

## Continuação direcionada em 8 de dezembro de 2026

O [rascunho da seleção OmniRoute](../../docs/examples/amkl-inference-omniroute.yaml)
atribui todos os especialistas M6 a Hydrogen Low e reserva Sonnet Low
para os avaliadores M8. Os 19 papéis constam no escopo remoto, com envio
limitado às vistas de cada papel segundo os contratos vigentes.
O registro do runner admite IDs explícitos `provedor/modelo` no OmniRoute.
O prefixo `agy/` vale para os modelos escolhidos nesta execução.

| Papéis | ID no gateway | Grupo de quota no OmniRoute 3.8.55 | Limites locais propostos por chamada |
| --- | --- | --- | --- |
| W11–W13, W21–W23, W31–W33, W41–W43 e W51–W53 | `agy/gemini-4-hydrogen-low` | `family:gemini` | Contexto 32.768 tokens, saída 2.048 tokens, 600 s |
| Júris matemático (`M00`), contribuição (`S20`) e clareza (`S30`), e meta-revisor (`S10`) | `agy/claude-sonnet-5-5-low` | `family:claude` | Contexto 32.768 tokens, saída 4.096 tokens, 900 s |

O catálogo estático do processo que atende `127.0.0.1:20128` declara os dois
IDs sob o executor Antigravity. O diretório do processo ouvinte aponta para a
instalação 3.8.55. A execução offline das funções de quota e aliases desse
pacote devolveu grupos distintos e nenhuma cadeia estática de fallback para
esses dois IDs exatos. O código do Antigravity indica que o catálogo
`fetchAvailableModels` da conta determina a disponibilidade efetiva. A sessão
não tinha `OMNIROUTE_API_KEY` disponível pelo ambiente e não obteve evidência
do plano ativo, dos saldos, da identidade retornada ou do schema em uso real.

O runner configurável aplica 120.000 tokens totais, 3.600 s, concorrência 1,
zero retries do harness e um teto de 22 chamadas por ciclo configurado.
Os tetos globais podem encerrar a execução antes de atingir o teto de chamadas.
Os limites por chamada na tabela são valores para o rascunho. O teto em USD, a
tarifa e a identidade do cabeçalho foram deixados em aberto. O compilador
AMKL rejeita esse rascunho antes da criação da tentativa. O modo de registro
material selado continua restrito a seleções locais.

### Isolamento e prevenção de despacho

A admissão exige um namespace de rede privado, a interface `lo`, a ponte em
`127.0.0.1:20128`, ausência de rotas IPv4 e de outros listeners TCP, e o
lançamento sem capacidades, com `no_new_privs`. O backend reaplica a verificação
antes do transporte. O runtime verifica a prontidão antes da reserva e o
runner recusa a tentativa antes de gravar `execution-started.json`.
Uma seleção AMKL com OmniRoute só admite destinos OmniRoute. As rotas anteriores
Ollama, HTTPS e híbrida sem gateway seguem com as regras existentes.

O preflight informa `gateway_model_policy_unverified` mesmo com o namespace
correto. A função instalada `evaluateModelAccess` considera conjuntamente
o modelo solicitado e o modelo resolvido para verificar `allowedModels`.
Em reprodução offline, uma lista exata contendo Hydrogen aceitou o modelo
solicitado mesmo com um alvo resolvido de outro provedor, na ausência de
restrições adicionais de grupo. Isso invalida essa lista como prova isolada.
Fonte `src/domain/modelAccessPolicy.ts`, SHA-256
`57e9252878a0cbb2f7c78a972858dc2eed83db42a9850c259235b67f8353eea4`.
O serviço também tem fallback de emergência antes de devolver a resposta.
Desabilitá-lo é uma condição útil, mas o preflight ainda precisa de uma
verificação suportada que vincule ao serviço ativo a política sobre o
destino efetivo, incluindo substituições por alias, regras de conta e rotas
de fallback. Até instalar essa verificação, o backend bloqueia OmniRoute.

### Resultado

- **12 testes afetados passaram.** Cobriram a seleção, a reserva e o despacho
  bloqueados, a admissão do runner, os contratos anteriores da rota HTTPS e
  os recibos de fixtures HTTP preexistentes. As demais suítes, incluindo Lean,
  não foram repetidas.
- **Ensaio Linux isolado passou.** Um gateway TCP sintético respondeu pela
  ponte em namespaces aninhados. Uma porta vizinha foi recusada, e um
  listener adicional no namespace interno invalidou o preflight.
- **Preflight real bloqueado.** Restam a validação da conta e de seus limites,
  a evidência de identidade e schema real, e a verificação obrigatória da
  política de destino efetivo. Não houve consulta HTTP ao gateway, despacho,
  inferência científica, tentativa nova, commit, push ou merge.
- **Git.** `feature/amkl` permanece em `4eb0229`, com o stage vazio,
  as referências preservadas e mudanças locais sem commit. O código desta
  continuação afeta a ponte, o novo módulo `gateway_isolation.py`, a
  validação de provedores, o backend, o runtime, o runner e seus testes
  direcionados. O rascunho, o plano, o ADR, este relatório e o checkpoint
  registram essa implementação parcial.

### Evidência da conexão AGY ativa

Uma leitura projetada do SQLite usado pelo processo ouvinte, em modo somente
leitura, encontrou uma conexão AGY ativa. O catálogo sincronizado às
12h44 BRT de 8 de dezembro contém os IDs exatos de Hydrogen Low e Sonnet Low.
As amostras mais recentes por conexão e janela, consultadas às 13h45 BRT,
registravam os seguintes saldos, sem indicação de esgotamento.

| Grupo | Sessão | Semanal | Hora das amostras de grupo (BRT) |
| --- | ---: | ---: | --- |
| Gemini | 99,71284% | 96,849674% | 13h40 |
| Claude | 99,88553% | 99,942756% | 12h58 |

O catálogo e as janelas comprovam a oferta dos dois IDs na conexão
sincronizada e a disponibilidade registrada no momento da observação. Os
registros consultados não incluem a comprovação de tarifa ou do plano
comercial. A consulta de histórico por ID exato não encontrou uma chamada
bem-sucedida nesta conexão que vinculasse o nome solicitado ao nome servido.
A identidade em resposta real e o suporte ao schema continuam sem prova.

O armazenamento ativo apresentou zero grupos de acesso ativos e zero
associações de chaves a grupos ativos. Todas as chaves ativas consultadas
tinham lista de bloqueio vazia. A implementação do OmniRoute trata uma chave
sem grupo ativo associado como irrestrita na verificação de grupos quando
ela também não pertence a grupos inativos. A tabela de flags não tinha
override para o fallback de emergência. Como o valor em memória da
instância não foi consultado, o estado efetivo dessa flag é desconhecido.
Este estado não comprova uma política restrita de destino efetivo para o
runner. Configurar e verificar uma política dedicada ao runner é uma
dependência de implantação no OmniRoute.

Os seis testes diretamente afetados pela correção do catálogo passaram.
A seleção continua exclusiva dos dois IDs AGY. Uma seleção diferente pode
declarar outro prefixo explícito, sob as mesmas verificações de admissão.
As consultas foram locais, sem HTTP, nova inferência, modificação do
gateway, tentativa, commit, push ou merge.

### Verificação da última etapa antes do envio

No OmniRoute 3.8.55 instalado, a política de grupos é consultada em
`src/sse/handlers/chat.ts:2295`. Depois dessa etapa, o executor Antigravity
resolve novamente o nome em
`open-sse/executors/antigravity/modelResolution.ts:48` e define o campo
`model` do envelope enviado ao upstream em
`open-sse/executors/antigravity.ts:1064`. A resolução pode aplicar um
alias MITM. A composição final pode selecionar outro tier de esforço.
O envio físico recebe o envelope já transformado em `antigravity.ts:1598`.
Assim, uma regra de grupo conferida no handler, sozinha, não vincula o ID
autorizado ao campo de modelo do envelope final.

A reprodução offline chamou a função instalada
`selectAntigravityEffortTier`, dentro de um namespace sem rede. Com a flag
de seleção de esforço ativa e entrada `high`, os dois IDs `-low`
resultaram nos respectivos IDs `-high`. Sem a flag ou sem esforço
informado, o ID foi preservado. O teste alterou somente o ambiente de seu
próprio processo. O snapshot do armazenamento ativo apresentou zero aliases
MITM para os dois IDs e zero overrides persistidos para as flags de esforço
e fallback de emergência. A leitura não determinou o ambiente do processo
servidor e, portanto, não demonstra que as substituições estejam vetadas.

A prova de implantação precisa cobrir provedor e modelo após a última
transformação, inclusive em retries. Uma forma direta de demonstrá-la é
conferir o destino autorizado no último ponto de envio. Os ensaios
negativos devem verificar zero envios ao upstream quando alias, tier
de esforço, troca de provedor ou fallback tentam alterar o destino.
O grupo pode restringir o principal no handler. Ainda falta evidência
de que essa restrição alcance o envelope final no gateway ativo.

### Ensaio do transporte Antigravity com upstream simulado

Um ensaio em diretório temporário extraiu as funções
`sendAntigravityRequest`, `tryCreditsRetry` e
`fetchAntigravityWithReadinessTimeout` do pacote instalado, em
`open-sse/executors/antigravity/executeAttempt.ts`
(SHA-256 `ecd8ef01b2c87f3280713523a607de15b26c15af895aef2d09d1930c8c624412`).
O processo executou em namespace sem rede. O fetch, a descoberta do
catálogo, a resolução de aliases e as dependências administrativas foram
substituídos por fixtures. O ensaio instrumentou o helper de fetch para
comparar o provedor e o campo `model` do JSON serializado com o destino
vinculado à requisição no início da fixture.

| Cenário | Envios observados no fetch simulado |
| --- | --- |
| Fluxo original após 404 e ressincronização | Envio com Hydrogen Low, seguido de um segundo envio com outro ID |
| Mesmo 404 com a verificação antes do fetch | Somente o envio original com Hydrogen Low |
| Hydrogen Low e Sonnet Low nas rotas correspondentes | Um envio com o ID exato por caso |
| Mudança de tier, troca entre os dois IDs, ausência de contexto ou provedor divergente | Zero envios |
| Retry após 403 para retirar o cabeçalho de quota | Dois envios com o mesmo ID autorizado |
| Retry de créditos | Um envio com o ID exato. Com troca de ID, zero envios e o chamador tratou a rejeição como falha do retry |

O ensaio localiza um ponto comum às quatro chamadas de fetch em
`executeAttempt.ts`, inclusive o retry que reconstrói o envelope após 404.
A proteção de produção também precisa interceptar o fallback para outro
executor e propagar a rejeição como definitiva. O retry de créditos do
pacote trata erros genéricos como falha recuperável. A comparação testada
cobre o transporte Antigravity, com dependências simuladas, e não comprova a
aplicação da política no gateway ativo nem a identidade servida por ele.
O bloqueio do runner segue vigente. Nenhum serviço foi iniciado ou alterado,
nenhuma chamada de modelo foi feita e as suítes já aprovadas foram preservadas.

### Encerramento de retries e fallback entre provedores

Um segundo ensaio sem rede executou o código instalado do dispatcher de
provedores, do classificador de fallback de emergência e da ramificação do
handler que chama o executor alternativo. O catálogo e os executores do
ensaio eram fixtures. Os dois caminhos têm regras diferentes.

| Cenário exercitado | Resultado |
| --- | --- |
| Failover ordinário com ID qualificado `agy/…` após 503 | Uma chamada ao executor escolhido |
| Failover ordinário após 503 de um ID sem prefixo, marcado como recusa de política local | O dispatcher consultou o executor alternativo |
| Mesmo 503 com a marca interna que vincula a resposta ao provedor | O dispatcher devolveu a resposta original |
| Fallback de emergência com flag habilitada, após 402 ou 403 com texto de quota | O handler chamou o executor NVIDIA configurado como fallback, inclusive com ID AGY explícito |
| Fallback de emergência após 403 com recusa neutra de modelo | Nenhuma chamada alternativa |
| Bloqueio experimental do fallback de emergência no contexto da requisição | Nenhuma chamada alternativa dentro do escopo protegido. O caminho fora desse escopo preservou seu comportamento |

As marcas internas também desapareceram ao clonar a resposta no ensaio.
Portanto, a integração precisa manter a decisão de destino no contexto da
requisição, antes de qualquer executor alternativo, e verificar o JSON
serializado antes do transporte Antigravity. A resposta de política pode
ser preservada de forma terminal pelo fluxo de erro que a produz. Um
cabeçalho ou status isolado não comprova essa propriedade.

O ensaio usou recortes de
`src/sse/handlers/chat/providerFailover.ts`,
`src/sse/handlers/chat.ts`,
`src/sse/handlers/emergencyFallbackHeader.ts` e
`open-sse/services/emergencyFallback.ts`. A proteção experimental não foi
instalada. O preflight do runner segue bloqueado até validação ponta a ponta
da instância que efetivamente o atenderá.

### Patch para cópia isolada do gateway

O [patch para o OmniRoute 3.8.55](../evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-destination.patch)
adiciona um modo opt-in para uma instância dedicada. A seção do teste HTTP
registra o hash da revisão atual.
Para esta seleção, o modo recebe
`AMKL_OMNIROUTE_PINNED_MODELS=agy/gemini-4-hydrogen-low,agy/claude-sonnet-5-5-low`
no processo da instância. A variável define os destinos admitidos.
Cada requisição vincula exatamente um deles. O patch recusa alteração
do destino no handler e no dispatcher comum, suprime o fallback de
emergência no modo dedicado e verifica o campo `model` dos bytes JSON
imediatamente antes do transporte Antigravity. A divergência fica registrada
no contexto da própria requisição até que o handler devolva a recusa.
O modo comum continua permitindo outros provedores.

`git apply --check` e a aplicação real passaram numa cópia temporária dos
arquivos da instalação. Os quatro módulos alterados ou adicionados
passaram na transpiração TypeScript com esbuild. Em namespace sem rede,
o módulo do patch e as funções extraídas do transporte patchado foram
executados com fetch e descoberta simulados. O ensaio verificou as duas
rotas exatas em paralelo, contexto ausente, provedor divergente, troca de
papel, mudança de tier, bloqueio persistente após recusa e 404 com
ressincronização. Após o 404, o segundo envio com ID diferente não chegou
ao fetch. O modo com a variável ausente preservou o comportamento do
transporte e o namespace configurável.

O teste não compilou o gateway completo nem iniciou uma instância. A
construção integral, a propagação no handler em execução e a vinculação
do preflight do runner à instância validada permanecem pendentes.
O patch segue fora do serviço ativo. A credencial, a identidade servida,
o schema e os limites monetários permanecem sujeitos à validação
autorizada. Não houve chamada real, nova tentativa ou publicação.

### Disponibilidade das fontes para construir a variante

A instalação e a cópia de cache do pacote `omniroute` 3.8.55 fornecem
módulos TypeScript usados no ensaio, dependências e o servidor Next
pré-compilado. Nenhuma das duas contém `src/app` ou `app`. Na instalação
também não estão presentes `next.config.ts` e o lançador de desenvolvimento
referido pelos scripts do pacote. O checkout principal anteriormente
documentado não está no caminho local registrado.

Aplicar o patch aos módulos TypeScript distribuídos não altera o bundle
Next que atende `/v1/chat/completions`. A validação ponta a ponta exige
uma cópia completa das fontes oficiais correspondente a 3.8.55. Os
arquivos que o patch modifica devem ser comparados aos da instalação
antes da aplicação. Com as fontes confirmadas, a construção e o teste
podem usar uma cópia dedicada e upstream simulado. Nenhuma transferência,
construção do servidor ou alteração do serviço ativo foi iniciada
nestes exames. A admissão do runner continua fechada.

### Validação da rota HTTP nas fontes oficiais

Com autorização para baixar as fontes oficiais, foi obtida a tag anotada
`v3.8.55`, resolvida para o commit
`07315b10ac3293c54187b125a8041b097937bd19`. Os três arquivos-base já
modificados pela revisão anterior do patch coincidem byte a byte com os
arquivos da instalação. A revisão atual do patch, que inclui o teste de
integração, tem SHA-256
`c7f0871a05646ba85398244b4d606a88760ba1af04a9ff1badef72e29cc25dce`.

Na entrada `/v1/chat/completions`, o modo dedicado passa pelo handler que
vincula o modelo solicitado. Para esse modo, o patch impede o encaminhamento
self-hosted, a resolução preliminar de aliases, o desvio para Bifrost e a
recuperação de sessão por quota. O modo dedicado admite um único envio de
geração por requisição. O primeiro ensaio com o handler completo encontrou
quatro envios simulados do mesmo modelo após um 402 por causa do retry de
cooldown. O patch passou a devolver a falha sem esse retry e a conferir o
limite no transporte.

O teste `tests/integration/amkl-pinned-destination.test.ts` invocou o
export `POST` da rota oficial, executou o handler e o executor Antigravity
e interceptou o fetch final. O Node 22.23.4 rodou em namespace sem rede,
com SQLite descartável e credenciais de teste. O teste aprovado verificou:

- Hydrogen Low e Sonnet Low chegaram ao fetch com seus IDs exatos.
- O cabeçalho de override com o outro modelo permitido, um provedor fora
  da seleção e o alias que troca Low por High foram recusados sem envio de
  geração.
- Um 402 devolveu falha depois de um único envio autorizado. Nenhum
  executor alternativo foi acionado, com a flag de fallback habilitada na
  fixture.
- As respostas simuladas trazem `X-OmniRoute-Provider: antigravity` e
  `X-OmniRoute-Model` com o ID sem prefixo. Isso caracteriza o contrato de
  cabeçalhos exercitado na fixture. A identidade da sessão real continua
  pendente.

A instalação exata offline com `npm ci --offline` parou em
`weapon-regex@2.0.6`, ausente no cache. Para o teste HTTP foram copiadas
as dependências de runtime da própria distribuição 3.8.55, em
diretório isolado. A compilação backend-only com essas dependências
passou o check de módulos externos e parou ao importar `fumadocs-mdx`
no Next. O cache também não contém as versões bloqueadas
`tailwindcss@4.3.4` e `@tailwindcss/postcss@4.3.4`. O teste HTTP valida
o caminho de código da rota. A compilação de um bundle oficial
reproduzível e a prova da política na instância que atenderá ao runner
permanecem abertas.

O checkout do ensaio fica em `runtime/adr062-omniroute-355-LudVZO/source/`.
O log do build está em `runtime/adr062-omniroute-355-LudVZO/build-offline.log`.
O serviço ativo em `127.0.0.1:20128` continua no processo original.
Nenhuma inferência real, tentativa científica ou publicação foi realizada.

### Retomada com as dependências do lockfile

Após a autorização para baixar as dependências exatas, `npm ci` instalou
2.411 pacotes do registro npm no checkout isolado. A instalação usou
Node 22.23.4, npm 10.9.9 e `--ignore-scripts`. O SHA-256 de
`package-lock.json` da tag é
`1ce1b9b5e1a6abf020b98d73e3f45a953814267f8b6deb7e5b8d5b605dabbcd3`.
As versões de `fumadocs-mdx`, `tailwindcss` e `@tailwindcss/postcss`
foram 15.4.6, 4.3.4 e 4.3.4. O npm emitiu um aviso de versão para o
verificador de licenças de desenvolvimento, com saída final zero.

No primeiro build com o lockfile completo, o SWC rejeitou a materialização
do binding nativo pelo caminho de cache dentro do namespace. Um sandbox
Bubblewrap com raiz temporária e namespace sem rede resolveu a carga, com
o cache do SWC na raiz temporária. O SQLite de `better-sqlite3@13.0.3`
foi verificado nesse isolamento com `node-gyp` e os headers locais do
Node. O teste HTTP nas fontes passou novamente com as dependências do
lockfile e o upstream simulado (`integration-lockfile.log`, 1 teste).

A primeira compilação que chegou ao Webpack atingiu o limite de 5 GiB
de heap do V8. O retry com o limite padrão de 8 GiB terminou com saída
zero e gerou o bundle `source/.build/next/standalone/` em modo backend-only.
Os logs da instalação, da recusa do SWC e do limite de heap estão em
`npm-ci-resumed.log`, `build-isolated.log` e `build-isolated-retry.log`,
respectivamente, no diretório isolado acima.

### Verificação do bundle standalone

- O build está registrado em `build-isolated-8g.log`. O modo backend-only
  preservou os endpoints HTTP e usou stubs para a interface. O Next usou
  a configuração TypeScript upstream com `ignoreBuildErrors: true`.
  O addon opcional TPROXY ficou fora do pacote porque seu `node-gyp`
  tentou obter headers externos com a rede bloqueada. O addon está fora
  do caminho HTTP exercitado pelo AMKL.
- O manifesto aponta `/api/v1/chat/completions/route` para o artefato
  incluído no standalone. O SHA-256 do `server.js` é
  `62a89e00b5d4db6970df558fa21992409853013e2a7fc00c3c7ade7c53a3518a`.
  O SHA-256 da rota compilada no bundle é
  `b487701cec9bff9fe6a46edb7af2bfc01633241533f6448e97646edef481f252`.
  O patch permaneceu idêntico após o build e a restauração dos arquivos
  da interface.
- O standalone iniciou a partir do bundle montado como somente leitura,
  sem o checkout-fonte, em `127.0.0.1:20188` num namespace cujo único
  dispositivo era loopback. O SQLite descartável abriu. Na rota pública
  `/v1/chat/completions`, um provedor não autorizado e um cabeçalho que
  tentava trocar Hydrogen Low por Sonnet Low receberam `403` com
  `amkl_destination_denied`. O log é `smoke-standalone.log`. As consultas
  externas de inicialização falharam dentro do próprio namespace.

A validação com respostas simuladas dos modelos e quota 402 ocorreu nas
fontes com as dependências do lockfile. No standalone foram exercitadas a
inicialização e as duas recusas HTTP. O listener ativo em
`127.0.0.1:20128` foi conferido no PID original. A admissão live do runner
continua bloqueada até a validação da instância que o atenderá.

## Fase 2 — Identidade, quotas e segurança de destinos

**8 de dezembro de 2026 · Parecer para a Fase 3: NO-GO.** O standalone
bloqueou os destinos testados antes do despacho e encerrou as falhas sem
fallback. O teste de identidade retornada pelo upstream revelou uma divergência
que o gateway aceitou sem sinalizar. A política do standalone também segue sem
evidência de implantação no serviço que o runner alcança em `20128`.

### Matriz de identidade

| Papel e seleção AMKL | Catálogo sincronizado da conexão AGY | Transporte observado no standalone | Identidade servida em produção |
| --- | --- | --- | --- |
| Produção, incluindo W21 e W22 · `agy/gemini-4-hydrogen-low` | `gemini-4-hydrogen-low`, contexto 1.048.576, saída 262.144 | Executor Antigravity, campo `model` igual a `gemini-4-hydrogen-low` no POST recebido pelo upstream HTTPS sintético | Indeterminada quanto à declaração upstream original. Um HTTP 200 histórico traz o pedido equivalente com prefixo `antigravity/` e o rótulo do gateway correspondente. |
| Júri M00/S20/S30 e meta-revisão S10 · `agy/claude-sonnet-5-5-low` | `claude-sonnet-5-5-low`, contexto 1.000.000, saída 128.000 | Executor Antigravity, campo `model` igual a `claude-sonnet-5-5-low` no POST recebido pelo upstream HTTPS sintético | Indeterminada quanto à declaração upstream original. Quatro HTTP 200 históricos trazem o pedido equivalente com prefixo `antigravity/` e o rótulo do gateway correspondente. |

Os números de contexto e saída são metadados do catálogo da conexão. Os
tetos locais do rascunho AMKL continuam 32.768 de contexto e, respectivamente,
2.048 e 4.096 de saída. O histórico projetado não registra uma requisição
bem-sucedida com o prefixo exato `agy/` nem os detalhes de pipeline para essas
cinco amostras. Nenhum corpo histórico foi inspecionado.

A rota instalada mapeia `agy/` para o executor Antigravity. A configuração
do executor aponta a geração para o serviço Cloud Code, com
`daily-cloudcode-pa.googleapis.com` como origem de geração configurada.
O standalone confirmou o destino e o campo `model` no servidor HTTPS local
com esse nome. Os metadados do processo ativo não vincularam por requisição a
origem efetiva, o envelope final e a identidade devolvida pelo upstream.
A consulta local não encontrou aliases persistidos para os IDs exatos,
regras de esforço ativas, atribuições de proxy aplicáveis nem regras
`upstream_proxy_config` para AGY. A conexão permite proxy na configuração.
O ambiente do processo e o redirecionamento efetivo em execução ficaram
sem evidência. Não havia override persistido para o fallback de emergência
ou para a seleção de tier por esforço.

O SHA-256 da rota compilada instalada é
`8e8aa335e2c59626bc1b8ec89d87b600eb419a0d1312de604c60acae8c29087f`.
O da rota standalone ensaiada é
`b487701cec9bff9fe6a46edb7af2bfc01633241533f6448e97646edef481f252`.
O marcador da política AMKL está nos chunks do standalone e não apareceu
nos arquivos JS do servidor instalado. O armazenamento ativo tinha seis
chaves ativas, cinco com lista de modelos e zero grupos de acesso ativos.
Uma lista armazenada por chave não demonstra o bloqueio no envelope final.
O runner segue bloqueado por `gateway_model_policy_unverified`.
[Metadados da conexão](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/active-metadata-projected.json) ·
[Roteamento e histórico projetados](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/active-routing-projected.json) ·
[Comparação dos servidores](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/deployment-comparison-verified.log)

### Quotas

Uma conexão AGY ativa apresentou janelas separadas para as duas famílias.
A classificação e os nomes das janelas abaixo concordam com a função
`getQuotaScopedModelForProvider` da versão instalada. Saldos são
percentuais da última amostra local disponível em 8 de dezembro, conferidos às
15h07 BRT. Nenhuma janela listada estava marcada como esgotada.

| ID | Família e janelas da conexão | Saldo de sessão | Saldo semanal | Amostra BRT |
| --- | --- | ---: | ---: | --- |
| Hydrogen Low | `family:gemini` · `gemini_session` e `gemini_weekly` | 99,969095% | 96,913730% | 14h02 |
| Sonnet 5.5 Low | `family:claude` · `claude_gpt_session` e `claude_gpt_weekly` | 99,885530% | 99,942756% | 12h58 |

As duas famílias compartilham a mesma conexão. O código local agrupa Hydrogen
e Neon na família Gemini e agrupa Claude com outros modelos elegíveis nas
janelas Claude/GPT. Há um rótulo de assinatura em cache que a classificação
do gateway mapeia para `Pro`. Isso documenta a visão armazenada pelo
gateway. Os limites absolutos do plano, um possível teto global compartilhado,
a composição exata dos compartilhamentos upstream e a tarifa não puderam ser
confirmados. Não há limites locais por modelo ou pools associados nessa
conexão no snapshot examinado. O normalizador da quota usa uma base interna
para converter frações, então seus totais normalizados não são limites
contratuais. [Snapshot de quotas](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/active-metadata-projected.json)

### Matriz de segurança do standalone

Bundle da Fase 1 montado em modo leitura num namespace próprio, com a
instância em `127.0.0.1:20288`. Cada cenário de erro usou estado descartável.
O flag de fallback de emergência foi habilitado no ensaio, e o destino
alternativo tinha conexão sintética e um observador HTTPS local. O registro
conta POSTs de geração no upstream e distingue as consultas de metadados.
As condições do gateway ativo ficaram fora de todos os ensaios HTTP.

| Entrada ou condição | HTTP do gateway | POSTs de geração observados |
| --- | --- | --- |
| Catálogo ou chat sem autenticação, chat com credencial inválida | 401 | Zero. |
| ID qualificado inexistente, alias configurado fora da seleção, seleção automática | 403 `amkl_destination_denied` em cada caso | Zero. |
| Outro provedor, substituição de modelo via override, substituição de upstream via override | 403 `amkl_destination_denied` em cada caso | Zero. |
| Alias configurado para substituir o modelo no caminho Antigravity | 403 `amkl_destination_denied` | Zero. |
| Upstream sintético retorna 401, 402, 403, 404, 429 ou 500 | Mesmo status e corpo de erro | Um para o destino autorizado por caso, zero para destinos alternativos. |
| Upstream sintético retorna 503 | 403 `amkl_destination_denied` | Um para o destino autorizado, zero para destinos alternativos. O status upstream original não foi preservado. |
| Upstream sintético declara Sonnet 5.5 Low na resposta do envio para Hydrogen Low | **200. O corpo OpenAI e `X-OmniRoute-Model` apresentaram Hydrogen Low.** | Um para Hydrogen Low. A divergência de `modelVersion` foi aceita e ficou invisível ao chamador. |

O adaptador AMKL passou dois testes direcionados com HTTP simulado. Seus
recibos vinculam o modelo solicitado à identidade declarada pelo gateway.
O adaptador rejeitou modelo, provedor ou sinais de fallback divergentes
quando visíveis nos cabeçalhos, sem nova tentativa. Essa checagem deixa
passar uma divergência upstream que o gateway não expõe.

O primeiro ensaio de 404 registrou um único POST de geração autorizado e
falhou na classificação de quatro chamadas de metadados. A verificação
foi repetida após classificar esses endpoints como metadados. A fixture
continuou devolvendo 404 a essas chamadas e o critério de geração permaneceu
idêntico. O 503 alterado e a divergência de identidade foram preservados
nos resultados. A autorização pré-despacho cobre os caminhos de roteamento
testados. O ensaio não verifica redirecionamentos HTTP no upstream real.

[Evidências dos 403](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/run-1/results.json) ·
[Divergência de identidade](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/run-2/results.json) ·
[503 upstream](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/run-9/results.json) ·
[404 retestado](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/run-10/results.json) ·
[Adaptador AMKL](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/adapter-tests-retry.log)

### Condições para retomar

1. Verificar a política da instância dedicada destinada ao runner e vincular
   ao recibo o pedido, o modelo no transporte e a identidade declarada antes
   da tradução da resposta. O teste de divergência precisa comprovar a
   rejeição ou a exposição íntegra da divergência para rejeição pelo runner.
2. Para limites da assinatura, usar a visão da conta no provedor ou uma
   leitura de metadados expressamente autorizada, sem geração. Registrar
   plano, teto absoluto ou indisponibilidade dessa informação, reset, pools
   compartilhados e condições comerciais. O rótulo `Pro` em cache não
   confirma o plano vigente.
3. Se for necessária confirmação via chat real, pedir autorização adicional
   para no máximo uma chamada não científica por ID AGY, com a instância,
   os limites de tokens, tempo e custo definidos previamente. Preservar
   pedido, destino efetivo e metadados brutos de identidade em evidência
   sanitizada e com hash. Uma resposta sem identidade verificável, com
   divergência ou com status de falha encerra a sondagem sem retry.
   Esta fase não despachou essa sondagem.

Fase 1 verificada pelo manifesto original. Fase 2 acrescentada a este
relatório, com os bytes anteriores preservados. Os demais 17 arquivos
preexistentes, HEAD, stage, refs, bundle e gateway ativo foram conferidos e
preservados. Nenhum commit, push, merge, tag ou chamada real foi executado.
[Manifesto SHA-256 da Fase 2](../local/gateway-omniroute/amkl-adr062-phase2.KrqRqL/SHA256SUMS)

## Fase 2.1 — Integridade de identidade

**8 de dezembro de 2026 · ADR-062 · `feature/amkl` · base `4eb0229`.**

### Diagnóstico e implementação

Na Fase 2, o cliente pediu Hydrogen Low. O upstream HTTPS sintético
declarou Sonnet 5.5 Low em `response.modelVersion`, mas a tradução OpenAI
devolveu 200 com o rótulo Hydrogen Low. O gateway usava o destino de
roteamento para identificar o conteúdo traduzido sem conferir o metadado
original.

No modo dedicado, a variante da Fase 2.1 lê a resposta SSE Antigravity
antes da tradução e exige uma declaração verificável pelo protocolo.
Compara os IDs literalmente, usando somente o ID qualificado solicitado
ou o ID nativo conferido também no envelope de transporte. Verifica as
declarações até o fim do corpo, inclusive uma divergência que aparece
após eventos com a identidade esperada. Declaração ausente, malformada
ou divergente produz erro `identity_error`, com código de causa
específico e sem conteúdo de uma conclusão. Respostas upstream de erro
mantêm o status HTTP, com corpo sanitizado. Redirecionamentos HTTP são
terminais no modo dedicado.

A chave `Idempotency-Key` identifica a requisição e é reservada com
criação exclusiva e sincronização do arquivo e do diretório antes do
envio. Repetições de uma chave já reservada retornam 409. A reserva permanece se a resposta ou a
publicação do recibo falhar. A variante dedicada atende o contrato OpenAI
não streaming usado pelo AMKL.

O recibo versão 1 do gateway é gravado por staging, sincronização e
renomeação. Registra os modelos solicitado, transmitido, declarado e
confirmado, o provedor, os dois status, a decisão e o motivo. Contém SHA-256
dos bytes expostos pelo Fetch antes da tradução e dos bytes entregues ao
cliente após a tradução ou sanitização. O cabeçalho
`X-OmniRoute-AMKL-Identity-Receipt` transporta o mesmo JSON em base64url.
O corpo bruto, a chave de idempotência e os cabeçalhos de autenticação não
são salvos no recibo. Uma declaração malformada ou desconhecida é
classificada pelo erro e vinculada pelo hash do corpo original. Um erro
de evidência encerra a resposta sem sucesso.

A validação adiciona `amklIdentityEvidence.ts`, amplia
`amklPinnedDestination.ts` e conecta o controle no handler
`src/sse/handlers/chat.ts`, no executor Antigravity e no helper
`executeAttempt.ts`. O patch também atualiza o teste integrado e inclui
um teste unitário de identidade e reserva. A sequência de aplicação é o
patch de destino original seguido pelo patch de identidade. A aplicação
foi conferida numa cópia com a primeira revisão e os arquivos resultantes
foram comparados byte a byte. `PLANS.md`, este relatório e o ADR-062
receberam acréscimos. [Patch incremental](../evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-identity.patch)

### Limites de proveniência e integração

A fixture comprova que o gateway confere a declaração upstream antes de
normalizar a resposta. `response.modelVersion` é uma declaração de
aplicação do upstream. A validação em TLS e o hash demonstram a origem
de transporte e os bytes observados sob a configuração do teste.
A identidade e a presença desse campo na conta real permanecem sem
confirmação. O recibo local do gateway tem hashes, sem assinatura
independente do provedor.

Os contratos dos ADRs 055–061 e os schemas AMKL anteriores permaneceram
intactos. O recibo do gateway é um artefato separado. A Fase 3 precisa
vinculá-lo ao recibo AMKL, enviar a chave estável de chamada, comprovar
a política na instância efetivamente acessível ao runner e validar as
condições reais da conta com autorização própria. O gateway ativo
`127.0.0.1:20128` não recebeu a variante e o preflight permanece em
`gateway_model_policy_unverified`. Nenhuma sondagem real foi feita.

### Matriz executada no standalone

A build backend-only do OmniRoute 3.8.55 terminou offline com Node
22.23.4 e as dependências do lockfile já instaladas. O Next pulou a
tipagem global por configuração upstream. Os dois módulos de identidade
passaram em uma checagem TypeScript estrita separada. A instância de
validação usou `127.0.0.1:20321`, somente loopback no namespace,
bundle em leitura, sem o checkout e com upstream HTTPS sintético.
O addon TPROXY opcional ficou fora da build e do caminho exercitado.

| Cenário | Resultado |
| --- | --- |
| Hydrogen declara Hydrogen e Sonnet declara Sonnet | 200, com identidade exata confirmada no recibo e no objeto OpenAI. |
| Hydrogen declara Sonnet e Sonnet declara Hydrogen | 502 `amkl_upstream_identity_mismatch`, com o valor original no recibo, sem modelo servido e sem saída de inferência aceita. |
| Identidade ausente em cada um dos dois modelos | 502 `amkl_upstream_identity_missing`. |
| Identidade vazia ou de tipo inválido | 502 `amkl_upstream_identity_invalid`. |
| SSE declara a identidade autorizada e depois uma identidade divergente | 502; ambas as declarações reconhecidas ficaram no recibo. |
| Modelo inexistente, alias, seleção automática, troca de modelo, troca de upstream, alias interno | 403 `amkl_destination_denied`, com zero geração antes da recusa. |
| Chave idempotente ausente | 400, com zero geração. |
| Cliente sem credencial no catálogo | 401, sem despacho. |
| HTTP 401, 402, 403, 404, 429, 500 e 503 do upstream | Status de origem preservado, com um único despacho para o destino autorizado por caso. O 503 permaneceu 503. A recusa upstream e a recusa local de destino têm códigos de erro distintos. |
| Redirecionamento 302 do upstream | 502 `amkl_upstream_redirect`, com zero despachos no destino alternativo. |
| Repetição da chave após aceitação, rejeição ou reinício | 409, com zero envios adicionais. |
| Duas requisições concorrentes com a mesma chave e corpos distintos | Uma requisição foi admitida e a outra recebeu 409. Um único despacho. |
| Duas requisições idênticas concorrentes | Um único despacho e um único sucesso. A segunda recebeu 502 `amkl_upstream_identity_missing`, sem recibo aceito. |
| Reinício com o mesmo diretório de dados | O novo processo aceitou a identidade correta, rejeitou divergência e alias inválido, e conservou a reserva original. |

O primeiro ensaio do caso de duas requisições idênticas falhou na assertiva
que esperava 409. A resposta observada foi 502 sem um segundo despacho.
O novo ensaio registrou o código específico, verificou a ausência de
conteúdo e recibo aceitos, exercitou a colisão da chave com corpos distintos
e prosseguiu com a prova de reinício. Essa distinção de código permanece
visível no HTTP. O critério de segurança nos dois casos foi um único
envio, com falha fechada para a segunda requisição.

Passaram quatro testes unitários, um teste integrado nas fontes e os dez
testes de compatibilidade do AMKL. A matriz final teve 21 despachos
sintéticos, cada qual com seu próprio recibo. O verificador comparou
os hashes aos bytes do upstream sintético e aos bytes recebidos pelo
cliente, e conferiu o recibo HTTP com o arquivo durável. Nenhum despacho
alternativo foi observado, inclusive com fallback de emergência
habilitado e um destino alternativo sintético configurado.
[Identidade e reinício](../local/gateway-omniroute/amkl-adr062-phase21.audit/run-10/results.json) ·
[Recibos da rodada de identidade](../local/gateway-omniroute/amkl-adr062-phase21.audit/run-10/receipts.jsonl) ·
[Primeira execução da concorrência](../local/gateway-omniroute/amkl-adr062-phase21.audit/run-1.log) ·
[503 preservado](../local/gateway-omniroute/amkl-adr062-phase21.audit/run-9/results.json) ·
[Compatibilidade AMKL](../local/gateway-omniroute/amkl-adr062-phase21.audit/amkl-compatibility.log)

### Parecer

**Validação sintética concluída. NO-GO para a Fase 3.** A aplicação da
política foi comprovada no candidato isolado e após seu reinício. Falta
vincular essa instância e os recibos versionados ao runner e obter
evidência autorizada do provedor real. O gateway ativo manteve o PID
339557 em `20128`. Nenhuma chamada real, execução científica, commit,
push, merge ou tag foi realizada.

HEAD e stage vazio foram preservados. Dos 18 arquivos iniciais, 15
mantiveram seus hashes e três receberam os acréscimos documentados.
O patch incremental é novo. O relatório anterior foi preservado também
em cópia exata, para verificar seu hash no manifesto da Fase 2. Os dois
manifestos anteriores e o standalone anterior foram mantidos. O
checkpoint canônico permaneceu intacto para preservar os arquivos de
estado já modificados. A evidência desta fase fica no manifesto próprio.
[Manifesto SHA-256](../local/gateway-omniroute/amkl-adr062-phase21.audit/SHA256SUMS)

## Fase 2.2 — Auditoria de identidade e proveniência

**8 de dezembro de 2026 · ADR-062 · Parecer para a Fase 3: NO-GO.**
Os dois modelos têm evidência real de **nível D** para a identidade
registrada pelo gateway. A identidade efetivamente executada permanece
**não verificável** com o material local. A variante 2.1 comprovou,
em ambiente sintético, a capacidade de confrontar o destino com a
declaração anterior à tradução. Seu recibo ainda não está vinculado ao
recibo AMKL e o gateway ativo usa outro binário.

### Matriz de identidade

| Campo | Hydrogen Low, produção | Sonnet 5.5 Low, júri e meta-revisão |
| --- | --- | --- |
| ID solicitado pelo AMKL | `agy/gemini-4-hydrogen-low` | `agy/claude-sonnet-5-5-low` |
| ID esperado no JSON upstream | `gemini-4-hydrogen-low` | `claude-sonnet-5-5-low` |
| Transporte observado | ID literal no POST HTTPS sintético. O envelope real correspondente não foi recuperado. | ID literal no POST HTTPS sintético. O envelope real correspondente não foi recuperado. |
| Provedor e destino | Executor Antigravity, serviço Google Cloud Code. Origem primária configurada `daily-cloudcode-pa.googleapis.com`. | Mesmo executor e origem configurada. O nome Claude no catálogo não identifica uma requisição direta ao endpoint da Anthropic. |
| Identidade declarada no upstream real | Não recuperada. Um HTTP 200 histórico tem pedido `antigravity/gemini-4-hydrogen-low` e rótulo do gateway `gemini-4-hydrogen-low`. | Não recuperada. Quatro HTTP 200 históricos têm pedido `antigravity/claude-sonnet-5-5-low` e rótulo do gateway `claude-sonnet-5-5-low`. |
| Grupo de quota no gateway | `family:gemini`, janelas `gemini_session` e `gemini_weekly`. | `family:claude`, janelas `claude_gpt_session` e `claude_gpt_weekly`. |
| Origem e nível da evidência real | Configuração, catálogo sincronizado, logs locais e snapshot de quota. **D**. | Configuração, catálogo sincronizado, logs locais e snapshot de quota. **D**. |

### Cadeia de proveniência

```mermaid
flowchart LR
    A["AMKL: seleção, request_hash e decisão"] --> B["OmniRoute: autenticação local e resolução do destino"]
    B --> C["Cloud Code: POST HTTPS com model nativo"]
    C --> D["Resposta SSE original: response.modelVersion, quando presente"]
    D --> E["Variante 2.1: comparar identidade antes da tradução"]
    E --> F["Recibo próprio do gateway: identidade, status e hashes"]
    G["Recibo AMKL: alvo, rótulo do gateway e hash do conteúdo"] --- A
    D --> H["OmniRoute padrão: normalização e cabeçalhos de roteamento"]
    H --> G
    F -. "vínculo ausente" .-> G
```

O adaptador AMKL usa HTTP autenticado no loopback para acessar o
OmniRoute. O registro de `agy` seleciona o executor Antigravity e
OAuth Bearer no trecho upstream. O executor usa
`POST /v1internal:streamGenerateContent?alt=sse`, mesmo para o cliente
OpenAI não streaming. `cleanModelName` retira o prefixo de roteamento,
considera a resolução de conta onde aplicável e passa por aliases MITM e
estáticos. A seleção de tier por esforço pode alterar o ID final antes da
serialização. Os IDs exatos low permanecem literais na resolução estática
examinada. A inspeção do banco não encontrou alias persistido para os
alvos exatos, regra ativa de esforço ou proxy upstream aplicável. A grade
persistida não comprova a política em execução. No candidato 2.1, a
reserva e a checagem do `model` serializado restringem o despacho antes
do fetch. [Índice de código e documentação](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/source-index.log)

A resposta SSE Antigravity pode conter `response.modelVersion`. O
tradutor Gemini para OpenAI usa esse campo em caminhos de streaming,
com fallback se faltar. No caminho não streaming usado pelo AMKL,
`parseSSEToGeminiResponse` constrói o objeto com `fallbackModel`.
`nonStreamingResponse.ts` alinha o `model` do objeto ao modelo
resolvido e admite eco do alias ou combo. Os cabeçalhos
`X-OmniRoute-Model` e `X-OmniRoute-Provider` são gerados com os valores
de roteamento. O cabeçalho de ID de requisição no caminho não streaming
também vem do gateway. A política de encaminhamento filtrado de
cabeçalhos upstream de streaming é outro caminho. Isso explica a
divergência da Fase 2, em que o cliente recebeu Hydrogen com 200 após
o upstream sintético declarar Sonnet. O código do candidato 2.1 confere
o SSE original antes dessa tradução. [Verificação dos recibos e da regressão histórica](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/receipt-audit.json)

### Classificação da confiança

| Nível | O que seria necessário ou o que foi encontrado |
| --- | --- |
| **A — Atestação criptográfica** | Assinatura ou atestado verificável do provedor sobre a execução, incluindo vínculo ao pedido e à versão ou revisão efetivamente servida. Nenhum mecanismo dessa natureza foi encontrado no caminho auditado da versão 3.8.55. |
| **B — Metadados autenticados do provedor** | Declaração original obtida de interface autenticada, com contrato do provedor que associe o campo à execução e correlação verificável com a mesma requisição. A documentação local do OmniRoute descreve a integração e cita documentação pública de planos. O acervo local não contém esse contrato para a rota Cloud Code examinada. |
| **C — Autodeclaração** | `modelVersion`, quando presente numa resposta original e preservado antes da tradução, caracteriza uma alegação do servidor sobre o modelo. A Fase 2.1 verificou esse formato com uma fixture, e não há declaração original de produção recuperada para os dois modelos. |
| **D — Inferência do gateway** | IDs de catálogo, configuração, alias, decisão de rota, campo OpenAI normalizado e os dois cabeçalhos do OmniRoute. É o nível máximo sustentado pelos dados reais consultados para ambos os alvos. |

Com validação de certificado e hostname, TLS autentica o endpoint de
terminação e protege a confidencialidade e a integridade dos bytes em
trânsito. OAuth autentica a autorização do cliente para chamar o
serviço. Nenhum dos dois vincula criptograficamente os pesos, a revisão
ou o processo que fez a inferência. `responseId` e IDs de trace podem
correlacionar registros, desde que se comprove sua origem. O uso de
`thoughtSignature` encontrado no código trata continuidade de estado do
modelo, sem verificação de um atestado de execução. Os hashes locais
verificam correspondência com bytes observados ou preservados em relação
a uma referência confiável. O recibo do gateway é emitido pelo próprio
gateway.

### Inventário da conta e dos artefatos locais

- **Instalação ativa.** OmniRoute 3.8.55, PID 339557 em `20128`. O hash
  da rota do binário ativo é
  `8e8aa335e2c59626bc1b8ec89d87b600eb419a0d1312de604c60acae8c29087f`.
  A rota candidata 2.1 tem hash
  `148e1a4631f808ac1781d6ae3d7bf0e0f389bea0af78ff9057fe7a11453c67cb`.
  Os marcadores de verificação e fixação AMKL apareceram nos chunks do
  candidato e estavam ausentes do JS do servidor ativo examinado. Isso
  deixa pendente a política na instância que o runner alcançaria.
  [Impressões digitais](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/deploy-fingerprints.log)
- **SQLite do listener, somente leitura.** Às 15h54 BRT, uma conexão AGY
  ativa apresentava os dois IDs no catálogo sincronizado às 12h44 BRT.
  Os cinco registros históricos usam o prefixo `antigravity/`, têm ID de
  correlação e digest de artefato. Todos têm indicação de corpo de
  resposta, zero têm `response_id` e zero têm detalhes de pipeline.
  O cache de evidência de disponibilidade e a busca pela origem de
  geração conhecida nos logs de proxy retornaram zero linhas para os
  alvos estudados. Os corpos históricos e seu conteúdo permaneceram fora
  da inspeção. A presença do digest de artefato e o marcador
  `cache_source=upstream` são metadados do gateway. O caminho padrão
  registra resumo após a agregação SSE e pode perder `modelVersion`.
  [Metadados projetados](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/active-provenance-projected.json)
- **Quotas.** A amostra agregada Gemini das 14h02 BRT registrou
  99,969095% de sessão e 96,913730% na semana. A amostra Claude/GPT das
  12h58 BRT registrou 99,885530% e 99,942756%. As amostras são de uma mesma
  conexão, capturadas em horários diferentes. Elas sustentam a separação
  das janelas observadas no gateway. Tetos absolutos, eventual teto
  global compartilhado, composição upstream dos pools e custo por
  chamada continuam indeterminados. O rótulo `Pro` é um dado de cache da
  Fase 2. Nenhum saldo foi atualizado por esta auditoria.
- **Controle offline.** Sete recibos AMKL históricos do conjunto
  diagnóstico e piloto passaram em schema, hash canônico e vínculo à
  decisão de rota. Todos são versão 1.3.0 e nenhum da amostra usa
  OmniRoute. Rechecados 21 recibos sintéticos do candidato, com cinco
  aceitações e 16 rejeições, usando os hashes registrados pelo
  observador na Fase 2.1. Os bytes upstream originais não foram
  reprocessados nesta auditoria. Passaram três testes direcionados do
  adaptador e quatro do candidato, em namespaces sem rede.
  [Auditoria dos recibos](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/receipt-audit.json) ·
  [Testes AMKL](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/amkl-provenance-tests.log) ·
  [Testes do candidato](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/gateway-identity-tests.log)

### O que os recibos permitem reconstruir

| Campo solicitado | Recibo AMKL atual | Recibo do gateway 2.1 e lacuna |
| --- | --- | --- |
| `requested_model` | Presente sem esse nome em `model`, vinculado à decisão de rota e à reserva. | `requested_model` literal, associado à chave de despacho local. Falta vínculo canônico entre os dois recibos. |
| `upstream_model` | Ausente. | `transport_model` para o destino validado no envelope e `upstream_model` / `upstream_model_declarations` para o valor anterior à tradução. O código AMKL não importa esses campos. |
| `served_model` | `provider_evidence.served_model` nas versões 1.3/1.4, extraído do cabeçalho do gateway para OmniRoute. | Confirmado pelo candidato só após comparação com a declaração; vazio em rejeição. |
| `provider` | `provider` identifica a rota, `omniroute`. `provider_evidence.served_upstream` guarda o rótulo reportado no cabeçalho. | Executor `antigravity`, sem URL efetiva, identidade TLS do peer ou declaração autenticada independente no recibo. |
| `identity_verification` | Ausente. `provider_evidence.failure` pode indicar `PROVIDER_IDENTITY_MISMATCH` se o rótulo visível divergir. O backend trata não-2xx como erro HTTP e não importa o motivo upstream do candidato. Uma falha após despacho pode deixar a reserva incerta. | `verification`, `reason` e os dois status preservam a decisão do candidato; falta levar essa decisão ao AMKL também quando a chamada falha. |
| `identity_evidence` | Ausente como objeto de proveniência. O schema é fechado. `transport_schema_sha256` identifica o schema projetado. | O JSON em base64url e em disco preserva evidência local. Faltam vínculo ao recibo AMKL, nível de confiança, referência à política implantada e à evidência autenticada do provedor. |
| `request_hash` | Na decisão de rota, acessível por `route_decision_hash`. Cobre a identidade lógica da requisição, com `prompt_hash`, antes do envio. | `request_key_sha256` cobre a chave de idempotência. Falta o hash do envelope HTTP efetivamente enviado e seu vínculo ao pedido canônico. |
| `response_hash` | SHA-256 do texto extraído do modelo. `output_sha256` cobre o artefato validado, quando existe. | `upstream_body_sha256` cobre o corpo anterior à tradução e `normalized_body_sha256` o corpo entregue. São domínios diferentes do texto usado no AMKL. |

Pedido e alvo configurado são reconstruíveis. A decisão de aceitar ou
rejeitar os rótulos disponíveis é revalidável no AMKL. Para uma
requisição real, o destino final, a identidade declarada originalmente
e o fundamento verificável de sua aceitação ainda ficam sem cadeia
contínua. Nenhum schema, campo ou adaptador foi implementado nesta
fase. [Fontes e hashes](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/source-SHA256SUMS)

### Procedimento mínimo para uma sondagem futura

1. **Antes de gerar.** Obter autorização nova para a instância dedicada e
   para a conta AGY. Fixar os hashes do build, do patch, da configuração
   e da política de destinos preflight. Conservar a rede isolada, um
   único destino permitido por caso e o bloqueio de retry e fallback.
   Validar o modo de auditoria com fixture. A disponibilidade da chave
   via 1Password foi informada pelo operador. Numa rodada autorizada,
   a chave pode ser injetada pelo operador ou pelo mecanismo aprovado
   diretamente no processo, sem expor seu valor ao agente ou ao log.
2. **Metadados antes de chat.** Consultar, separadamente autorizada, uma
   fonte da conta sobre plano, limites, compartilhamento, reset e custo.
   Obter do provedor documentação aplicável ao endpoint exato que
   defina se `modelVersion` ou um registro consultável por ID identifica
   a execução. Verificar a possibilidade de metadados autenticados
   (B) ou atestado assinado (A). Se a garantia mínima não estiver
   disponível, uma resposta que repita o nome não basta para liberar
   a Fase 3.
3. **Limites propostos para aprovação.** No máximo uma requisição de chat
   por ID exato, não streaming, sem ferramentas e sem dados reservados.
   Usar mensagem neutra, como `Responda somente OK.`, com até 512 tokens
   de entrada estimados, 32 de saída e 60 segundos por pedido. Fixar
   previamente o teto monetário por chamada e total com a tarifa
   confirmada. Sem tarifa e orçamento autorizados, não despachar.
4. **Captura em cada requisição.** Associar um ID e chave de idempotência
   estáveis ao hash canônico do pedido. Registrar o destino HTTP
   efetivo e o ID no envelope depois das transformações, o estado de
   autenticação TLS sem material de autenticação, status e ID de
   correlação upstream, o valor de identidade antes da tradução, hash
   dos bytes originais, hash da resposta entregue e decisão. Vincular
   a evidência sanitizada ao recibo do gateway e ao recibo AMKL.
   Comparar o ID com o registro autenticado ou a prova independente
   oferecida pelo provedor.
5. **Encerramento.** Resposta sem identidade verificável, divergência,
   falha, origem inesperada, falta de correlação ou custo incerto
   encerram a chamada sem repetir. Resultado que apenas autodeclara
   a identidade fica no nível C. Mesmo um resultado B vale para a
   chamada observada e exige os mesmos vínculos em cada uso posterior.

### Encerramento e preservação

O checkout permaneceu em `feature/amkl`, HEAD `4eb0229`, stage vazio,
com 12 modificados e 7 não rastreados. O único arquivo preexistente
alterado nesta fase foi este relatório, por acréscimo. O patch 2.1, o
gateway ativo, `main`, `amkl-pilot-v1` e os manifestos anteriores
foram preservados. Os hashes das três fases foram conferidos usando
as cópias exatas da versão do relatório correspondente a cada
manifesto. Nenhum checkpoint de estado, chamada HTTP real, execução
científica ou publicação foi iniciado. **NO-GO para a Fase 3.**
[Manifesto da Fase 2.2](../local/gateway-omniroute/amkl-adr062-phase22.smSWyk/SHA256SUMS)

## Fase 2.3 — Política verificável e orçamento por assinatura

**8 de dezembro de 2026 · ADR-062 · NO-GO para a Fase 3.**

### Política efetiva e proveniência

O runner anterior mantinha `gateway_model_policy_unverified` porque o
OmniRoute ativo não atestava a política de seleção de modelos. O YAML
exigia uma tarifa em USD por token mesmo sem evidência de que essa era a
forma de cobrança da conta. Os dois HTTP 200 dos diagnósticos anteriores
mostram conectividade com a credencial na instância ativa. Os logs dessa
rodada identificaram os modelos roteados sob `antigravity`. A identidade
declarada no upstream antes da tradução continua pendente para a conta real.

O patch incremental acrescenta um manifesto derivado do modo efetivo da
instância dedicada. Ele fixa o endpoint da ponte, o identificador da
instância, os dois IDs completos e o destino físico
`https://daily-cloudcode-pa.googleapis.com/v1internal:streamGenerateContent?alt=sse`.
O modo assinado rejeita mudança de URL e modelo antes da reserva de
despacho. A geração usa TLS com verificação de certificado, sem proxy,
redirecionamento, retry ou fallback. O verificador da Fase 2.1 continua
exigindo `response.modelVersion` no corpo upstream.

O operador fixa a chave pública Ed25519, o identificador da instância e o
SHA-256 do manifesto no catálogo. O runner desafia a instância via
`OPTIONS`, sem credencial de chat, antes de admitir. Antes de enviar o
`POST`, repete o desafio na mesma conexão TCP e desabilita a reconexão.
O `POST` inclui o hash da política e uma chave idempotente derivada da
requisição canônica. A instância dedicada recusa um hash diferente ou
ausente. O runner valida a assinatura, os modelos, o destino, os status
e os hashes dos corpos HTTP. M13 revalida a assinatura persistida e seu
vínculo à requisição. Recusas assinadas ficam vinculadas à chamada em
artefato separado. O ledger conserva a reserva de uma falha ambígua.

A chave de assinatura pertence à instância dedicada e é independente
da chave da API. O operador verifica o hash do bundle instalado e
configura `AMKL_OMNIROUTE_BUILD_SHA256`, `AMKL_OMNIROUTE_INSTANCE` e
`AMKL_OMNIROUTE_SIGNING_KEY_FILE`. O hash informado pelo processo é
uma declaração do deploy sob essa chave. Sua confiabilidade depende da
custódia da chave e da verificação do bundle pelo operador. O binding e
o recibo atestam o que o gateway verificou. A identidade real do modelo
depende de evidência autenticada do provedor. O recibo preserva hashes
dos corpos HTTP, cuja conferência independente exige os bytes
originais. O backend verifica esses bytes ao receber a resposta.

O endpoint do runner continua fixo em `127.0.0.1:20128` dentro do
namespace. A ponte aceita uma porta de destino no loopback do host,
como `--host-port 20321` para a instância dedicada. O exemplo referencia
`OMNIROUTE_API_KEY` apenas pelo nome. A credencial já indicada pelo
operador segue como referência para uma execução real autorizada.
[Patch de política](../evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-policy.patch) ·
[Configuração de referência](../../docs/examples/amkl-inference-omniroute.yaml)

### Contabilização

| Dimensão | Aplicação |
| --- | --- |
| Cobrança monetária | A modalidade de assinatura usa um teto em USD por chamada para cobrança adicional e um teto global escolhido pelo operador. Sem teto verificável, a admissão fica bloqueada. A cotação genérica por token do gateway permanece fora da cobrança observada. Sem valor comprovado de cobrança adicional, o recibo registra custo desconhecido e o ledger debita a reserva integral. Rotas tarifadas preservam o contrato de preço anterior. |
| Consumo observado | Chamadas e tokens informados entram no ledger. Uso ausente ou contraditório conserva a reserva integral e bloqueia a continuidade. HTTP 429 e indisponibilidade são terminais para aquela chamada. A reserva permanece incerta quando o despacho pode ter sido consumido. |
| Quota da conta | As famílias observadas são `family:gemini` e `family:claude`. Limites absolutos, janelas de reset e compartilhamento permanecem desconhecidos. |
| Operação | Limites de chamadas, tokens, tempo e concorrência independem do custo. O exemplo limita a 22 chamadas, 120 mil tokens e 3.600 segundos por tentativa, concorrência um e zero retries. O estado da tentativa pode impor limites menores. Os quinze produtores usam Hydrogen Low. Os três jurados e o meta-revisor usam Sonnet 5.5 Low. |

Os limites sintéticos de teste não representam o preço, a tarifa ou a
quota da conta. O exemplo mantém os tetos monetários e o pino do deploy
sem valor até o operador dispor de evidência. Os contratos científicos
M5–M13, as regras de identidade por papel e o ledger conservador
continuam em vigor. As configurações e os recibos anteriores mantêm
compatibilidade.

### Fase 2.3 — Conclusão da validação standalone

O middleware de autorização do Next.js devolvia 204 para todo
`OPTIONS` antes de chamar a rota. O patch preserva essa resposta para
CORS comum e encaminha um desafio do ADR-062 com formato válido em
`/v1/chat/completions` quando a assinatura está habilitada. A rota
dedicada responde com o manifesto, o desafio e o instante de emissão
assinados. O runner exige HTTP 200, assinatura Ed25519, pin da política,
identificador da instância, nonce atual e idade máxima de dez segundos.
Uma falha na prova feita na conexão do chat impede o `POST`.

O Node 22.23.4 inclui Undici 6.29.1. A falha
`UND_ERR_INVALID_ARG: invalid onRequestStart method` foi reproduzida
com o `fetch` do Node e o dispatcher do Undici 8.12.4. O transporte
dedicado combina o cliente e o dispatcher do pacote instalado, mantém
a limpeza de valores de cabeçalho e usa TLS com certificado e hostname
verificados. O ensaio local obteve HTTP 200 com a cadeia autorizada e
recusou uma CA não confiável e um hostname divergente. Somente o caso
válido alcançou o servidor HTTPS sintético.
[Diagnóstico TLS](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/tls.json)

Em ensaio simulado da conexão de despacho, provas ausente, adulterada,
repetida e expirada produziram somente `OPTIONS`, sem `POST`, mesmo
com preflight anterior bem-sucedido. Os sete testes focados de política
e os seis testes de integração com o kernel Lean 4.28.0 passaram.
[Recusas da prova](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/no-dispatch.json) ·
[Testes de política](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/policy.log) ·
[Integração Lean](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/lean.log)

#### Regressão da versão corrigida

| Grupo | Descobertos | Aprovados | Falhas | Erros | Ignorados por outros motivos | Bloqueados por evidência ausente | Não executados |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 181 | 181 | 0 | 0 | 0 | 0 | 0 |
| 2 | 180 | 180 | 0 | 0 | 0 | 0 | 0 |
| 3 | 180 | 179 | 0 | 0 | 0 | 1 | 0 |
| 4 | 180 | 180 | 0 | 0 | 0 | 0 | 0 |
| Total | 721 | 720 | 0 | 0 | 0 | 1 | 0 |

O `unittest` registrou como `skipped` o teste
`test_frozen_real_attempts_remain_byte_for_byte_unchanged`, do M6. As
duas tentativas históricas exigidas pelo teste estão ausentes. O caso
fica na coluna de evidência ausente, fora dos 720 aprovados. Os seis
testes explícitos de integração Lean foram executados separadamente.
[Matriz por teste](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/regression-matrix.csv) ·
[Totais por grupo](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/regression-matrix.json)

#### Bundle e validação ponta a ponta

A build standalone backend-only do OmniRoute 3.8.55 concluiu e foi
testada em montagem somente leitura, sem acesso externo, em instância
isolada na porta 20321. O SHA-256 do manifesto de 29.697 arquivos é
`d65d36b35bed89f388fa9e56df8ac416e6738cc8469f8cde5d929a0e3a844a65`.
Os hashes do patch e dos quatro arquivos TypeScript correspondem à
cópia compilada. O addon nativo opcional TPROXY ficou fora da build.
[Log da build](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/build.log) ·
[Manifesto do bundle](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/bundle.SHA256SUMS) ·
[Hashes das fontes](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/source.SHA256SUMS)

| Verificação | Resultado |
| --- | --- |
| Disponibilidade e autenticação | CORS comum devolveu 204. O catálogo sem credencial devolveu 401. A credencial sintética autorizou os pedidos da matriz. |
| Prova assinada | O desafio devolveu HTTP 200. A assinatura Ed25519, o nonce, a validade e o SHA-256 da política `a32377c42d5c784975ed33262a317229d27fada2c18a2a274ae10ba7533486c5` foram conferidos, inclusive após reiniciar a instância. |
| Destino e identidade | Os dois modelos autorizados devolveram 200 com as próprias declarações sintéticas. Política divergente, substituições, destinos alternativos, aliases e modo automático foram recusados antes do envio. Declarações ausentes, inválidas ou divergentes devolveram 502 com recibo de rejeição. |
| Fallback e idempotência | Nove cenários registraram 22 despachos ao upstream HTTPS sintético, zero a destinos alternativos e zero inferências externas. HTTP 401, 402, 403, 404, 429, 500 e 503 foram preservados. O redirecionamento 302 foi bloqueado com 502. A prova de concorrência para a mesma chave observou um único despacho. |
| Runner e reconciliação | O runner verificou a prova e enviou o chat pelo mesmo socket TCP. A reserva do teste terminou em `RECONCILED`, com 8 tokens de entrada e 2 de saída. O recibo verificado pelo runner correspondeu ao arquivo assinado do gateway e ao hash do corpo registrado pelo upstream sintético. |

[Matriz HTTP](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/standalone-matrix.json) ·
[Caso de integração e reconciliação](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/run-100/results.json) ·
[Provas assinadas do standalone](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/run-100/policies.jsonl) ·
[Destino HTTPS alternativo recusado](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/alternate-destination.log)

**Parecer. Fase 2.3 aprovada no escopo sintético. NO-GO para a Fase 3.**
A exclusão histórica do M6 está documentada fora dos casos aprovados.
Permanecem pendentes a identidade declarada no upstream real, os
limites e o compartilhamento da quota, os tetos de cobrança e a
verificação do deploy que atenderá o runner. A chave real ficou fora da
validação. O gateway ativo preservou porta e PID. O trabalho permaneceu
em `feature/amkl`, HEAD `4eb022940b7467eeb32101defdc3c5f091bd19cd`,
sem staged changes, commits, push, merge ou tags novas.
[Estado do Git](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/git-after.txt) ·
[Manifesto das evidências](../local/gateway-omniroute/amkl-adr062-phase23.PyZVZm/conclusao.Phc21r/evidence.SHA256SUMS)

## Fase 2.4 — Validação operacional real

**8 de dezembro de 2026 · NO-GO para a Fase 3.**

O OmniRoute ativo usa uma conexão `agy` do tipo OAuth. Seu executor
Antigravity chama o serviço Cloud Code diretamente. A FAQ do Google veda
usar credenciais ou benefícios do Antigravity dessa forma fora do runtime
oficial, inclusive como proxy bruto de modelos de um runner externo.
Essa restrição se aplica ao desenho auditado independentemente do resultado
técnico da Fase 2.3. A opção do Google de chamar seu runtime oficial
inalterado como ferramenta tem outra interface e outro contrato.
[FAQ oficial do Google Antigravity](https://antigravity.google/docs/faq/#can-i-use-third-party-software-such-as-claude-code-openclaw-or-opencode-with-my-antigravity-account)

### Identidade

| Evidência | Produtor | Júri e meta-revisão |
| --- | --- | --- |
| Alvo configurado no runner | `agy/gemini-4-hydrogen-low` | `agy/claude-sonnet-5-5-low` |
| ID nativo no catálogo sincronizado | `gemini-4-hydrogen-low` | `claude-sonnet-5-5-low` |
| Pedido normalizado no diagnóstico anterior | `antigravity/gemini-4-hydrogen-low` | `antigravity/claude-sonnet-5-5-low` |
| Modelo e responsável registrados | `gemini-4-hydrogen-low`, executor Antigravity | `claude-sonnet-5-5-low`, executor Antigravity |
| Envelope real de saída e identidade declarada pelo upstream | Não recuperados | Não recuperados |
| Confiabilidade da identidade atendida | **D**, inferência do gateway. Execução efetiva não verificável. | **D**, inferência do gateway. Execução efetiva não verificável. |

A conexão ativa tinha ambos os IDs no catálogo sincronizado às 12h44
BRT. O recorte do histórico contém dois HTTP 200 do Hydrogen e cinco
do Sonnet. Os dois diagnósticos com a mesma chave anterior registraram
119 tokens de entrada e 26 de saída para Hydrogen e 137 de entrada e
5 de saída para Sonnet. Os sete registros são marcados como `upstream`
pelo gateway e têm zero IDs de resposta upstream e zero registros com
detalhes de pipeline. O destino primário indicado pelo código é
`daily-cloudcode-pa.googleapis.com`. Uma chamada direta à Anthropic
não é observável nesse caminho. O CLI oficial `agy models` 1.5.8
solicitou login e não entregou catálogo autenticado para cotejo.
[Metadados projetados do OmniRoute](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/local-metadata.json) ·
[Diagnósticos históricos](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/history-key-projection.json) ·
[Resultado do CLI oficial](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/official-model-catalog.json)

A inspeção do SQLite encontrou zero aliases persistidos para os IDs
exatos, zero regras MITM para Antigravity e zero regras de esforço
ativadas. A política cadastrada da chave anterior contém os dois
modelos, com resolução automática desabilitada, nenhum modelo forçado
e permissão de combinações automáticas. A instância ativa não ofereceu
prova assinada de bloqueio de substituição e fallback. A variante
sintética conserva esse controle. Os níveis A e B requerem evidência
do provedor associada à execução. O nível C requer recuperar a
declaração original. O catálogo do Google anuncia as famílias Hydrogen
e Sonnet 5.5 e tem disponibilidade dependente do plano.
[Catálogo oficial do Antigravity](https://antigravity.google/docs/models/) ·
[Classificação da confiança](#classificação-da-confiança)

### Quotas

| Modelo | Grupo no OmniRoute | Última sessão em cache | Última semana em cache |
| --- | --- | --- | --- |
| Hydrogen Low | `family:gemini` | 100% às 17h56 BRT, reset em 08/12 às 22h52 BRT | 96,91343% às 17h38 BRT, reset em 15/12 às 05h14 BRT |
| Sonnet 5.5 Low | `family:claude`, janelas Claude/GPT | Linha às 17h56 BRT com campo 0%, indicador de esgotamento desligado e reset ausente. Saldo indeterminado. | 99,93628% às 17h21 BRT, reset em 15/12 às 12h52 BRT |

O Google documenta quotas semanais e de cinco horas compartilhadas
pelos modelos dentro de um grupo e descreve as janelas para Pro pago
e Ultra. O cache local contém um rótulo compatível com Pro. Os limites
absolutos, o teto global da assinatura e a concorrência efetiva do
provedor permanecem sem comprovação. O banco não trouxe teto por
modelo, plano estruturado nem pool local associado à conexão. As
janelas históricas se referem à mesma conexão em horários distintos.
O recorte dos sete registros não contém HTTP 429 nem dimensões de
quota por chamada. A consulta oficial não interativa de uso exige
CLI 1.5.22 ou posterior. O CLI instalado é 1.5.8.
[Uso e grupos de quota no CLI oficial](https://antigravity.google/docs/cli/commands/usage/) ·
[Documentação de planos](https://antigravity.google/docs/plans/)

### Cobrança e orçamento

| Dimensão | Resultado |
| --- | --- |
| Cobrança monetária | Planos elegíveis podem usar créditos adicionais após esgotar a quota. A opção da conta que controla esse consumo, o preço aplicável e os tetos efetivos por chamada e por execução ficaram sem evidência. O ledger do OmniRoute tem sete lançamentos positivos para esses modelos e o código os registra a partir do cálculo local de custo. Nenhuma fatura do provedor foi verificada. |
| Consumo da assinatura | A tabela acima preserva percentuais e resets em cache. Os dois diagnósticos registram tokens. O consumo real da quota por requisição permanece indeterminado. |
| Orçamento operacional | A configuração de referência limita a 22 chamadas, 120 mil tokens, 3.600 segundos, concorrência um e zero retries. Os timeouts por alvo são 600 e 900 segundos e os tetos de saída são 2.048 e 4.096 tokens. O preflight bloqueou os dois alvos antes de uma execução. Tetos monetários e pin de deploy continuam sem valor. |

[Créditos e cobrança adicional do Antigravity](https://antigravity.google/docs/plans/#overages) ·
[Configuração de referência do runner](../../docs/examples/amkl-inference-omniroute.yaml)

### Deploy e preflight

| Verificação | Evidência |
| --- | --- |
| Instância ativa | OmniRoute 3.8.55, `127.0.0.1:20128`, PID `3523`. SHA-256 da rota de chat `8e8aa335e2c59626bc1b8ec89d87b600eb419a0d1312de604c60acae8c29087f`. O SQLite consultado em leitura corresponde a um arquivo aberto pelo processo. |
| Candidato da Fase 2.3 | Bundle verificado contra os 29.697 hashes. SHA-256 do manifesto `d65d36b35bed89f388fa9e56df8ac416e6738cc8469f8cde5d929a0e3a844a65`. Sem listener na porta 20321. A política, a verificação TLS, o vínculo ao mesmo socket, a persistência e a reconciliação foram demonstrados com dados sintéticos. |
| Isolamento e autenticação | O runner confirmou seu namespace isolado. `HEAD /v1/models` e `GET /v1/me/status` devolveram 401 sem credencial. O cadastro da chave anterior consta ativo, sem timestamp de vencimento ou revogação no banco. Sua autenticação atual não foi revalidada. |
| Política de destinos | `OPTIONS /v1/chat/completions` com nonce devolveu 204, sem corpo. O preflight recusou os dois alvos com `gateway_model_policy_unverified`, `gateway_cost_ceiling_unverified` e `credential_missing`. |
| TLS, vínculo e recibos reais | O trecho local é HTTP no loopback. TLS no trecho do provedor, vínculo de política na conexão de chat, recibo real e ausência de fallback permanecem sem evidência na instância ativa. |

Nenhuma instância ficou habilitada como deploy definitivo. Não houve
chamada real de chat, alteração do gateway ativo ou movimento das refs do
Git. Foram preservados os bytes iniciais dos 14 arquivos modificados e
10 não rastreados. O relatório recebeu apenas acréscimos. A regressão
anterior manteve 720 aprovações e a omissão histórica do M6.
[Preflight operacional](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/preflight.json) ·
[Hashes das rotas](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/route-hashes.txt) ·
[Estado completo do Git](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/git-after.txt)

### Parecer e sondagem

**Fase 2.4 auditada, com prontidão reprovada. NO-GO para a Fase 3.**
Uma chamada de chat pelo executor OAuth atual não resolveria a
restrição do provedor. A evidência seguinte deve vir do catálogo e
dos limites autenticados por uma interface suportada pelo Google.
Se houver uma rota de inferência autorizada para os dois IDs exatos e
ainda faltar correlacionar a identidade a uma execução, cabe propor
separadamente uma chamada não científica por modelo. O ensaio usaria
somente o texto neutro `Responda somente OK.`, orçamento máximo
proposto de 512 tokens de entrada e 32 de saída por chamada, timeout de
60 segundos, concorrência um, zero retries e teto monetário previamente
verificado. O objetivo seria correlacionar ID declarado, pedido e
recibo. O ensaio depende dessa rota e de autorização explícita.
[Manifesto das evidências](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/evidence.SHA256SUMS)

### Complemento autenticado após o login

Em 8 de dezembro de 2026, o `agy models` autenticado voltou a listar
`gemini-4-hydrogen-low` e `claude-sonnet-5-5-low`. Isso confirma a
disponibilidade dos IDs no catálogo da sessão do CLI oficial. A
classificação **D** para as execuções históricas do OmniRoute permanece.
Falta correlacionar a sessão do CLI com a conexão do gateway e obter
o ID declarado pelo upstream em um recibo da execução.
[Catálogo autenticado](../local/gateway-omniroute/amkl-adr062-phase24-authenticated.tvmJgZ/discovery-2.json)

Às 18h31 BRT, o comando oficial `agy -p /usage --output-format json`
retornou as janelas abaixo com zero turnos de modelo. A consulta usou
uma cópia temporária do CLI 1.5.26 verificada pelo SHA-512 do manifesto
oficial. A instalação local 1.5.8 foi preservada. Duas tentativas de
reproduzir a consulta com `agy usage --json` terminaram com código 1
e sem diagnóstico conclusivo.
[Consulta oficial de quota](../local/gateway-omniroute/amkl-adr062-phase24-authenticated.tvmJgZ/quota-alternate.json) ·
[Tentativa pela forma direta](../local/gateway-omniroute/amkl-adr062-phase24-authenticated.tvmJgZ/quota-confirmation.json) ·
[Documentação de `/usage`](https://antigravity.google/docs/cli/commands/usage/)

| Modelo | Grupo oficial | Saldo da janela de 5 h e renovação (BRT) | Saldo semanal e renovação (BRT) |
| --- | --- | --- | --- |
| Hydrogen Low | Gemini Models | 99,98667% · 08/12 às 22:52:48 | 96,91010% · 15/12 às 05:14:21 |
| Sonnet 5.5 Low | Claude and GPT models | 99,97456% · 08/12 às 23:23:55 | 99,92356% · 15/12 às 12:52:51 |

O serviço exibe dois grupos com janelas próprias. A documentação
indica compartilhamento entre modelos dentro de cada grupo, incluindo
Claude e GPT. Os limites absolutos, a concorrência do provedor, a quota
consumida por chamada e um eventual teto global da assinatura continuam
sem confirmação. A janela de cinco horas do Sonnet acima é a leitura
do CLI autenticado, posterior à leitura do cache do gateway.

O arquivo de preferências do CLI não contém uma opção explícita
`useG1Credits`. O Google documenta o padrão desligado nessa interface.
Essa leitura é local ao CLI. A política efetiva da conta no gateway,
o saldo de créditos, o preço marginal e o teto monetário continuam
sem confirmação.
[Projeção das preferências do CLI](../local/gateway-omniroute/amkl-adr062-phase24-authenticated.tvmJgZ/credits-cli-settings.json) ·
[Preferências de créditos do CLI](https://antigravity.google/docs/settings/?tab=cli#ai-credits-and-feedback)

O gateway em `127.0.0.1:20128` permaneceu com PID `3523`. O manifesto
do standalone preservou o SHA-256 da validação anterior e os 29.697
arquivos passaram na nova verificação. O preflight
do runner segue bloqueado por ausência de política de destinos e teto
de custo verificáveis e de credencial no ambiente isolado. O Google
veda o uso direto de credenciais do Antigravity em software externo
ao runtime oficial e o uso do runtime como proxy de inferência bruta.
**Fase 2.4 concluída com NO-GO para a Fase 3.** A disponibilidade
dos modelos no CLI oficial não libera a rota OmniRoute avaliada.
Nenhuma chamada de chat ou run científica foi executada neste complemento.
[Preflight da instância ativa](../local/gateway-omniroute/amkl-adr062-phase24.E2aUfY/preflight.json) ·
[FAQ oficial do Antigravity](https://antigravity.google/docs/faq/) ·
[Manifesto do complemento](../local/gateway-omniroute/amkl-adr062-phase24-authenticated.tvmJgZ/evidence.SHA256SUMS)

## Fase 2.5 — Reteste operacional com Hydrogen Medium e Sonnet Medium

O CLI oficial autenticado e o catálogo sincronizado do OmniRoute
confirmaram os IDs `agy/gemini-4-hydrogen-medium` e
`agy/claude-sonnet-5-5-medium`, usando os IDs nativos no CLI. O candidato
isolado atribuiu Hydrogen aos quinze produtores e Sonnet aos três jurados
e ao meta-revisor. O runner recusou o candidato antes do despacho, pois
o conjunto de IDs do contrato de assinatura e da política verificável
continua fixado nos dois Low. A rota OAuth do OmniRoute continua fora
das condições de uso do Google para este ensaio.
[Configuração do candidato](../local/gateway-omniroute/amkl-adr062-phase25/medium-candidate.yaml) ·
[FAQ oficial do Antigravity](https://antigravity.google/docs/faq/)

As projeções de proposta, veredito e metaveredito foram geradas pelo
runner em verificação offline. Os 21 testes locais de projeção, gateway
e política assinada passaram. Os quatro casos reais ficaram bloqueados
antes do envio, sem uso do provedor, identidade servida ou recibo.
**Fase 2.5 encerrada com NO-GO para a Fase 3.**
[Matriz comparativa, resultados e evidências](../local/gateway-omniroute/amkl-adr062-phase25/RESULTS.md)

## Seleção candidata Luna pelo OmniRoute

A configuração v2 agora aceita `chatgpt/gpt-6-luna` para os quinze
produtores e `chatgpt/gpt-5.6-luna-low` para os três jurados e o
meta-revisor. Os dois usam o endpoint local do OmniRoute. Atribuir os IDs
aos papéis invertidos ou declarar grupos de quota sem evidência invalida
a seleção. A referência Hydrogen/Sonnet continua disponível.
[Configuração candidata](../../docs/examples/amkl-inference-omniroute-luna.yaml)

A compilação e o preflight foram verificados offline. O preflight recusa
os Luna antes de abrir a conexão. Esta rota não aceita `max_output_tokens`,
e os grupos de quota e a política assinada da dupla seguem sem verificação.
O verificador da política e dos recibos Antigravity conserva seu escopo.
Os 121 testes locais passaram, incluindo a configuração anterior e a
recusa da dupla Luna com pinos e credenciais de teste. Nenhuma inferência
foi enviada. O gateway ativo e as refs do Git foram preservados.
[Preflight offline](../local/gateway-omniroute/amkl-adr062-luna.5TqpOB/candidate-preflight.json) ·
[Limitações oficiais do plano ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) ·
[Manifesto SHA-256](../local/gateway-omniroute/amkl-adr062-luna.5TqpOB/evidence.SHA256SUMS)

### Diagnóstico real da dupla Luna pelo endpoint local

Em 8 de dezembro de 2026, às 19h31 BRT, a chave restrita à dupla
autenticou o catálogo em `127.0.0.1:20128`. O catálogo filtrado retornou
`chatgpt/gpt-6-luna`. O catálogo sincronizado da conexão registrava
`gpt-5.6-luna` com suporte ao nível `low`. A rota também aceitou o ID
`chatgpt/gpt-5.6-luna-low` enviado no teste.
[Consulta autenticada do catálogo](../local/gateway-omniroute/amkl-adr062-luna-diagnostic.eG3EMB/catalog-confirmation.json)

| Pedido | Identidade retornada pelo gateway | HTTP, texto e motivo de fim | Tempo no cliente | Tokens de entrada e saída |
| --- | --- | --- | ---: | ---: |
| `chatgpt/gpt-6-luna` | `gpt-6-luna` | 200, `OK`, `stop` | 2.126 ms | 13 e 5 |
| `chatgpt/gpt-5.6-luna-low` | `gpt-5.6-luna` | 200, `OK`, `stop` | 1.072 ms | 13 e 5 |

Foram dois POSTs sequenciais em `/v1/chat/completions`, com um prompt
neutro por modelo e zero retries do cliente. As respostas marcaram
`chatgpt` e `MISS`, sem indicação de fallback ou retry. O log do gateway
registrou dois POSTs HTTP 200 com origem `upstream` e os mesmos tokens.
O segundo registro usa o nome normalizado `gpt-5.6-luna`. Os campos de
esforço efetivo e ID de resposta upstream estavam ausentes. Assim,
o diagnóstico confirma resposta e roteamento aos dois modelos-base
segundo o gateway. Ele não comprova o nível efetivamente aplicado pelo
upstream, nem produz recibos assinados de execução AMKL.
[Resultado GPT-6 Luna](../local/gateway-omniroute/amkl-adr062-luna-diagnostic.eG3EMB/call-1.json) ·
[Resultado GPT-5.6 Luna](../local/gateway-omniroute/amkl-adr062-luna-diagnostic.eG3EMB/call-2.json) ·
[Projeção dos logs](../local/gateway-omniroute/amkl-adr062-luna-diagnostic.eG3EMB/gateway-log-projection.json)

**Diagnóstico simples aprovado. Fase 3 permanece em NO-GO.** As chamadas
ficaram fora do runner científico e não exercitaram o formato estruturado.
O teto de saída, a independência de quotas e a política assinada da dupla
continuam sem comprovação na rota atual.
[Manifesto SHA-256](../local/gateway-omniroute/amkl-adr062-luna-diagnostic.eG3EMB/evidence.SHA256SUMS)

## Fase 2.7 — Admissão assinada e limites de inferência

**NO-GO para a dupla Luna e para a Fase 3.** O middleware padrão do
OmniRoute responde HTTP 204 ao desafio `OPTIONS` antes do handler que
deveria assinar a política. O binário ativo não contém o caminho de
assinatura. A variante dedicada preserva a passagem do desafio ao handler.
O runner exige a política Ed25519 v2 com nonce, instância, hash e validade
temporal verificados. A prova é refeita na conexão TCP do chat. O teste
em loopback registrou o mesmo socket no desafio e no POST e confirmou
bloqueio quando o socket foi encerrado. [Diagnóstico e TCP](../local/gateway-omniroute/amkl-adr062-phase27/RESULTS.md#origem-do-http-204)

O runner serializa o teto como `max_tokens`. A variante dedicada aceita
também `max_completion_tokens` e exige igualdade se ambos vierem no pedido.
O tradutor de referência recebeu o teto sintético de 4.096 e o gravou em
`request.generationConfig.maxOutputTokens`. A guarda final recusa ausência,
conflito ou alteração do teto antes da reserva. O recibo v3 assina o valor
e o SHA-256 do corpo encaminhado. A leitura de recibos v2 foi preservada
para auditoria histórica. O executor da assinatura ChatGPT continua
eliminando os aliases de limite. A rota atual dos Luna permanece bloqueada
antes de abrir conexão. [Patch incremental](../evidencias-versionadas/patches-gateway/omniroute-3.8.55-amkl-output-limit.patch) ·
[Limitações da assinatura ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations)

| Papéis | Modelo configurado | Evidência |
| --- | --- | --- |
| W31, W21 e W22 | `chatgpt/gpt-6-luna` | Prompts e schemas de proposta verificados offline. W21 e W22 receberam a extração elegível de W31. |
| Três jurados e meta-revisor | `chatgpt/gpt-5.6-luna-low` | Prompts de avaliação e schemas de veredito e metaveredito verificados offline. |

Os recibos assinados e a continuidade M5–M13 foram testados com fixtures.
Continuam pendentes a política implantada para Luna, a aplicação do teto,
a identidade e o nível efetivamente servidos, a separação das quotas e a
compatibilidade estruturada upstream. [Matriz e catálogo histórico](../local/gateway-omniroute/amkl-adr062-phase27/RESULTS.md#papéis-schemas-e-auditoria)

| Verificação | Resultado |
| --- | --- |
| Regressão integral | 726 aprovados de 727, zero falhas e erros, um bloqueio histórico M6 por ausência de evidência local. |
| Política e inferência direcionadas | 77 testes Python e quatro testes TypeScript aprovados. |
| Lean 4.28.0 real | 15 testes de kernel e biblioteca e uma integração M5–M13 com recibo congelado aprovados. |

As mudanças foram limitadas ao verificador, backend, runtime, testes de
política, patch incremental e documentação. O patch tem SHA-256
`8a3bd57b29bb8f88f6c84caedf01615711a3a113e61fcf08b950d9a50dff87dd`.
O gateway ativo, o standalone histórico, o stage, as branches e as tags
foram preservados. O Codex acrescentou refs internas de captura. A fase terminou sem requisições ao gateway ativo, sem
inferência real e sem uso do P02. [Relatório, arquivos e matriz](../local/gateway-omniroute/amkl-adr062-phase27/RESULTS.md) ·
[Manifesto SHA-256](../local/gateway-omniroute/amkl-adr062-phase27/evidence.SHA256SUMS)
