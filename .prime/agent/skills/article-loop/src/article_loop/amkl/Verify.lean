import Lean

open Lean Elab Command

namespace AMKLVerifier

set_option autoImplicit false
set_option warningAsError true
set_option maxRecDepth 256
set_option maxHeartbeats 100000
set_option Elab.async false

-- Only syntax whose elaborators come from the pinned logical environment is accepted.
-- Quotations, metaprogramming and native decision tactics are excluded.
-- The only positive decide option is kernel checking of closed subproofs.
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
   `Lean.Parser.Tactic.rwRuleSeq, `Lean.cdot, `Lean.cdotTk]

private def isAtom (stx : Syntax) (token : String) : Bool :=
  match stx with
  | .atom _ value => value == token
  | _ => false

private def explicitNames : Syntax → Bool
  | .node _ `null names =>
    !names.isEmpty && names.all fun
      | .node _ `Lean.binderIdent #[.ident ..] => true
      | _ => false
  | _ => false

private def reverseRewrite : Syntax → Bool
  | .node _ `null #[.node _ `patternIgnore #[.node _ `token.«← » #[arrow]]] =>
    isAtom arrow "←"
  | .node _ `null #[] => true
  | _ => false

mutual
private partial def validateSyntax : Syntax → Except String Unit
  | .node _ `Lean.Parser.Tactic.decide #[keyword, .node _ `Lean.Parser.Tactic.optConfig #[.node _ `null options]] => do
    unless isAtom keyword "decide" do throw "unsupported decision tactic syntax"
    match options with
    | #[] => pure ()
    | #[.node _ `Lean.Parser.Tactic.configItem #[.node _ `Lean.Parser.Tactic.posConfigItem #[sign, key]]] =>
      unless isAtom sign "+" && key.isIdent && key.getId == `kernel do
        throw "unsupported decide option"
    | _ => throw "unsupported decide option"
  | .node _ `Lean.Parser.Tactic.rwRule #[direction, term] => do
    unless reverseRewrite direction do throw "unsupported rewrite direction syntax"
    validateSyntax term
  | .node _ `«term∃_,_» #[existsToken, binders, comma, body] => do
    unless isAtom existsToken "∃" && isAtom comma "," do
      throw "unsupported existential syntax"
    match binders with
    | .node _ `Lean.explicitBinders #[.node _ `null groups] =>
      if groups.isEmpty then throw "missing existential binders"
      groups.forM validateExistentialBinder
    | .node _ `Lean.explicitBinders #[binder] => validateExistentialBinder binder
    | _ => throw "unsupported existential binders"
    validateSyntax body
  | .node _ kind #[left, operator, right] =>
    if kind == `«term_%_» || kind == `«term_∣_» then do
      unless isAtom operator (if kind == `«term_%_» then "%" else "∣") do
        throw "unsupported arithmetic operator syntax"
      validateSyntax left
      validateSyntax right
    else do
      unless termKinds.contains kind || tacticKinds.contains kind do
        throw s!"unsupported Lean syntax: {kind}"
      #[left, operator, right].forM validateSyntax
  | .node _ kind args => do
    unless termKinds.contains kind || tacticKinds.contains kind do
      throw s!"unsupported Lean syntax: {kind}"
    args.forM validateSyntax
  | .missing => throw "missing syntax"
  | _ => pure ()

private partial def validateExistentialBinder : Syntax → Except String Unit
  | .node _ `Lean.bracketedExplicitBinders #[openParen, names, colon, type, closeParen] => do
    unless isAtom openParen "(" && explicitNames names && isAtom colon ":" &&
        isAtom closeParen ")" do
      throw "unsupported bracketed existential binder"
    validateSyntax type
  | .node _ `Lean.unbracketedExplicitBinders #[names, annotation] => do
    unless explicitNames names do throw "unsupported existential binder names"
    match annotation with
    | .node _ `null #[] => pure ()
    | .node _ `null #[colon, type] => do
      unless isAtom colon ":" do throw "unsupported existential binder annotation"
      validateSyntax type
    | _ => throw "unsupported existential binder annotation"
  | _ => throw "unsupported existential binder"
end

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

private def requireClosed {m : Type → Type} [Monad m] [MonadError m] (expr : Expr) : m Unit := do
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

private def kernelAdd (env : Environment) (thm : TheoremVal) : CommandElabM Environment :=
  match env.addDeclCore 1000000 (.thmDecl thm) none true with
  | .error _ => throwError "the Lean kernel rejected the declaration"
  | .ok checked => pure checked

-- Tactics such as omega create opaque helper theorems. Replay only the referenced
-- theorem declarations into the original environment, using the kernel for each.
private partial def replayAuxiliaries (original elaborated : Environment)
    (state : Environment × Array Name) (name : Name) : CommandElabM (Environment × Array Name) := do
  if (original.find? name).isSome then
    if (`AMKL).isPrefixOf name then return (state.1, state.2.push name)
    unless (original.getModuleIdxFor? name).isSome do
      throwError "a helper from another proof must be used through its certified theorem"
    return state
  if (state.1.find? name).isSome then return state
  if (`AMKL).isPrefixOf name then
    throwError "an auxiliary theorem cannot occupy the certified declaration namespace"
  let some (.thmInfo thm) := elaborated.find? name
    | throwError "elaboration introduced a reference other than an auxiliary theorem"
  requireClosed thm.type
  requireClosed thm.value
  let dependencies := thm.type.getUsedConstants ++ thm.value.getUsedConstants
  let (env, observed) ← dependencies.foldlM (replayAuxiliaries original elaborated) state
  let checked ← kernelAdd env thm
  return (checked, observed)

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
  let elaborated ← getEnv
  let references := type.getUsedConstants ++ value.getUsedConstants
  let (checked, dependencies) ← references.foldlM
    (replayAuxiliaries logicalEnv elaborated) (logicalEnv, #[])
  let env ← kernelAdd checked { name := declarationName, levelParams := [], type, value }
  setEnv env
  let axioms ← collectAxioms declarationName
  let result := Json.mkObj [
    ("name", toJson name.getString),
    ("type", expression type),
    ("axioms", toJson (axioms.map Name.toString)),
    ("dependencies", toJson (dependencies.map Name.toString))]
  logInfo result.compress

end AMKLVerifier
