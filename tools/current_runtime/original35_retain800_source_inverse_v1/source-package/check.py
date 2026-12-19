#!/usr/bin/env python3
"""Replay the complete retained800 textual ancestry callback without native or Torch."""
import argparse, hashlib, importlib.util, json, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open("x")as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
 path.chmod(0o644)
def check_package(expected):
 raw=(HERE/"source-lock.json").read_bytes();assert pin(raw)["sha256"]==expected
 index=json.loads(raw);rows=index["files"]
 assert len(rows)==len({row["path"]for row in rows})
 assert {p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={row["path"]for row in rows}|{"source-lock.json"}
 for row in rows:
  p=HERE/row["path"];assert not p.is_symlink()and p.stat().st_nlink==1 and stat.S_IMODE(p.stat().st_mode)==0o644
  assert pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")}
 return pin(raw)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source",type=Path,required=True)
 ap.add_argument("--expected-source-lock-sha256",required=True);ap.add_argument("--output",type=Path,required=True)
 args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 lock=check_package(args.expected_source_lock_sha256);audit=dict(process_attempts=0,Torch_import_attempts=0)
 def watch(event,values):
  if event=="import"and values and str(values[0]).split(".")[0]=="torch":
   audit["Torch_import_attempts"]+=1;raise RuntimeError("no Torch in complete source inverse")
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp")or event.startswith(("os.exec","os.spawn")):
   audit["process_attempts"]+=1;raise RuntimeError("no process in complete source inverse")
 sys.addaudithook(watch)
 values={};identities={};records={}
 def identity(row):return(row.st_dev,row.st_ino,row.st_size,row.st_mode,row.st_nlink,row.st_mtime_ns,row.st_ctime_ns)
 def bind(path,expected=None):
  path=Path(path);assert path.is_absolute()and path.resolve(strict=True)==path
  before=path.lstat();assert stat.S_ISREG(before.st_mode)and before.st_nlink==1
  raw=path.read_bytes();assert identity(before)==identity(path.lstat())and len(raw)==before.st_size
  assert expected is None or pin(raw)["sha256"]==expected
  if path in values:assert values[path]==raw and identities[path]==identity(before)
  values[path]=raw;identities[path]=identity(before);records[str(path)]=dict(**pin(raw),mode=stat.S_IMODE(before.st_mode))
  return raw
 callback_path=HERE/"source_inverse.py";callback_raw=bind(callback_path)
 spec=importlib.util.spec_from_file_location("retain800_frozen_source_inverse",callback_path)
 C=importlib.util.module_from_spec(spec);sys.modules[spec.name]=C;spec.loader.exec_module(C)
 source=bind(args.source.absolute());canonical,proof=C.verify(source,bind)
 assert proof["functions"]==3632 and proof["canonical_functions"]==800
 assert proof["whole_actual_to_original800_source_chain_verified"]and proof["whole_forward_roundtrip_verified"]
 assert proof["all_original800_definitions_in_actual_compiled_projection"]and proof["all_68_original_numerical_bodies_byte_identical"]
 assert not proof["numerical_qualification_transferred"]
 controls=[]
 for label,mutant in(
  ("one-candidate-byte-removed",source[:-1]),
  ("unaccounted-extra-source-byte",source+b"\n"),
  ("original800-substituted-for-actual3632",canonical),
  ("retained-convolution-name-altered",source.replace(b"fn conv_term_forward(",b"fn conv_term_forward_changed(",1)),
  ("retained-convolution-removed",source.replace(source[source.index(b"fn conv_no_grad_forward("):source.index(b"\nend\n",source.index(b"fn conv_no_grad_forward("))+5],b"",1))):
  assert mutant!=source
  try:C.verify(mutant,bind)
  except(ValueError,AssertionError)as error:controls.append(dict(name=label,rejected=True,error=str(error)))
  else:raise ValueError("whole source inverse negative accepted: "+label)
 for path,raw in list(values.items()):assert bind(path,pin(raw)["sha256"])==raw
 assert check_package(args.expected_source_lock_sha256)==lock
 assert audit==dict(process_attempts=0,Torch_import_attempts=0)
 args.output.mkdir(parents=True,exist_ok=False)
 (args.output/"canonical800.hepta").write_bytes(canonical)
 report=dict(schema="heptatorch.original35.retained800-whole-source-inverse-actual.v1",
  status="PASS_COMPLETE_RETAINED3632_TO3836_TO3700_TO3395_TO800_SOURCE_INVERSE_ONLY",
  source=pin(source),canonical=pin(canonical),callback=pin(callback_raw),source_lock=lock,
  source_inverse=proof,negative_controls=controls,inputs=records,all_inputs_unchanged=True,pure_audit=audit,
  compiler_executed=False,native_executed=False,Torch_executed=False,original35_qualified=False,
  same_image_F64_1124_1175_qualified=False,original14_Owner_qualified=False,full_pytorch_rewrite_complete=False)
 save(args.output/"report.json",report)
 print(json.dumps({key:report[key]for key in("status","source","canonical","callback","pure_audit")}
                  |dict(negative_controls=len(controls),complete_inputs=len(records)),sort_keys=True))
if __name__=="__main__":main()
