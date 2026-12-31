import Std

/- Charge cuts. Only the order and linear arithmetic used are required,
   so this file can be checked by a stock Lean kernel without Mathlib.
   Interpret R as the reals, and mix as interpolation at a fixed fraction.
   Upstream Core supplies the memory inequalities and first excursion. -/
namespace Charge

class Line (R : Type) extends Add R, Sub R, LE R, Zero R where
  refl (x : R) : x ≤ x
  trans {a b c : R} : a ≤ b → b ≤ c → a ≤ c
  total (x y : R) : x ≤ y ∨ y ≤ x
  assoc (x y z : R) : x + y + z = x + (y + z)
  comm (x y : R) : x + y = y + x
  zeroR (x : R) : x + 0 = x
  cancel (x y : R) : x - y + y = x
  mono {a b c d : R} : a ≤ b → c ≤ d → a + c ≤ b + d
  strip {a b c : R} : a + c ≤ b + c → a ≤ b

variable {R : Type} [Line R]
open Line

instance : Std.Commutative (α := R) (· + ·) := ⟨comm⟩
instance : Std.Associative (α := R) (· + ·) := ⟨assoc⟩

theorem zeroL (a : R) : 0 + a = a := by rw [comm,zeroR]
theorem sle {a b c : R} : a-b ≤ c ↔ a ≤ c+b := by
  constructor
  · intro h
    have w := mono h (refl b)
    rwa [cancel] at w
  · intro h
    apply strip (c:=b)
    rwa [cancel]
theorem les {a b c : R} : a ≤ b-c ↔ a+c ≤ b := by
  constructor
  · intro h
    have w := mono h (refl c)
    rwa [cancel] at w
  · intro h
    apply strip (c:=c)
    rwa [cancel]

def addOver {I : Type} (is : List I) (f : I → R) : R :=
  is.foldr (fun i a => f i + a) 0

theorem sum_nil {I : Type} (f : I → R) : addOver [] f = 0 := rfl
theorem sum_cons {I : Type} (i : I) (is : List I) (f : I → R) :
    addOver (i::is) f = f i + addOver is f := rfl

theorem permute {I : Type} (f : I → R) {a b : List I} (h : a.Perm b) :
    addOver a f = addOver b f := by
  induction h with
  | nil => rfl
  | cons i _ ih => rw [sum_cons,sum_cons,ih]
  | swap => simp only [sum_cons]; ac_rfl
  | trans _ _ ha hb => exact ha.trans hb

theorem sumAdd {I : Type} (is : List I) (f g : I → R) :
    addOver is (fun i => f i + g i) = addOver is f + addOver is g := by
  induction is with
  | nil => simp only [sum_nil,zeroR]
  | cons i is ih => simp only [sum_cons,ih]; ac_rfl

theorem sumSub {I : Type} (is : List I) (f g : I → R) :
    addOver is (fun i => f i - g i) + addOver is g = addOver is f := by
  rw [← sumAdd]
  simp only [cancel]

theorem sumLe {I : Type} {is : List I} {f g : I → R} (h : ∀ i ∈ is, f i ≤ g i) :
    addOver is f ≤ addOver is g := by
  induction is with
  | nil => exact refl _
  | cons i is ih =>
    exact mono (h i List.mem_cons_self) (ih (fun j a => h j (List.mem_cons_of_mem _ a)))

-- A channel may end at a pin outside the dynamic set.
structure Edge (R : Type) where
  dst : Nat
  src : Nat
  q : R

def single (i : Nat) (q : R) (j : Nat) : R := if i=j then q else 0
def stamp (e : Edge R) (i : Nat) := single e.dst e.q i + single e.src (0-e.q) i

def flux (S : List Nat) (e : Edge R) : R :=
  if e.dst ∈ S then (if e.src ∈ S then 0 else e.q)
  else (if e.src ∈ S then 0-e.q else 0)

theorem oneStamp (i : Nat) (q : R) {S : List Nat} (h : S.Nodup) :
    addOver S (single i q) = if i ∈ S then q else 0 := by
  induction S with
  | nil => simp [sum_nil]
  | cons j js ih =>
    obtain ⟨hj,hs⟩ := List.nodup_cons.mp h
    rw [sum_cons,ih hs]
    by_cases e : i=j
    · subst i; simp [single,hj,zeroR]
    · simp [single,e,zeroL]

theorem cancelInternal (e : Edge R) {S : List Nat} (h : S.Nodup) :
    addOver S (stamp e) = flux S e := by
  unfold stamp flux
  rw [sumAdd,oneStamp _ _ h,oneStamp _ _ h]
  by_cases d : e.dst ∈ S <;> by_cases s : e.src ∈ S <;>
    simp only [d,s,if_true,if_false,zeroR,zeroL]
  rw [comm,cancel]

theorem cutFlow (es : List (Edge R)) {S : List Nat} (h : S.Nodup) :
    addOver S (fun i => addOver es (fun e => stamp e i)) = addOver es (flux S) := by
  induction es with
  | nil =>
    simp only [sum_nil]
    clear h
    induction S with
    | nil => rfl
    | cons i is ih => rw [sum_cons,ih,zeroR]
  | cons e es ih =>
    simp only [sum_cons]
    rw [sumAdd,cancelInternal _ h,ih]

#print axioms cutFlow

-- At one fixed time, let q be the compensated charge of each node.
-- The empty set has level zero. K is indexed by subsets, in any order.
theorem inside {q : Nat → R} {S : List Nat} {i : Nat} (hi : i ∈ S)
    {k small eps : R} (hit : k ≤ addOver S q)
    (collar : addOver (S.erase i) q ≤ small + eps) :
    k - (small + eps) ≤ q i := by
  rw [permute q (List.perm_cons_erase hi),sum_cons] at hit
  exact sle.mpr (trans hit (mono (refl _) collar))

theorem outside {q : Nat → R} {S : List Nat} {i : Nat}
    {k big eps : R} (hit : k ≤ addOver S q)
    (collar : addOver (i::S) q ≤ big + eps) :
    q i ≤ big + eps - k :=
  les.mpr (trans (mono (refl _) hit) collar)

-- Actual positive capacitance, fixed across a slab. volts = divide by C.
-- The two laws are the usual order adjunctions for multiplying by C.
structure Capacity (R : Type) [Line R] where
  charge : R → R
  volts : R → R
  leC {x y : R} : x ≤ charge y ↔ volts x ≤ y
  Cle {x y : R} : charge x ≤ y ↔ x ≤ volts y
  sub (x y : R) : charge (x-y) = charge x - charge y

-- Generic affine-combination laws. This avoids division by the slab length
-- in the proof. A common interpolation fraction is essential here.
structure Mix (R : Type) [Line R] where
  atT : R → R → R
  fix (a : R) : atT a a = a
  add (a b c d : R) : atT (a+b) (c+d) = atT a c + atT b d
  sub (a b c d : R) : atT (a-b) (c-d) = atT a c - atT b d
  ord {a b c d : R} : a ≤ b → c ≤ d → atT a c ≤ atT b d

theorem affineLow (m : Mix R) {x a b : R} (ha : x ≤ a) (hb : x ≤ b) :
    x ≤ m.atT a b := by
  have h := m.ord ha hb
  rwa [m.fix] at h

theorem affineHigh (m : Mix R) {x a b : R} (ha : a ≤ x) (hb : b ≤ x) :
    m.atT a b ≤ x := by
  have h := m.ord ha hb
  rwa [m.fix] at h

def Below (x y : R) := ¬ y ≤ x

theorem affineStrict (m : Mix R) {x a b : R} (ha : Below a x) (hb : Below b x) :
    Below (m.atT a b) x := by
  intro bad
  cases total a b with
  | inl h => exact hb (trans bad (affineHigh m h (refl _)))
  | inr h => exact ha (trans bad (affineHigh m (refl _) h))

theorem insideVoltage (C : Capacity R) (m : Mix R)
    (linear : ∀ a b, C.volts (m.atT a b) = m.atT (C.volts a) (C.volts b))
    {q : Nat → R} {S : List Nat} {i : Nat} (hi : i ∈ S)
    {k l a b eps r s u A low : R}
    (hit : m.atT k l ≤ addOver S q)
    (collar : addOver (S.erase i) q ≤ m.atT a b + eps)
    (phys : q i + A = C.charge (u - m.atT r s)) (mem : 0 ≤ A)
    (left : low ≤ C.volts (k - (a + eps)) + r)
    (right : low ≤ C.volts (l - (b + eps)) + s) : low ≤ u := by
  have h := inside hi hit collar
  have t := mono h mem
  rw [zeroR,phys,C.leC,les] at t
  have z := affineLow m left right
  rw [m.add,← linear,m.sub,m.add,m.fix] at z
  exact trans z t

theorem outsideVoltage (C : Capacity R) (m : Mix R)
    (linear : ∀ a b, C.volts (m.atT a b) = m.atT (C.volts a) (C.volts b))
    {q : Nat → R} {S : List Nat} {i : Nat}
    {k l a b eps r s u A B high : R}
    (hit : m.atT k l ≤ addOver S q)
    (collar : addOver (i::S) q ≤ m.atT a b + eps)
    (phys : q i + A = C.charge (u - m.atT r s)) (mem : A ≤ B)
    (left : C.volts (a + eps - k + B) + r ≤ high)
    (right : C.volts (b + eps - l + B) + s ≤ high) : u ≤ high := by
  have h := outside hit collar
  have t := mono h mem
  rw [phys,C.Cle,sle] at t
  have z := affineHigh m left right
  rw [m.add,← linear,m.add,m.sub,m.add,m.fix,m.fix] at z
  exact trans t z

theorem readout (C : Capacity R) (m : Mix R)
    (linear : ∀ a b, C.volts (m.atT a b) = m.atT (C.volts a) (C.volts b))
    {q k l r s u A B target : R}
    (safe : q ≤ m.atT k l)
    (phys : q + A = C.charge (u - m.atT r s)) (mem : A ≤ B)
    (left : Below (C.volts (k+B) + r) target)
    (right : Below (C.volts (l+B) + s) target) : Below u target := by
  have t := mono safe mem
  rw [phys,C.Cle,sle] at t
  have z := affineStrict m left right
  rw [m.add,← linear,m.add,m.fix] at z
  exact fun bad => z (trans bad t)

#print axioms insideVoltage
#print axioms outsideVoltage
#print axioms readout

-- Arithmetic of a subinterval of a possible excursion. In nodeStep,
-- a,b are compensated charges, x,y raw charges, c,d reference charges,
-- p,r the two memory values. w is accumulated absolute disturbance,
-- pay is the window rate times elapsed time.
theorem nodeStep {a b x y c d p r w pay current extra : R}
    (start : a + p + c = x) (stop : b + r + d = y)
    (bal : y - x ≤ current + w)
    (memory : w - pay ≤ r - p)
    (drift : pay - (d-c) ≤ extra) :
    b - a ≤ current + extra := by
  subst x; subst y
  have t := trans (sle.mp bal) (mono (mono (refl current) (sle.mp memory)) (refl _))
  have v := trans t (mono (mono (refl current) (mono (refl _) (sle.mp drift))) (refl _))
  rw [sle]
  apply strip (c:=r+d)
  rw [← assoc b]
  refine trans v ?_
  have e : current + (r-p + (extra + (d-c))) + (a+p+c) =
      current + extra + a + ((r-p+p)+(d-c+c)) := by ac_rfl
  rw [e,cancel,cancel]
  exact refl _

theorem excursion {S : List Nat} (unique : S.Nodup) (es : List (Edge R))
    {a b cost : Nat → R} {k l : R} {upper : Edge R → R}
    (node : ∀ i ∈ S, b i - a i ≤ addOver es (fun e => stamp e i) + cost i)
    (face : ∀ e ∈ es, flux S e ≤ upper e)
    (row : addOver es upper + addOver S cost ≤ l - k) :
    addOver S b - l ≤ addOver S a - k := by
  have h := sumLe node
  rw [sumAdd,cutFlow _ unique] at h
  have t := trans h (trans (mono (sumLe face) (refl _)) row)
  have v := mono (les.mp t) (refl (addOver S a))
  rw [sle]
  apply strip (c:=k)
  rw [show addOver S a-k+l+k = addOver S a-k+k+l by ac_rfl, cancel]
  rw [show addOver S (fun i => b i - a i)+k+addOver S a =
      addOver S (fun i => b i - a i)+addOver S a+k by ac_rfl,
      sumSub,comm l] at v
  exact v

-- Use the excursion given by the inherited first-hit and last-zero
-- construction. If any violation existed it would supply such an interval.
-- Each edge carries its actual integrated current. 'upper' is its signed
-- outward bound times elapsed time, zero for an internal edge.
structure Segment (R : Type) [Line R] where
  S : List Nat
  unique : S.Nodup
  es : List (Edge R)
  a : Nat → R
  b : Nat → R
  x : Nat → R
  y : Nat → R
  c : Nat → R
  d : Nat → R
  p : Nat → R
  r : Nat → R
  w : Nat → R
  pay : Nat → R
  cost : Nat → R
  k : R
  l : R
  upper : Edge R → R
  start : ∀ i ∈ S, a i + p i + c i = x i
  stop : ∀ i ∈ S, b i + r i + d i = y i
  bal : ∀ i ∈ S, y i - x i ≤ addOver es (fun e => stamp e i) + w i
  memory : ∀ i ∈ S, w i - pay i ≤ r i - p i
  drift : ∀ i ∈ S, pay i - (d i - c i) ≤ cost i
  face : ∀ e ∈ es, flux S e ≤ upper e
  row : addOver es upper + addOver S cost ≤ l - k

theorem safeSegment (P : Segment R) :
    addOver P.S P.b - P.l ≤ addOver P.S P.a - P.k :=
  excursion P.unique P.es
    (fun i h => nodeStep (P.start i h) (P.stop i h) (P.bal i h)
      (P.memory i h) (P.drift i h)) P.face P.row

#print axioms nodeStep
#print axioms excursion
#print axioms safeSegment

-- A nonnegative fraction of a slab. Apply to the complete row,
-- allowing independent upper bounds on each channel and each node.
structure FractionOf (R : Type) [Line R] where
  f : R → R
  f0 : f 0 = 0
  plus (a b : R) : f (a+b) = f a + f b
  order {a b : R} : a ≤ b → f a ≤ f b

theorem distribute {I : Type} (s : FractionOf R) (is : List I) (a : I → R) :
    s.f (addOver is a) = addOver is (fun i => s.f (a i)) := by
  induction is with
  | nil => exact s.f0
  | cons i is ih => rw [sum_cons,sum_cons,s.plus,ih]

theorem scaledRow {I J : Type} (s : FractionOf R) {es : List I} {ns : List J}
    {u v : I → R} {a b : J → R} {k l K L : R}
    (edge : ∀ i ∈ es, u i ≤ s.f (v i)) (cost : ∀ i ∈ ns, a i ≤ s.f (b i))
    (debit : addOver es v + addOver ns b ≤ L-K) (affine : l-k = s.f (L-K)) :
    addOver es u + addOver ns a ≤ l-k := by
  rw [affine]
  have h := s.order debit
  rw [s.plus,distribute,distribute] at h
  exact trans (mono (sumLe edge) (sumLe cost)) h

-- The signs of the capacitance corrections need not be predicted.
-- The interval evaluator encloses actual multiplication and division by
-- two endpoint values, in *either* order, for each fixed operand.
theorem between {x a b : R} (h : (a ≤ x ∧ x ≤ b) ∨ (b ≤ x ∧ x ≤ a))
    {lo hi : R} (la : lo ≤ a) (lb : lo ≤ b) (ha : a ≤ hi) (hb : b ≤ hi) :
    lo ≤ x ∧ x ≤ hi := by
  cases h with
  | inl p => exact ⟨trans la p.1, trans p.2 hb⟩
  | inr p => exact ⟨trans lb p.1, trans p.2 ha⟩

theorem physical (C : Capacity R) {z a u r : R}
    (q : z + a = C.charge (u-r)) : z + a + C.charge r = C.charge u := by
  rw [q,C.sub,cancel]

-- Apply the first-excursion implication supplied by the continuous
-- comparison to the new gaps. No one-sided derivative at a knot is used.
theorem noExit {bad : Prop}
    (first : bad → ∃ P : Segment R,
      addOver P.S P.a - P.k ≤ 0 ∧ Below 0 (addOver P.S P.b - P.l)) : ¬ bad := by
  intro h
  obtain ⟨P,h₀,h₁⟩ := first h
  exact h₁ (trans (safeSegment P) h₀)

#print axioms scaledRow
#print axioms noExit
end Charge
