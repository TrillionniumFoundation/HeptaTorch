"""Admit the already-built 3815 image through the complete original public14 gate."""
import importlib.util,json,os,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def admit(root,build_basis,parent,basis_source,read):
 assert __debug__
 modes={}
 def guarded(path,want=None):
  path=Path(path);assert path.is_file() and not path.is_symlink()
  mode=stat.S_IMODE(path.stat().st_mode);key=str(path.resolve())
  if key in modes:assert modes[key]==mode
  modes[key]=mode;return read(path,want)
 lock=json.loads(guarded(HERE/"source-lock.json"))
 expected={row["path"] for row in lock["files"]}
 actual={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
 assert actual-{"publication-manifest.json"}==expected|{"source-lock.json"}
 for row in lock["files"]:
  rel=Path(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
  path=HERE/rel;guarded(path,{k:row[k] for k in ("bytes","sha256")});assert modes[str(path.resolve())]==0o644
 config=json.loads(guarded(HERE/"candidate.json"))
 assert config["schema"]=="heptatorch.joint3815.frozen-regression-admission.v1"
 guarded(parent,config["parent"]);guarded(basis_source,config["basis_source"])
 gate=HERE/"admission/public14-package/image_admission.py"
 spec=importlib.util.spec_from_file_location("joint3815_unchanged_complete_public14_admission",gate)
 A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
 accepted=A.admit(root,build_basis,HERE/"admission/basis-public14",guarded,parent,basis_source)
 assert accepted["source"]==config["source"] and accepted["native"]==config["native"]
 for side in ("native-first","native-second"):
  receipt=json.loads(guarded(root/"build-v1"/side/"build.json"));assert receipt["limits"]==config["original_limits"]
 pair=json.loads(guarded(root/"build-v1/paired.json"))
 assert pair["product_count"]==len(pair["products"])==66 and pair["all_products_byte_identical"]
 product_modes=[]
 for row in pair["products"]:
  name=Path(row["path"]);assert len(name.parts)==1 and not name.is_absolute()
  left=root/"build-v1/native-first"/name;right=root/"build-v1/native-second"/name
  want={k:row[k] for k in ("bytes","sha256")}
  guarded(left,want);guarded(right,want)
  lm=modes[str(left.resolve())];rm=modes[str(right.resolve())];assert lm==rm
  if name.name=="heptatorch":assert lm&0o111 and os.access(left,os.X_OK) and os.access(right,os.X_OK)
  product_modes.append(dict(path=name.as_posix(),mode=lm))
 assert any(row["path"]=="heptatorch" for row in product_modes)
 accepted.update(all_66_actual_product_modes_equal=True,native_executable_on_both_sides=True,product_modes=product_modes,mode_snapshot=modes,existing_build_recompiled=False,original_observers_readers_and_assertions_unchanged=True)
 recheck_modes(accepted)
 return accepted
def recheck_modes(accepted):
 for name,mode in accepted["mode_snapshot"].items():
  path=Path(name);assert path.is_file() and not path.is_symlink() and stat.S_IMODE(path.stat().st_mode)==mode
