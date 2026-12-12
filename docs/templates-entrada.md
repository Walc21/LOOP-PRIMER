# Templates de entrada do LOOP-PRIMER

Inventário baseado no README do merge `4fc62e9` e conferido nos consumidores
da mesma revisão. Abra o exemplo ou schema na linha do destino que você quer
usar. Caminhos com `<...>` são preenchidos com valores fornecidos pela tarefa,
pela configuração ou pela execução. Nos exemplos de resposta, os valores são
ilustrativos. Substitua locators, IDs e conclusões pelos dados reais.

## Entradas fornecidas pelo operador

| Destino ou consumidor | Template aceito e condição de uso |
| --- | --- |
| `input/inbox/artigo.pdf` ou `<source-dir>/artigo.pdf` | PDF regular, legível por Poppler, sem symlink. O gate de entrada confere páginas, texto extraível, referências, equações e renderização conforme a política. O limite versionado do PDF é 50 MiB. [Limites M3](../config/gates.yaml) |
| `input/inbox/source.zip` ou `<source-dir>/source.zip` | ZIP LaTeX opcional. A árvore típica contém `paper.tex` e, quando usados, bibliografia, classes, estilos e figuras. Use caminhos relativos, sem duplicatas, arquivos especiais ou entradas criptografadas. Textuais `.tex`, `.bib`, `.sty` e `.cls` em UTF-8. Para M3 preferir o ZIP, cada `.tex` tem de passar o verificador de documento completo, com `\\documentclass` e um ambiente `document` balanceado. Um ZIP seguro com fonte estruturalmente incompleta cai na reconstrução por PDF. Um ZIP inseguro bloqueia a ingestão. [LaTeX de exemplo](../control/fixtures/artigo-sintetico.tex) · [Validador M3](../.prime/agent/skills/article-loop/src/article_loop/ingestion.py) |
| `scripts/local_loopback_full_cycle.py prepare --luna-models` | [JSON de modelos Luna](examples/luna-models.json), com 19 campos e um ID `chatgpt/<modelo>` por papel. `validate-luna-models` valida essa entrada offline. |
| `scripts/local_loopback_full_cycle.py prepare --inference-config` e `scripts/amkl_study.py register --inference` | YAML de seleção de inferência. As versões e os exemplos estão na tabela abaixo. O registro de estudo material requer modalidade local e os materiais dos modelos. |
| `--amkl-config` → `<tentativa>/config/amkl.json` | JSON `RunSettings`. Pode ser gerado pelo planejador experimental. Veja o template AMKL abaixo. |
| `--math-policy` → `<tentativa>/config/math-evidence-policy.json` | JSON de política matemática. No runner configurado, exige `mode: "attested"`, ao menos uma formalização e o mesmo ambiente fixado no AMKL. Veja o template abaixo. |
| `--albert-root` → `<tentativa>/config/albert.json` | Instalação local do ALBERT e Leanify, com ambiente compilado. O runner gera o AMKL baseline e verifica a fonte `.tex` autônoma da candidata. Use esse modo ou os dois JSONs manuais. [Contrato de operação](runbook.md#interface-no-terminal) |
| `scripts/amkl_study.py register --model-manifests` | JSON `{"<target_id>":"manifests/<caminho-relativo-do-modelo>"}`. Uma entrada por alvo declarado. O arquivo referenciado é o manifesto real do Ollama, com `config` e `layers` contendo descritores `digest` e `size`. O estudo reabre e confere os bytes dos blobs. [Validador](../scripts/amkl_study.py) |
| `scripts/amkl_study.py register --fidelity-sources` | JSON opcional `{"<problem_id>":["<sha256-da-fonte-revisada>"]}`. IDs do protocolo, até 15 hashes SHA-256 distintos por problema. [Validador](../scripts/amkl_study.py) |
| `scripts/m6_context_selection.py` → `runtime/m6-context-selections/selection-<UUID>.json` → `scripts/m6_official_smoke.py --selection-manifest` | Dois formatos gerados pela ferramenta `--page N` repetível (páginas completas, schema 1.0.0) **ou** `--segment P:INI:FIM` repetível (intervalos inclusivos das linhas canônicas, schema 2.0.0). A seleção vincula os bytes a M3, `normalized.json`, locators e hashes. [Schema dos dois formatos](../config/schemas/m6-context-selection.schema.json) · [Argumentos e pré-condições](m6-official-smoke.md) |
| `.env`, quando usado pelo launcher OmniRoute | Arquivo local de ambiente. O launcher procura a variável `OMNIROUTE_API_KEY`. Use o template versionado para os nomes das variáveis. Os valores vêm da configuração local do operador. [Exemplo de ambiente](../.env.example) · [Launcher](../bin/run-omniroute-luna.sh) |
| `control/STOP` | Marcador de parada. A verificação usa a presença do arquivo. [Runbook](runbook.md#estados-pausa-e-stop) |

### YAML de inferência AMKL

Todos usam `version`, `modality`, `targets`, `roles` e `remote_context_roles`.
A seleção das novas tentativas dispensa `max_run_cost_microunits`.
O mapa `roles` cobre os 15 workers e
`juror-math`, `juror-contrib`, `juror-clarity`, `meta-reviewer`. A lista
`remote_context_roles` coincide exatamente com os papéis roteados a alvos remotos.
Cada alvo declara pelo menos provider, modelo explícito, grupo de independência,
janela de contexto, teto de saída e timeout. A versão determina os campos de
gateway, geração e orçamento. O arquivo completo de exemplo é o template.

| Versão | Diferença de formato | Arquivos de exemplo |
| --- | --- | --- |
| 1 | Seleção de provedores. Mesma forma para as três modalidades. | [Local](examples/amkl-inference-local.yaml) · [Remota](examples/amkl-inference-remote.yaml) · [Híbrida](examples/amkl-inference-hybrid.yaml) |
| 2 | OmniRoute com `endpoint`, `credential_env`, `gateway_policy`, `operational_limits`, `quota` e `billing` por alvo. | [OmniRoute](examples/amkl-inference-omniroute.yaml) · [Luna v2](examples/amkl-inference-omniroute-luna-v2.yaml) |
| 3 | OmniRoute na porta 20128 com `generation` obrigatório e limites adicionais de geração conforme o perfil. | [Luna v3](examples/amkl-inference-omniroute-luna.yaml) |
| 4 | Contrato de geração Luna aplicado localmente, com os requisitos de política e cobrança dessa rota. | [Luna v4](examples/amkl-inference-omniroute-luna-local.yaml) |
| 5 | Perfil exploratório com `operator_financial_declaration` e regras próprias de confiança e cobrança. | [Luna v5](examples/amkl-inference-omniroute-luna-exploratory.yaml) |
| 6 | Início direto, identidade reportada, com autenticação e isolamento local. | [Luna v6](examples/amkl-inference-omniroute-luna-direct.yaml) |

A validação estática desses exemplos cobre a forma e as relações do YAML.
A admissão das novas tentativas aplica as condições da rota, do contexto e
dos limites técnicos no comando de início. [Validador de seleção](../.prime/agent/skills/article-loop/src/article_loop/inference_providers.py) · [Contrato de transporte](contracts/omniroute-luna-transport.md) · [Contrato de geração Luna](contracts/luna-local-generation.md) · [Orçamento de geração](contracts/model-generation-budget.md)

### Configuração AMKL

`amkl.json` tem o seguinte esqueleto. Troque o caminho e o hash pelo
ambiente Lean efetivamente fixado. `mode` aceita `baseline`, `partial` ou
`complete`. `timeout_seconds` é inteiro de 5 a 120. As quatro listas
`imports`, `import_roots`, `targets` e `reductions` têm até 16 itens.

```json
{
  "version": 1,
  "mode": "baseline",
  "lean_toolchain": "<caminho-da-toolchain>",
  "environment_sha256": "<sha256-do-ambiente>",
  "timeout_seconds": 30,
  "imports": [],
  "import_roots": [],
  "targets": [],
  "reductions": []
}
```

| Campo composto | Forma |
| --- | --- |
| `targets[]` | `{"worker":"W31","claim":"<id-ou-$source>","statement":"<tipo Lean>"}`. Workers elegíveis W31–W33. |
| `reductions[]` | Campos `goal`, `premises`, `conditional_proof`, `claim`, `worker`, `family`. Opcionais `probability_percent`, `gain`, `exploration`, `estimate_seconds`, `applications`, `premise_sources`. Em `applications`, cada string traz exatamente um `{lemma}` e corresponde a uma premissa. |
| `source_claim` | Objeto opcional com `text`, `type`, `location`, `evidence`. `location` é objeto. `evidence` é lista não vazia de locators. |
| `transfer` | Objeto opcional com `attempt`, `run`, `cycle`, `event_tip_sha256`, `root` (hash ou nulo). `baseline` não admite transferência. |
| `experiment` | Objeto opcional com `protocol`, `protocol_sha256`, `condition` (A/B/C), `problem`, `seed`, `order`, `cycles`. Gera a identidade da célula, coerente com o plano e a tentativa. |

[Validador AMKL](../.prime/agent/skills/article-loop/src/article_loop/amkl/operational.py) · [Reduções](../.prime/agent/skills/article-loop/src/article_loop/amkl/search.py) · [Transferência e célula](../.prime/agent/skills/article-loop/src/article_loop/amkl/transfer.py)

### Política de evidência matemática

`math-policy.json`, ou o nome congelado `config/math-evidence-policy.json`,
segue este esqueleto para o modo atestado. O revisor de fidelidade é um humano
identificado. Use o enunciado formal que corresponde ao trecho da fonte.

```json
{
  "version": 1,
  "mode": "attested",
  "environment_sha256": "<sha256-do-ambiente-Lean>",
  "formalizations": [{
    "claim_text": "<enunciado do manuscrito>",
    "claim_type": "<tipo de claim registrado>",
    "statement": "<tipo Lean correspondente>",
    "fidelity_reviewer": "<identificador do revisor humano>",
    "source_anchor": {"path": "latex-source/paper.tex", "line": 1, "excerpt": "<trecho exato>"},
    "source_sha256": ["<sha256-da-fonte-vinculada>"]
  }],
  "human_reviewers": [],
  "programs": []
}
```

Quando presentes, `source_anchor` e `source_sha256` formam um par. Um item de
`programs` leva `program_id`, `kind` (`symbolic_engine` ou
`recalculation_program`), `locator` sob `config/verifiers/`, `sha256` e
`execution_public_key`. O loader também reconhece `legacy`, sujeito às
regras do fluxo que o consome. [Validador da política](../.prime/agent/skills/article-loop/src/article_loop/math_attestation.py) · [Geração dos dois JSONs](../scripts/amkl_experiment.py)

#### Política para o apêndice certificado

Inclua `"certified_appendix": true` e uma única formalização. Use
`program:lean-statement-anchor-v1` como `fidelity_reviewer`. O valor de
`claim_text` e o `source_anchor.excerpt` são o mesmo bloco LaTeX
`verbatim`, com o enunciado Lean em uma única linha ASCII. A âncora
aponta para a linha em que esse bloco começa em `latex-source/paper.tex`.
`source_sha256` guarda o hash da árvore de fonte com um arquivo, calculado
a partir dos bytes arquivados em `source.zip`.

```bash
PYTHONPATH=.prime/agent/skills/article-loop/src \
    .venv/bin/python -B - "$SOURCE_DIR/source.zip" <<'PY'
import sys
from zipfile import ZipFile

from article_loop.claim_source import single_file_source_hash

with ZipFile(sys.argv[1]) as archive:
    print(single_file_source_hash("paper.tex", archive.read("paper.tex")))
PY
```

No JSON AMKL, use o mesmo texto e tipo em `source_claim` e a mesma âncora
em `source_claim.location.source_anchor`. O enunciado configurado para W31
deve coincidir com o `statement` da formalização. Os alvos de W32 e W33 são
os auxiliares da mesma claim. [Contrato do apêndice](decisions.md#adr-089--apêndice-reproduzível-a-partir-de-provas-certificadas)

## Respostas de IA e entregas dos papéis

O conteúdo do modelo routed é um objeto JSON. Envie o objeto diretamente no
conteúdo da mensagem. O leitor também aceita um único bloco Markdown `json`
sem texto externo. O sistema deriva o schema do papel,
do ciclo e do perfil. No backend OpenAI-compatible, o conteúdo vem em
`choices[0].message.content`. Na via nativa Ollama, vem em `message.content`.
O envelope do provedor, uso de tokens e metadados de rota têm contratos
próprios. [Parser do backend](../.prime/agent/skills/article-loop/src/article_loop/inference_backends.py) · [Projeção dos schemas](../.prime/agent/skills/article-loop/src/article_loop/inference.py)

| Quem envia | Onde chega | Template |
| --- | --- | --- |
| W11–W13, W21–W23, W31–W33, W41–W43, W51–W53 | `workspaces/<run>/cycle-<NNNN>/<Wxx>/agent-proposal.json` | Proposta de worker. O JSON routed usa os campos científicos abaixo. O arquivo aceito por receipt segue o schema completo. [AgentProposal](../config/schemas/agent-proposal.schema.json) · [Fixture completa](../control/fixtures/m4/agent_proposal.json) |
| W31, W32 e W33 com AMKL | Mesmo arquivo de proposta | Variante com `lean_proofs`; o perfil científico restringe operações de arquivo a `no_op`. |
| W21 e W22 com vista científica contendo extratos | Mesmo arquivo de proposta | Variante com `scope_reviews`. O protocolo vincula os claims e, quando aplicável, o pedido de verificação de W22. |
| S10, S20, S30, S40, S50 | `workspaces/<run>/cycle-<NNNN>/<Sxx>/department-packet.json` | O orquestrador consolida o pacote no ciclo routed. O smoke M6 de S10 solicita `status`, `no_change_justification` e `evidence_locators`. O runtime compõe o pacote inteiro da tarefa validada, com listas de filhos vazias. Uma entrega por receipt segue o schema inteiro. [DepartmentPacket](../config/schemas/department-packet.schema.json) · [Fixture completa](../control/fixtures/m4/department_packet.json) |
| M00 | Prompt compilado com `run_id`, `cycle_id`, `base_hash` | O compilador expõe o schema completo de `AgentProposal`. A síntese que efetivamente alimenta o merge é produzida pelo orquestrador a partir dos receipts. [Compilador](../.prime/agent/skills/article-loop/src/article_loop/prompts.py) · [Síntese](../.prime/agent/skills/article-loop/src/article_loop/synthesis.py) |
| Jurados `juror-math`, `juror-contrib`, `juror-clarity` | `state/evaluations/<run>/c<NNNN>/verdicts/<verdict_id>.json` | Parecer cego. O modelo envia o payload abaixo e o sistema deriva o envelope. [JuryVerdict](../config/schemas/jury-verdict.schema.json) |
| `meta-reviewer` | `state/evaluations/<run>/c<NNNN>/meta-verdict.json` | Meta-parecer compacto. O sistema converte a decisão nos campos canônicos. [MetaVerdict](../config/schemas/meta-verdict.schema.json) |

A tarefa de cada worker ou departamento chega pelos arquivos gerados
`task.json`, `view.json` e `prompt.txt` dentro do workspace. O template de
`task.json` está no schema e na fixture. Use os IDs e hashes que a tarefa
fornece. O protocolo de entrega ao pai usa
`{"path":"<arquivo-do-workspace>","sha256":"<sha256-dos-bytes>","schema_version":"1.1.0"}`.
M6 confere o workspace, os bytes e a identidade antes de preservar a cópia
imutável. [AgentTask](../config/schemas/agent-task.schema.json) · [Fixture de tarefa](../control/fixtures/m4/agent_task.json) · [Recepção M6](../.prime/agent/skills/article-loop/src/article_loop/orchestrator.py)

### Proposta base de worker routed

```json
{
  "scope": ["<escopo da tarefa>"],
  "evidence_locators": ["<locator fornecido>"],
  "patch_or_operations": {"kind": "no_op", "justification": "O trecho foi revisado e nenhuma edição foi proposta."},
  "affected_claims": [],
  "dependencies": [],
  "risk": {"level": "low", "factors": [], "technical_effect_possible": false},
  "confidence": 0.5,
  "requested_validations": []
}
```

- `scope` e `evidence_locators` precisam de pelo menos uma entrada. `risk.level`
  aceita `low`, `medium`, `high` e `critical`. `confidence` vai de 0 a 1.
- No perfil editorial, `patch_or_operations` tem três formas do schema.
  `{"kind":"no_op","justification":"<10 a 500 caracteres>"}`,
  `{"kind":"operations","operations":[{"op":"replace","target":"<arquivo editável>","value":"<texto completo>"}]}`
  e `{"kind":"unified_diff","patch":"<diff>"}`. As operações são
  `add`, `replace`, `remove`, `annotate`. A triagem canônica exige alvo
  relativo permitido, texto para operações que o usam e adaptador auditado
  para aplicar diff. `dependencies` referencia IDs de propostas do ciclo.
  [Triagem e aplicação](../.prime/agent/skills/article-loop/src/article_loop/synthesis.py)
- O runtime acrescenta `schema_version`, `proposal_id`, `role_id`, `cycle_id`,
  `base_hash` e `prompt_version`. No perfil científico, omita `dependencies`
  e `requested_validations`. Omita também `affected_claims` quando a projeção
  do revisor delegar esse campo ao protocolo. Onde o campo é solicitado, use
  os IDs da execução. No perfil científico todos os workers usam `no_op` para
  arquivos. [Projeção e envelope](../.prime/agent/skills/article-loop/src/article_loop/inference.py)

### Variante AMKL com provas

Em W31–W33, acrescente `lean_proofs` ao objeto da proposta quando o schema
projetado solicitar esse campo. Use `[]` se não houver termo a submeter. Com
uma prova, o campo tem esta forma. A proposta precisa listar o mesmo `claim`
em `affected_claims` e o mesmo `locator` em `evidence_locators`.

```json
{
  "lean_proofs": [{
    "claim": "<id de claim>",
    "locator": "<locator de evidência>",
    "name": "AMKL.Exemplo",
    "statement": "<enunciado Lean>",
    "proof": "<termo Lean>",
    "dependencies": []
  }]
}
```

São até oito itens. `dependencies` dentro de uma prova contém hashes dos lemas
referenciados. A admissão ainda confere a origem, o escopo, o ambiente e o kernel.
A implementação conserva a leitura de provas legadas em strings
`amkl:extract-json:<objeto JSON da prova>` dentro de `evidence_locators`.
[Admissão de provas](../.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py)

### Variante AMKL com revisão de escopo

Em W21 e W22, quando existe uma vista congelada com extratos, acrescente este
campo ao objeto da proposta. Inclua exatamente uma entrada para cada ID
recebido. `verdict` aceita `approve`, `reject` ou `abstain`. O motivo tem de
ser não vazio, com até 1024 caracteres.

```json
{
  "scope_reviews": {
    "<id-do-extrato>": {"verdict": "abstain", "reason": "O excerto disponível não permite conferir a hipótese."}
  }
}
```

A revisão trata da correspondência entre enunciado, hipóteses e escopo.
A implementação conserva strings históricas da forma
`amkl:scope-json:{"extract":"<sha256-do-extrato>","approved":true}` em
`evidence_locators` para receipts anteriores. [Contrato de revisão](../.prime/agent/skills/article-loop/src/article_loop/scientific_brief.py) · [Leitura de receipts](../.prime/agent/skills/article-loop/src/article_loop/amkl/evidence.py)

### Pacote departamental

Use a [fixture completa](../control/fixtures/m4/department_packet.json) para
ver todos os campos. O pacote contém a identidade da tarefa e
`proposal_ids`, `specialist_task_ids`, `dependency_reviews`, `status`,
`no_change_justification`, `evidence_locators` e `created_at`. Os estados
são `complete`, `blocked`, `no_change`. `complete` exige ao menos uma
proposta e `no_change` exige as três listas de encaminhamento vazias,
justificativa de 10 a 500 caracteres e pelo menos um locator. Nos demais
estados, `no_change_justification` é nulo. Revisões de dependência são do S20
e levam `proposal_id`, `reviewer_role_id`, `status`, `cycle_id`,
`base_hash` e `evidence_locators`. [Schema](../config/schemas/department-packet.schema.json)

### Parecer cego routed

As duas posições dos vetores são sempre A e B, mesmo quando a apresentação
chega em ordem B e A. Preencha todas as oito dimensões com valores de 0 a 5
para cada candidato. Cite um locator neutro de até 160 caracteres. `outcome`
aceita `winner`, `tie` ou `inconclusive`. `winner_neutral_id` é A ou B se
houver vencedor, e nulo nos demais casos.

```json
{
  "dimension_scores": [
    {"correctness_math": 3, "proof_completeness": 3, "logical_coherence": 3, "scientific_contribution": 3, "semantic_precision": 3, "clarity": 3, "format_integrity": 3, "reproducibility": 3},
    {"correctness_math": 3, "proof_completeness": 3, "logical_coherence": 3, "scientific_contribution": 3, "semantic_precision": 3, "clarity": 3, "format_integrity": 3, "reproducibility": 3}
  ],
  "correctness_math_pass": [false, false],
  "outcome": "inconclusive",
  "winner_neutral_id": null,
  "evidence_locators": ["<locator neutro fornecido>"]
}
```

### Meta-parecer routed

```json
{
  "verdict": "withhold",
  "explanation": "A evidência apresentada é insuficiente para confirmar os pareceres.",
  "evidence_locator": "divergences"
}
```

Os valores aceitos são `confirm`, `withhold`, `veto`. `explanation` tem
até 256 caracteres e o locator é `gate_summary`, `consistent_verdicts` ou
`divergences`. O adaptador também reconhece o formato projetado de versões
anteriores do prompt, com `confirmed`, `vetoed`, `veto_reason`,
`explanation` e `evidence_locators`. [Contratos M8 routed](../.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py)

## Comandos, prompts e configuração do projeto

### JSON de comandos e entradas da Central

O bridge `scripts/article_loop_command.py` aceita `--input ARQUIVO` ou
`--input -` para stdin. O arquivo é um objeto JSON UTF-8 de até 1 MiB.
Argumentos de CLI podem suprir os mesmos valores. Chaves desconhecidas e
valores conflitantes são recusados. `root` indica a raiz e pode ser omitido
para usar o checkout do comando. Os exemplos abaixo mostram a forma dos
parâmetros aceitos. [Parser](../scripts/article_loop_command.py)

| Comando | Objeto JSON |
| --- | --- |
| `bootstrap` | `{"root":".","pdf":"input/inbox/artigo.pdf"}`. `pdf` é obrigatório. |
| `preflight`, `check` | `{"root":"."}`. |
| `checkpoint`, `pause`, `resume`, `stop` | `{"root":".","run_id":"<run-id>"}`. |
| `status`, `finalize` | `{"root":".","run_id":"<run-id>","cycle_id":0}`. |
| `run` | `{"root":".","run_id":"<run-id>","cycle_id":0,"dry_run":true}`. `dry_run` é booleano e o padrão é `true`. |

Os cinco bridges especializados também recebem JSON via `--input`. Os
campos comuns são `root`, `run_id` (obrigatório) e `cycle_id` (inteiro ≥ 0
quando fornecido). Os demais campos lidos são os seguintes.

| Consumidor | Campos adicionais |
| --- | --- |
| [01_external_evaluator.py](../scripts/01_external_evaluator.py) | `candidate_id`, `gate_report_locator`, `order_seed`. |
| [02_stagnation_detector.py](../scripts/02_stagnation_detector.py) | `candidate_id`, `window_size`, `mde`. |
| [03_refocus_generator.py](../scripts/03_refocus_generator.py) | `diagnosis_locator`. |
| [04_compensation_policy.py](../scripts/04_compensation_policy.py) e [05_transactional_finalizer.py](../scripts/05_transactional_finalizer.py) | Somente os campos comuns. |

A Central M14 recebe estes dois corpos JSON pela API local. Os POSTs exigem
`Origin` correspondente ao host e cabeçalho `Idempotency-Key`.
[Rotas e validadores](../.prime/agent/skills/article-loop/src/article_loop/control_center.py)

| POST | Corpo |
| --- | --- |
| `/api/v1/preflight`, `/api/v1/runs/<run>/<ação>` e `/api/v1/config/drafts/<id>/{validate,apply}` | `{"confirmed":true,"expected_hash":"<hash vigente>"}`. Use o hash da configuração, versão da run ou candidato do rascunho, conforme a rota. As ações de run são `checkpoint`, `pause`, `resume`, `stop`, `finalize`. |
| `/api/v1/config/drafts` | `{"confirmed":true,"config_path":"<arquivo permitido>","base_hash":"<hash atual>","value":{}}`. Preencha `value` com o objeto completo e tipado devolvido para aquele arquivo. O objeto vazio só indica o tipo no esqueleto. |

### Prompts e YAMLs versionados

| Caminho | Template ou formato |
| --- | --- |
| [article-bootstrap.md](../.prime/agent/prompts/article-bootstrap.md) | Markdown de comando Prime com front matter `description` e `argument-hint`. Recebe exatamente `<pdf-path>`. |
| [article-preflight.md](../.prime/agent/prompts/article-preflight.md) | Mesmo formato Markdown. Sem argumentos posicionais. |
| [article-status.md](../.prime/agent/prompts/article-status.md), [article-checkpoint.md](../.prime/agent/prompts/article-checkpoint.md), [article-pause.md](../.prime/agent/prompts/article-pause.md), [article-resume.md](../.prime/agent/prompts/article-resume.md) e [article-stop.md](../.prime/agent/prompts/article-stop.md) | Mesmo formato Markdown. A interface anunciada pelos templates é `[--run-id ID]`. |
| [article-run.md](../.prime/agent/prompts/article-run.md) | Mesmo formato Markdown. Argumentos `[--cycle-id N] [--run-id ID] [--live]`. |
| [article-finalize.md](../.prime/agent/prompts/article-finalize.md) | Mesmo formato Markdown. Argumentos `[--run-id ID] [--cycle-id N]`. |
| `prompts/immutable/global.md` e `prompts/immutable/<papel>.md` | Núcleos Markdown UTF-8. Um arquivo global e um por cada um dos 21 papéis. O compilador anexa contexto, eventual overlay e schema. Os bytes precisam corresponder a `prompts/registry.json`. [Diretório dos núcleos](../prompts/immutable) · [Registry JSON](../prompts/registry.json) |
| `prompts/overlays/<papel>/<versão>.yaml` | YAML fechado com `parent_version`, `diagnostic`, `author`, `evidence`, `scope`, `hash`, `rollback`, `instructions`. O hash usa o JSON canônico do objeto sem `hash` e tem de corresponder ao registry. O escopo deve caber na tarefa e referências de versão têm de existir. [Exemplo W11](../prompts/overlays/W11/v1.yaml) · [Validação](../.prime/agent/skills/article-loop/src/article_loop/prompts.py) |
| [config/system.yaml](../config/system.yaml) | Template YAML de projeto, entrada, modos, estados, ações, pipeline e autoridade. |
| [config/gates.yaml](../config/gates.yaml) | Template YAML de política de gates, `source_ready`, limites e verificadores previstos para M7. |
| [config/decision-policy.yaml](../config/decision-policy.yaml) | Template YAML de precedência, ações por classificação, limites e papéis de finalização. |
| [config/budgets.yaml](../config/budgets.yaml) | Template YAML de execução, privacidade, autorização, orçamento, observabilidade e routing. [Exemplo de parametrização humana M12.5.1](examples/m1251-human-configuration.yaml) |
| `config/roles/<papel>.yaml` | Mesmo template YAML para os 21 papéis. Campos de identidade, parent/children, profundidade, modos e autoridade. [Exemplo W11](../config/roles/W11.yaml) · [Catálogo completo](../config/roles) |
| [config/rubrics/evaluation.yaml](../config/rubrics/evaluation.yaml) | Template YAML de escala, oito dimensões e condições de aprovação. |

O [check do projeto](../bin/check.sh) usa o [bridge canônico](../scripts/article_loop_command.py)
para validar as superfícies e relações cruzadas. O editor M14 aplica uma
lista de campos permitidos para configurações de futuras execuções.
[Central de Controle](control-center.md#configuração)

### Corpus e manutenção

| Arquivo | Template |
| --- | --- |
| [experiments/amkl-corpus-v1/public/problems.json](../experiments/amkl-corpus-v1/public/problems.json) | Catálogo JSON de problemas fornecido ao experimento. [Schema de problemas](../experiments/amkl-corpus-v1/schemas/problems.schema.json) |
| `experiments/amkl-corpus-v1/reserved/reference-solutions.json` | Soluções de referência para validação do corpus, com acesso separado da vista do produtor. [Schema de soluções](../experiments/amkl-corpus-v1/schemas/reference-solutions.schema.json) |
| [experiments/amkl-protocol-v1/protocol.json](../experiments/amkl-protocol-v1/protocol.json) e [experiments/amkl-protocol-v2/protocol.json](../experiments/amkl-protocol-v2/protocol.json) | Dois documentos de protocolo experimental versionados, com condições, ordem, parâmetros e, conforme a versão, reduções. O planejador usa o protocolo e o corpus como entradas e vincula os hashes. [Leitor e planejador](../scripts/amkl_experiment.py) |
| `scripts/ai_history.py --entry-file` ou `--stdin-json` | Objeto JSON de handoff. `summary` é o texto obrigatório. Listas `changes`, `decisions`, `validations`, `risks`, `next_steps` documentam a sessão. O script gera o journal e o histórico. [Parser de manutenção](../scripts/ai_history.py) |
| [bug_report.md](../.github/ISSUE_TEMPLATE/bug_report.md), [feature_request.md](../.github/ISSUE_TEMPLATE/feature_request.md) e [pull_request_template.md](../.github/pull_request_template.md) | Templates de colaboração do GitHub. Cada arquivo contém o texto e os campos que a pessoa preenche. |

## Evidência e estado que o LOOP consome

As linhas abaixo dão a forma exata de cada documento e seu produtor. Os
schemas são os templates completos. Artefatos duráveis precisam chegar pela
etapa responsável, com conteúdo, hashes e relações da tentativa válidos.
`prepare` gera `runtime/local-full-cycle/<tentativa>/run-plan.json`,
e `preflight` e `run` o reabrem e verificam seus vínculos. O documento
[proposto para P02](examples/amkl-p02-pilot-plan.json) descreve o piloto.
O plano executável é o resultado de `prepare`.
[Runner](../scripts/local_loopback_full_cycle.py)

| Documento ou destino | Produtor e contrato |
| --- | --- |
| Issues em `state/blackboard/<run>/issues.jsonl` | Blackboard. O gate matemático valida cada issue pelo schema. [MathIssue](../config/schemas/math-issue.schema.json) |
| `state/math-evidence/<candidate>/<hash>.json` | Publicador de evidência independente. Dois contratos de evidência, [MathEvidence legado](../config/schemas/math-evidence.schema.json) e [MathEvidence atestado](../config/schemas/math-evidence-attested.schema.json). No atestado, o schema lista as variantes de prova Lean, revisão humana e verificação por programa. |
| `state/math-verifications/<candidate>/<hash>.json` | Verificação independente vinculada à evidência, ao pedido e ao candidato. [MathVerification](../config/schemas/math-verification.schema.json) |
| `state/formal/<run>/receipts/<receipt_id>.json` | Verificador formal. [FormalReceipt](../config/schemas/formal-receipt.schema.json) |
| `versions/challengers/<candidate>/manifest.json` | Merge canônico. [CandidateManifest](../config/schemas/candidate-manifest.schema.json) |
| `state/gates/<candidate>/<hash>.json` | M7. [GateReport](../config/schemas/gate-report.schema.json) |
| `state/evaluations/<run>/c<NNNN>/{evaluation,manifest}.json` | Avaliador M8 compõe os pareceres já aceitos. [EvaluationReport](../config/schemas/evaluation-report.schema.json) · [EvaluationManifest](../config/schemas/evaluation-manifest.schema.json) |
| `state/diagnosis/<run>/c<NNNN>/{diagnosis,manifest}.json` e `state/refocus/<run>/c<NNNN>/refocus-plan.json` | M9. [Diagnosis](../config/schemas/diagnosis.schema.json) · [DiagnosisManifest](../config/schemas/diagnosis-manifest.schema.json) · [RefocusPlan](../config/schemas/refocus-plan.schema.json) |
| `state/decisions/<run>/c<NNNN>/{decision,finalization-receipt}.json` | M10. [Decision](../config/schemas/decision.schema.json) · [FinalizationReceipt](../config/schemas/finalization-receipt.schema.json) |
| `state/final-gates/<run>/c<NNNN>/*.json` | Um JSON imutável por papel, W22 para `correctness_math`, W51 para `manifest_integrity` e W53 para `pdf_valid`. Cada um referencia o mesmo manifesto, PDF e relatório final por `{"locator":"<path>","sha256":"<hash>"}`. Os gates correspondentes precisam já ter passado. [FinalGateReport](../config/schemas/final-gate-report.schema.json) |
| `reports/<run>/c<NNNN>/<arquivo>.json` | Relatório final em JSON canônico, com os IDs e hashes do mesmo candidato avaliado. Verificado com o PDF renderizado e os três relatórios de papel. [FinalReport](../config/schemas/final-report.schema.json) · [Validador do pacote final](../.prime/agent/skills/article-loop/src/article_loop/policy.py) |
| `state/events/<run>.jsonl` e `state/snapshots/<run>.json` | Escritores canônicos de estado. [Event](../config/schemas/event.schema.json) · [Snapshot](../config/schemas/snapshot.schema.json) |
| Identidade de manifesto de run | [RunManifest](../config/schemas/run-manifest.schema.json). |
| `state/budgets/<run>.jsonl`, `logs/<run>.jsonl` e `state/inference/<run>/receipts/<call_id>.json` | Runtime e ledger. [BudgetEvent](../config/schemas/budget-event.schema.json) · [ObservabilityEvent](../config/schemas/observability-event.schema.json) · [InferenceReceipt](../config/schemas/inference-receipt.schema.json) |
| `state/control-center/drafts/<id>.json` e `state/control-center/audit.jsonl` | Central. [ControlCenterDraft](../config/schemas/control-center-draft.schema.json) · [ControlCenterAudit](../config/schemas/control-center-audit.schema.json) |

`FINALIZE` tem uma dependência adicional. M10 reabre o pacote com os três
relatórios, o manifesto e o PDF em `artifacts/rendered/<run>/c<NNNN>/*.pdf`.
O código de produção consultado valida esse pacote. O exemplo que monta os
relatórios está na suíte M10. Um JSON solto ou a solicitação de finalização
pela CLI não produz o pacote. [Validador](../.prime/agent/skills/article-loop/src/article_loop/policy.py) · [Exemplo de montagem em teste](../control/test_m10_policy_finalization.py)

O [exemplo auditado do MVP](../arquivo-historico/evidencias-versionadas/local-qwen-mvp/README.md) mostra
artefatos já publicados de avaliação, decisão e finalização. O [runbook](runbook.md)
tem os pontos de entrada para verificação e recuperação.
