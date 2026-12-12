# AMKL — fase 3/5 · Infraestrutura unificada de inferência

## P1-04 — RESOLVIDO na validação offline

A fase integra o catálogo de provedores ao runner AMKL que executa M5–M13.
O plano da tentativa fixa um destino por papel científico, a permissão de envio
remoto por papel, as identidades de serviço e o teto monetário compartilhado.
O Lean 4.28.0, a atestação M7, os gates e a auditoria M13 usam o host local nas
três modalidades. A fase verifica compatibilidade offline. A disponibilidade e
a adequação de combinações reais de conta, modelo e provedor ficam em aberto.
[Auditoria independente, seção 5](auditoria-independente-amkl.md#5-inferência-privacidade-e-orçamento)

A base foi `7880bc3aa3b81b5be054fc170e6c7fdbee5672a7` em
`feature/amkl`. O relatório independente preexistente permaneceu fora do índice,
com SHA-256
`1f588bc9ee13443a3782afaa2539799c4fe48ca8c301881ec12bcd8cb533f062`.
As fases anteriores, seu corpus e seus protocolos continuam disponíveis em seus
caminhos originais. [Fase 1](amkl-fase-01.md) · [Fase 2](amkl-fase-02.md)

## Matriz de compatibilidade

| Configuração | Cobertura offline | Disponibilidade real |
| --- | --- | --- |
| **Local** | B/P01 completou dois ciclos e passou no M13 com Ollama simulado, Lean local e débito zero. | Em aberto. Exige pesos locais com digest fixado e serviço sem encaminhamento à nuvem. |
| **Remota** | B/P02 e B/P03 completaram dois ciclos por célula e passaram no M13 com OpenRouter e Command Code simulados, contabilização USD e Lean local. | Em aberto para conta, modelo, preço, identidade e respeito ao esquema. |
| **Híbrida** | C/P01–P03 completaram dois ciclos por célula e passaram no M13 com os três provedores simulados e ledger único. | Em aberto para cada rota e para a combinação autorizada. |

| Provedor | Sessão e identidade | Contabilização |
| --- | --- | --- |
| Ollama | `/api/tags` confere o digest no início e antes do despacho local. O metadado `model` da resposta deve coincidir com o alvo. | Teto e débito locais de zero. |
| OpenRouter | HTTPS, modelo explícito, upstream único por `provider.only` e `order`, parâmetros obrigatórios, coleta de dados desabilitada no pedido e `allow_fallbacks: false`. A resposta deve informar o modelo e o upstream esperados. | `usage.cost` é lido em decimal e tratado como USD quando o campo de moeda é omitido. |
| Command Code Provider API | HTTPS e Chat Completions. A configuração exige reconhecimento explícito de capacidade estruturada ainda sem verificação live. O modelo servido é conferido. O upstream é registrado quando informado. | Uma quantia informada precisa de moeda USD explícita para ser aceita. Sem quantia, o débito conserva a reserva. |

## Contabilidade e privacidade

O M12 reserva dinheiro antes de admitir a chamada. O teto estimado de uma
chamada paga usa todo o limite de contexto como entrada, o maior preço unitário
entre entrada comum e em cache e o teto de saída do pedido. Chamadas de
produção e julgamento competem pelo mesmo saldo. Operações Lean continuam
compartilhando o ledger, o prazo e o STOP. A estimativa por tokens observados
fica disponível para comparação.

- `confirmed` indica quantia declarada pelo provedor em USD. O ledger arredonda
  para cima à microunidade de dólar e grava o débito observado. Uma declaração
  acima da reserva é gravada e bloqueia a continuidade científica e novas
  reservas.
- `estimated` indica tokens disponíveis e custo não informado. O recibo
  registra a cotação por tokens e o ledger debita o teto inteiro da chamada.
- `unknown` registra custo sem base de confirmação ou ausência de uso
  suficiente. Uso ambíguo mantém a reserva aberta. Uma quantia sem moeda
  reconhecida impede publicação e conserva o débito máximo quando os tokens
  permitem reconciliar.
- `local_zero` indica a rota Ollama local configurada sem cobrança.

Os recibos `1.3.0` (M6) e `1.4.0` (M8) registram o modelo pedido, o
provedor, o modelo servido, o upstream observado quando disponível, consumo,
custo informado, moeda, cotação, reserva e débito. `RECONCILED` vincula o
hash canônico do recibo. M13 recompõe a seleção por papel e o débito, vincula
o recibo à saída aceita em M6/M8 e verifica os grupos usados nos resultados
do júri. Mantém a leitura dos recibos históricos.

O envio M6 segue a tarefa e a vista materializada do papel. Isso pode incluir
texto de manuscrito, extratos, lemas e histórico científico autorizado para
aquele papel. Os jurados recebem os arquivos neutros e a rubrica canônica em
duas ordens. O meta-revisor recebe resumos neutros e indicadores dos gates.
Cada papel remoto precisa constar de `remote_context_roles`. A configuração
recusa sobreposição de modelos, grupos e digests locais entre produtores
M6 e avaliadores M8. A classificação das famílias remotas depende da
declaração do operador.

As credenciais vêm de `OPENROUTER_API_KEY` e `COMMAND_CODE_API_KEY`, do
ambiente do processo. O catálogo fixa o destinatário HTTPS. Os clientes
recusam redirecionamentos e proxies de ambiente e registram apenas códigos
de falha. Os processos de ingestão, dos gates e do Lean recebem ambientes
sem essas credenciais. A seleção configurável oferece uma rota e uma tentativa por papel.
A operação reconciliada é reutilizável por identidade no M12. A tentativa
científica iniciada tem admissão durável de uso único no runner.

## Preparação e uso

Copie o exemplo correspondente e substitua os identificadores dos modelos,
digests, preços e upstreams ilustrativos. As tarifas estão em microunidades
USD por milhão de tokens. Defina `roles` para os quinze especialistas,
os três jurados e o meta-revisor. M00 e os gerentes de departamento coordenam
M6 localmente. O runner mapeia a autoridade de roteamento dos avaliadores para
M00, S20, S30 e S10, respectivamente. O recibo M8 identifica o avaliador
pelo nome canônico do júri.

- [Configuração local](../../docs/examples/amkl-inference-local.yaml)
- [Configuração remota](../../docs/examples/amkl-inference-remote.yaml)
- [Configuração híbrida](../../docs/examples/amkl-inference-hybrid.yaml)

O exemplo abaixo parte de uma célula já produzida por
`scripts/amkl_experiment.py plan`. Defina `ATTEMPT_ID` com o identificador
da célula, `CELL_DIR` com o diretório que contém `amkl.json`,
`math-policy.json` e `source/`, e `INFERENCE_YAML` com a sua configuração.
A política M7 precisa apontar para o mesmo ambiente Lean da célula e registrar
a revisão humana de fidelidade aplicável.

```bash
.venv/bin/python scripts/local_loopback_full_cycle.py prepare \
  --attempt-id "$ATTEMPT_ID" --amkl-cycles 2 \
  --amkl-config "$CELL_DIR/amkl.json" --math-policy "$CELL_DIR/math-policy.json" \
  --source-dir "$CELL_DIR/source" --inference-config "$INFERENCE_YAML"

.venv/bin/python scripts/local_loopback_full_cycle.py preflight \
  --attempt-id "$ATTEMPT_ID"
```

`prepare` escreve uma tentativa isolada e devolve o SHA-256 do plano.
O `preflight` da entrada configurável valida os arquivos congelados, a
seleção e a disponibilidade da credencial no ambiente, sem consultar
provedores. Somente com autorização específica para o plano, os destinatários
dos dados e o teto, forneça o SHA-256 retornado em `PLAN_SHA256` e um prazo
UTC futuro em `DEADLINE_UTC`. Este comando executa a tentativa.

```bash
.venv/bin/python scripts/local_loopback_full_cycle.py run \
  --attempt-id "$ATTEMPT_ID" --plan-sha256 "$PLAN_SHA256" \
  --deadline-utc "$DEADLINE_UTC" --human-authorized
```

Depois de uma interrupção use `status` para inspecionar a tentativa e
`reconcile --attempt-id "$ATTEMPT_ID"` para fechar apenas os lançamentos
que tenham prova durável suficiente. `reconcile` lê a saída ou o recibo,
valida o vínculo com a admissão original e lança a reconciliação uma vez,
sem abrir conexão ou continuar o ciclo. Uma chamada sem evidência de uso
continua pendente. Uma tentativa bloqueada conserva sua identidade e seu
estado científico. A entrada de loopback antiga continua disponível aos
chamadores históricos.

## Validação direcionada

```bash
export PYTHONPATH=".prime/agent/skills/article-loop/src"
export AMKL_TEST_LEAN_TOOLCHAIN="$HOME/.elan/toolchains/leanprover--lean4---v4.28.0"

.venv/bin/python -m unittest -v \
  control.amkl_cumulative_integration.ConfiguredCumulativeExperiment
.venv/bin/python -m unittest -q \
  control.test_amkl_inference_configured control.test_local_loopback_full_cycle \
  control.test_m1251_dual_execution control.test_m12_budget_observability
.venv/bin/python -m unittest -q \
  control.test_inference_providers control.test_m125_inference_routing \
  control.test_m131_routed_evaluation
.venv/bin/python -m unittest -q \
  control.test_m13_system_delivery.M13SystemTests.test_routed_fake_payload_rejoins_complete_pipeline_and_audit \
  control.test_m13_system_delivery.M13SystemTests.test_routed_artifact_tamper_and_missing_budget_fail_closed
```

O teste integrado bloqueia conexões de rede no processo Python, simula o
catálogo Ollama e injeta respostas no transporte dos adaptadores existentes.
Executa Lean 4.28.0 real (build `7e01a1bf5c70fc6167d49c345d3bf80596e9a79b`)
no sandbox `bubblewrap` e usa o pipeline normal de
ingestão, ativação, propostas, síntese, gates, júri, decisão, finalização e
M13. Nenhuma credencial real, inferência real ou crédito foi usado. A primeira
tentativa sob o sandbox externo falhou na criação do namespace, e a validação
com Lean real usou o sandbox interno do verificador. A regressão global e a
repetição da auditoria integral ficaram fora da fase.

- A rodada M12–M12.5.1 e do runner passou em 78 testes. Os 17 casos do
  módulo configurável também passaram após a correção de arredondamento,
  incluindo o novo limite inteiro de 64 bits.
- Dos 80 casos de catálogo, roteamento e júri, 79 passaram. O ambiente
  impediu o teste que abre um socket em loopback. A integração da fase
  intercepta o transporte HTTP e cobre esse adaptador sem abrir socket.
- Os dois testes direcionados do M13 histórico passaram, incluindo
  entrega roteada e recusa de evidência adulterada ou sem ledger. Os
  dois schemas alterados passaram na validação Draft 2020-12.
- As sondas específicas da fase incluem ausência de credencial e de
  permissão de contexto, HTTP 401/403/429, timeout, envelope inválido,
  saída estruturada truncada, credencial refletida, divergência de modelo
  e upstream, custo sem moeda, estouro pré e pós-despacho, concorrência
  e interrupções após admissão, saída, recibo e reconciliação.

| Células | Inferência por célula | Débito simulado por célula |
| --- | --- | --- |
| B/P01 local | 23 chamadas, 23 com débito local zero | 0 µUSD |
| B/P02 e B/P03 remotas | 23 chamadas, 7 com custo confirmado e 16 com estimativa | 2.360.157 µUSD |
| C/P01, C/P02 e C/P03 híbridas | 23 chamadas, 12 com custo confirmado, 4 com estimativa e 7 com débito local zero | 591.300 µUSD |

As seis células produziram 12 ciclos e 138 chamadas HTTP simuladas. A
disposição científica das células foi `REJECT` após o fluxo completo. O
teste variou a modalidade de inferência para exercitar as rotas e usou
respostas determinísticas, com semente experimental 102 em B e C.

- O M13 reabriu as duas cadeias P01 → P02 → P03 com nova execução do
  Lean bloqueada durante a releitura das sementes. Em P03, o certificado
  de cada ciclo conservou a dependência certificada de P02. W31 recebeu
  a redução em C e voltou a recebê-la por cobertura periódica. B utilizou
  os mesmos lemas sem receber a atribuição adaptativa. B e C tiveram
  23 chamadas cada em P03, com 4 e 8 operações Lean, respectivamente.
- O M13 recusou a alteração do custo informado mesmo com os hashes do
  recibo e do manifesto de saída recalculados. O ledger ainda vinculava
  o recibo original. A corrupção do recibo formal de P01 também bloqueou
  a verificação da cadeia em P03.
- Uma célula híbrida adicional, com semente 101, foi interrompida após
  a publicação da primeira saída e antes do recibo. O comando
  `reconcile` reconstruiu o recibo e fechou a reserva. Sua segunda
  execução ficou sem lançamentos novos. A tentativa permaneceu com
  uma única chamada HTTP, sem nova execução científica.

## Limitações residuais

- Identidade do modelo remoto e custo confirmado significam declaração do
  provedor na resposta. A identidade dos pesos e dos processos internos, a
  fatura e a retenção dependem de evidência adicional do provedor. O Command
  Code pode omitir a identidade do upstream. Em todos os casos, o cliente
  exige que o modelo declarado coincida com o modelo fixado.
- O teto é aplicado às admissões e ao ledger. Se o serviço cobrar acima do
  pedido, o cliente só observa o excesso após o despacho e bloqueia novas
  operações. Preços, limites e esquemas nos exemplos são ilustrativos.
- O digest Ollama depende da integridade do serviço local e de configurações
  e pesos sob controle do operador. A inspeção confirma o que o catálogo
  local informa. A estimativa conservadora da janela usa o tamanho do pedido e pode divergir do tokenizer remoto.
- O contrato estruturado do Command Code e a disponibilidade das rotas
  remotas e locais para modelos concretos exigem ensaios autorizados em
  serviço real. As respostas determinísticas permitem aferir o
  comportamento do software. A eficácia científica ainda precisa ser medida.

## Commits e Git

- `e1501bd41c2a74a3a944cd41c0d6bf6cab430f34` registra o plano e o ADR-055.
- `65775bf377906b7472fc7b4e3cc001982772795e` integra a seleção, o
  ledger e os recibos ao runner e ao M13, adiciona os exemplos e exercita
  os transportes simulados e a interrupção.
- `9634f7a000cdefdf81638f97d068329963a3f0b2` fixa o arredondamento
  de microunidades no limite contábil de 64 bits.

O commit do relatório e o checkpoint são identificáveis com
`git log 7880bc3..HEAD --oneline`. Os commits ficaram locais em
`feature/amkl`. A `main`, a referência local `origin/main` e a tag
`amkl-experimental-base` apontam para
`5e35ef966b1c004f2fcd6227632ced590d0ce6d7`.
