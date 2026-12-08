import Lean

open Lean Elab Command

namespace AMKLVerifier

set_option autoImplicit false
set_option warningAsError true
set_option maxRecDepth 256
set_option maxHeartbeats 100000
set_option Elab.async false

-- Only syntax whose elaborators come from the pinned logical environment is accepted.
-- In particular, options, quotations, metaprogramming and native decision tactics
-- have no entry in this grammar.
private def termKinds : List Name :=
  [`null, `num, `hygieneInfo, `fieldIdx, `patternIgnore, `token.«· »,
   `Lean.Parser.Term.forall, `Lean.Parser.Term.explicitBinder, `Lean.Parser.Term.implicitBinder,
   `Lean.Parser.Term.fun, `Lean.Parser.Term.basicFun, `Lean.Parser.Term.app,
   `Lean.Parser.Term.prop, `Lean.Parser.Term.type, `Lean.Parser.Term.sort,
   `Lean.Parser.Term.arrow, `Lean.Parser.Term.paren, `Lean.Parser.Term.hygienicLParen,
   `Lean.Parser.Term.typeAscription, `Lean.Parser.Term.show, `Lean.Parser.Term.fromTerm,
   `Lean.Parser.Term.byTactic, `Lean.Parser.Term.proj, `Lean.Parser.Term.anonymousCtor,
   `Lean.Parser.Term.syntheticHole, `Lean.Parser.Term.hole, `Lean.Parser.Term.letConfig,
   `Lean.Parser.Term.letDecl, `Lean.Parser.Term.letIdDecl, `Lean.Parser.Term.letId,
   `Lean.Parser.Term.typeSpec, `Lean.Parser.Term.let,
   `«term_=_», `«term_≠_», `«term_+_», `«term_-_», `«term_*_», `«term_/_», `«term_^_»,
   `«term-_», `«term_≤_», `«term_<_», `«term_≥_», `«term_>_»,
   `«term_∧_», `«term_∨_», `«term_↔_», `«term¬_», `«term[_]»]

private def tacticKinds : List Name :=
  [`Lean.Parser.Tactic.tacticSeq, `Lean.Parser.Tactic.tacticSeq1Indented,
   `Lean.Parser.Tactic.tacticSeqBracketed, `Lean.Parser.Tactic.intro, `Lean.Parser.Tactic.exact,
   `Lean.Parser.Tactic.apply, `Lean.Parser.Tactic.refine, `Lean.Parser.Tactic.assumption,
   `Lean.Parser.Tactic.constructor, `Lean.Parser.Tactic.tacticRfl, `Lean.Parser.Tactic.tacticTrivial,
   `Lean.Parser.Tactic.tacticHave__, `Lean.Parser.Tactic.«tactic_<;>_»,
   `Lean.Parser.Tactic.decide, `Lean.Parser.Tactic.omega, `Lean.Parser.Tactic.simp,
   `Lean.Parser.Tactic.optConfig, `Lean.Parser.Tactic.simpLemma, `Lean.Parser.Tactic.rwSeq,
   `Lean.Parser.Tactic.rwRuleSeq, `Lean.Parser.Tactic.rwRule, `Lean.cdot, `Lean.cdotTk]

private partial def validateSyntax : Syntax → Except String Unit
  | .node _ kind args => do
    unless termKinds.contains kind || tacticKinds.contains kind do
      throw s!"unsupported Lean syntax: {kind}"
    args.forM validateSyntax
  | .missing => throw "missing syntax"
  | _ => pure ()

private def parseTerm (text : String) : CommandElabM Syntax := do
  match Parser.runParserCategory (← getEnv) `term text with
  | .error _ => throwError "invalid proof or statement syntax"
  | .ok syntaxTree =>
    match validateSyntax syntaxTree with
    | .ok () => pure syntaxTree
    | .error reason => throwError reason

private def binderKind : BinderInfo → String
  | .default => "explicit"
  | .implicit => "implicit"
  | .strictImplicit => "strictImplicit"
  | .instImplicit => "instance"

-- Alpha-normalize binders and omit elaborator metadata. Binder modes stay visible.
private partial def expression : Expr → Json
  | .bvar index => toJson ["bvar", toString index]
  | .sort level => toJson ["sort", reprStr level]
  | .const name levels => toJson ("const" :: name.toString :: levels.map reprStr)
  | .app fn arg => Json.arr #[toJson "app", expression fn, expression arg]
  | .lam _ type body kind =>
    Json.arr #[toJson "lam", toJson (binderKind kind), expression type, expression body]
  | .forallE _ type body kind =>
    Json.arr #[toJson "forall", toJson (binderKind kind), expression type, expression body]
  | .letE _ type val body _ =>
    Json.arr #[toJson "let", expression type, expression val, expression body]
  | .lit lit => toJson ["literal", reprStr lit]
  | .proj name index val =>
    Json.arr #[toJson "projection", toJson name.toString, toJson index, expression val]
  | .mdata _ inner => expression inner
  | other => toJson ["invalid", reprStr other]

private def requireClosed (expr : Expr) : MetaM Unit := do
  if expr.hasSorry || expr.hasMVar || expr.hasFVar || expr.hasLooseBVars then
    throwError "term is incomplete or contains a provisional proof or free variable"

elab "amkl_ready" : command => logInfo "amkl-verifier-ready-v1"

private def elaborateProposition (typeSyntax : Syntax) : Term.TermElabM Expr := do
  let type ← Term.elabType typeSyntax
  Term.synthesizeSyntheticMVarsNoPostponing
  let type ← instantiateMVars type
  requireClosed type
  unless ← Meta.isProp type do
    throwError "the declaration must have a propositional type"
  pure type

elab "amkl_inspect " name:str typeText:str : command => do
  let typeSyntax ← parseTerm typeText.getString
  let type ← runTermElabM fun _ => elaborateProposition typeSyntax
  logInfo (Json.mkObj [
    ("name", toJson name.getString), ("type", expression type),
    ("axioms", Json.arr #[]), ("dependencies", Json.arr #[])]).compress

elab "amkl_verify " name:str typeText:str proofText:str : command => do
  let logicalEnv ← getEnv
  let typeSyntax ← parseTerm typeText.getString
  let proofSyntax ← parseTerm proofText.getString
  let (type, value) ← runTermElabM fun _ => do
    let type ← elaborateProposition typeSyntax
    let value ← Term.elabTermEnsuringType proofSyntax (some type)
    Term.synthesizeSyntheticMVarsNoPostponing
    let value ← instantiateMVars value
    requireClosed value
    pure (type, value)
  let declarationName := name.getString.toName
  let declaration : Declaration :=
    .thmDecl { name := declarationName, levelParams := [], type := type, value := value }
  match logicalEnv.addDeclCore 100000 declaration none true with
  | .error _ => throwError "the Lean kernel rejected the declaration"
  | .ok env => setEnv env
  let axioms ← collectAxioms declarationName
  let dependencies := (type.getUsedConstants ++ value.getUsedConstants).filter
    (fun constant => (`AMKL).isPrefixOf constant)
  let result := Json.mkObj [
    ("name", toJson name.getString),
    ("type", expression type),
    ("axioms", toJson (axioms.map Name.toString)),
    ("dependencies", toJson (dependencies.map Name.toString))]
  logInfo result.compress

end AMKLVerifier
