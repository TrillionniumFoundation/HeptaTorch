#!/usr/bin/env python3
"""Original real25-frame/26 corruptions and current reader identity. SOURCE only, no current transport claim."""
from pathlib import Path
import ast,json,hashlib,importlib.util,sys
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_i64_dims_singleton_role7_pure_v3"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name,pin):
 raw=path.read_bytes();need(sha(raw)==pin,"whole original control source")
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def check(output,s,c):
 old=load(ORIGINAL/"source_controls.py","current1433_original1411_transport26","d972116b03dd25401b19aaa8015b8620e774ee3e76d7cd3fd65267a16831f9e1")
 original=old.check(output)
 need(original["negative_transport_controls"]==26 and original["actual_transport_initialization_positive"]==1 and original["actual_complete_transport_rows"]==25 and original["frames_consumed"]==0 and original["native_or_Torch_executed"]is False,"all original actual receipt corruption controls, initialization only")
 physical=load(HERE/"physical_replay.py","current1433_exact_physical_reader",c["local_inputs"]["physical_replay.py"])
 need(physical.SOURCE==s.SOURCE_SHA and physical.NATIVE==s.NATIVE_SHA,"current1433 literal source/image from independent admission")
 before=(ORIGINAL/"physical_replay.py").read_bytes();after=(HERE/"physical_replay.py").read_bytes()
 need(sha(before)=="ebaa53341267aaeec6ee3106059ed04caeb6061eb224ab98be537d99e6d46805","entire corrected physical reader")
 for a,b in((s.SOURCE_SHA,"2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668"),(s.NATIVE_SHA,"2716f32f2d4d256d90eb748b97c707db58c22ba0021be14e94811749d4ba625e")):
  need(after.count(a.encode())==1,"exact literal changed once");after=after.replace(a.encode(),b.encode())
 need(after==before,"entire frame/Owner/PID/EOF/phase/rollback replay code unchanged")
 reader=s.load(HERE/"read_record.py","current1433_current_reader",c["local_inputs"]["read_record.py"])
 boot=reader.boot(s.sha(s.read(HERE/"source-contract.json")))
 need(boot.SOURCE_SHA==s.SOURCE_SHA and boot.NATIVE_SHA==s.NATIVE_SHA,"actual reader boot binds same current contract")
 tree=ast.parse(s.read(HERE/"read_record.py"))
 expected=ast.parse('s.need(lib.SOURCE==s.SOURCE_SHA and lib.NATIVE==s.NATIVE_SHA,"physical replay source/image equal the actual current1433 admitted contract")').body[0]
 need(sum(ast.dump(n)==ast.dump(expected)for n in ast.walk(tree))==1,"reader checks exact physical identity before first recorded frame")
 return dict(status="PASS_CURRENT1433_READER_WHOLE_INVERSE_AND_ORIGINAL_REAL26_TRANSPORT_REFUSALS_ONLY",original_actual_1411_transport_controls=original,current1433_identity_checks=True,whole_physical_reader_inverse=True,current1433_native_executed=False,current1433_frames_consumed=0,original1411_qualification_transferred=False)
