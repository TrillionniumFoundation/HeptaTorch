#!/usr/bin/env python3
"""Local stdlib checks of v4 byte inverses, AST, last uses and JSON I/O cost only."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys,time
BASE=Path("/dev/shm/scope_ms161_v4")
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(path,pin):
 b=path.read_bytes();assert sha(b)==pin,(str(path),sha(b),pin);return b
def sample():
 unit=['dict',[[['str','definitions'],['set',[['str','v%05d'%n]for n in range(12)]]],[['str','blocks'],['list',[[ 'dict',[[['str','name'],['str','b%03d'%n]],[['str','instructions'],['list',[[ 'tuple',[[ 'str','x'],['str','u64'],['int',k]]]for k in range(8)]]]]]for n in range(5)]]]]]
 return {'schema':'typed-python-diagnostic.v1','outcomes':[{'ordinal':i,'parser':unit,'whole_roundtrip':True,'refusals':[{'gate':'source','error':'identity'}]}for i in range(500)]}
def function_bytes(source):
 text=source.decode();lines=text.splitlines(keepends=True);tree=ast.parse(source)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()for n in tree.body if isinstance(n,ast.FunctionDef)}
def main():
 out=BASE/"local-final-static-cost-review";out.mkdir()
 current=raw(BASE/"controller_v4_final.py","5882b87e4fe54a179352a6716edf04af4aa708f47465a333647fa29a2ad2bb94")
 d=json.loads(raw(BASE/"controller_derivation_v4_final.json","d2f0820657e9e4226b2f8c0cf66f22d94394ffaa2d09b516c85f6946e83747fb"))
 old=raw(BASE/"controller_cancelled_v3.py","dbf48e016f30a559af056ff08af8958c0cb82576cc638cca439310302417f2df")
 assert current==d["derived_complete_text"].encode()
 middle=d["original_complete_text"].encode()
 for i,e in enumerate(d["edits"]):
  b=e["before"].encode();a=e["after"].encode();assert e["count"]==1 and middle.count(b)==1;middle=middle.replace(b,a,1)
  if i==56:assert middle==old
 assert middle==current
 back=current
 for e in reversed(d["edits"]):
  b=e["before"].encode();a=e["after"].encode();assert back.count(a)==1;back=back.replace(a,b,1)
 assert back==d["original_complete_text"].encode()
 tree=ast.parse(current);oldtree=ast.parse(old);mainbody=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
 oldf=function_bytes(old);newf=function_bytes(current);unchanged=[name for name in oldf if oldf[name]==newf[name]]
 assert unchanged==["need","sha","read","write","load","deny","module_inverse"],unchanged
 oldneeds=[ast.dump(n,include_attributes=False)for n in ast.walk(oldtree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"]
 newneeds=[ast.dump(n,include_attributes=False)for n in ast.walk(tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"]
 removed=[n for n in oldneeds if n not in newneeds]
 assert len(removed)==1 and "all physical inputs unchanged"in removed[0],removed
 lifetime=[]
 for n in ast.walk(mainbody):
  if isinstance(n,ast.Delete):
   for target in n.targets:
    assert isinstance(target,ast.Name)
    later=[x.lineno for x in ast.walk(mainbody)if isinstance(x,ast.Name)and x.id==target.id and isinstance(x.ctx,ast.Load)and x.lineno>n.lineno]
    assert not later,(target.id,n.lineno,later)
    lifetime.append({"name":target.id,"delete_line":n.lineno,"no_later_load":True})
 mods=json.loads((BASE/"module_verification_v4.json").read_bytes())
 rows=[]
 for name,row in mods["files"].items():
  b=row["text"].encode();assert len(b)==row["bytes"]and sha(b)==row["sha256"];ast.parse(b)
  rows.append({"name":name,"bytes":len(b),"sha256":sha(b)})
 assert mods["files"]["source_controls.py"]["text"].encode()==raw(BASE/"source_controls_cancelled_v3.py","3f997e78436021c0fa47020450cdcb88e27f250f1c583627888f20b1a08685ce")
 controls=raw(BASE/"local-canonical-controls-final-v2/report.json","502e60e8faab57174d8219e16786b9bfc73c35a5c1b58934f6d9d728994d0228")
 cc=json.loads(controls);assert cc["positive_cases"]==27 and cc["refused_cases"]==21 and cc["semantic_serialization_mutants"]==6
 helper=raw(BASE/"bounded_source_evidence_final_v2.py","229a384751fd4b6a921f94ddb987a5469175b7166dc19b45dec63b2c8a071f19");ast.parse(helper)
 assert cc["helper_sha256"]==sha(helper)
 spec=importlib.util.spec_from_file_location("bounded_final_cost",BASE/"bounded_source_evidence_final_v2.py");io=importlib.util.module_from_spec(spec);spec.loader.exec_module(io)
 io.configure(out,{})
 value=sample();start=time.monotonic();expected=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();old_seconds=time.monotonic()-start
 assert len(expected)==13949455 and sha(expected)=="92a66c5d69440969a67268390432f08584bc44e385c83806cf891caa0bbd9e59"
 start=time.monotonic();io.dump(out/"bounded.json",value);dump_seconds=time.monotonic()-start;assert(out/"bounded.json").read_bytes()==expected
 start=time.monotonic();fragment=io.copy_report(out/"copy.json",out/"bounded.json",value);copy_seconds=time.monotonic()-start;assert(out/"copy.json").read_bytes()==expected
 start=time.monotonic();io.dump_object(out/"parent.json",{"record":fragment,"empty":{}});parent_seconds=time.monotonic()-start
 assert(out/"parent.json").read_bytes()==(json.dumps({"record":value,"empty":{}},sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 report=dict(schema="heptatorch.masked-scatter161.source-v4-local-static-review.v1",status="PASS_LOCAL_STDLIB_INVERSE_AST_CANONICAL_IO_ONLY",python=sys.version,controller=dict(bytes=len(current),sha256=sha(current),full_ancestor_edits=len(d["edits"]),cancelled_v3_prefix_edits=57,new_edits=len(d["edits"])-57,whole_forward=True,whole_inverse=True,unchanged_complete_functions=unchanged,removed_original_need_calls=removed,streamed_recheck_preserves_full_hash_length_mode_regular_file_and_stability=True),source_controls_byte_identical=True,AST=rows,last_use_releases=lifetime,canonical_controls_report=dict(bytes=len(controls),sha256=sha(controls),positive_cases=cc["positive_cases"],refused_cases=cc["refused_cases"],mutants=cc["semantic_serialization_mutants"]),local_cost=dict(sample_kind="constructed typed-like JSON; not actual127 diagnostic bodies",sample_bytes=len(expected),sample_sha256=sha(expected),original_encode_seconds=old_seconds,bounded_dump_seconds=dump_seconds,current_value_exact_duplicate_seconds=copy_seconds,complete_parent_embedding_seconds=parent_seconds,helper_sha256=sha(helper),counters=dict(io.COUNTS),all_complete_bytes_equal=True,remote_600_second_completion_claimed=False),H_SOURCE_executed=False,compiler_executed=False,Tensor_executed=False,reference_executed=False,resource_limits_changed=False)
 content=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();(out/"report.json").write_bytes(content)
 print(json.dumps(dict(status=report["status"],report=str(out/"report.json"),bytes=len(content),sha256=sha(content),controller_edits=len(d["edits"]),last_use_releases=len(lifetime),local_cost=report["local_cost"]),sort_keys=True,allow_nan=False),flush=True)
if __name__=="__main__":main()
