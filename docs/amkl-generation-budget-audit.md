# AMKL — auditoria e operação do orçamento de geração

Base auditada `7e837d5fc11475b9cf969d232573549fa7276cec`, branch
`feature/amkl`, PR 81. A inspeção percorreu configuração, materialização,
roteamento, transporte, validação, reservas, STOP, recibos, M13 e planos
AMKL. A tabela descreve o comportamento anterior à mudança.

## Inventário anterior

A indica constante no código, B configuração explícita, C valor derivado,
D restrição do provedor, E invariante do sistema e F plano ou perfil
experimental. Quando duas classes aparecem, elas descrevem aspectos
diferentes do mesmo limite.

| Componente | Arquivo | Limite anterior | Classe | Origem | Alteração necessária |
|---|---|---|---|---|---|
| Catálogo de inferência | `inference.py`, `inference_providers.py` | `target.max_output_tokens` e `context_limit` positivos, saída ≤ contexto. Helper usa 2.048 e 8.192 se o chamador omitir os parâmetros. | A/B/E | Defaults do helper e validação do catálogo. A seleção AMKL exige valores explícitos por alvo. | Aplicar teto geral no registry e permitir reduções por run e papel. |
| Exemplos AMKL local, remoto e híbrido | `docs/examples/amkl-inference-{local,remote,hybrid}.yaml` | 2.048 na saída de cada alvo, janelas específicas de cada perfil. | B/F | Configurações de referência com alvos e limites definidos. | Preservar exemplos anteriores. |
| Loopback legado | `scripts/local_loopback_full_cycle.py` | 2.048 para produtores, 4.096 para júri/meta, contexto de 16.384 e variantes 32.768. | A/F | Construção dos destinos do perfil local histórico e variantes pré-autorizadas. | Preservar simulação e tentativas congeladas. A seleção AMKL com contrato usa o catálogo. |
| M6 smoke | `m6_smoke.py`, `scripts/m6_official_smoke.py` | W11 tem **mínimo** de 2.048. Contexto > saída. Uma chamada, ciclo e filho, sem retry e custo externo zero. M12 recebe o contexto como total e como limite por escopo. | A/B/C/E/F | Spec do smoke e ledger dedicado. | Preservar. O mínimo do smoke nunca foi teto universal. |
| Produtores e materialização | `execution.py` | Menor teto e menor contexto dos alvos candidatos. A saída e o overhead eram retirados do espaço de materialização. Estimativa inicial do prompt de 4 bytes por token. | A/C/E | Controller e materializador, antes do router. | Na política nova, calcular a saída depois de compilar o prompt definitivo, mantendo materialização controlada e política remota. |
| Júri e meta | `routed_evaluation.py`, `scripts/local_loopback_full_cycle.py` | Adaptador padrão de 1.000, runner AMKL o substitui pelo teto do alvo. Entrada inicialmente estimada em bytes. Serialização de dados tem limite de 1 MiB. | A/B/C/E | Construtor do adaptador, seleção da run e projeção cega M8. | Passar pela mesma compilação do produtor. Preservar projeção cega e limites de dados. |
| Admissão histórica do wire | `m6_smoke.py`, `scripts/local_loopback_full_cycle.py` | Entrada estimada por `ceil(bytes_do_corpo × 2/4)`, mais 512 de margem de contexto. O teto reservado podia inviabilizar uma janela. Alias `num_ctx` precisava corresponder à janela do runner. | A/C/D/E/F | Pré-admissão M6 e loopback, parâmetros do Ollama. | Manter o cálculo congelado. Usar corpo compilado, margem e `num_ctx` explícito para o novo contrato. |
| Roteamento | `inference.py` | Rejeita se pedido > alvo ou entrada estimada + saída > contexto. Também limita bytes do prompt a `max(4096, contexto × 16)`. | A/B/C/E | `ModelRegistry` e `ModelRouter`. | Aplicar limites cumulativos antes da reserva, com recusa se a entrada não couber. |
| Transporte | `inference_backends.py` | Chat usa `max_tokens`. Ollama nativo histórico usa `options.num_predict`, sem `num_ctx` no corpo. JSON HTTP tem teto padrão de 1 MiB. | A/B/D/E | Construtores HTTP, dialetos e backend. | Verificar o parâmetro após serialização e exigir capacidade demonstrável para o modo novo. |
| Saída, schemas e diagnóstico | `inference.py`, `raw_response.py`, `config/schemas/{agent-proposal,department-packet,jury-verdict,meta-verdict}.schema.json` | Conteúdo ≤ `max(4096, alvo × 32)` bytes. Rejeições guardam até 262.144 bytes, captura raw até 1 MiB. Campos científicos têm obrigatoriedade, cardinalidade e tamanhos próprios. Há rejeição de repetição degenerada. | A/C/E | Limites de segurança e validação científica local. | Manter os limites de bytes e schemas. Um corpo completo precisa passar pelos controles locais. |
| M12 e autorização | `config/budgets.yaml`, `budget.py`, `observability.py`, `control_center.py` | Padrões operacionais fechados. Perfis desabilitados de 250.000 e 1.500.000 tokens. Tetos de autorização, total e escopos ciclo/departamento/papel/modelo. Contagem e alertas em inteiros até 2⁶³−1. | A/B/C/E/F | Configuração, autorização hash-bound e ledger. | Manter reserva atômica e limites existentes. Soma planejamento por escopo e multiplica pelos ciclos. |
| Reserva e reconciliação | `inference.py`, `budget.py`, `config/schemas/budget-event.schema.json` | Reserva usa entrada estimada + saída. Reconciliação usa entrada + saída + cache, comportamento contábil histórico. Ausência de uso deixa `UNCERTAIN`. Rotas pagas têm reserva financeira separada. | C/E | M12 e políticas de preço. | Preservar a unidade contábil, provisionar cache onde aplicável e vincular ao recibo o teto encaminhado. |
| Operações Lean | `budget.py`, `amkl/formal_receipts.py` | Reserva exclusiva com zero de entrada, saída e cache. Consome tempo e tem recibo formal vinculado à autorização. | C/E | M12 formal e atestação AMKL. | Preservar a separação entre tempo de prova formal e tokens de inferência. |
| STOP e ativação | `activation.py`, `orchestrator.py`, `policy.py`, `refocus.py`, `control/STOP`, `budget.py` | Planejamento de ativação tem padrão de 20.000 tokens estimados e pode restringir papéis antes da inferência. M10 avalia estimativas e progresso. M12 impede novas reservas com STOP, pausa, prazo, limites ou consumo incerto. | A/B/C/E | Planner científico, M10 e admissão atômica M12. | Preservar. Esses limites não são o teto de saída de uma chamada. |
| Recibos e M13 | `inference.py`, `delivery.py`, `config/schemas/inference-receipt.schema.json` | Recibos 1.0–1.4 informam uso observado quando disponível. Recibos estritos registram `output_token_limit` e motivo do backend. M13 verifica rota, hash, reserva, custo, publicação e envelopes. | C/E | Store, ledger e auditor de entrega. | Versões 1.5/1.6 acrescentam teto pedido/efetivo/encaminhado, reserva de entrada, contrato, contexto verificado e raciocínio quando informado. |
| Planos e estudos AMKL | `scripts/local_loopback_full_cycle.py`, `scripts/amkl_study{,_inputs,_metrics}.py`, `experiments/amkl-protocol-v{1,2}/protocol.json` | No runner local, 120.000 tokens por run, ciclo e modelo por padrão, 300.000 por departamento e 120.000 por papel. Legado tem 12 chamadas. Configurado reserva até 22 chamadas por ciclo e permite 1–10 ciclos, com estudo/transferência vinculados ao plano. | A/B/C/E/F | Constantes do runner, plano e registros de protocolo. | Conservar defaults. Permitir alteração explícita de tetos M12 em novos planos, com preflight de toda a agenda. |
| Piloto P02 | `docs/examples/amkl-p02-pilot-plan.json`, `arquivo-historico/evidencias-versionadas/amkl-p02-execution` | 2.048 de saída por chamada, 16.384 de contexto, 22 chamadas e 120.000 tokens de run no plano histórico. | B/F | Evidência e configuração do piloto, com identidade própria. | Preservar. |
| OmniRoute Antigravity | `docs/examples/amkl-inference-omniroute.yaml`, `inference_providers.py`, `gateway_evidence.py`, ADR-062 | Exemplo 2.048/4.096. Escopo v2 limita até 120.000 tokens, 3.600 segundos, uma chamada concorrente e zero retries. Tradução aceita `max_tokens` ou `max_completion_tokens` equivalente e atesta `generationConfig.maxOutputTokens` em recibo assinado v3. | A/B/C/D/E/F | Política fechada do gateway e escopo original de implantação. | Preservar v2/v3 e limites. A prova de tradução não fixa capacidade real para novos planos. |
| OmniRoute ChatGPT Luna | `docs/examples/amkl-inference-omniroute-luna.yaml`, ADR-062 | 9.024 de contexto e 1.024 de saída por alvo no exemplo, 36.096 tokens e quatro chamadas no total. A assinatura descarta o teto no executor. | B/D/E/F | Seleção candidata bloqueada, tradução e regras de assinatura. | Manter NO-GO. |

Os módulos Python sem outro prefixo na tabela ficam em
`.prime/agent/skills/article-loop/src/article_loop/`. `max_run_tokens`,
`max_run_calls`, `max_context_tokens` e `token_budget` não eram chaves
operacionais do runner. Os equivalentes são `budget.limits.total_tokens`,
`max_calls`, `context_limit` e os limites de perfil/autorização. `max_tokens`
é usado tanto no transporte Chat quanto no plano para o orçamento **total**.
`max_output_tokens_per_call` é um campo do plano de demonstração P02.
`context_window` e `max_context_window` aparecem no lado do fornecedor
OmniRoute/Codex.

Os conflitos principais eram o teto pequeno da seleção antes da compilação
final, o menor limite entre alvos na fronteira do controller, o espaço
restante após prompt/schema, o alias de contexto Ollama e o débito compartilhado
do M12. A rota Luna tem um conflito independente no executor, mesmo quando a
requisição HTTP local já carrega o teto correto.

## Configuração de uma nova tentativa

Acrescente este bloco na seleção AMKL fornecida por `--inference-config`.
`max_input_tokens` é a reserva máxima de entrada por chamada, incluindo
prompt, contrato, schema e margem. Os limites de papel usam as chaves do mapa
`roles`, inclusive os nomes públicos dos avaliadores.

```yaml
generation:
  max_output_tokens: 50000
  max_input_tokens: 10000
  role_max_output_tokens:
    W21: 8000
    juror-math: 4000
    meta-reviewer: 3000
```

Cada alvo continua declarando `context_limit` e `max_output_tokens`.
Para permitir 50.000 de saída num alvo com entrada reservada em 10.000,
a janela configurada e verificada deve comportar as duas parcelas. Se
o teto declarado no alvo for 2.048, a run continuará limitada a 2.048
nesse alvo. A política aceita chamadas menores, e o operador pode baixar
o teto global da run ou o de um papel.

Em configuração v1, `generation_budget` permite fornecer explicitamente
`total_tokens`, `per_cycle_tokens`, `per_department_tokens`,
`per_role_tokens` e `per_model_tokens`. Cada chave omitida mantém o
limite padrão. V2 OmniRoute conserva os limites próprios do ADR-062.
O teto monetário e as autorizações permanecem em seus campos atuais.
Estudos registrados usam os tetos de seu protocolo, e o registro vincula
também o Markdown quando a seleção ativa `generation`.

O preflight soma um máximo de 15 chamadas de produção, seis chamadas dos
jurados (ordens A/B e B/A) e um metaveredito por ciclo. Ele reserva capacidade
para as 66 chamadas de três ciclos, mesmo quando a ativação científica puder
dispensar algumas. Se todas as chamadas locais pudessem usar 10.000 de
entrada e 50.000 de saída, a reserva conservadora seria de 3.960.000 tokens
no total, com 1.320.000 por ciclo. O preflight também confere os escopos
de departamento, papel e modelo. Escolha valores compatíveis com as chamadas
do plano e com a autorização. O preflight mostra o primeiro limite
incompatível e bloqueia antes de qualquer despacho.

## Contrato no runtime

O [contrato Markdown](contracts/model-generation-budget.md) é copiado para a
tentativa e tem seu SHA-256 vinculado à política de roteamento. A compilação
insere o valor efetivo antes do prompt de produção, júri ou meta-revisão,
recalcula o SHA-256 e verifica o corpo serializado. O teto é o menor entre
pedido, run, papel, alvo e contexto restante. M12 admite a chamada somente
quando a reserva real cabe em todos os escopos ativos. As políticas históricas
sem a chave `generation` mantêm os prompts e recibos anteriores.

A capacidade da rota local Ollama é verificada contra o digest local e o
contexto do modelo em `/api/tags` e `/api/show`. O pedido usa `/api/chat`
com `options.num_predict`, `options.num_ctx` e `think: false`. A verificação
determina a capacidade declarada pelo backend para o artefato fixado. Não mede
a disponibilidade de memória, o comportamento do hardware ou a qualidade
científica sob carga. O contrato de geração recusa rotas live sem uma forma
implementada de verificar sua capacidade e a aplicação do teto. As rotas
históricas preservam suas políticas de admissão.

O campo `output_tokens` do recibo contém o total observado pelo adaptador.
Se a API declarar raciocínio como subconjunto da saída, o recibo registra
também `reasoning_tokens`, sem contá-lo duas vezes. Um campo ausente não
permite deduzir a parte visível. Em Ollama nativo, o runner desativa thinking
e usa a contagem `eval_count`. M13 cruza os novos campos com a rota, o
contrato, o ledger e o hash do resultado.

Um término `length`, desconhecido ou por ferramenta, um schema inválido
ou consumo incompatível bloqueiam a entrega científica. O término original
fica em `provider_evidence.backend_finish_reason`. Uso coerente é reconciliado
mesmo quando a saída é rejeitada. Uso ausente ou contraditório deixa
`UNCERTAIN`. Não há continuação automática. A estimativa de entrada usa bytes
do prompt e do schema e uma margem de transporte. O schema impõe um mínimo
estrutural em caracteres, mas suas alternativas e o conteúdo científico
variam. Sem tokenização e template exatos do alvo, esse mínimo não estabelece
um orçamento universal em tokens. O preflight verifica a reserva planejada,
a admissão verifica o prompt efetivo e o runtime valida a resposta completa.

## OmniRoute 3.8.55 e Luna

A seleção atribui `chatgpt/gpt-6-luna` à produção e
`chatgpt/gpt-5.6-luna-low` aos avaliadores. No código instalado, o registro
do provedor `chatgpt` usa descoberta por credencial e contém uma lista
estática vazia de modelos. O ADR-062 registra a descoberta anterior dos
IDs, sem janela ou saída efetiva comprovada para a modalidade. As
declarações de 9.024/1.024 no exemplo AMKL são limites de planejamento.
O preset separado do provedor `codex` anuncia 872.000/128.000 para os
modelos-base e pertence a outra modalidade de acesso.

A tradução Chat → Responses transforma `max_tokens` ou
`max_completion_tokens` em `max_output_tokens`. Em seguida,
`prepareChatGptRequest` no executor `chatgpt.ts` remove silenciosamente os
três nomes antes do envio autenticado para Responses. O executor valida
entradas e ferramentas incompatíveis separadamente e pode responder 400.
A tradução de resposta pode projetar
`output_tokens_details.reasoning_tokens` em
`completion_tokens_details.reasoning_tokens` quando o upstream o informa.
Nenhum dos HTTP 200 anteriores mostrou aplicação do teto ou a parcela
interna de raciocínio. A variante Antigravity ensaiada no ADR-062 usa
tradução e atestação próprias. [Evidências do ADR-062](../arquivo-historico/relatorios/amkl-adr-062.md)

**NO-GO para Luna na assinatura atual.** Permanecem pendentes a capacidade
efetiva da rota, o teto aplicado, a geração estruturada e o escopo de quotas
e cobrança. A inspeção desta rodada leu apenas código público instalado
(`open-sse/config/providers/registry/chatgpt/index.ts`,
`open-sse/executors/chatgpt.ts`, `open-sse/config/providers/shared.ts` e
`open-sse/translator/`) e evidências já versionadas. A validação nova usa
upstream sintético.

## Arquivos da alteração

- Runtime e auditoria em `inference.py`, `inference_backends.py`,
  `inference_providers.py`, `execution.py`, `routed_evaluation.py` e
  `delivery.py`, além de `config/schemas/inference-receipt.schema.json`.
- Preparação e planejamento em `scripts/local_loopback_full_cycle.py`,
  `scripts/amkl_study.py` e `scripts/amkl_study_inputs.py`.
- Testes em `control/test_generation_budget.py`,
  `control/test_amkl_study.py` e `control/amkl_cumulative_integration.py`.
- Contrato, documentação e checkpoint em `docs/contracts/model-generation-budget.md`,
  `README.md`, neste inventário, em `PLANS.md`, no ADR-063 de
  `docs/decisions.md` e nos arquivos gerados da sessão.

## Validação

- A regressão integral com Lean 4.28 local executou 757 casos. Houve
  756 aprovações e um skip histórico do M6, pela ausência da evidência
  operacional congelada no checkout de teste.
- Os 17 testes direcionados de geração passaram. Eles incluem a reserva e a
  serialização de 50.000 tokens com uma resposta curta, os tetos menores,
  rejeição por contexto e orçamento, parâmetro descartado, término e
  consumo inválidos, M12, recuperação do output durável sem novo POST e
  conferência M13.
- A integração de geração verificou a mensagem enviada para W31,
  juror-math e meta-reviewer. Ela auditou a entrega com M13 e confirmou
  que uma alteração no Markdown congelado invalida a entrega.
- Oito integrações operacionais passaram com Lean local. Os três
  problemas da cadeia suplementar C passaram pelo M13 com inferência
  sintética. A bateria suplementar foi encerrada nesse ponto, antes de
  concluir a comparação B × C.
- `bin/check.sh`, compilação Python, sintaxe dos scripts shell, sintaxe
  JavaScript e `git diff --check` passaram.

Os testes iniciais apontaram uma lista de versões desatualizada na
publicação de manifests e uma divergência na recomposição do identificador
de veredito após compilar o prompt. Ambas foram corrigidas. A reexecução
passou usando o mesmo request compilado para gerar e validar o veredito.
Toda a inferência usada nesta validação foi sintética.
