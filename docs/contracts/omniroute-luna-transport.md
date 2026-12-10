# Transporte canônico de OmniRoute Luna v4

Para novas tentativas, a seleção v6 usa mensagens `system` e `user`
conforme o [template operacional](../OMNIROUTE_INFERENCE_GUIDE.md) e
registra a identidade reportada. O fluxo de assinatura, o teto financeiro
e a mensagem única do exemplo histórico abaixo correspondem à versão v4.
[Operação da seleção v6](../amkl-omniroute-luna-local.md#novas-tentativas)

O LOOP-PRIMER usa o adaptador HTTP comum de inferência para os 15 produtores,
os três jurados nas duas ordens cegas e o meta-revisor. A seleção congelada
atribui `chatgpt/gpt-6-luna` à produção e `chatgpt/gpt-5.6-luna` à avaliação.
A infraestrutura compila o prompt, seleciona o schema, autentica, envia,
decodifica a resposta, valida o conteúdo e contabiliza o uso. Os papéis entregam
propostas ou avaliações ao runtime.

## Endpoints e autenticação

| Operação | Método | URL |
| --- | --- | --- |
| Inferência estruturada | POST | `http://localhost:20128/v1/chat/completions` |
| Catálogo de modelos | GET | `http://localhost:20128/v1/models` |

O POST usa `Content-Type: application/json` e `Accept: application/json`.
O adaptador obtém a credencial por `os.environ.get("OMNIROUTE_API_KEY")` e a
usa no cabeçalho `Authorization: Bearer <credencial>`. O namespace dedicado
encaminha a porta 20128 por loopback IPv4, com `Host: localhost:20128` no
POST. Proxies de ambiente, redirecionamentos e retries automáticos ficam
desabilitados. O perfil permite uma chamada concorrente e nenhum fallback.

Para uma operação autorizada, invoque `bin/run-omniroute-luna.sh` no checkout
que contém o código a executar. O launcher desativa o rastreamento do shell,
carrega uma vez o `.env` confiável pelo caminho absoluto do checkout
operacional e inicia o isolamento e o runner com o ambiente herdado. O
procedimento vale em worktrees, inclusive quando o diretório corrente é outro.
A chave ausente ou vazia interrompe o launcher. O adaptador também exige
uma credencial válida antes do despacho.

```bash
bin/run-omniroute-luna.sh inspect-luna \
  --inference-config docs/examples/amkl-inference-omniroute-luna-local.yaml
```

O equivalente para um shell que o operador já controla segue abaixo.
Inicie o runner no mesmo shell depois da verificação. O launcher também
suprime a saída de `source` para proteger a credencial de mensagens do
arquivo ou do shell.

```bash
set +x
unset OMNIROUTE_API_KEY
set -a
source "/home/victor/GPT PROJETOS/LOOP-PRIMER/repositorio/.env" >/dev/null 2>&1 || exit 1
set +a

if [[ -n "${OMNIROUTE_API_KEY:-}" ]]; then
    echo "OMNIROUTE_API_KEY disponível"
else
    echo "ERRO: credencial indisponível"
    exit 1
fi
```

O `.env` operacional contém código de shell confiável e permanece local.
Mantenha a chave fora dos prompts, logs, recibos e arquivos versionados.
O adaptador rejeita material da chave no corpo serializado antes do POST e
bloqueia resposta que reflita a credencial no corpo ou em conteúdo ou
identidade extraídos. A operação preserva a credencial existente.

## Requisição estruturada

Na seleção v6, a primeira entrada de `messages` é `system` e contém os
contratos do papel e de geração. A segunda é `user` e contém a tarefa e
os dados autorizados. A identidade da requisição vincula as duas mensagens
e a estimativa de entrada inclui seus bytes. O exemplo abaixo ilustra a
projeção histórica com uma única mensagem.

```json
{
  "model": "{{model_id}}",
  "messages": [
    {
      "role": "user",
      "content": "{{compiled_prompt}}"
    }
  ],
  "stream": false,
  "response_format": {
    "type": "json_schema",
    "json_schema": {
      "name": "{{schema_name}}",
      "strict": true,
      "schema": {}
    }
  }
}
```

O objeto vazio ilustra a posição do JSON Schema. O runtime seleciona o schema
real do papel e projeta os campos para o dialeto `json_schema_subset_v1`. O
nome deriva do arquivo de schema sem `.schema.json`, com hífens trocados por
underscores. O prompt inclui o Markdown congelado com o limite efetivo do
papel. A mensagem preserva esse texto. O construtor
`build_openai_structured_request` serializa o corpo em UTF-8, com chaves
ordenadas e separadores compactos.

O perfil v4 omite `temperature`, `max_tokens`, `max_completion_tokens`,
`max_output_tokens`, controles de raciocínio e campos de roteamento no JSON.
A defesa contra alterações no gateway usa os cabeçalhos de opt-out de cache,
memória e compressão, a política assinada confirmada por `OPTIONS`, a chave de
idempotência e a verificação da identidade e do recibo assinado da resposta.
O adaptador confere o SHA-256 do corpo serializado contra o recibo. A
assinatura também é necessária para verificar o destino e o custo incremental.
Uma resposta de catálogo ou de inferência manual tem alcance diagnóstico.

## Resposta e aceitação local

```json
{
  "object": "chat.completion",
  "model": "{{reported_model}}",
  "choices": [
    {
      "index": 0,
      "finish_reason": "stop",
      "message": {
        "role": "assistant",
        "content": "{{structured_json}}"
      }
    }
  ],
  "usage": {
    "prompt_tokens": 43,
    "completion_tokens": 17,
    "total_tokens": 60
  }
}
```

Os números exemplificam o diagnóstico estruturado. O adaptador exige
`object: chat.completion` e uma única escolha de assistente com índice
inteiro zero. A validação local interpreta `choices[0].message.content` como
um único objeto JSON, diretamente ou dentro de um único bloco Markdown `json`
sem texto externo. O compositor aplica o contrato científico da tarefa
antes de entregar o arquivo à etapa seguinte. A publicação exige
`finish_reason: stop`, identidade compatível e uso consistente.
O M12 reconcilia consumo confirmado inclusive quando a saída falha na
validação, termina incompleta ou ultrapassa o teto orientativo. Uso ausente
ou contraditório mantém a reserva em `UNCERTAIN`. O M13 verifica os vínculos
da geração local, da identidade e do recibo assinado. O runtime respeita STOP
antes de admitir uma nova inferência.

O cliente padrão lê até 1 MiB de resposta e usa timeout de 360 s para
produção e 240 s para avaliação no perfil de referência. A conexão e o
desafio assinado usam até 3 s por operação de socket. O runtime também
confere o tempo observado para aceitação. O adaptador limita o prompt a
`max(4096, context_limit * 16)` bytes e compara o tamanho do corpo
serializado em bytes ao valor numérico reservado como estimativa de entrada.
A estimativa conservadora parte dos bytes do prompt compilado e do schema
em JSON canônico ASCII, com margem fixa de 512 e respeito à estimativa
original do chamador. Essa comparação é uma barreira local de tamanho.
O uso em tokens vem de `usage`, incluindo a igualdade
`total_tokens = prompt_tokens + completion_tokens`. A janela de 82.768
tokens é declarada para planejamento. Os tetos locais por papel, o limite
orientativo geral de 50.000 tokens de saída e o orçamento incremental global
de USD 10 seguem o ADR-065.

## Diagnósticos manuais informados pelo operador

| Modelo | Resposta | Entrada | Saída | Total | Término |
| --- | --- | ---: | ---: | ---: | --- |
| `chatgpt/gpt-6-luna` | Texto simples | 12 | 5 | 17 | `stop` |
| `chatgpt/gpt-5.6-luna` | Texto simples | 12 | 5 | 17 | `stop` |
| `chatgpt/gpt-6-luna` | JSON Schema simples | 43 | 17 | 60 | `stop` |
| `chatgpt/gpt-5.6-luna` | JSON Schema simples | 43 | 17 | 60 | `stop` |

As quatro respostas tiveram conteúdo válido, com **154 tokens reportados**
no total. O operador carregou a chave do `.env`, usou a porta 20128 e
fixou `stream: false`. As fixtures offline reproduzem o formato e as
contagens reportados com conteúdo representativo sanitizado. Esses
diagnósticos evidenciam conectividade e retorno curto nos dois formatos.
Capacidade máxima, custo, imposição estrita do schema pelo provedor e
atestação criptográfica requerem evidências próprias. A implantação
registrada na revisão financeira do ADR-065 respondeu HTTP 204 sem prova
assinada. A operação científica depende da atestação válida da rota e do teto
financeiro efetivo. Siga o [tutorial de diagnóstico no terminal](../amkl-omniroute-luna-local.md#tutorial-de-diagnóstico-no-terminal)
para reproduzir os exemplos ou inspecionar o perfil v4.
