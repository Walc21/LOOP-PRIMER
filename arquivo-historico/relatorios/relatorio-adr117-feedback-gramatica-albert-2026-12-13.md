# Relatório — Implementação da Opção 2 (ADR-117): Feedback Técnico Sanitizado do ALBERT e Cola de Gramática Leanify

- Data `2026-12-13`
- Branch `arrumar-workers` sobre o commit `6eb3647`
- [ADR-117](../../docs/decisions.md#adr-117--diagnóstico-técnico-sanitizado-do-albert-e-cola-de-gramática-leanify-para-w31)

---

## 1. Problema observado na execução anterior

Na execução real de dez ciclos com tradução prévia do ADR-116 (`attempt-74ec66ca-cf6c-4026-b179-07ecc6181a66`), todas as 10 candidatas foram rejeitadas por `incomplete_reading` (`0/5` provas completas), mesmo sem rejeições de schema nas 32 chamadas.

A análise dos artefatos (`albert-traducao-inicial/reading.json` e candidatos `state/albert/c-*/reading.json`) identificou três lacunas diretas na comunicação entre o ALBERT e o worker W31:

1. **Ciclo 1 às cegas:** `controller.albert_reading_feedback` só era preenchido após uma rejeição de gate; o primeiro ciclo partia sem nenhum diagnóstico da tradução inicial.
2. **Feedback genérico demais:** `albert.reading_feedback` resumia até 12 linhas apenas com rótulos genéricos (`L68 (substantivo não reconhecido)`), sem indicar:
   - o ambiente bloqueante (`definition`, `theorem`, `example`, `proof`, `text` — incluindo os 16 itens de `example` e 3 falhas de `text` que também reprovam `_ready_reading`),
   - os intervalos de linhas das provas incompletas (`L123-L127`, `L133-L141`, etc.),
   - o token técnico rejeitado pelo Leanify (notação `\boxed`, substantivo `the domain of a function` / `limits`, símbolo `\delta`, ou contradição sem hipótese).
3. **Briefing contraditório e cola mínima:** `execution.py` continha apenas ~5 linhas genéricas de gramática Leanify e orientava reparar apenas um bloco isolado (*"Repair only a local result or proof"* / *"Start with a short, self-contained unread result"*), em conflito com o gate integral do ALBERT.

---

## 2. O que foi implementado (Opção 2 apenas)

### 2.1. Diagnóstico estruturado e sanitizado (`albert.py`)
- Criada a função pura `_format_reading_feedback` (usada por `reading_feedback` e por `baseline_reading_feedback`) que projeta do `reading.json`:
  - cobertura completa de `results`, `proofs` e `text` (explicitando `Falhas no texto corrido` quando `text.failed > 0`);
  - contagem de pendências por ambiente (`Pendências por ambiente: definition=..., example=..., proof=..., text=..., theorem=...`);
  - intervalos de linhas de até 10 provas incompletas (`Provas incompletas nas linhas: L123-L127, ...`);
  - até 20 achados deduplicados por `(linha, categoria)` com ambiente e **detalhe técnico filtrado por allowlist estrita**:
    - `unknown noun:` → apenas identificador alfanumérico curto (`[A-Za-z][A-Za-z0-9 _-]{0,35}`);
    - `unknown notation` → apenas comando LaTeX simples (`\\[A-Za-z@]{1,24}`, ex.: `\boxed`);
    - `<sym> is not defined` → apenas símbolo matemático simples (`\\[A-Za-z]{1,20}` ou `[A-Za-z][A-Za-z0-9_']{0,15}`);
    - `a contradiction without a hypothesis` → dica estática `use "Suppose, for contradiction, that ..."`;
    - sentenças não lidas (`proof sentence not read`, `example sentence not read`, `no form reads`) **nunca** copiam prosa bruta da candidata (proteção contra prompt injection preservada).
- Adicionada `baseline_reading_feedback(root, champion_id="v0000", timeout=30.0)`: executa apenas `convert(..., certify=False)` (isto é, `leanify check`, sem compilação Lean) sobre o `latex-source/paper.tex` do champion inicial.
- Ajustado `convert(...)` para verificar a instalação com `certify = certify or bool(policy.get("libraries"))`, permitindo rodar `certify=False` contra uma política congelada com bibliotecas Lean sem afrouxar a checagem de integridade.
- Publicadas `LEANIFY_GRAMMAR_GUIDE` e `LEANIFY_GRAMMAR_GUIDE_SHA256`, baseadas em `leanify/docs/writing.md` (binders, definições locais com `\coloneqq`, hipóteses/casos, contradição, passos explícitos e restrições de notação/ambientes).

### 2.2. Briefing do W31 (`execution.py`)
- Injetada `albert.LEANIFY_GRAMMAR_GUIDE` no briefing do perfil ALBERT em `DualExecutionController`.
- Removida a instrução contraditória de reparar apenas um bloco isolado, alinhando o briefing ao gate integral do candidato (uso de operações `replace_text` disjuntas cobrindo definições, teoremas, provas, exemplos e linhas `failed` de texto reportadas no diagnóstico).

### 2.3. Leitura inicial no ciclo 1 (`scripts/local_loopback_full_cycle.py`)
- Quando `using_albert` está ativo, `controller.albert_reading_feedback` é inicializado antes do loop com `albert.baseline_reading_feedback(attempt)`.

### 2.4. Governança
- `arquivo-historico/orientacao/PLANS.md` atualizado com o plano do ADR-117.
- `docs/decisions.md` atualizado com o `ADR-117`.

---

## 3. O que permaneceu inalterado

- Prompts imutáveis (`prompts/immutable/*.md`).
- Tradutor integral pré-M3 (`latex_translation.py`, ADR-116).
- Gate integral tudo-ou-nada do ALBERT (`_ready_reading` e `_certified`), revisão técnica S20 (`W21`/`W22`) e verificação no kernel Lean com axiomas padrão.
- Nenhuma chamada de modelo, rede ou API paga foi executada nesta etapa.

---

## 4. Exemplo real da saída gerada sobre a tradução inicial

Aplicando `_format_reading_feedback` ao `reading.json` real de [relatório de leitura](../local/arrumar-workers/teste-luna-tradutor-yCnZOC/albert-traducao-inicial/reading.json):

```text
Diagnóstico inicial da base atual (números de linha correspondem exatamente ao paper.tex atual).
Resultados lidos: 1 (falhas: 4, prosa: 25). Provas completas: 0 de 5.
Passos de prova lidos como prosa: 23, falhas em prova: 3. Falhas no texto corrido: 3.
Pendências por ambiente: definition=9, example=16, proof=26, text=3, theorem=4.
Provas incompletas nas linhas: L123-L127, L133-L141, L152-L157, L169-L177, L235-L237.
Primeiros diagnósticos: L68 (substantivo não reconhecido) [text; noun: the domain of a function],
L70 (forma não reconhecida) [definition], L76 (notação não reconhecida) [definition; notation: \boxed],
..., L152 (substantivo não reconhecido) [proof; noun: limits], ...,
L152 (símbolo não definido) [proof; symbol: \delta],
L152 (contradição sem hipótese) [proof; use "Suppose, for contradiction, that ..."], ...
```

---

## 5. Validação executada

1. **Suíte offline (`control/test_albert.py`, `control/test_local_loopback_full_cycle.py`, `control/test_m1251_dual_execution.py`, `control/test_m4_prompts.py`):**
   - `77` testes executados (`74` aprovados, `3` pulados por exigir `LOOP_PRIMER_TEST_ALBERT_ROOT`).
   - Novos testes cobrem projeção por ambiente, intervalos de provas incompletas, tokens permitidos, rejeição de payloads de prompt injection no feedback, `baseline_reading_feedback` (`certify=False` e validação de `champion_id`) e hash da cola `LEANIFY_GRAMMAR_GUIDE`.
2. **Integração local com ALBERT/Lean real (`LOOP_PRIMER_TEST_ALBERT_ROOT=/home/victor/Projetos/ALBERT python3 -m unittest control/test_albert.py`):**
   - `18` testes executados em `165.35s` — **todos aprovados** (`OK`), incluindo os 3 fluxos completos de ciclo com Leanify e kernel Lean reais (com LLM simulado).

---

## 6. Risco residual conhecido (escopo da Opção 2 pura)

Como solicitado, o gate integral do ALBERT **não** foi alterado para progresso cumulativo (Opção 1). Assim:
- O W31 agora enxerga desde o ciclo 1 todos os ambientes bloqueantes, tokens técnicos rejeitados, linhas das provas incompletas e a gramática exata do Leanify.
- Contudo, em manuscritos extensos com muitos blocos não lidos (como o artigo de limites com 5 provas, 4 definições e 6 `example`s), o W31 ainda precisa corrigir todos os blocos bloqueantes em uma única proposta para não ser rejeitado pelo gate integral, e depois passar pelo `leanify_step` no kernel Lean.

## Revisão posterior no ADR-118

O filtro por formato aceitava frases arbitrárias curtas em `unknown noun`.
A revisão passou a permitir apenas os termos técnicos cadastrados, mantendo
a categoria e a linha para qualquer outro substantivo. A leitura inicial
passou a chamar somente `leanify check`. Antes, `certify=False` ainda chamava
`leanify init` para gerar arquivos Lean. Limites de tempo e memória nessa
etapa diagnóstica produzem um aviso no briefing, e as falhas de integridade
continuam bloqueando a tentativa. A revisão retirou as cotas individuais de
saída no perfil Luna direto.
