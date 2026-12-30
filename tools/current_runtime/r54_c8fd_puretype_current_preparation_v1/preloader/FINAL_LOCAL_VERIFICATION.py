import ast,base64,difflib,hashlib,json,lzma
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole_inverse(before,after):
 current=before;edits=[]
 a=before.decode();b=after.decode()
 for tag,i,j,k,l in reversed(difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes()):
  if tag=="equal":continue
  offset=len(a[:i].encode());old=a[i:j].encode();new=b[k:l].encode();need(current[offset:offset+len(old)]==old,"whole checker forward span")
  result=current[:offset]+new+current[offset+len(old):]
  edits.append(dict(offset=offset,before=old.decode(),after=new.decode(),whole_before=pin(current),whole_after=pin(result)));current=result
 need(current==after,"whole checker final bytes")
 for e in edits[::-1]:
  need(pin(current)==e["whole_after"],"whole checker reverse after");offset=e["offset"];new=e["after"].encode();old=e["before"].encode()
  need(current[offset:offset+len(new)]==new,"whole checker reverse span");current=current[:offset]+old+current[offset+len(new):];need(pin(current)==e["whole_before"],"whole checker reverse before")
 need(current==before,"whole checker original restored")
 return dict(schema="r54.c8fd.puretype-preloader-local-negative-coverage-inverse.v1",before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,whole_forward_equal=True,whole_reverse_equal=True,production_controller_changed=False)
def main():
 code=(HERE/"PRELOAD_EXACT19.py").read_bytes();prior=(HERE/"ORIGINAL_MATERIALIZER.py").read_bytes();inverse=json.loads((HERE/"PRELOADER_WHOLE_INVERSE.json").read_bytes())
 value=prior
 for e in inverse["edits"]:
  need(pin(value)==e["whole_before"],"whole production before");offset=e["offset"];old=e["before"].encode();new=e["after"].encode();need(value[offset:offset+len(old)]==old,"exact production forward span")
  value=value[:offset]+new+value[offset+len(old):];need(pin(value)==e["whole_after"],"whole production after")
 need(value==code,"full production forward equality")
 for e in inverse["edits"][::-1]:
  offset=e["offset"];old=e["before"].encode();new=e["after"].encode();need(value[offset:offset+len(new)]==new,"exact production reverse span");value=value[:offset]+old+value[offset+len(new):];need(pin(value)==e["whole_before"],"whole production reverse hash")
 need(value==prior,"full production reverse equality")
 olddefs={n.name:ast.get_source_segment(prior.decode(),n)for n in ast.parse(prior).body if isinstance(n,ast.FunctionDef)}
 newdefs={n.name:ast.get_source_segment(code.decode(),n)for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
 need(len(olddefs)==9 and all(newdefs.get(k)==v for k,v in olddefs.items()),"all nine complete original helper bodies")
 qr=(HERE/"PRELOAD_REQUEST.ready.json").read_bytes();q=json.loads(qr);lr=(HERE/"PRELOAD_LAUNCH.ready.json").read_bytes();launch=json.loads(lr)
 need(q["controller"]==pin(code)and launch["stdin"].encode()==qr and launch["args"]==["-I","-S","-B","-c",code.decode()],"complete exact control and stdin launch")
 need(launch["host"]=="ai395"and launch["executable"]=="/usr/bin/python3"and launch["memory_max_bytes"]==268435456 and launch["timeout_seconds"]==35 and launch["nice"]==19,"unchanged outer budget")
 need(not any("quota"in k.lower()for k in launch),"no CPU quota setting")
 need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_bytes=268435456,nice=19),"unchanged inner budget")
 b64=q["payload"]["base64"].encode("ascii");need(b64==(HERE/"PAYLOAD.base64").read_bytes(),"complete frozen base64 bytes")
 compressed=base64.b64decode(b64,validate=True);d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=67108864);raw=d.decompress(compressed,max_length=10886550)
 need(d.eof and not d.unused_data and pin(compressed)==q["payload"]["compressed"]and pin(raw)==q["payload"]["decoded"],"complete original single XZ stream")
 manifest=json.loads(raw);need(enc(manifest)==raw and len(manifest["files"])==19,"whole canonical original manifest")
 source=HERE.parent/"type54-static"/"prepared-route";rows=[]
 for row in manifest["files"]:
  name=row["name"];data=(source/name).read_bytes()if name=="INSTALL.py"else json.loads((source/(name+".json")).read_bytes())["whole_utf8"].encode()
  need(row["text"].encode()==data and pin(data)=={k:row[k]for k in("bytes","sha256")},"complete original exact input "+name);rows.append(dict(name=name,**pin(data)))
 need(sum(r["bytes"]for r in rows)==8383512,"full exact nineteen-byte population")
 positive=json.loads((HERE/"LOCAL_POSITIVE_RESULT.json").read_bytes());neg=json.loads((HERE/"LOCAL_NEGATIVE_RESULT.json").read_bytes());complete=json.loads((HERE/"LOCAL_COMPLETE_CHECKS.json").read_bytes());initial=json.loads((HERE/"LOCAL_NEGATIVE_RESULT.initial.json").read_bytes())
 need(positive["total_bytes"]==8383512 and complete["positive"]==1 and complete["negative"]==22 and neg["negative"]==21,"actual local test populations")
 need(all(x["intended_rejection_stage_verified"]for x in neg["results"]),"all twenty-one intended rejection sites")
 early=[x["name"]for x in initial["results"]if x["error"]["text"]=="bounded full input request"]
 coverage=dict(schema="r54.c8fd.puretype-preloader-local-negative-coverage-correction.v1",initial_report=pin((HERE/"LOCAL_NEGATIVE_RESULT.initial.json").read_bytes()),initial_generic_refusals=21,initial_cases_rejected_by_outer_request_bound=early,initial_interior_gates_proven=False,correction="Only local mutant XZ compression changed from preset 0 to preset 3; each mutated request must fit the unchanged one-MiB limit and must fail at its exact declared gate.",production_controller=pin(code),production_controller_unchanged=True,production_request_unchanged=True,corrected_report=pin((HERE/"LOCAL_NEGATIVE_RESULT.json").read_bytes()),corrected_intended_gate_refusals=21,full_positive_reused_without_rerun=True,H_processes_executed=0)
 (HERE/"LOCAL_COVERAGE_CORRECTION.json").write_bytes(enc(coverage))
 checker_inverse=whole_inverse((HERE/"CHECK_PRELOADER_LOCAL.initial.py").read_bytes(),(HERE/"CHECK_PRELOADER_LOCAL.py").read_bytes());(HERE/"LOCAL_CHECKER_WHOLE_INVERSE.json").write_bytes(enc(checker_inverse))
 result=dict(schema="r54.c8fd.puretype-preloader-final-local-verification.v1",status="PASS_EXACT_NINETEEN_INPUT_PRELOADER_PREPARATION_ONLY",controller=pin(code),request=pin(qr),launch=pin(lr),production_inverse_steps=len(inverse["edits"]),original_helpers=list(olddefs),all_helpers_whole_equal=True,complete_file_rows=rows,full_file_bytes=8383512,base64=pin(b64),compressed=pin(compressed),decoded=pin(raw),request_stdin_whole_equal=True,local_positive=1,local_refusals=22,all_negative_intended_gates_verified=True,initial_coverage_correction=coverage,checker_inverse_steps=len(checker_inverse["edits"]),original_INSTALL_executed=False,H_process_executed=False,main_changed=False,contract_qualification=None)
 (HERE/"FINAL_LOCAL_VERIFICATION.json").write_bytes(enc(result));print(json.dumps({k:result[k]for k in("status","controller","request","launch","production_inverse_steps","local_positive","local_refusals","all_negative_intended_gates_verified")},sort_keys=True))
if __name__=="__main__":main()
