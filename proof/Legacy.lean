-- One physical MOS per deck, copied by legacy_audit.py from the hashed inputs.
-- 0 and v are the only DC nodes. The weaker test even allows a channel swap.
namespace Legacy
structure Pin where
  cell : String
  mos : String
  d : String
  g : String
  s : String
  b : String

def necessary (p : Pin) : Bool :=
  (p.g == "0" || p.g == "v") && (p.s == p.b || p.d == p.b)

def witnesses : List Pin := [
  ⟨"01_INV_X1","m4","y","a","0","0"⟩,
  ⟨"02_INV_X4","m3","z","a","0","0"⟩,
  ⟨"03_NAND2","m5","y","0","x0","0"⟩,
  ⟨"04_NAND3","m3","y","a","v","v"⟩,
  ⟨"05_NAND4","m3","y","a","v","v"⟩,
  ⟨"06_NOR2","m5","y","0","x0","v"⟩,
  ⟨"07_NOR3","m3","y","a","0","0"⟩,
  ⟨"08_NOR4","m3","y","a","0","0"⟩,
  ⟨"09_AOI21","m4","y","a","x00","0"⟩,
  ⟨"10_OAI21","m4","y","a","x00","v"⟩,
  ⟨"11_AOI22","m4","y","a","x00","0"⟩,
  ⟨"12_OAI22","m4","y","a","x00","v"⟩,
  ⟨"13_AOI211","m4","y","a","x00","0"⟩,
  ⟨"14_OAI211","m4","y","a","x00","v"⟩,
  ⟨"15_XOR2","m3","bb","b","0","0"⟩,
  ⟨"16_XNOR2","m3","bb","b","0","0"⟩,
  ⟨"17_MUX2","m5","y","v","v","0"⟩,
  ⟨"18_MUXI2","m3","sb","s","0","0"⟩,
  ⟨"19_TINV","m5","y","e","n0","0"⟩,
  ⟨"20_TBUF","m8","y","e","n0","0"⟩,
  ⟨"21_BUF_X2","m3","x","a","0","0"⟩,
  ⟨"22_BUF_X4","m3","x","a","0","0"⟩,
  ⟨"23_AND2","m3","x","a","v","v"⟩,
  ⟨"24_OR3","m3","x","a","0","0"⟩,
  ⟨"25_TG_LATCH","m3","x","0","d","0"⟩,
  ⟨"26_C2MOS_LATCH","m4","y","0","n0","0"⟩,
  ⟨"27_FF_MASTER","m6","x","clkb","n0","0"⟩,
  ⟨"28_LEVEL_KEEPER","m2","b","y","0","0"⟩,
  ⟨"29_SRAM6T","m2","y","yb","0","0"⟩,
  ⟨"30_BUS_HOLD","m2","b","y","0","0"⟩]

set_option maxHeartbeats 4000000 in
theorem distinct : (witnesses.map Pin.cell).Nodup := by decide +kernel

theorem audit : witnesses.length = 30 ∧
    witnesses.all (fun p => !necessary p) = true := by decide +kernel

theorem refuses {p : Pin} (hp : p ∈ witnesses) {A : Type} (resized : A → Prop)
    (required : ∀ x, resized x → necessary p = true) : ¬∃ x, resized x := by
  intro h
  obtain ⟨x,hx⟩ := h
  have bad := (List.all_eq_true.mp audit.2) p hp
  simp [required x hx] at bad

#print axioms distinct
#print axioms audit
#print axioms refuses
end Legacy
