# Relatório de prontidão experimental da AMKL

**Data:** 2026-12-08
**Ramo:** `feature/amkl` (commits locais, não publicados)
**Escopo:** preparação local e validação offline. Nenhuma chamada real a
provedores de inferência foi feita, nenhum crédito foi consumido e nenhuma run
científica foi iniciada. A aprovação offline descrita aqui não é validação
empírica com modelos reais.

## 14.1 Sumário executivo

O LOOP-PRIMER está pronto para uma run piloto controlada da AMKL, sujeita a
três decisões do operador: os modelos e o provedor, o revisor humano que
assina a fidelidade das formalizações e a autorização explícita da execução.

Nesta sessão foram implementados e testados:

- **Atestação M7 independente** (ADR-049): o gate `correctness_math` só aceita
  evidência formal com certificados Lean vinculados ao enunciado registrado,
  ao challenger e ao pedido W22. Identidades de modelos e papéis não aprovam.
- **Revalidação após promoção** (ADR-050): as afirmações são reatadas ao novo
  champion a partir dos recibos M10 e das aprovações M7; as afirmações
  bloqueadas não são reutilizadas.
- **Catálogo fechado de provedores** (ADR-051): OpenRouter, Provider API da
  Command Code e Ollama local, com credenciais por variável de ambiente,
  recusa antes da reserva quando falta credencial, classificação das falhas
  HTTP e registro do modelo servido e do custo informado.
- **Corpus `amkl-corpus-v1`**: 13 problemas com área pública e área
  reservada; as 17 rotas de referência foram certificadas pelo verificador
  AMKL com o Lean 4.28.0.
- **Condições A, B e C e métricas** (ADR-052): planejamento isolado por
  célula, verificação de isolamento, exportação por condição e contrastes
  pareados B−A, C−B e C−A em unidades originais.

As limitações que mais pesam são o fragmento restrito aceito pelo verificador
Lean (sem `omega`, `←`, `∃`) e a ausência de uma medição real do número de
chamadas por ciclo.

## 14.2 Inventário técnico

| Componente | Arquivo | Situação |
|---|---|---|
| Esquema de evidência atestada 1.1.0 | `config/schemas/math-evidence-attested.schema.json` | novo |
| Atestação e política matemática | `article_loop/math_attestation.py`, `article_loop/gates.py` | novo / alterado |
| Revalidação de afirmações | `article_loop/claim_revalidation.py` | novo |
| Catálogo de provedores | `article_loop/inference_providers.py` | novo |
| Runtime e backends de inferência | `article_loop/inference.py`, `article_loop/inference_backends.py`, `article_loop/budget.py`, `article_loop/observability.py` | alterado |
| Comando local | `scripts/local_loopback_full_cycle.py` | alterado: revalidação, `--math-policy`, `--source-dir`, atestação antes dos gates |
| Corpus | `experiments/amkl-corpus-v1/`, `scripts/amkl_corpus.py` | novo |
| Protocolo e métricas | `experiments/amkl-protocol-v1/protocol.json`, `scripts/amkl_experiment.py` | novo |
| Nomes de credenciais | `.env.example` | novo, sem valores |
| Decisões | `docs/decisions.md` (ADR-049 a ADR-052), `PLANS.md` | atualizado |

Testes acrescentados: `control/test_m7_math_attestation.py`,
`control/test_claim_revalidation.py`, `control/test_inference_providers.py`,
`control/test_amkl_corpus.py`, `control/test_amkl_experiment.py`, dois casos em
`control/test_local_loopback_full_cycle.py` e as integrações com Lean
`control/amkl_attestation_integration.py`,
`control/amkl_continuity_integration.py` e
`control/amkl_corpus_integration.py`. Nenhum teste existente foi enfraquecido.
`control/test_contracts.py` passou a listar o novo esquema.

## 14.3 Matriz de rastreabilidade

Estados: Validado (com Lean real ou com o código de produção completo),
Validado offline (dublês de rede ou de modelo), Parcialmente validado,
Pendente, Bloqueado.

| Requisito | Evidência | Estado |
|---|---|---|
| A. Evidência vinculada aos bytes do challenger, à afirmação e ao W22 | `test_m7_math_attestation`, `amkl_attestation_integration` | Validado |
| A. Challenger alterado invalida a evidência | `test_m7_math_attestation` (política, programa e bytes), integração com recibo trocado | Validado |
| A. Formal, simbólico, recálculo e revisão humana identificada | esquema 1.1.0; `lean_kernel` com Lean real; demais tipos offline | Validado (Lean) / Validado offline (demais) |
| A. Avaliação por modelo nunca vale como certificação | recusa de papéis, `model:`, alvos e provedores dos recibos | Validado offline |
| A. Lema isolado não aprova o manuscrito; rejeição global preserva conhecimento local | `amkl_attestation_integration` | Validado |
| B. Revalidar afirmações após novo champion, rastreabilidade e retomada | `test_claim_revalidation`, `amkl_continuity_integration` | Validado |
| B. Afirmações alteradas, removidas ou dependentes bloqueadas | `test_claim_revalidation` | Validado offline |
| B. Evidência antiga não reutilizada; registro adulterado recusado | `test_claim_revalidation`, `amkl_continuity_integration` | Validado |
| B. Sequência promoção → revalidação → planejamento → reuso → auditoria M13 | `amkl_continuity_integration` | Validado |
| C. Endpoints e modelos configuráveis, autenticação por ambiente | `test_inference_providers` | Validado offline |
| C. Saídas estruturadas e validação do contrato JSON | `test_inference_providers` (`schema_invalid`) | Validado offline |
| C. Limites de taxa, timeouts e respostas inválidas | `test_inference_providers` (429, 401, 408, 503, corpo de erro, timeout, envelope inválido) | Validado offline |
| C. Reserva, recibo e reconciliação; tokens, custo, latência e modelo | `test_inference_providers`, regressão M12.5 | Validado offline |
| C. Limites de contexto e privacidade | `test_inference_providers` | Validado offline |
| C. Disponibilidade real dos provedores | nenhuma chamada feita | Pendente (não verificada) |
| C. Comando local com provedor remoto | catálogo pronto; o comando segue restrito ao Ollama | Parcialmente validado |
| D. Corpus com campos exigidos, dificuldades e dependências | `test_amkl_corpus`, `amkl_corpus_integration` | Validado |
| D. Soluções de referência inacessíveis aos produtores | `check`, `view`, `test_amkl_corpus`, `test_amkl_experiment` | Validado offline |
| E. Condições A, B, C, isolamento e variáveis controladas | `test_amkl_experiment` | Validado offline |
| E. Preparação real de uma tentativa a partir do plano | `test_amkl_experiment` (manuscrito compilado, `prepare` real) | Validado offline |
| E. Sementes de amostragem e de júri | registradas; o backend não envia `seed` e o júri tem ordem fixa | Parcialmente validado |
| F. Métricas primárias, secundárias e contrastes | `test_amkl_experiment`, auditoria real em `amkl_attestation_integration` | Validado offline |
| F. Inclusão de tentativas interrompidas, rejeitadas e bloqueadas | `test_amkl_experiment` | Validado offline |
| Injeção de falhas: ENOSPC | recibo de inferência e registro de revalidação | Validado offline |
| Execução com modelos reais | não autorizada | Bloqueado até autorização |

## 14.4 Resultados dos testes

| Execução | Antes (2026-12-08, `afadd9d`) | Depois (`15d1648`) |
|---|---|---|
| `unittest discover -s control -p 'test_*.py'` | 606 testes, OK, 1 skip, 335,8 s | 652 testes, OK, 1 skip, 323,8 s, 0 `ResourceWarning` |
| `control.amkl_lean_integration` | — | 11 testes, OK, 61,8 s |
| `control.amkl_operational_integration` | — | 7 testes, OK, 310,2 s |
| `control.amkl_mathlib_example` (Mathlib 4.28.0) | — | 1 teste, OK, 52,0 s |
| `control.amkl_attestation_integration` | não existia | 3 testes, OK, 59,7 s |
| `control.amkl_continuity_integration` | não existia | 1 teste, OK, 54,5 s |
| `control.amkl_corpus_integration` | não existia | 1 teste, OK, 31,7 s |
| `scripts/amkl_corpus.py validate` | não existia | 13 problemas, 17 rotas certificadas, cerca de 30 s |

O skip é a exceção histórica autorizada
`OfficialM6SmokeTests.test_frozen_real_attempts_remain_byte_for_byte_unchanged`,
que não foi alterada. Verificações estáticas: `git diff --check` sem
ocorrências, `compileall` sem erros, nenhuma credencial no diff desde
`afadd9d` e nenhum arquivo de credencial rastreado.

## 14.5 Corpus

`experiments/amkl-corpus-v1/` contém 13 problemas sobre naturais e listas,
todos no núcleo do Lean 4.28.0, sem importações (ambiente
`6619d5c1…6a9d`). Há 4 problemas de dificuldade 1, 5 de dificuldade 2 e 4 de
dificuldade 3. Sete problemas dependem de outros (P03, P04, P06, P08, P10,
P11 e P13 têm rotas que reutilizam P01, P02, P05, P07 ou P09), quatro têm rotas
alternativas certificadas e as cinco estruturas pedidas (direto,
decomponível, dependência compartilhada, transferência, rotas alternativas)
estão presentes.

Cada problema registra identificador, enunciado, enunciado Lean, hipóteses,
fonte, importações, ambiente lógico, critério de sucesso, dificuldade,
dependências, equivalentes no núcleo ou no Mathlib (conferidos no Mathlib
local) e elegibilidade. As provas ficam em `reserved/`, que o planejamento
nunca copia para uma tentativa. O manifesto congela os bytes e o relatório de
validação liga a certificação aos hashes dos arquivos.

Os enunciados são identidades clássicas, provavelmente presentes nos dados de
treinamento dos modelos. O corpus mede custo e taxa de certificação sob
orçamento e o efeito da reutilização de lemas, não a descoberta de resultados
novos. Duas identidades (somas de quadrados e de cubos) foram excluídas
porque nenhuma prova foi certificada no fragmento atual do verificador.

## 14.6 Configuração experimental

| Condição | Modo AMKL | Biblioteca | Recuperação | Adaptação | Certificação | Cadeia entre problemas |
|---|---|---|---|---|---|---|
| A — Baseline | `baseline` | não | não | não | sim | não |
| B — Parcial | `partial` | sim | sim | não | sim | sim, mesma condição e semente |
| C — Completa | `complete` | sim | sim | sim | sim | sim, mesma condição e semente |
| D | reservada | — | — | — | — | — |

A tag `amkl-experimental-base` (`5e35ef9`) é referência histórica. Ela não
substitui a condição A, que roda o código atual com a biblioteca desligada.

Variáveis controladas (`experiments/amkl-protocol-v1/protocol.json`): ambiente
Lean, tempo-limite Lean de 60 s, 2 ciclos AMKL por tentativa, produtor W31,
temperatura 0, até 44 chamadas, 120.000 tokens e 3.600 s por tentativa,
concorrência 1, sem novas tentativas automáticas, os mesmos modelos nas três
condições e a mesma ordem de problemas.

Sementes: amostragem 101, 102 e 103; ordem do júri 7001, 7002 e 7003. Os
clientes compatíveis com OpenAI não enviam `seed` e a ordem do júri é fixa no
código atual, então as sementes identificam réplicas pareadas e não garantem
reprodutibilidade bit a bit.

## 14.7 Estimativa de recursos

As estimativas usam os tetos congelados por tentativa. O número real de
chamadas por ciclo ainda não foi medido com modelos; um ciclo que chega ao
júri com ativação AMKL envolve pelo menos W21, W22, W31–W33, três jurados e o
meta-revisor, o que sugere cerca de 9 chamadas, valor a confirmar na run
piloto.

| Orçamento | Células (problemas × condições × sementes) | Teto de chamadas | Estimativa estrutural (≈ 9 por ciclo, 2 ciclos) | Teto de tokens | Teto de tempo sequencial |
|---|---|---|---|---|---|
| Reduzido | 5 × 3 × 1 = 15 | 660 | ≈ 270 | 1,8 M | 15 h |
| Intermediário | 13 × 3 × 1 = 39 | 1.716 | ≈ 702 | 4,7 M | 39 h |
| Estendido | 13 × 3 × 3 = 117 | 5.148 | ≈ 2.106 | 14,0 M | 117 h |

O custo monetário depende do provedor e do modelo escolhidos e não foi
estimado. O Ollama local não tem custo por chamada. O tempo Lean por tentativa
é limitado pelo tempo-limite de 60 s por operação; a revalidação completa do
corpus levou cerca de 30 s.

**Cenário com cerca de 100 chamadas gratuitas.** A disponibilidade e as cotas
de planos gratuitos não foram verificadas e não são presumidas. Com o teto de
44 chamadas, 100 chamadas cobrem apenas duas tentativas no pior caso. Com 1
ciclo por tentativa e a estimativa estrutural, cobririam cerca de 9 tentativas,
por exemplo P02, P03 e P04 nas três condições. Isso serve como piloto
operacional, não como evidência estatística sobre a eficácia da AMKL.

## 14.8 Manual de execução

Os passos abaixo só devem ser seguidos depois da autorização explícita.

1. Conferir o ambiente e o corpus:

   ```bash
   .venv/bin/python scripts/amkl_corpus.py check
   .venv/bin/python scripts/amkl_corpus.py validate --lean "$AMKL_LEAN"
   ```

2. Escolher os modelos. Para Ollama, confirmar que os modelos estão no
   catálogo local. Para provedor remoto, definir a credencial no ambiente da
   máquina (`OPENROUTER_API_KEY` ou `COMMAND_CODE_API_KEY`), nunca em arquivo
   versionado. O comando local ainda só aceita Ollama em loopback.
3. Planejar cada célula, na ordem do protocolo. Para B e C a partir do segundo
   problema, informar a tentativa anterior da mesma condição e semente:

   ```bash
   .venv/bin/python scripts/amkl_experiment.py plan --condition B --problem P03 --seed 101 \
     --fidelity-reviewer human:<revisor> --lean "$AMKL_LEAN" --out <dir-da-celula> \
     --transfer-attempt runtime/local-full-cycle/<tentativa-anterior> \
     --transfer-run <run> --transfer-cycle <ciclo>
   ```

4. Verificar o isolamento dos planos de uma célula ou de todas:

   ```bash
   .venv/bin/python scripts/amkl_experiment.py isolation <dir-A> <dir-B> <dir-C>
   ```

5. Preparar a tentativa com o comando registrado em `plan.json`
   (`prepare_command`), substituindo os modelos. Ele usa `--amkl-config`,
   `--math-policy` e `--source-dir`.
6. Rodar `preflight` e depois `run --human-authorized --deadline-utc <UTC>`.
   Em interrupção, usar `recover`; uma reserva incerta bloqueia novas chamadas
   até a reconciliação.
7. Auditar cada tentativa com `verify_delivery` (ou o checkpoint de gate),
   montar as linhas com `row_from_audit` e resumir:

   ```bash
   .venv/bin/python scripts/amkl_experiment.py metrics linhas.json
   ```

## 14.9 Estado do Git

- Ramo `feature/amkl`, árvore limpa ao fim da sessão. Os commits abaixo são
  locais e estão à frente de `origin/feature/amkl` (`ed78e4f`); nenhum foi
  publicado.

  | Commit | Conteúdo |
  |---|---|
  | `afadd9d` | checkpoint documental anterior (já existente, local) |
  | `183f23b` | inventário e plano incremental |
  | `6c26c26` | atestação M7 (ADR-049) |
  | `719e6b0` | revalidação após promoção (ADR-050) |
  | `7a1d44a` | catálogo de provedores (ADR-051) |
  | `88eb6c9` | corpus certificado |
  | `44851fa` | condições e métricas (ADR-052) |
  | `15d1648` | injeção de ENOSPC, política formalizada obrigatória, `PLANS.md` |
  | seguinte | este relatório e o checkpoint de contexto para IAs |

- `main` e a tag `amkl-experimental-base` continuam em `5e35ef9`, localmente
  e no remoto. Não houve merge, force-push, reescrita de histórico nem
  remoção de backups. O worktree de backup `checkout-amkl-afadd9d` foi
  preservado.
- O `input/inbox` do repositório (ignorado pelo Git) não foi alterado; o
  experimento lê manuscritos de diretórios explícitos.

## 14.10 Veredito

| Dimensão | Classificação |
|---|---|
| Verificação matemática independente (M7) | Pronta, validada com Lean real |
| Continuidade após promoção | Pronta, validada com Lean real |
| Provedores externos | Pronta offline; disponibilidade real não verificada; comando local só com Ollama |
| Corpus | Pronto e certificado; limitado pelo fragmento do verificador |
| Condições e isolamento | Prontos, validados offline |
| Instrumentação e métricas | Prontas, validadas offline e contra uma auditoria M13 real |
| Execução com modelos reais | Não iniciada; aguarda autorização |

**Classificação geral: pronto para uma run piloto controlada com Ollama
local, após autorização.** A comparação científica entre as condições exige,
além disso, a escolha dos modelos, a medição do custo real por ciclo na run
piloto e, se for usado um provedor remoto, a ligação do catálogo ao comando
local.

Fontes consultadas para os provedores (apenas documentação, sem chamadas):
[OpenRouter API](https://openrouter.ai/docs/api/reference/overview),
[OpenRouter structured outputs](https://openrouter.ai/docs/guides/features/structured-outputs),
[OpenRouter usage accounting](https://openrouter.ai/docs/guides/administration/usage-accounting),
[Command Code Provider API](https://commandcode.ai/docs/provider-api).
