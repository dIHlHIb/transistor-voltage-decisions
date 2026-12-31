/- Additional case split used by boxcheck.py. Core Lean only.
   X can be a parameter vector together with an arbitrary solution.
   A parent hypothesis includes launch, waveform and all parameter bounds.
   The two children retain every hypothesis, including the closed endpoints.
   Reapply this lemma at each internal node. -/
namespace AnyCell
theorem joinClosed {X V : Type} (le : V → V → Prop)
    (total : ∀ a b, le a b ∨ le b a)
    (value : X → V) (cut : V) (parent goal : X → Prop)
    (left : ∀ x, parent x ∧ le (value x) cut → goal x)
    (right : ∀ x, parent x ∧ le cut (value x) → goal x) :
    ∀ x, parent x → goal x :=
  fun x hx => Or.elim (total (value x) cut)
    (fun h => left x ⟨hx, h⟩) (fun h => right x ⟨hx, h⟩)

#print axioms joinClosed
end AnyCell
