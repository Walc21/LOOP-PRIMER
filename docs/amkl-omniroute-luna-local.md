# AMKL com controle local de geração Luna

A seleção v4 do [ADR-065](decisions.md#adr-065--controle-local-de-geração-para-omniroute-luna)
ativa o perfil experimental para `chatgpt/gpt-6-luna` na produção e
`chatgpt/gpt-5.6-luna` no júri e na meta-revisão. O destino fixo do runner
é `http://localhost:20128/v1/chat/completions`, com
`OMNIROUTE_API_KEY` no ambiente. A política de privacidade exige a lista
exata de papéis que podem encaminhar contexto. Os critérios científicos
seguem os contratos AMKL existentes.

## Admissão e recibos

| Verificação | Decisão e evidência na v4 |
|---|---|
| `gateway_output_ceiling_unsupported` | Limitação aceita no ADR-065. O Markdown congelado pede até o limite efetivo, sem mínimo. Os campos de teto são omitidos no corpo HTTP e ficam nulos no recibo. |
| `generation_capacity_unverified` | O planejamento usa uma janela declarada de 82.768 tokens. O recibo identifica a janela como declarada e deixa a capacidade observada nula. |
| `gateway_quota_groups_unverified` | Franquia e independência de quotas seguem desconhecidas. Os grupos científicos identificam a dupla por modelo para a independência do júri. |
| `gateway_namespace_required` | Exige namespace Linux privado com apenas loopback e a ponte fixada na porta 20128. |
| `gateway_model_policy_unverified` | Exige política v3 do gateway assinada por uma implantação confiável, confirmada por desafio fresco e repetida no socket do POST. A política fixa o destino upstream, os IDs, a fonte do uso reportado e zero substituições, fallback ou retries. |
| `gateway_cost_ceiling_unverified` | Exige teto incremental por chamada em USD, aplicado antes da cobrança e com o mesmo valor da reserva M12. Estimativas e alertas de gasto são insuficientes. |

O protocolo reaproveita a assinatura Ed25519 e os cabeçalhos do ADR-062.
O manifesto v3 cobre a URL upstream
`https://chatgpt.com/backend-api/codex/responses`, o modo de identidade
`response.model`, `output_token_limit: null`, a origem
`usage_source: upstream_reported_only`. Para custo incremental limitado,
o campo `billing` assinado contém `regime: monthly_subscription`,
`currency: USD`, `enforcement: hard_per_call`,
`incremental_cost_ceiling_microunits` e o estado observado de
`additional_credits` e `usage_billing`. O manifesto anterior
`base_subscription_only` continua válido para reserva zero com ambas
as fontes de cobrança desativadas.

O responsável pela implantação deve verificar o teto aplicado à conta
antes de fornecer o pin público. A implantação deve recusar despacho se
a política deixar de valer. O LOOP não altera cobrança, rotas ou contas.
A reserva M12 usa o valor atestado por chamada. O ledger confere gasto
reconciliado mais reservas em aberto antes de admitir nova chamada. Um
recibo v4 vincula a requisição, a resposta, o modelo servido e o débito
incremental observado à política fixada. Os recibos M13
1.7.0 e 1.8.0 preservam esse vínculo para produção e avaliação, além de
registrar o controle local e as propriedades upstream sem verificação.

A leitura HTTP aceita até 1 MiB no cliente padrão. Esse controle limita
o recebimento local. Fechar a conexão pode deixar a inferência upstream
em andamento. A aceitação científica requer saída estruturada válida,
término completo e uso consistente dentro do limite efetivo. Se o
consumo reportado exceder o limite e for consistente, o M12 debita o
valor integral e a saída é rejeitada. Uso ausente ou contraditório
mantém a reserva em `UNCERTAIN`. As fixtures validam o código que confere
essas propriedades. A evidência de catálogo só confirma os IDs listados.

## Uma run, três ciclos

Use o [perfil de referência](examples/amkl-inference-omniroute-luna-local.yaml)
com Condição C (`mode: complete`), biblioteca inicial vazia, persistência
entre ciclos, sem transferência anterior e Lean 4.28.0 pinado nas
configurações da tentativa. Preserve o PDF original e forneça o LaTeX no
ZIP de fonte. Use uma nova raiz e vincule o ambiente e o enunciado à
política matemática atestada. O pacote para os agentes deve conter o
enunciado e os critérios, sem solução de referência.

| Controle local de planejamento | Valor |
|---|---:|
| Entrada por chamada | 32.768 |
| Janela declarada de planejamento | 82.768 |
| Limite orientativo geral de saída | 50.000 |
| Saída por W31–W33 / demais W | 32.000 / 12.000 |
| Saída por júri matemático / demais jurados / meta | 24.000 / 16.000 / 24.000 |
| Reserva M12 por ciclo / três ciclos, incluindo margem de cache | 1.817.792 / 5.453.376 |
| Chamadas por ciclo / três ciclos | 22 / 66 |
| Timeout por produção / avaliação | 360 s / 240 s |
| Soma dos timeouts / limite de execução | 21.240 s / 23.400 s |
| Concorrência / retries / fallback | 1 / 0 / nenhum |
| Reserva de referência por chamada | 151.515 microunidades |
| Soma máxima projetada, 66 chamadas | 9.999.990 microunidades |
| Teto incremental global | USD 10, equivalente a 10.000.000 microunidades |

A reserva de referência divide o teto local entre as 66 chamadas. O valor
configurado deve corresponder ao teto efetivamente atestado e a soma deve
caber no orçamento global antes de congelar o plano.

## Verificação operacional

O comando abaixo inspeciona o perfil e a agenda dentro do namespace. Ele
pode fazer um `OPTIONS` para validar a política assinada quando o exemplo
contiver o pin público verificado. A opção `--catalog` acrescenta apenas
um `GET /v1/models` autenticado. Exporte a credencial no processo
autorizado sem registrá-la em artefatos.

```bash
.venv/bin/python scripts/amkl_gateway_isolation.py -- \
  .venv/bin/python scripts/local_loopback_full_cycle.py inspect-luna \
  --inference-config docs/examples/amkl-inference-omniroute-luna-local.yaml
```

A ponte local foi validada. O OmniRoute disponível em 20128 respondeu
`HTTP 204` com zero bytes ao desafio `OPTIONS`. Assim, a configuração
efetiva de roteamento e de cobrança da assinatura permanece sem prova.
O exemplo deixa os campos do pin nulos e a preparação fica bloqueada.
A condição para prosseguir é a implantação comprovar a política da
dupla Luna e o teto financeiro efetivo por chamada, com as reservas
ajustadas aos valores verificados.

Com a rota aprovada e as entradas verificadas, rode `prepare --amkl-cycles 3`
com o perfil v4, a configuração AMKL e a política matemática. Execute
`preflight` no mesmo namespace. Submeta o SHA-256 do plano congelado e o
prazo para autorização humana antes de `run`.
