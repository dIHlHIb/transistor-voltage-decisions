import Trace

/- Assemble the excursion binding using one fixed trajectory. Time starts at
   the slab's left end. Quantity names use oriented V, fF, fC and ps.
   The analytic inputs (balance, memory, crossing integral bounds, linear
   interpolation and extrema) are hypotheses. No deck parser is involved. -/
namespace Charge
open Line

structure Trajectory (R : Type) [Line R] where
  T : R
  sets : List (List Nat)
  unique : ∀ S ∈ sets, S.Nodup
  C : Nat → Capacity R
  u : R → Nat → R
  r : R → Nat → R
  A : R → Nat → R
  U : R → Nat → R
  K : R → List Nat → R
  -- Use one ordered pair for parallel channels. Sum their actual transports
  -- and their individual crossing bounds. Pins receive indices outside all sets.
  edges : List (Nat × Nat)
  transport : R → R → Nat × Nat → R
  fraction : R → R → FractionOf R
  payment : R → R → Nat → R
  price : Nat → R
  crossing : List Nat → Nat → Nat → R

namespace Trajectory
variable {R : Type} [Line R] (D : Trajectory R)

def q (t : R) (i : Nat) := (D.C i).charge (D.u t i - D.r t i) - D.A t i
def gap (S : List Nat) (t : R) := addOver S (D.q t) - D.K t S

def edge (s t : R) (e : Nat × Nat) : Edge R := ⟨e.1, e.2, D.transport s t e⟩

-- Only crossing channels consume the row's current allowance.
def bound (S : List Nat) (e : Edge R) :=
  if e.dst ∈ S then (if e.src ∈ S then 0 else D.crossing S e.dst e.src)
  else (if e.src ∈ S then D.crossing S e.src e.dst else 0)

def Active (S : List Nat) (s t eps : R) :=
  (∀ x, s ≤ x → x ≤ t → ∀ H ∈ D.sets, D.gap H x ≤ eps) ∧
  (∀ x, s ≤ x → x ≤ t → 0 ≤ D.gap S x)

-- One slab-wide row bound for each S. The edge charges in the argument
-- to bound are ignored. Only the endpoint indices occur in that sum.
def RowBound (S : List Nat) :=
  addOver (D.edges.map (D.edge 0 D.T)) (D.bound S) + addOver S D.price ≤
    D.K D.T S - D.K 0 S

structure Laws (eps : R) : Prop where
  scalar : ∀ S ∈ D.sets, Scalar (D.gap S) D.T
  balance : ∀ s t, Time D.T t → Time t s → ∀ S ∈ D.sets, ∀ i ∈ S,
    (D.C i).charge (D.u t i) - (D.C i).charge (D.u s i) ≤
      addOver (D.edges.map (D.edge s t)) (fun e => stamp e i) + (D.U t i - D.U s i)
  memory : ∀ s t, Time D.T t → Time t s → ∀ S ∈ D.sets, ∀ i ∈ S,
    D.U t i - D.U s i - D.payment s t i ≤ D.A t i - D.A s i
  reference : ∀ s t, Time D.T t → Time t s → ∀ S ∈ D.sets, ∀ i ∈ S,
    D.payment s t i - ((D.C i).charge (D.r t i) - (D.C i).charge (D.r s i)) ≤
      (D.fraction s t).f (D.price i)
  affine : ∀ s t, Time D.T t → Time t s → ∀ S ∈ D.sets,
    D.K t S - D.K s S = (D.fraction s t).f (D.K D.T S - D.K 0 S)
  into : ∀ S ∈ D.sets, ∀ s t, Time D.T t → Time t s → D.Active S s t eps →
    ∀ e ∈ D.edges, e.1 ∈ S → e.2 ∉ S →
      D.transport s t e ≤ (D.fraction s t).f (D.crossing S e.1 e.2)
  outOf : ∀ S ∈ D.sets, ∀ s t, Time D.T t → Time t s → D.Active S s t eps →
    ∀ e ∈ D.edges, e.2 ∈ S → e.1 ∉ S →
      0 - D.transport s t e ≤ (D.fraction s t).f (D.crossing S e.2 e.1)

theorem sameBound (S : List Nat) (s t : R) (es : List (Nat × Nat)) :
    addOver (es.map (D.edge s t)) (D.bound S) =
    addOver (es.map (D.edge 0 D.T)) (D.bound S) := by
  induction es with
  | nil => rfl
  | cons e es ih =>
    rw [List.map_cons,List.map_cons,sum_cons,sum_cons,ih]
    rfl

theorem atTime (t : R) (i : Nat) :
    D.q t i + D.A t i + (D.C i).charge (D.r t i) = (D.C i).charge (D.u t i) :=
  physical (D.C i) (cancel _ _)

theorem safe {eps : R} (positive : Below 0 eps) (h : D.Laws eps)
    (rows : ∀ S ∈ D.sets, D.RowBound S) {t : R} (ht : Time D.T t)
    {S : List Nat} (hs : S ∈ D.sets) :
    addOver S (D.q t) ≤ D.K t S := by
  have binding : ∀ H ∈ D.sets, ∀ s u, Time D.T u → Time u s →
      (∀ x, s ≤ x → x ≤ u → ∀ i ∈ D.sets, D.gap i x ≤ eps) →
      (∀ x, s ≤ x → x ≤ u → 0 ≤ D.gap H x) →
      ∃ P : Segment R, D.gap H s = addOver P.S P.a - P.k ∧
                       D.gap H u = addOver P.S P.b - P.l := by
    intro H hH s u hu hsu collar hit
    let f := D.fraction s u
    let es := D.edges.map (D.edge s u)
    have face : ∀ e ∈ es, flux H e ≤ f.f (D.bound H e) := by
      intro e he
      obtain ⟨p,hp,rfl⟩ := List.mem_map.mp he
      by_cases a : p.1 ∈ H <;> by_cases b : p.2 ∈ H <;>
        simp only [edge,flux,bound,a,b,if_true,if_false,f.f0]
      · exact Line.refl (0 : R)
      · exact h.into H hH s u hu hsu ⟨collar,hit⟩ p hp a b
      · exact h.outOf H hH s u hu hsu ⟨collar,hit⟩ p hp b a
      · exact Line.refl (0 : R)
    have full : addOver es (D.bound H) + addOver H D.price ≤ D.K D.T H - D.K 0 H := by
      unfold es
      rw [D.sameBound]
      exact rows H hH
    let seg : Segment R := {
      S := H, unique := D.unique H hH, es := es
      a := D.q s, b := D.q u
      x := fun i => (D.C i).charge (D.u s i)
      y := fun i => (D.C i).charge (D.u u i)
      c := fun i => (D.C i).charge (D.r s i)
      d := fun i => (D.C i).charge (D.r u i)
      p := D.A s, r := D.A u
      w := fun i => D.U u i - D.U s i
      pay := D.payment s u
      cost := fun i => f.f (D.price i)
      k := D.K s H, l := D.K u H
      upper := fun e => f.f (D.bound H e)
      start := fun i _ => D.atTime s i
      stop := fun i _ => D.atTime u i
      bal := fun i hi => h.balance s u hu hsu H hH i hi
      memory := fun i hi => h.memory s u hu hsu H hH i hi
      drift := fun i hi => h.reference s u hu hsu H hH i hi
      face := face
      row := scaledRow f (fun _ _ => refl _) (fun _ _ => refl _) full
        (h.affine s u hu hsu H hH) }
    exact ⟨seg,rfl,rfl⟩
  have aux := sle.mp (slab h.scalar positive binding ht hs)
  rwa [zeroL] at aux

theorem probe {eps : R} (positive : Below 0 eps) (h : D.Laws eps)
    (rows : ∀ S ∈ D.sets, D.RowBound S) {t : R} (ht : Time D.T t)
    {i : Nat} (singleton : [i] ∈ D.sets)
    (m : Mix R) (linear : ∀ a b, (D.C i).volts (m.atT a b) =
      m.atT ((D.C i).volts a) ((D.C i).volts b))
    (knot : D.K t [i] = m.atT (D.K 0 [i]) (D.K D.T [i]))
    (refT : D.r t i = m.atT (D.r 0 i) (D.r D.T i))
    {B target : R} (cap : D.A t i ≤ B)
    (left : Below ((D.C i).volts (D.K 0 [i]+B) + D.r 0 i) target)
    (right : Below ((D.C i).volts (D.K D.T [i]+B) + D.r D.T i) target) :
    Below (D.u t i) target := by
  have qbound := D.safe positive h rows ht singleton
  rw [sum_cons,sum_nil,zeroR,knot] at qbound
  apply readout (D.C i) m linear qbound _ cap left right
  rw [← refT,q,cancel]

#print axioms safe
#print axioms probe
end Trajectory
end Charge
