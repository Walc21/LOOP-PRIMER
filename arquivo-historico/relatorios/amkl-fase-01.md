# AMKL — fase 1/5 · Integridade matemática

## Ambiente e integridade

- Branch local `feature/amkl` de `Walc21/LOOP-PRIMER`. O trabalho partiu de
  `0fb21d471d089a25eea5e7a24d0cc71bb89154b0`, também presente na referência
  local `origin/feature/amkl`.
- A `main`, a referência local `origin/main` e a tag
  `amkl-experimental-base` apontam para
  `5e35ef966b1c004f2fcd6227632ced590d0ce6d7`. A tag é ancestral do commit inicial.
- O relatório normativo permaneceu fora do índice Git, com SHA-256
  `1f588bc9ee13443a3782afaa2539799c4fe48ca8c301881ec12bcd8cb533f062`.
  [Auditoria independente](auditoria-independente-amkl.md)
- Lean 4.28.0 real, build `7e01a1bf5c70fc6167d49c345d3bf80596e9a79b`,
  via o verificador isolado da AMKL. A execução foi local, com dublês nas
  integrações que usam interfaces de inferência.

## Correções e evidência

| Achado | Parecer | Commits de implementação |
|---|---|---|
| P1-05 · Atestação matemática | **RESOLVIDO** | `1852c8b` |
| P2-01 · Expressividade do Lean | **RESOLVIDO** | `c7bbb20` |
| P2-03 · Continuidade semântica | **RESOLVIDO** | `1852c8b`, `0ffc8ab` |

O commit `8f77a66` registrou o plano e os contratos dos ADRs 049, 050 e 053
antes das alterações de execução. [Decisões](../../docs/decisions.md)

### P1-05 · Atestação matemática

O teste original do programa passou no commit inicial com dois digests
arbitrários e sem saída de execução. Agora os métodos externos exigem a chave
pública Ed25519 do executor independente, congelada na política, e um recibo
assinado com código de saída zero e resultado matemático positivo. O gate
reconstitui a entrada canônica com o payload, a afirmação, o challenger, a
política e o recibo W22, verifica os bytes da saída estruturada, confere o
programa registrado e valida a assinatura. A releitura de um relatório
aprovado exige novamente as aprovações matemáticas.

A fixture executou um programa determinístico que consumiu a entrada e
produziu a saída depois assinada por uma chave descartável. O caminho canônico
recusou recibos incompletos, resultado falso, código de erro, assinatura
inválida, mudanças na saída, no programa, na identidade do challenger e no
recibo W22. O gate também recusou a aprovação legada de programa. O teste
integrado de Lean passou com as listas de programas e revisores de aprovação
vazias, mantendo o revisor de fidelidade da formalização.

### P2-01 · Expressividade do Lean

Antes da mudança, o harness rejeitou as cinco sondas da auditoria no
Lean 4.28.0 real. A versão corrigida verificou `omega`, `rw [← h]`,
`∃` com ligadores explícitos, `%` e `∣`. A AST restringe `←` à regra
de reescrita, valida os ligadores existenciais e confere os operadores
infixos em seus nós específicos. O kernel reintroduz apenas os teoremas
auxiliares referenciados, em ordem de dependência, antes de verificar a
declaração candidata. As sondas negativas recusaram proposições falsas,
metavariáveis, `sorry`, axiomas transitivos fora da política, táticas
proibidas e tentativa de inserir um comando no termo.

Identidade anterior
`6619d5c152538e438d36c198ba7d229176be3f94439b59625d981446e6da6a9d`.
Identidade recertificada
`a60d553db6e868dee1a37f5b6c329d88d2cd35c1e2f8d619b3ede0250216184a`.
As 17 soluções de referência dos 13 problemas foram certificadas. O
relatório reproduziu os tipos elaborados, os axiomas e as dependências
da certificação anterior. As soluções reservadas e o relatório anterior
foram preservados. [Recertificação](../../experiments/amkl-corpus-v1/validation/lean-core-v4.28.0-phase-01.json)

### P2-03 · Continuidade semântica

O teste inicial reproduziu a continuidade por efeitos declarados. Agora o
vínculo usa o arquivo, a linha e o trecho literal único de cada afirmação.
Para aprovar pelo Lean, a mesma âncora precisa estar nas duas versões e as
duas árvores de fonte precisam corresponder aos hashes pré-revisados. Os
arquivos fora da árvore de fonte também são comparados. A prova precisa
ser a declaração final do certificado do alvo auditado no mesmo ciclo.

As promoções de teste com alterações omitidas pelo editor bloquearam a
transferência quando o TeX mudou o enunciado, trocou ou acrescentou uma
hipótese, deslocou ou removeu a afirmação. A revisão humana de
correspondência pôde validar um deslocamento com a nova linha conferida.
Um tipo Lean idêntico teve a aprovação recusada quando o contexto do
challenger mudou sem revisão. A integração de dois ciclos verificou a
linhagem da afirmação promovida e a rejeição de uma entrada simplesmente
copiada para o hash do novo champion.

## Limitações e riscos residuais

- A assinatura de programa comprova a origem e integridade do recibo. A
  fidelidade do executor ao cálculo, a leitura da entrada pelo programa e
  a custódia da chave privada pertencem ao executor registrado. O caminho
  de verificação usa `/usr/bin/openssl`; a fixture é a única emissora
  exercitada nesta fase.
- A âncora fixa os bytes observados, e a revisão estabelece sua
  interpretação. TeX e linguagem natural continuam exigindo julgamento
  humano em equivalências e mudanças de escopo. Sem correspondência
  revisada, até modificações editoriais podem bloquear a continuidade. Os
  planos gerados a partir do corpus pré-vinculam a fonte original; uma
  revisão futura precisa do seu próprio vínculo para aprovação Lean. Uma
  proposição matematicamente distinta exige nova extração e formalização.
- A identidade do novo harness exige certificação no novo ambiente.
  Recibos e registros históricos foram preservados como evidência da
  política anterior.

## Validação executada

- Testes locais de M7, atestação, continuidade, corpus, planejamento
  experimental, runner local, M13 e AMKL. **108 passaram** com
  `python -m unittest` nos módulos `control.test_m7_synthesis_gates`,
  `control.test_m7_math_attestation`, `control.test_claim_revalidation`,
  `control.test_amkl_corpus`, `control.test_amkl_experiment`,
  `control.test_local_loopback_full_cycle`, `control.test_m13_system_delivery`
  e `control.test_amkl`.
- `control.amkl_lean_integration` e `control.amkl_corpus_integration`.
  **14 passaram** com Lean real. O teste de corpus reexecutou as 17 rotas
  e reproduziu integralmente o relatório versionado.
- `control.amkl_attestation_integration`, `control.amkl_continuity_integration`
  e `control.amkl_operational_integration`. **12 passaram** com Lean real.
  As integrações cobriram o alvo formal, os recibos alterados, os dois
  ciclos com promoção e auditoria M13, as três condições operacionais e
  o runner local com backend simulado.
- `scripts/amkl_corpus.py validate --lean <toolchain-4.28.0> --write` e
  `scripts/amkl_corpus.py check`. **17/17 rotas certificadas**, manifesto
  verificado e relatório vinculado ao ambiente e aos arquivos congelados.
- `py_compile` dos arquivos Python alterados, `git diff --check` e
  `git fsck --full --no-dangling` passaram.

## Git

Último commit de implementação
`0ffc8ab35e059239d88766cc6bf4b1a9261e3c7e`. O hash do commit que contém
esta entrega pode ser consultado com
`git log -1 --format=%H -- docs/amkl-fase-01.md`.

A regressão global e a repetição da auditoria integral ficaram fora da
fase. Nenhuma inferência real, consumo de créditos, alteração de `main`
ou da tag de referência, push ou merge foi executado. O único arquivo
fora do índice é a auditoria preexistente.
