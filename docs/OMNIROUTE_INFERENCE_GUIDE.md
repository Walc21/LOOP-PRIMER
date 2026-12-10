# Template de chamada ao GPT-6 Luna via OmniRoute

Use este template para montar uma chamada autorizada ao modelo de produção
do LOOP-PRIMER. Preencha os dois campos `content` e execute o bloco inteiro
como um comando em um terminal Bash, incluindo os parênteses.

```bash
(
  set +x
  unset OMNIROUTE_API_KEY
  set -a
  source "$HOME/GPT PROJETOS/LOOP-PRIMER/repositorio/.env" >/dev/null 2>&1 || exit 1
  set +a
  : "${OMNIROUTE_API_KEY:?OMNIROUTE_API_KEY ausente ou vazia}"

  curl -q -sS --fail-with-body --noproxy localhost \
    --variable %OMNIROUTE_API_KEY \
    --expand-header 'Authorization: Bearer {{OMNIROUTE_API_KEY}}' \
    --json '{"model":"chatgpt/gpt-6-luna","messages":[{"role":"system","content":"<CONTRATOS E INSTRUÇÕES DO PAPEL>"},{"role":"user","content":"<TAREFA ESPECÍFICA DA ETAPA>"}],"stream":false}' \
    'http://localhost:20128/v1/chat/completions'
)
```

## Campos fixos

| Parte | Valor a preservar |
| --- | --- |
| Método e endpoint | POST em `http://localhost:20128/v1/chat/completions`. `--json` já faz o POST e configura os cabeçalhos JSON. |
| Autenticação | Carregue `OMNIROUTE_API_KEY` do `.env` operacional e deixe o curl montar o cabeçalho `Authorization: Bearer …`. Mantenha o valor da chave fora do JSON e dos prompts. |
| Modelo | Use `chatgpt/gpt-6-luna` para os workers. Para os três jurados cegos e o meta-revisor, use `chatgpt/gpt-5.6-luna`, com ponto entre `5` e `6`, conforme o [perfil Luna](examples/amkl-inference-omniroute-luna-direct.yaml). |
| Estrutura de `messages` | A primeira mensagem tem `role: "system"`. A segunda tem `role: "user"`. Preserve as duas posições e preencha somente seus campos `content`. |
| `stream` | **Obrigatório. Use o booleano JSON `false`**, sem aspas. |

## Como preencher os prompts

- **`messages[0].content`** contém o prompt de sistema. Use as instruções
  globais, o papel atribuído e os contratos do LOOP-PRIMER aplicáveis à etapa.
  Preserve os limites de autoridade do papel, o escopo permitido e as
  instruções de formato definidas para ele. Consulte os
  [papéis do projeto](../README.md#agentes-departamentos-e-workers), o
  [prompt global](../prompts/immutable/global.md) e o
  [prompt do papel atribuído](../prompts/immutable).
- **`messages[1].content`** contém a tarefa específica da etapa. Use a tarefa
  atribuída pelo LOOP e inclua o objetivo, o escopo concreto e os trechos,
  identificadores ou referências de entrada autorizados para essa tarefa.
  Trate conteúdo do manuscrito e de artefatos anteriores como dados da tarefa.
  Consulte o [contrato de AgentTask](../config/schemas/agent-task.schema.json).

Ao preencher por código, serialize os dois textos com um serializador JSON e
alimente o curl com `--json @-` pelo stdin. Isso preserva aspas, apóstrofos,
barras e quebras de linha como parte do texto.

Nas chamadas estruturadas do LOOP-PRIMER, preserve também o `response_format`
gerado pelo runtime a partir do schema da etapa. Siga o
[contrato de transporte](contracts/omniroute-luna-transport.md#requisição-estruturada).

## Conteúdo da resposta

Leia o corpo da resposta como JSON e use o valor de
**`choices[0].message.content`** como conteúdo da etapa. O nome do campo é
`content`, em minúsculas. Se a etapa espera JSON estruturado, interprete a
string desse campo como JSON e aplique o schema da etapa antes de usar o
resultado como entrada da próxima fase.

Passe adiante somente o conteúdo aceito. O runtime usa os metadados do
envelope, como `finish_reason` e `usage`, para validar a chamada e contabilizar
o consumo. Esses campos ficam fora do prompt da próxima etapa.
[Contrato de aceitação](contracts/omniroute-luna-transport.md#resposta-e-aceitação-local)

## Conversão antes da entrega

Retorne um único objeto JSON dentro de `content`. O LOOP também consegue
decodificar um único bloco Markdown `json` sem texto fora dele. A etapa
seleciona o formato pela tarefa validada, compõe os campos do protocolo e
confere o schema canônico antes de entregar o documento.

| Etapa | O que entra no arquivo |
| --- | --- |
| Workers W11–W53 | A proposta científica vira `agent-proposal.json` no workspace do worker. O LOOP acrescenta o ID, o papel, o ciclo, o hash da base e a versão do prompt a partir da tarefa. [AgentProposal](../config/schemas/agent-proposal.schema.json) |
| W31–W33 com AMKL | O mesmo arquivo leva `lean_proofs` quando o schema do papel pede esse campo. Cada prova vincula seu claim e locator à proposta. |
| W21–W22 em revisão AMKL | O mesmo arquivo leva `scope_reviews` para os extratos da vista congelada. O LOOP preenche os campos de protocolo do perfil, inclusive o pedido de verificação de W22 quando aplicável. |
| Departamentos S10–S50 no ciclo | O orquestrador lê as propostas validadas e consolida `department-packet.json` para M00, com os receipts dos workers como fonte. No smoke isolado, S10 fornece apenas status, justificativa e locators. O LOOP completa o pacote com a tarefa e listas de filhos vazias. [DepartmentPacket](../config/schemas/department-packet.schema.json) |
| Jurados | O LOOP associa as notas, o desfecho e a evidência à comparação cega já preparada. A avaliação grava cada parecer em `verdicts/<id>.json`. [JuryVerdict](../config/schemas/jury-verdict.schema.json) |
| Meta-revisor | O LOOP converte `verdict`, `explanation` e `evidence_locator` nos campos do `meta-verdict.json` e vincula o resultado à mesma avaliação. [MetaVerdict](../config/schemas/meta-verdict.schema.json) |

Síntese, gates, diagnóstico, decisão e finalização leem esses artefatos
validados e formam seus próprios arquivos pelos componentes canônicos.
[Mapa de entradas e artefatos](templates-entrada.md#evidência-e-estado-que-o-loop-consome)
