import Lean
import Rows

/- Avoid elaborating four overloaded literals per row. Each band produces a
   closed theorem whose type contains the actual List Row. Its entire proof
   term is Eq.refl true. No native decision procedure is used. -/
open Lean Elab Command AnyCell

elab "#band " name:ident raw:str : command => do
  let mut rows := #[]
  for row in raw.getString.splitOn "|" do
    let some [a,n,q,b] := (row.splitOn ",").mapM String.toInt?
      | throwError "expected four integers"
    rows := rows.push (mkApp4 (mkConst ``Row.mk)
      (mkIntLit a) (mkIntLit n) (mkIntLit q) (mkIntLit b))
  if rows.isEmpty || rows.size > 128 then throwError "invalid band length"
  let ty := mkConst ``Row
  let u := [Level.zero]
  let nil := mkApp (mkConst ``List.nil u) ty
  let cons := mkApp (mkConst ``List.cons u) ty
  let xs := rows.foldr (fun r rest => mkApp2 cons r rest) nil
  let lhs := mkApp3 (mkConst ``List.all u) ty xs (mkConst ``Row.ok)
  let b := mkConst ``Bool
  let t := mkConst ``Bool.true
  let prop := mkApp3 (mkConst ``Eq [Level.succ .zero]) b lhs t
  let pf := mkApp2 (mkConst ``Eq.refl [Level.succ .zero]) b t
  liftCoreM (addDecl (.thmDecl { name := name.getId, levelParams := [], type := prop, value := pf }))
