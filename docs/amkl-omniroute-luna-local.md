# AMKL com controle local de geração Luna

## Novas tentativas

Escolha os IDs exatos no [JSON de modelos por papel](examples/luna-models.json)
conforme o [ADR-099](decisions.md#adr-099--seleção-de-modelos-luna-por-papel).
O runner aplica o perfil de início direto do
[ADR-079](decisions.md#adr-079--início-direto-e-remoção-dos-tetos-financeiros).
A rota usa identidade reportada, com cobrança registrada como desconhecida
quando não há valor confirmado. Autenticação, isolamento, STOP e os limites
técnicos do plano participam da admissão.

O runner estrutura as mensagens conforme o
[template de chamada](OMNIROUTE_INFERENCE_GUIDE.md), com as instruções e os
contratos em `system` e a tarefa e a evidência autorizada em `user`.

O operador pode verificar a seleção, preparar uma tentativa com a
configuração AMKL e a política matemática, e então iniciar a tentativa
congelada pelo seu ID. O [runbook](runbook.md#ciclo-completo-com-omniroute-luna)
mostra a preparação, os comandos e a auditoria a partir de outro checkout.

`run` registra o hash do plano e aplica seu prazo técnico automaticamente.
As seções sobre política assinada e reserva financeira abaixo descrevem as
versões históricas.

## Perfil histórico v4

A seleção v4 do [ADR-065](decisions.md#adr-065--controle-local-de-geração-para-omniroute-luna)
ativa o perfil experimental para `chatgpt/gpt-6-luna` na produção e
`chatgpt/gpt-5.6-luna` no júri e na meta-revisão. O destino fixo do runner
é `http://localhost:20128/v1/chat/completions`, com
`OMNIROUTE_API_KEY` no ambiente. A política de privacidade exige a lista
exata de papéis que podem encaminhar contexto. Os critérios científicos
seguem os contratos AMKL existentes.

## Tutorial de diagnóstico no terminal

O registro do operador mostra uma chamada rejeitada por autenticação, seguida
de quatro respostas válidas depois de exportar a variável. Duas respostas foram
de texto simples e duas usaram JSON Schema. Os três primeiros passos reproduzem
o diagnóstico no mesmo terminal. Para inspecionar o perfil científico
diretamente, comece pelo passo 4.

### 1. Carregue a credencial

Abra um Bash dedicado ao diagnóstico. Carregue o arquivo operacional pelo
caminho absoluto, inclusive a partir de um worktree. A confirmação exibe
somente o nome da variável. Cole os próximos blocos nesse mesmo shell.

```bash
set +x
unset OMNIROUTE_API_KEY
set -a
source "/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env" >/dev/null 2>&1 || exit 1
set +a

if [[ -n "${OMNIROUTE_API_KEY:-}" ]]; then
    printf '%s\n' 'OMNIROUTE_API_KEY disponível'
else
    printf '%s\n' 'ERRO: credencial indisponível' >&2
    exit 1
fi
```

`set -a` exporta as atribuições feitas durante o `source`. Assim, o
processo filho recebe a variável. Um terminal aberto depois precisa carregar o
arquivo na própria sessão.

### 2. Confirme uma resposta simples de cada Luna

Os POSTs desta etapa e da próxima são diagnósticos manuais. Execute-os
somente quando a autorização operacional incluir inferência. A função
envia o cabeçalho Bearer ao `curl` pela entrada padrão, deixando o valor da
credencial fora dos argumentos de linha de comando. A opção `--json`
seleciona POST e os cabeçalhos JSON.

```bash
luna_post() {
    printf 'Authorization: Bearer %s\n' "${OMNIROUTE_API_KEY:?carregue a credencial}" |
        curl --noproxy '*' --silent --show-error --fail --max-time 30 \
            --header @- --json "$1" \
            http://localhost:20128/v1/chat/completions
}

for modelo in chatgpt/gpt-6-luna chatgpt/gpt-5.6-luna; do
    printf '\n%s\n' "$modelo"
    luna_post "$(cat <<JSON
{
  "model": "$modelo",
  "messages": [{"role": "user", "content": "Responda apenas OK."}],
  "stream": false
}
JSON
)" || break
done
```

No terminal do operador, cada modelo devolveu `OK` em
`choices[0].message.content`, com `finish_reason: stop` e 17 tokens totais
(12 de entrada e 5 de saída).

### 3. Confirme o JSON Schema nos dois modelos

Este teste usa um objeto com o campo obrigatório `status`. O LOOP-PRIMER usa
o mesmo envelope com o prompt compilado e o schema de cada papel.

```bash
for modelo in chatgpt/gpt-6-luna chatgpt/gpt-5.6-luna; do
    printf '\n%s\n' "$modelo"
    luna_post "$(cat <<JSON
{
  "model": "$modelo",
  "messages": [{"role": "user", "content": "Retorne um JSON com status OK."}],
  "stream": false,
  "response_format": {
    "type": "json_schema",
    "json_schema": {
      "name": "luna_diagnostic",
      "strict": true,
      "schema": {
        "type": "object",
        "properties": {"status": {"type": "string"}},
        "required": ["status"],
        "additionalProperties": false
      }
    }
  }
}
JSON
)" || break
done
```

Em cada resposta, procure `object: chat.completion`, `finish_reason: stop` e
o texto JSON `{"status":"OK"}` em `choices[0].message.content`. O operador
observou 60 tokens em cada chamada estruturada (43 de entrada e 17 de saída).
Os quatro diagnósticos reportaram 154 tokens. Essas contagens registram
aquela sessão. Capacidade máxima, imposição estrita do schema e custo da
rota exigem evidências próprias.
[Contrato canônico e tabela dos diagnósticos](contracts/omniroute-luna-transport.md).

### 4. Inspecione o runner

No checkout de execução, o launcher faz o carregamento protegido e inicia o
runner no namespace isolado. Pode ser executado em um novo shell, pois
carrega o `.env` no próprio processo.

```bash
bin/run-omniroute-luna.sh inspect-luna \
  --inference-config docs/examples/amkl-inference-omniroute-luna-local.yaml
```

Leia `targets.producer` e `targets.reviewer`. Com `credential_ready: true`
e `isolation_verified: true`, a chave chegou ao processo isolado. Se
`gateway_model_policy_unverified` ou `gateway_cost_ceiling_unverified` aparecer,
a preparação continua bloqueada até o gateway comprovar a rota assinada e o
teto incremental por chamada. Se a lista contiver `credential_missing`, repita
o passo 1 no shell do diagnóstico ou use o launcher para carregar o arquivo
operacional. Acrescente `--catalog` se a operação autorizada incluir um GET
para verificar os IDs publicados em `/v1/models`.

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

## Da inspeção à autorização científica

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
