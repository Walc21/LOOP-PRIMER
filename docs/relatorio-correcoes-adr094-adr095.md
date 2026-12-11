# Relatório de correções — ADR-094 e ADR-095

**Data:** 11 de dezembro de 2026  
**Escopo:** Correção dos gargalos internos do ciclo de melhoria identificados na auditoria das 25 tentativas de divisibilidade e congruências (S30 formal, `ARCHIVE_PARETO` e `REQUEST_EXTRA_JUDGMENT`), preservando imutabilidade, compatibilidade histórica e execução estritamente offline.

---

## 1. Resumo executivo

A auditoria das 25 tentativas localizadas apontou três gargalos recorrentes no próprio código do ciclo (responsáveis por 20 das 23 tentativas sem promoção):

| Gargalo auditado | Ocorrências | Causa raiz no código | Correção aplicada |
|---|---:|---|---|
| Bloqueio em S30 (`AMKLTargetSubmissionMissing`) | 16/25 | `verification.py` descartava diagnósticos `--json` do Lean; `formal_execution.py` gravava recibos rejeitados sem causa; `_refine_producer` reenviava revisões cegas sem histórico estruturado; `verifier_rules` não explicitava armadilhas da allowlist fechada (`rw ... at ...`, `calc`, `simpa`, `induction`, loop em `simp only`). | **ADR-094** |
| Arquivamento `ARCHIVE_PARETO` com vitória unânime no júri | 2/25 (`09edb44d`, `dbdd87b9`) | `_dominates` em `policy.py` aplicava tolerância zero nas 8 dimensões; com `format_integrity = 5.00` na entrada, 1–2 notas `4` em 6 vereditos (`-0.17` / `-0.33`) bloqueavam a promoção apesar de ganhos técnicos acumulados de `+3.84` a `+4.51`. | **ADR-095** |
| Parada por `REQUEST_EXTRA_JUDGMENT` sem julgamento extra | 2/25 (`42d97939`, `fa502d06`) | Oscilação de um jurado sobre `correctness_math_pass` do manuscrito original A invalidava o jurado, a meta-revisão retinha confirmação e o runner encerrava com `status: "stopped"` sem executar a rodada adicional prevista em `decision-policy.yaml`. | **ADR-095** |

Os outros 3 incidentes da auditoria são fatores externos ou de processo (2 HTTP 400 por cota atingida na rota ChatGPT do OmniRoute com reserva `UNCERTAIN`, e 1 processo interrompido em voo com chamada W33 em estado `ADMITTED`) e permanecem sob a política fail-closed vigente.

---

## 2. ADR-094 — Diagnósticos Lean estruturados e orientação de revisão em S30

### Alterações realizadas

- **Planejamento e decisão:** [PLANS.md](../PLANS.md) e [docs/decisions.md](decisions.md) atualizados com o ADR-094.
- **Extração sanitizada de diagnósticos (`amkl/verification.py` e `amkl/library.py`):**
  - `Verify.lean` e `VerifyPR81.lean` foram mantidos **intactos byte a byte**, preservando o fingerprint do ambiente Lean e a validação do corpus histórico.
  - `LeanVerifier._results` passa a classificar até 8 diagnósticos estruturados (`{"category", "detail"}`) em `ProofRejected.diagnostics`, cobrindo: sintaxe fora da allowlist (`Lean.Parser.Tactic.location`, `Lean.calcTactic`, `Lean.Parser.Tactic.simpa`, `Lean.Parser.Tactic.induction`, etc.), erro de parse, limites de recurso e loop de `simp` (`looping_simp_theorem`, `max_recursion_depth`, `max_heartbeats`), identificador desconhecido (incluindo notação com backticks do Lean 4.28), falha de `rewrite`, `unsolved_goals`, `type_mismatch`, tática falha, termo incompleto/`sorry`, aviso tratado como erro (`warning_as_error`), axioma não autorizado e divergência de dependências (`dependency_mismatch` em `amkl/library.py`).
  - Quando existe diagnóstico primário concreto, o erro secundário em cascata de `requireClosed` (`incomplete_term`) é suprimido para não poluir a causa real.
  - Nenhum texto livre ou termo bruto submetido pelo modelo é reecoado, preservando a separação de dados não confiáveis (ADR-092).
- **Persistência durável em recibos formais (`config/schemas/formal-receipt.schema.json`, `amkl/formal_receipts.py`, `amkl/formal_execution.py`):**
  - Adicionado campo opcional `diagnostics` no schema de recibo formal, aceito exclusivamente quando `outcome == "rejected"`.
  - Recibos históricos sem `diagnostics` permanecem integralmente válidos.
  - `FormalExecution._perform` persiste os diagnósticos no hash canônico do recibo rejeitado e `_terminal` os repropaga inclusive em recuperação determinística (`_recover`).
- **Revisão S30 informada e regras explícitas (`amkl/operational.py`, `amkl/verification.py`):**
  - `verifier_rules()` explicita de forma agnóstica a problemas: `rw` apenas no alvo (com suporte a `←`, rejeitando `rw ... at ...`), rejeição de `calc`/`simpa`/`induction`/`cases`/`rcases`/`obtain`/`match`, limites de `maxHeartbeats` (100000) e `maxRecDepth` (256), loops em `simp only` e tratamento de avisos.
  - `_formal_feedback` traduz os diagnósticos estruturados em orientação objetiva e diferencia também prova certificada para enunciado distinto do alvo atribuído, dependências faltantes/inválidas e ausência de `lean_proofs`.
  - `_refine_producer` acumula apenas o resumo estruturado das rodadas anteriores em `# Prior formal rejection diagnostics`, sem repetir o termo bruto anterior, eliminando a amnésia entre revisões 1 e 2.
  - `producer_context` de W31–W33 reforça explicitamente as restrições da allowlist fechada.

---

## 3. ADR-095 — Tolerância de apresentação na promoção e julgamento adicional auditável

### 3.1 `ARCHIVE_PARETO` — tolerância controlada apenas em apresentação

- **[config/decision-policy.yaml](../config/decision-policy.yaml):** adicionado o campo opcional `promotion_presentation_tolerance: 0.35`.
- **[policy.py](../.prime/agent/skills/article-loop/src/article_loop/policy.py):**
  - `load_policy()` aceita `promotion_presentation_tolerance` como campo opcional (`0.0 <= tol <= 0.35`, não booleano), assumindo `0.0` quando ausente para preservar integralmente a revalidação de tentativas históricas com `decision-policy.yaml` congelado.
  - `_dominates(record, presentation_tolerance=...)` mantém **tolerância zero (`delta >= 0.0`)** nas seis dimensões técnicas/científicas (`correctness_math`, `logical_coherence`, `proof_completeness`, `reproducibility`, `scientific_contribution`, `semantic_precision`), exige ganho estrito (`delta > 0.0`) em ao menos uma delas e ganho líquido total positivo nas oito dimensões (`sum(deltas) > 0.0`).
  - Apenas `clarity` e `format_integrity` toleram queda de até `promotion_presentation_tolerance`, sujeita ao piso mínimo `>= 4.0/5.0` no challenger.
  - `pareto_relation()` sobre `versions/pareto/` permanece dominância Pareto pura nas 8 dimensões.

| Cenário | Política histórica (`0.0`) | Política ADR-095 (`0.35`) |
|---|---|---|
| Perfil `dbdd87b9` (`format_integrity` `5.00 → 4.83`, 5 ganhos técnicos `+0.67..+1.67`) | `ARCHIVE_PARETO` | `PROMOTE` |
| Perfil `09edb44d` (`clarity` `-0.17`, `format_integrity` `-0.33`, 5 ganhos técnicos `+0.50..+2.00`) | `ARCHIVE_PARETO` | `PROMOTE` |
| Tradeoff real (`clarity` `4.00 → 3.00`, `-1.00`) | `ARCHIVE_PARETO` | `ARCHIVE_PARETO` |
| Qualquer regressão técnica (ex.: `logical_coherence` `-0.17`) | `ARCHIVE_PARETO` | `ARCHIVE_PARETO` |
| Queda em apresentação abaixo do piso (`4.00 → 3.83`) | `ARCHIVE_PARETO` | `ARCHIVE_PARETO` |

### 3.2 `REQUEST_EXTRA_JUDGMENT` — clareza nos prompts e execução auditável

- **[routed_evaluation.py](../.prime/agent/skills/article-loop/src/article_loop/routed_evaluation.py):**
  - `PROMPT_CONTRACT` explicita que `correctness_math_pass` avalia correção matemática absoluta de cada manuscrito individualmente (manuscrito informal sem erro permanece `true`), evitando oscilações por contraste de ordem.
  - O complemento `formal_evidence` clarifica que um apêndice formal bem estruturado não deve penalizar `format_integrity` apenas por ser mais longo que a entrada minimalista.
  - `META_PROMPT_CONTRACT` explicita o quórum de M8 (`confirm` com gates aprovados, `>= 2` jurados consistentes concordando e sem motivo de veto).
  - `_RoutedReview` suporta `extra_judgment` e `extra_judgment_first_only` para ancorar a contabilização da rodada extra no `BudgetLedger`.
- **[evaluation.py](../.prime/agent/skills/article-loop/src/article_loop/evaluation.py):**
  - `evaluate_candidate` recebe `extra_judgment_limit` (padrão `0`), `extra_juror_adapters`, `extra_meta_adapter` e `can_extra_judge`.
  - Quando uma rodada resulta em `overall_outcome == "inconclusive"` e há autorização/folga de orçamento, a rodada inconclusiva é publicada de modo atômico, canônico e somente leitura em `state/evaluations/<run_id>/c{cycle:04d}-inconclusive-r{k}/`, e uma nova rodada cega completa roda com `order_seed + k + 1` (novo `comparison_id` e novos `verdict_id`s), com suporte a recuperação idempotente após queda.
- **[policy.py](../.prime/agent/skills/article-loop/src/article_loop/policy.py):** `_prior_extra_judgments` contabiliza também diretórios `c{cycle:04d}-inconclusive-r*` já consumidos, de modo que uma segunda rodada inconclusiva encerra em `PAUSE` (`INCONCLUSIVE_LIMIT_REACHED`).
- **[delivery.py](../.prime/agent/skills/article-loop/src/article_loop/delivery.py):** `_verify_routed` revalida criptograficamente cada pasta `-inconclusive-r{k}` (exigindo `overall_outcome == "inconclusive"`, identidade de candidato/gate/seed, limite dentro de `extra_judgment_limit` e vínculo 1:1 de todos os recibos de avaliação), impedindo qualquer descarte silencioso ou re-rolagem de júri decisivo.
- **[scripts/local_loopback_full_cycle.py](../scripts/local_loopback_full_cycle.py):** `_configured_limits` habilita `max_extra_judgments: 1`; `_complete_cycle` e `run` aplicam guarda fail-closed de orçamento (reservas liquidadas, `>= 7` chamadas livres e `>= 1` slot extra) antes da rodada adicional e auditam checkpoints remanescentes via `verify_extra_judgment_checkpoint`.

---

## 4. Validação executada (estritamente offline, sem modelos ou rede)

| Suíte | Resultado | Cobertura principal |
|---|---:|---|
| Unitários AMKL e contratos (`test_amkl_verifier_rules`, `test_amkl_formal_budget`, `test_amkl`, `test_contracts`, `test_amkl_contracts_postpilot`, `test_amkl_corpus`) | 92 OK (1 skip sem Lean) | Regras de gramática, recibos legados e com diagnósticos, sanitização, contratos e corpus histórico |
| Regressão AMKL (`test_amkl_experiment`, `gateway*`, `inference_configured`, `luna*`, `raw_response`, `study`) | 136 OK (4 skips padrão) | Transporte, gateway, perfis Luna e estudo AMKL |
| Integração com **Lean 4.28 real** (`test_amkl_verifier_rules`, `test_amkl_formal_budget`, `test_amkl`, `test_contracts`, `test_amkl_corpus`, `amkl_lean_integration.test_structured_diagnostics_identify_real_lean_rejection_causes`, `amkl_operational_integration.test_formal_revisions_surface_structured_diagnostics_and_history_without_raw_terms`) | **82 OK, 0 skips** | Reprodução real de `rw ... at ...`, `calc`, `simpa`, `induction`, loop de `simp only`, `rw` com subgoal aberto, identificador desconhecido e `type_mismatch`; ciclo S30 de 3 rodadas sem eco de termo bruto; corpus histórico |
| Regressão M8 + M9 + M10 + M13 + M13.1 + Contratos | **227 OK, 0 skips** | Compatibilidade integral do pipeline M8–M13 |
| M10 + M13.1 com testes novos do ADR-095 (`test_m10_policy_finalization`, `test_m131_routed_evaluation`) | **48 OK, 0 skips** | Perfis `dbdd87b9`/`09edb44d`, bloqueios de regressão técnica/piso, rodada extra com `PROMOTE` + `verify_delivery`, bloqueio fail-closed contra adulteração, `PAUSE` ao esgotar limite e guarda de orçamento |
| Runner local (`test_local_loopback_full_cycle`) e Contratos | Todos OK | Limites configurados e integração `_complete_cycle` |
| M14 Central de Controle (`test_m14_control_center`) | **24 OK, 0 skips** | Compatibilidade de `config/decision-policy.yaml` com validação M14 |

---

## 5. Limites preservados e próximos passos

- Nenhuma execução live, chamada de modelo, Prime Agent ou tráfego de rede foi disparado durante a implementação e validação.
- Nenhuma evidência histórica, PDF ou tentativa anterior foi modificada ou retomada.
- Quando houver nova autorização explícita de execução, uma nova tentativa isolada permitirá validar em campo o ganho de taxa de conclusão em S30 e a eliminação dos bloqueios espúrios em Pareto e júri.
