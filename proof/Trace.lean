import Charge

/- A version of the comparison step for sums of node memories.
   Scalar hypotheses below are the compactness and IVT facts for
   continuous real functions on a closed interval. They need only be
   supplied for one gap at a time. No differentiability is required. -/
namespace Charge
open Line

variable {R : Type} [Line R] {I : Type}
def Time (T t : R) := 0 ≤ t ∧ t ≤ T

structure Scalar (g : R → R) (T : R) : Prop where
  initial : g 0 ≤ 0
  -- If the closed superlevel meets [0,T], it has a least point.
  first (d : R) : (∃ t, Time T t ∧ d ≤ g t) →
    ∃ t, Time T t ∧ d ≤ g t ∧ ∀ x, Time T x → d ≤ g x → t ≤ x
  -- The nonempty closed sublevel on [0,t] has a last point.
  last (t : R) : Time T t →
    ∃ s, Time t s ∧ g s ≤ 0 ∧ ∀ x, Time t x → g x ≤ 0 → x ≤ s
  -- Strict excess at the right end gives an earlier crossing.
  up (a b d : R) : Time T b → Time b a → g a ≤ d → Below d (g b) →
    ∃ x, Time b x ∧ Below x b ∧ d ≤ g x
  down (a b : R) : Time T b → Time b a → Below (g a) 0 → 0 ≤ g b →
    ∃ x, Time b x ∧ Below a x ∧ g x ≤ 0

def Hit (g : I → R → R) (is : List I) (T d u : R) :=
  Time T u ∧ ∃ i ∈ is, d ≤ g i u

theorem firstOfList {g : I → R → R} {is : List I} {T d : R}
    (sc : ∀ i ∈ is, Scalar (g i) T)
    (someHit : ∃ t, Hit g is T d t) :
    ∃ u, Hit g is T d u ∧ ∀ x, Hit g is T d x → u ≤ x := by
  induction is with
  | nil =>
    obtain ⟨_,_,_,h,_⟩ := someHit
    exact False.elim (List.not_mem_nil h)
  | cons i is ih =>
    have rest := fun j (h : j ∈ is) => sc j (List.mem_cons_of_mem _ h)
    by_cases a : ∃ t, Time T t ∧ d ≤ g i t
    · obtain ⟨p,tp,hp,lp⟩ := (sc i List.mem_cons_self).first d a
      have ph : Hit g (i::is) T d p := ⟨tp,i,List.mem_cons_self,hp⟩
      by_cases b : ∃ t, Hit g is T d t
      · obtain ⟨q,⟨tq,j,hj,hq⟩,lq⟩ := ih rest b
        have qh : Hit g (i::is) T d q := ⟨tq,j,List.mem_cons_of_mem _ hj,hq⟩
        cases total p q with
        | inl h =>
          refine ⟨p,ph,?_⟩
          rintro x ⟨tx,k,hk,hx⟩
          rcases List.mem_cons.mp hk with e|m
          · subst k; exact lp x tx hx
          · exact trans h (lq x ⟨tx,k,m,hx⟩)
        | inr h =>
          refine ⟨q,qh,?_⟩
          rintro x ⟨tx,k,hk,hx⟩
          rcases List.mem_cons.mp hk with e|m
          · subst k; exact trans h (lp x tx hx)
          · exact lq x ⟨tx,k,m,hx⟩
      · refine ⟨p,ph,?_⟩
        rintro x ⟨tx,k,hk,hx⟩
        rcases List.mem_cons.mp hk with e|m
        · subst k; exact lp x tx hx
        · exact False.elim (b ⟨x,tx,k,m,hx⟩)
    · have prune : ∀ t, Hit g (i::is) T d t → Hit g is T d t := by
        rintro t ⟨ht,k,hk,ge⟩
        rcases List.mem_cons.mp hk with e|m
        · subst k; exact False.elim (a ⟨t,ht,ge⟩)
        · exact ⟨ht,k,m,ge⟩
      obtain ⟨x,hx⟩ := someHit
      obtain ⟨u,⟨tu,j,hj,hu⟩,lu⟩ := ih rest ⟨x,prune x hx⟩
      exact ⟨u,⟨tu,j,List.mem_cons_of_mem _ hj,hu⟩,fun t ht => lu t (prune t ht)⟩

theorem slab {g : I → R → R} {is : List I} {T eps : R}
    (sc : ∀ i ∈ is, Scalar (g i) T) (positive : Below 0 eps)
    (bind : ∀ j ∈ is, ∀ s u, Time T u → Time u s →
      (∀ x, s ≤ x → x ≤ u → ∀ i ∈ is, g i x ≤ eps) →
      (∀ x, s ≤ x → x ≤ u → 0 ≤ g j x) →
      ∃ P : Segment R, g j s = addOver P.S P.a - P.k ∧ g j u = addOver P.S P.b - P.l)
    {t : R} (ht : Time T t) {i : I} (hi : i ∈ is) : g i t ≤ 0 := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨d,dp,de,di⟩ : ∃ d, Below 0 d ∧ d ≤ eps ∧ d ≤ g i t := by
    cases total eps (g i t) with
    | inl h => exact ⟨eps,positive,refl _,h⟩
    | inr h => exact ⟨g i t,bad,h,refl _⟩
  have dz : 0 ≤ d := (total 0 d).resolve_right dp
  obtain ⟨u,⟨hu,j,hj,ju⟩,least⟩ := firstOfList (d:=d) sc ⟨t,ht,i,hi,di⟩
  have above : ∀ x, Time u x → ∀ k ∈ is, g k x ≤ eps := by
    intro x hx k hk
    apply Classical.byContradiction
    intro exceed
    have tx : Time T x := ⟨hx.1,trans hx.2 hu.2⟩
    obtain ⟨y,hy,lt,high⟩ := (sc k hk).up 0 x d tx ⟨refl _,hx.1⟩
      (trans (sc k hk).initial dz) (fun h => exceed (trans h de))
    exact lt (trans hx.2 (least y ⟨⟨hy.1,trans hy.2 tx.2⟩,k,hk,high⟩))
  obtain ⟨s,hs,low,last⟩ := (sc j hj).last u hu
  have hit : ∀ x, s ≤ x → x ≤ u → 0 ≤ g j x := by
    intro x sx xu
    apply Classical.byContradiction
    intro neg
    obtain ⟨y,hy,lt,zero⟩ := (sc j hj).down x u hu ⟨trans hs.1 sx,xu⟩ neg (trans dz ju)
    exact lt (trans (last y hy zero) sx)
  obtain ⟨P,h₁,h₂⟩ := bind j hj s u hu hs (fun x sx xu => above x ⟨trans hs.1 sx,xu⟩) hit
  rw [h₁] at low
  rw [h₂] at ju
  exact dp (trans ju (trans (safeSegment P) low))

#print axioms slab

-- Repeated use of the comparison with shared rows. A slab may provide
-- the scalar continuity facts conditional on an entry bound.
structure Mesh (R I : Type) [Line R] where
  is : List I
  g : Nat → I → R → R
  len : Nat → R
  duration (n : Nat) : 0 ≤ len n
  eps : R
  pos : Below 0 eps
  initial : ∀ i ∈ is, g 0 i 0 ≤ 0
  transfer (n : Nat) (i : I) : g (n+1) i 0 = g n i (len n)
  scalar : ∀ n, ∀ i ∈ is, g n i 0 ≤ 0 → Scalar (g n i) (len n)
  bind : ∀ n, ∀ j ∈ is, ∀ s u, Time (len n) u → Time u s →
      (∀ x, s ≤ x → x ≤ u → ∀ i ∈ is, g n i x ≤ eps) →
      (∀ x, s ≤ x → x ≤ u → 0 ≤ g n j x) →
      ∃ P : Segment R, g n j s = addOver P.S P.a - P.k ∧ g n j u = addOver P.S P.b - P.l

theorem run (M : Mesh R I) (n : Nat) {t : R} (ht : Time (M.len n) t)
    {i : I} (hi : i ∈ M.is) : M.g n i t ≤ 0 := by
  have entry : ∀ k, ∀ j ∈ M.is, M.g k j 0 ≤ 0 := by
    intro k
    induction k with
    | zero => exact M.initial
    | succ k ih =>
      intro j hj
      rw [M.transfer]
      exact slab (fun x hx => M.scalar k x hx (ih x hx)) M.pos (M.bind k)
        ⟨M.duration k,refl _⟩ hj
  exact slab (fun j hj => M.scalar n j hj (entry n j hj)) M.pos (M.bind n) ht hi

-- Auxiliary numerical tests use absolute charge periodic in its increments.
theorem periodicBudget (U : R → R) {B W s t : R}
    (monotone : ∀ x y, x ≤ y → U x ≤ U y)
    (period : ∀ x, U (x + W) = U x + B)
    (window : t - s ≤ W) : U t - U s ≤ B := by
  rw [sle,comm B,← period]
  apply monotone
  rw [comm s]
  exact sle.mp window

#print axioms run
#print axioms periodicBudget
end Charge
