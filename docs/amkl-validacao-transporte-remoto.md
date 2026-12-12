# AMKL — validação do transporte remoto

Base `bbfd109fcbfc4aff9c0d0de8be94635540f47a03`, branch `feature/amkl`, PR #81.
**NO-GO para preparar o plano científico executável.** A rota da assinatura
não oferece o controle exigido. A alternativa recomendada para qualificação
futura é OpenRouter direto, com o adaptador existente e um endpoint OpenAI
verificável por modelo. O checkout atual bloqueia a admissão remota de
`generation`. Nenhum endpoint autenticado ou de inferência foi chamado,
e a configuração operacional ficou intacta.

## Matriz de admissibilidade

| Critério | Luna via OmniRoute | Melhor alternativa — OpenRouter direto |
|---|---|---|
| Utilização autorizada | Sign in with ChatGPT admite uso programático elegível, com consentimento e escopo de uso do plano. Elegibilidade e franquia da conta ficaram sem verificação. | API programática com credencial própria e autorização de gasto pendente. |
| Modelo produtor | `chatgpt/gpt-6-luna` | `openai/gpt-6-luna`, catálogo padrão OpenAI aponta para `gpt-6-luna-20260922`. |
| Modelo avaliador | `chatgpt/gpt-5.6-luna-low` | `openai/gpt-5.6-luna`, catálogo aponta para `gpt-5.6-luna-20260709`. O esforço precisa de parâmetro explícito e evidência. |
| Separação exigida pelo protocolo | ADR-055 aceita os IDs e grupos declarados disjuntos. Qualificação científica e separação de quota por provar. | IDs e grupos `gpt-6-luna` / `gpt-5.6-luna` são disjuntos. A identidade servida e a qualificação científica ficam pendentes. Mesmo upstream e franquias possivelmente compartilhadas. |
| Janela de contexto | 9.024 é o limite declarado no exemplo local. A capacidade efetiva da assinatura é desconhecida. | Catálogo público do endpoint anuncia 1.050.000 de contexto e 922.000 de entrada em ambos. Janela de planejamento proposta de 65.536. |
| Teto de saída efetivo | Sem teto controlável por pedido, inclusive a 1.024. | Catálogo anuncia 128.000 por endpoint. O LOOP limita a 50.000. Aplicação remota e truncamento ficaram sem prova autenticada. |
| JSON estruturado | Compatibilidade sintética de tradução. O teste histórico de resposta simples não exerceu os schemas. | Catálogo declara `response_format` e `structured_outputs`. O builder local exige esquema e o runner revalida localmente. Compatibilidade upstream fica pendente. |
| Política de inferência | O namespace do runner bloqueia a rota, e a atestação do ADR-062 pertence à variante Antigravity. | Um destino fixado por papel, `only`, `order`, `require_parameters: true`, `allow_fallbacks: false` e política de dados `deny`. Antes de aprovar, comprovar endpoint exato, variante, identidade observada e ausência de fallback ou retry. |
| Quotas | Franquia da conta e regras do plano. O limite de cinco horas dos usuários Plus é compartilhado entre apps. A divisão entre os dois IDs não foi demonstrada. | RPM, TPM, acesso e quota compartilhada dependem de workspace, chave e upstream. Catálogo público não prova saldo. |
| Custo adicional | Plano e créditos elegíveis. Teto incremental e estado dos créditos não verificados. | Cobrança por uso. Catálogo padrão por milhão de tokens de entrada/saída: US$ 0,10/0,50 e US$ 0,20/1,20. Requer autorização e limite de crédito próprio. |
| Recibos | HTTP 200 histórico mostrou modelo-base segundo o gateway. Ausentes prova de wire, esforço e recibo científico. | O adaptador registra identidade, uso, custo observado e reserva. O modo novo ainda requer prova do teto e da variante antes de emitir recibo válido. |
| Compatibilidade M12/M13 | Bloqueio antes do POST por teto, quota e política sem prova. | A seleção e o orçamento compilam offline. O preflight retorna `generation_capacity_unverified` para os dois alvos. |
| Resultado | **NO-GO estrutural nesta modalidade.** | **Candidato técnico. NO-GO operacional no checkout atual.** |

Fontes da comparação. [ADR-055 e ADR-062](decisions.md) ·
[Limitações Sign in with ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) ·
[GPT-6 Luna, catálogo do endpoint](https://openrouter.ai/api/v1/models/openai/gpt-6-luna/endpoints) ·
[GPT-5.6 Luna, catálogo do endpoint](https://openrouter.ai/api/v1/models/openai/gpt-5.6-luna/endpoints) ·
[Roteamento OpenRouter](https://openrouter.ai/docs/guides/routing/provider-selection) ·
[Quotas da assinatura](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions) ·
[Limites de crédito](https://learn.openrouter.ai/courses/first-request/create-an-api-key)

## A — Sign in with ChatGPT pelo OmniRoute

A instalação pública é 3.8.55. O SHA-256 de
`open-sse/executors/chatgpt.ts` é
`dfe9dcd9db7b6960f9ede991afad1a0b2d47008fec61351629aafc36770fa20c`.
O tradutor Chat → Responses converte os aliases compatíveis em
`max_output_tokens`. O executor `chatgpt.ts` elimina os três nomes em
`OMIT_FIELDS` antes de enviar para `/v1/responses`. Exige
`chatgpt.tokens.use.direct` e usa `store: false` e `stream: true`.
A documentação oficial exige omitir `max_output_tokens` na modalidade
de assinatura, inclusive por Codex app-server. Os outros dois nomes
são do formato Chat. O corte do stream pelo cliente, o JSON Schema, as
janelas e as quotas do plano não são limites de geração por chamada no
upstream. Reduzir o número ou usar outro alias não resolve.
[Executor publicado](https://github.com/cheaper-inference/OmniRoute/blob/release/v3.8.55/open-sse/executors/chatgpt.ts) ·
[Protocolo da assinatura](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) ·
[Escopos e consentimento](https://developers.openai.com/siwc/token-sharing-open-source/sign-in)

O sufixo `-low` pode ser reconhecido como variante de catálogo quando o
modelo-base descoberto declara esse esforço. A normalização do alias e o
repasse do esforço são etapas distintas. No código instalado, a injeção
genérica com `resolvedThinkingEffort` em `upstreamBody.ts` depende do
formato Chat. Para Responses, a injeção específica examinada atende ao
seletor GPT-6.2 do provedor `openai`. O executor `chatgpt` conserva
`reasoning.effort` quando ele já vem no corpo. O ID-base devolvido no
ensaio antigo e o registro sem campo de esforço são insuficientes para
confirmar `low`. A API oficial declara o valor suportado e padrão
`medium` para GPT-5.6 Luna. A quantidade de tokens de raciocínio também
não prova qual nível foi aplicado.
[Resolução de modelos](https://github.com/cheaper-inference/OmniRoute/blob/release/v3.8.55/src/sse/services/model.ts) ·
[Construção do corpo upstream](https://github.com/cheaper-inference/OmniRoute/blob/release/v3.8.55/open-sse/handlers/chatCore/upstreamBody.ts) ·
[GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna) ·
[Ensaio anterior](../arquivo-historico/relatorios/amkl-adr-062.md)

## B e C — rotas pagas documentadas

- **OmniRoute com API key OpenAI.** O provedor `openai` é distinto de
  `chatgpt` e executa com chave da API. A tradução para Responses pode
  preservar o limite que a API oficial documenta. O runner aceita pelo
  OmniRoute apenas os pares declarados nos ADRs 062/063. A prova assinada
  fixa Antigravity, seus dois IDs e seu campo nativo
  `request.generationConfig.maxOutputTokens`. O gateway padrão não
  fornece essa prova para o provedor de API key. A rota Antigravity tem
  evidência sintética de tradução, sem a política efetiva, custo, quota e
  capacidade dessa implantação. V2 ainda limita o total a 120.000 tokens
  e a janela de execução a 3.600 s. Configurar chave, mudar alias ou baixar
  a saída não resolve o conjunto de bloqueios.
  [Catálogo OmniRoute](https://github.com/cheaper-inference/OmniRoute/blob/release/v3.8.55/docs/reference/PROVIDER_REFERENCE.md) ·
  [Atestação ADR-062](../arquivo-historico/relatorios/amkl-adr-062.md)
- **OpenRouter direto.** É o candidato mais próximo do código existente.
  O catálogo fixo do LOOP já aceita sua API de Chat Completions. A
  inspeção pública sem credencial retornou os dois IDs, o tag `openai`,
  o snapshot de catálogo, preços e suporte a `max_tokens`, JSON Schema e
  esforço. O tag de família, o ID de catálogo e o nome observado em um
  recibo são dados distintos. Como o OpenRouter pode publicar variantes
  de serviço sob um provedor, confirme a capacidade de travar a rota no
  endpoint padrão, o snapshot servido e o nome que o runner confronta no
  recibo. `order` e `allow_fallbacks` sozinhos não bastam para excluir
  endpoints privados. O adaptador também usa `only`, e as regras da
  chave e da conta precisam ser confirmadas. O adaptador atual não expõe
  esforço remoto por papel, portanto o perfil recomendado deve vincular
  explicitamente `low` aos avaliadores antes de prometer esse nível.
  [Seleção de endpoints](https://openrouter.ai/docs/guides/routing/provider-selection) ·
  [Schemas estruturados](https://openrouter.ai/docs/guides/features/structured-outputs) ·
  [Referência do catálogo](https://openrouter.ai/docs/api/api-reference/endpoints/list-endpoints)
- **OpenAI oficial direto.** A modalidade com chave de API documenta
  `max_output_tokens` e `reasoning.effort` em Responses e
  `max_completion_tokens` em Chat Completions. O limite inclui raciocínio
  e saída visível. O endpoint Responses dá motivo de conclusão incompleta
  e detalhes de uso. A API oficial publica os dois modelos a 1.050.000 de
  contexto e 128.000 de saída. A integração existente só constrói Chat,
  envia `max_tokens` e não tem preset direto OpenAI. A alternativa mais
  próxima num futuro ajuste seria adaptar o mesmo transporte Chat ao
  parâmetro nativo e adicionar preset/atestação. O controle de custo
  precisaria de orçamento M12 e teto rígido da chave ou do projeto.
  [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) ·
  [Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create) ·
  [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) ·
  [GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna) ·
  [Rate limits e limites de gasto](https://developers.openai.com/api/docs/guides/rate-limits)

## Dimensionamento conservador dos três ciclos

Cenário de planejamento, sem configuração operacional. Entrada por chamada
até **32.768**, incluindo o corpo compilado e sua margem. Janela de 65.536,
teto de run 50.000 e saída efetiva reduzida **explicitamente** por papel.
Os valores não certificam que o manuscrito e as apresentações cegas caibam
sem perda de conteúdo. O preflight do plano real precisa medir isso.

| Papéis | Chamadas por ciclo | Saída por chamada | Timeout por chamada |
|---|---:|---:|---:|
| W31, W32, W33 | 3 | 32.000 | 360 s |
| Demais W | 12 | 12.000 | 360 s |
| Juror-math, ordens A/B e B/A | 2 | 24.000 | 240 s |
| Juror-contrib e juror-clarity, duas ordens cada | 4 | 16.000 | 240 s |
| Meta-revisor | 1 | 24.000 | 240 s |

| Escopo | Entrada | Saída | Reserva M12, inclui cache |
|---|---:|---:|---:|
| Por ciclo | 720.896 | 376.000 | 1.817.792 |
| Três ciclos | 2.162.688 | 1.128.000 | 5.453.376 |

A agenda foi calculada por `_generation_schedule` com a seleção compilada
e socket bloqueado. Os máximos por escopo ao longo da run são 292.608 por
worker, 1.367.040 por departamento e 3.669.120 no modelo produtor, com
1.784.256 no avaliador. O limite individual do ledger por papel incide
nos workers. Os avaliadores são alocados por modelo e departamento no
M12 e têm teto individual de saída na configuração de geração. Uma
reserva remota usa `2 × entrada + saída` por causa da contabilidade de
cache do M12. Com 120.000 tokens, o preflight recusou o total.

Para 66 chamadas seriais, os timeouts somam 21.240 s, equivalentes a
5 h 54 min. Um teto de planejamento de 23.400 s deixaria 2.160 s para
Lean e etapas locais, sujeitos à medição. Concorrência 1, zero retries,
zero juízos extras e STOP em vigor. O runner configurado conserva
3.600 s como máximo no plano atual. O modelo de orçamento não aumenta
o prazo do runner. Também faltam RPM, TPM, grupos compartilhados e
disponibilidade real para a chave.

A simulação de reserva financeira deu **US$ 1,562304** em tarifa padrão,
antes de taxas da rota ou compra de créditos. Foi calculada por chamada
com o preço conservador de escrita de cache para cada token da janela
configurada de 65.536, mais a saída por papel. Isso não é uma cotação
final nem uma autorização de despesa. Custos, tier, cobranças adicionais
e teto rígido precisam ser verificados para a chave. Consumo ausente ou
contraditório deixa `UNCERTAIN`; confirmação de custo acima da reserva
bloqueia continuidade e nenhuma operação admitida é repetida.
[Cotações e tiers do produtor](https://openrouter.ai/api/v1/models/openai/gpt-6-luna/endpoints) ·
[Cotações e tiers do avaliador](https://openrouter.ai/api/v1/models/openai/gpt-5.6-luna/endpoints)

## Evidência offline e proposta de alteração

- `bin/check.sh` passou; os defaults para chamadas reais continuam fechados.
- Passaram 83 testes em `control.test_generation_budget`,
  `control.test_amkl_gateway`, `control.test_amkl_gateway_policy`,
  `control.test_amkl_inference_configured` e
  `control.test_m131_routed_evaluation`. Cobrem compilação com teto
  50.000, tetos menores, destinos e autenticação sintética, serialização,
  schemas, truncamento, erros, uso contraditório, recibos assinados
  Antigravity e reconciliação M12/M13.
- A função pública `prepareChatGptRequest` da instalação, compilada
  isoladamente com entradas sintéticas em memória, removeu os três
  aliases para 128 e 50.000. Esforço `low` explícito já presente no
  corpo foi preservado. O ensaio confirma a sanitização local e não
  exercita a cadeia de tradução do sufixo nem a execução upstream.
- Os dois alvos OpenRouter compilaram com `generation`; ambos foram
  recusados por `generation_capacity_unverified` pela classe remota.
  O código de preflight da geração confia atualmente apenas em Ollama
  local. Isso impede qualificar qualquer uma das rotas remotas por YAML.
- A autenticação real da conta, os parâmetros encaminhados upstream,
  a aplicação de `low`, o custo e os motivos de término reais não
  foram exercitados. Pelo mesmo motivo, nenhuma das quatro chamadas
  sintéticas reais foi iniciada. As evidências anteriores do ADR-062
  permanecem como histórico.

O [patch proposto](examples/openrouter-generation-preflight-proposta.patch)
está **sem aplicação**. Mostra o ponto de extensão no adaptador existente
mantendo o bloqueio sem evidência. Para habilitar um alvo, a verificação
deve vincular ao plano congelado a capacidade publicada e conferida para
o endpoint fixado, o provedor/modelo servido, a política de dados, o
limite e a conta autorizados, a identidade e o teto no wire e o esquema
de resposta. Os controles de M12/M13 permanecem obrigatórios. A criação
de um caminho configurável para prazo de run acima de 3.600 s também
precisa de decisão separada; escolher timeouts menores exige medição.

O plano científico continua reservado à autorização posterior. A entrada
deve ser a fonte PDF/LaTeX fornecida pelo operador, em tentativa isolada,
Condição C, três ciclos, biblioteca inicial vazia, sem transferência e
Lean 4.28.0. Se a rota for qualificada, o preflight ainda deverá conferir a
correspondência PDF/LaTeX, o ambiente Lean fixado, o enunciado formal e
as obrigações de validade e completude da classificação geométrica,
incluindo integralidade, perímetro, condição pitagórica e tratamento
de permutações ou duplicatas conforme o enunciado. Esta auditoria
não altera nem resolve o problema matemático.
