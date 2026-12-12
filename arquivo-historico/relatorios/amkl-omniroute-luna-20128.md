# OmniRoute Luna na porta 20128

Este documento registra a seleção v3 e a validação daquele contrato. A
[operação do perfil v4](../../docs/amkl-omniroute-luna-local.md) usa o orçamento v3 com
o controle local opcional do ADR-065.

A seleção v3 do LOOP-PRIMER reconhece exatamente `chatgpt/gpt-6-luna`
para produção e `chatgpt/gpt-5.6-luna` para júri e meta-revisão em
`http://localhost:20128/v1/chat/completions`. O estado é **NO-GO para
congelar um plano científico executável**. A seleção é adequada para inspeção
offline; o operador também relatou as chamadas diagnósticas abaixo.

## Evidência e impedimentos

- A porta correta é 20128. Em `http://localhost:20128`,
  `GET /v1/models` sem chave retornou HTTP 401 e
  `OPTIONS /v1/chat/completions` retornou HTTP 204. Isso confirma que
  o gateway responde nessa porta. A chave disponível no terminal do
  operador não estava exportada para o processo de verificação.
  Naquela verificação, o catálogo autenticado e os dois IDs ficaram pendentes.
- Em teste posteriormente informado pelo operador, o catálogo autenticado
  retornou HTTP 200 e incluiu os dois IDs. Uma chamada curta para cada modelo
  retornou HTTP 200, resposta `OK`, término `stop`, 12 tokens de entrada e 5
  de saída. Os cabeçalhos reportaram `chatgpt` e nenhum fallback. Trata-se de
  evidência relatada pelo operador, não de captura independente deste runner.
  O pedido continha `max_tokens: 32`, mas uma resposta curta não comprova a
  aplicação desse teto pelo provedor nem a capacidade de 50.000 tokens.
- A consulta autenticada `GET /v1/models` foi posteriormente repetida de
  forma independente neste checkpoint, com a chave fornecida pelo operador:
  retornou os dois IDs exatos. A consulta não iniciou inferência nem exibiu
  a credencial. Ela não comprova os limites de geração ou a rota upstream.
- O executável público instalado aponta para OmniRoute 3.8.55. O registro
  `chatgpt` usa OAuth e Responses. Seu executor descarta os três nomes de
  teto de saída. A documentação oficial da assinatura exige omitir
  `max_output_tokens`. Uma conexão oficial com chave de API é oferecida
  pelo provedor separado `openai` do OmniRoute e usa outra modalidade e IDs.
  Ela está fora da seleção autorizada desta tarefa.
  [Executor ChatGPT](https://github.com/cheaper-inference/OmniRoute/blob/release/v3.8.55/open-sse/executors/chatgpt.ts) ·
  [Limitações da assinatura](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) ·
  [Catálogo do OmniRoute](https://github.com/cheaper-inference/OmniRoute/blob/release/v3.8.55/docs/reference/PROVIDER_REFERENCE.md)
- A rota local é classificada como remota para privacidade. A seleção
  fixa os IDs e grupos disjuntos, exige consentimento exato por papel e
  proíbe fallback, retries e troca automática de porta. A prova assinada do
  ADR-062 fixa os IDs e o destino do Antigravity. O namespace e a política
  de segurança do deploy, o teto, a quota compartilhada, a janela e a cobrança
  incremental da rota Luna ficam por demonstrar. Os valores `null` da
  configuração mantêm essas lacunas explícitas.
- O preflight de geração remoto ainda recusa falta de capacidade verificada.
  O adaptador também recusa explicitamente o teto não suportado da
  assinatura. A recusa ocorre antes do POST e da reserva M12. M13 rejeita
  recibos atribuídos à nova rota sem um contrato suportado de evidência
  upstream. Não há alteração nos recibos aceitos para rotas históricas.

### Controles distintos

| Controle | Evidência e alcance |
|---|---|
| Teto upstream | Obriga o provedor a parar a geração, incluindo raciocínio quando contabilizado junto à saída. O Sign in with ChatGPT não expõe esse campo. |
| Reserva/consumo M12 | Limita admissão local por tokens, tempo, chamadas e custo. Uso ausente ou contraditório retém a reserva `UNCERTAIN` em rotas já admitidas. |
| Limite de recebimento | O adaptador aceita até 1 MiB de corpo HTTP por padrão. Esse limite controla recursos do cliente. |
| Orientação | O contrato Markdown insere o teto efetivo no prompt compilado. É instrução ao modelo e faz parte da identidade do pedido. |

Uma mudança futura para operar sem teto upstream exigiria uma decisão
separada. O contrato e o recibo teriam de declarar ausência de limite
upstream e registrar apenas a garantia local. Cancelar o recebimento pode
deixar geração ou cobrança upstream em andamento e consumo desconhecido.
Um modo exclusivamente diagnóstico, com autorização e limite externo de
custo verificável, teria evidência de alcance menor e não qualificaria a
rota para a run científica atual. Nenhuma mudança desse tipo foi aplicada.

## Orçamento de planejamento

| Escopo | Valor planejado |
|---|---:|
| Entrada por chamada | 32.768 tokens |
| Janela declarada de planejamento | 82.768 tokens |
| Teto configurável por chamada | 50.000 tokens |
| Saída dos produtores W31–W33 / demais W | 32.000 / 12.000 tokens |
| Saída do júri matemático / demais jurados / meta | 24.000 / 16.000 / 24.000 tokens |
| Reservas por ciclo | 22 chamadas e 1.817.792 tokens M12 |
| Reservas de três ciclos | 66 chamadas e 5.453.376 tokens M12 |
| Timeout por produção / avaliação | 360 s / 240 s |
| Soma dos timeouts / limite da run | 21.240 s / 23.400 s |
| Concorrência / retries / fallback | 1 / 0 / nenhum |

A reserva remota M12 inclui entrada, margem para cache e saída por papel.
A seleção conserva os limites por ciclo, departamento, papel e modelo.
O perfil congela o total e o prazo sem os tetos experimentais de 120.000
tokens e 3.600 s do perfil anterior. Esses números dimensionam a agenda.
Capacidade real, custo incremental e quota da assinatura não foram
demonstrados. O teto monetário é obrigatório na preparação de uma tentativa
e permanece ausente no exemplo.

## Inspeção sem geração

O comando a seguir compila o perfil e projeta somente os dois IDs
autorizados no catálogo. Execute-o no terminal com a chave protegida
exportada. A opção `--catalog` consulta apenas `GET /v1/models` na porta
20128. Sem essa opção, a inspeção é offline.

```bash
.venv/bin/python scripts/local_loopback_full_cycle.py inspect-luna \
  --inference-config docs/examples/amkl-inference-omniroute-luna.yaml --catalog
```

Mesmo com os dois IDs presentes, o catálogo só confirma disponibilidade
declarada para a chave. A captura bruta opcional existente é restrita ao
piloto local Ollama. A ciência, a validação de schemas e a exigência de
recibos permanecem as mesmas. Uma tentativa futura ainda exige o PDF/LaTeX
do operador, configuração Condição C com biblioteca vazia e sem transferência,
ambiente Lean 4.28.0 e autorização pelo hash do plano e pelo prazo.

## Validação realizada

A revalidação executou 170 testes com `unittest` nos módulos Luna, geração,
M12, M13, roteamento, provedores e configuração AMKL: todos passaram. A
tentativa inicial com `pytest` não executou testes porque esse pacote não está
instalado no ambiente; a suíte usa `unittest`.

A bateria direcionada executou 162 testes offline com sucesso. O módulo
Luna final, com o caso acrescentado de autorização M12 pelo total explícito,
executou 10 testes com sucesso. Os testes cobrem a projeção autenticada
simulada, IDs e destinos inválidos, preservação do perfil histórico,
parâmetro e schema serializados, o Markdown, teto por papel, reserva,
reconciliação, consumo desconhecido, resposta incompleta, recusa de despacho
e verificação M13. Os caminhos admitidos usam fixtures das rotas existentes.
`bin/check.sh`, compilação Python e `git diff --check` também passaram.
