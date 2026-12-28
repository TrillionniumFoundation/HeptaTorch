"""Portable exact source reconstruction of the frozen alpha-block capacity layer.
The original SOURCE/B/T/C remain byte-identical. No compiler or native is run.
"""
import argparse,base64,copy,hashlib,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
FIXED=json.loads(r'''{"original/BLOCK_ALPHA.py":{"bytes":4644,"sha256":"3fd45e6cb0a659f329536ee48f93b6afced92fb73c518009e4838f3e50617cad"},"original/BLOCK_CONTROLS.py":{"bytes":2960,"sha256":"34d0f68ce6a24139fc4c2dd2fcae08678effabd1f1bc2217408ea451c571fa47"},"original/BLOCK_TRANSFORM.py":{"bytes":3307,"sha256":"cbeba4f307f1a7accb946d7c88ebbeb196133837c88d0142ef0141c36c43c283"},"original/COMMON_SOURCE.original.py":{"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"},"original/EXCLUSIONS.json":{"bytes":1136,"sha256":"67eea1a503b1f24cf3a8bb516c3ae5d3ec75fb070b511e0b2bae0b006845cad6"},"original/FIXED_INPUTS.json":{"bytes":1352,"sha256":"610b4eff12b70a279f04bfa8cf6b3fbfccc46df4720d7759be39a18c8cfb1d4e"},"original/NATIVE_SSA_CAPACITY_GUARD.py":{"bytes":3996,"sha256":"20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"},"original/SOURCE.py":{"bytes":14166,"sha256":"a22240c90adef5dfb5cbeb0dce0c7124c506a495793c74aaa930bf96b31b0815"},"original/SSA_CHECK.original.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},"original/SSA_DECLARATION_UNIQUENESS.py":{"bytes":6089,"sha256":"327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"},"original/SSA_PROFILE.json":{"bytes":12361,"sha256":"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"},"original/CONTROL_MANIFEST.json":{"bytes":1617,"sha256":"a3b570e7700c0a70e666996cad9db3a559bf1d46f2979f0005b5817361b24135"},"PARENT_SOURCE_INDEX.json":{"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"},"EXPECTED_SOURCE_INDEX.json":{"bytes":36876,"sha256":"fb1b2ab346a28937d548a711aa8249904ac05b1df814f8efd65e035d58eebd50"},"records/original-source/HANDOFF.json":{"bytes":11596,"sha256":"0ae97954e8de37aa998526e75f9b800ceba03374af1ed43fdd717043677f7d64"},"records/original-source/REPORT.json":{"bytes":51724,"sha256":"abf1edaad14a055d45f9a753af5b13fad6ccfa8700dfa190ef5c9f11af68ed85"},"evidence/COMPLETE_TYPED_BLOCK_RELATIONS.json.zlib.base64":{"bytes":863901,"sha256":"9174895edef6a07285de15c78908c11cd5b9d7719860bfc6decca7fe9a9558a6"}}''')
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
STATUS="PASS_PORTABLE_ALPHA_BLOCK_CAPACITY_SOURCE_ONLY"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(p):return {k:p[k]for k in ("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def project_index(actual,fixed):
 need(set(actual)==set(fixed),"exact index fields")
 result=copy.deepcopy(actual);changes=[]
 for group,directory,count in GROUPS:
  need(len(actual[group])==len(fixed[group])==count and set(actual[group])==set(fixed[group]),"complete index group")
  for name,row in actual[group].items():
   need(set(row)==set(fixed[group][name]) and isinstance(row["path"],str) and P(row["path"]).is_absolute(),"explicit index file locator")
   changes.append({"field":[group,name,"path"],"actual":row["path"],"frozen":fixed[group][name]["path"]})
   result[group][name]["path"]=fixed[group][name]["path"]
 need(set(actual["parent_index"])==set(fixed["parent_index"]) and isinstance(actual["parent_index"]["path"],str) and P(actual["parent_index"]["path"]).is_absolute(),"explicit provenance locator")
 changes.append({"field":["parent_index","path"],"actual":actual["parent_index"]["path"],"frozen":fixed["parent_index"]["path"]})
 result["parent_index"]["path"]=fixed["parent_index"]["path"]
 need(result==fixed,"all nonlocator index fields identical")
 return changes
def controls(fixed):
 checks=[]
 for name,mutate in (
  ("source_digest",lambda x:x["source82"][next(iter(x["source82"]))].update(sha256="0"*64)),
  ("missing_client",lambda x:x["client14"].pop(next(iter(x["client14"])))),
  ("instruction_count",lambda x:x.update(instructions=x["instructions"]+1)),
  ("parent_digest",lambda x:x["parent_index"].update(sha256="0"*64)),
  ("limit",lambda x:x["limits"].update(image_bytes=x["limits"]["image_bytes"]+4096))):
  changed=copy.deepcopy(fixed);mutate(changed)
  try:project_index(changed,fixed)
  except ValueError:checks.append({"name":name,"rejected":True})
  else:raise ValueError("locator projection accepted "+name)
 positive=copy.deepcopy(fixed)
 for group,_,_ in GROUPS:
  for n,row in positive[group].items():row["path"]="/explicit-relocation/"+group+"/"+n
 positive["parent_index"]["path"]="/explicit-relocation/parent.json"
 need(len(project_index(positive,fixed))==111,"exact111 locator fields")
 return checks
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B without optimization")
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 common=(here/"original/COMMON_SOURCE.original.py").read_bytes()
 need(pin(common)==FIXED["original/COMMON_SOURCE.original.py"],"fixed common source")
 U=types.ModuleType("_portable_alpha_common");U.__file__=str(here/"original/COMMON_SOURCE.original.py")
 exec(compile(common,U.__file__,"exec"),U.__dict__)
 need(base.is_dir() and not out.exists() and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh isolated output")
 R={"schema":"r47.alpha-block-capacity.portable-source-report.v1","status":"STARTING","started_time_ns":time.time_ns(),"compiler_executed":False,"native_executed":False,"Torch_executed":False,"actual_cold":None,"actual_native":None,"full_SOURCE_admission":None}
 raw={};before={};bindings=[];input_raw=None
 try:
  for n,e in FIXED.items():
   raw[n]=U.read(here/U.relative(n));need(pin(raw[n])==e,"fixed complete package input "+n)
  frozen=parse(raw["PARENT_SOURCE_INDEX.json"]);expected=parse(raw["EXPECTED_SOURCE_INDEX.json"])
  need(pin(raw["PARENT_SOURCE_INDEX.json"])=={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"},"original41fa")
  need(pin(raw["EXPECTED_SOURCE_INDEX.json"])=={"bytes":36876,"sha256":"fb1b2ab346a28937d548a711aa8249904ac05b1df814f8efd65e035d58eebd50"},"originalfb1b")
  input_raw=U.read(ip);actual=parse(input_raw);parent_projection=project_index(actual,frozen);negative=controls(frozen)
  for group,directory,count in GROUPS:
   root=base/directory
   need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(frozen[group]),"exact actual assembly membership")
   before[group]={}
   for n,row in frozen[group].items():
    b=U.read(root/U.relative(n));need(pin(b)==ident(row)==ident(actual[group][n]),"all110 actual parent content")
    bindings.append({"role":group,"member":n,"index_path":actual[group][n]["path"],"actual_path":str(root/U.relative(n)),"identity":pin(b)})
    before[group][n]=b
  h=parse(raw["records/original-source/HANDOFF.json"]);rp=h["block_relation_proof"]
  encoded=raw["evidence/COMPLETE_TYPED_BLOCK_RELATIONS.json.zlib.base64"]
  need(encoded.endswith(b"\n") and b"\n"not in encoded[:-1],"complete single-line base64 archive")
  packed=base64.b64decode(encoded[:-1],validate=True);need(pin(packed)==ident(rp["file"]),"whole original compressed relation")
  relation=zlib.decompress(packed);need(pin(relation)==rp["decoded"],"whole original decoded relation")
  relation_obj=parse(relation);need(len(relation_obj["functions"])==272,"all272 whole function relations")
  source_path=here/"original/SOURCE.py"
  S=types.ModuleType("_frozen_alpha_source");S.__file__=str(source_path);sys.modules[S.__name__]=S
  exec(compile(raw["original/SOURCE.py"],S.__file__,"exec"),S.__dict__)
  argv=[str(source_path),"--base-assembly",str(base),"--base-index",str(here/"PARENT_SOURCE_INDEX.json"),"--output",str(out)]
  saved=sys.argv
  try:sys.argv=argv;code=S.main()
  finally:sys.argv=saved
  need(code==0,"original unchanged SOURCE gate succeeded")
  original_report_raw=U.read(out/"REPORT.json");original_report=parse(original_report_raw)
  need(original_report["status"]=="PASS_ALPHA_EQUIVALENT_BLOCK_CAPACITY_SOURCE_ONLY","original source report status")
  need(original_report["all64_original14_passed"] and original_report["all_functions_and64_native_ssa_passed"] and original_report["all_declarations_unique"],"original64/14/SSA")
  need(original_report["complete82_forward_inverse"] and original_report["complete28_forward_inverse"] and original_report["negative_controls"]==11,"original inverses and controls")
  ixraw=U.read(out/"STATIC_SOURCE_INDEX.json");candidate=parse(ixraw)
  output_projection=project_index(candidate,expected);after={}
  for group,directory,count in GROUPS:
   root=out/"candidate"/directory
   need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected[group]),"whole output member set")
   after[group]={}
   for n,row in candidate[group].items():
    need(P(row["path"])==root/U.relative(n),"actual output file locator")
    b=U.read(row["path"]);need(pin(b)==ident(row)==ident(expected[group][n]),"all110 exact frozen output bytes")
    after[group][n]=b
  actual_relation=original_report["block_relation_proof"]
  pb=U.read(actual_relation["file"]["path"]);need(pin(pb)==ident(actual_relation["file"]),"new complete relation archive")
  rb=zlib.decompress(pb);need(pin(rb)==actual_relation["decoded"] and rb==relation,"all272 original whole-body relations unchanged")
  iv=original_report["full_source_inverse"];packed_inverse=U.read(iv["file"]["path"]);need(pin(packed_inverse)==ident(iv["file"]),"complete110 inverse file")
  inverse_raw=zlib.decompress(packed_inverse);need(pin(inverse_raw)==iv["decoded"],"complete110 inverse decoded identity")
  inverse=parse(inverse_raw);need(inverse["schema"]=="r47.alpha-block-capacity.complete110-inverse.v1" and inverse["whole_forward_inverse"],"original complete inverse schema")
  need(inverse["before_index"]==frozen and inverse["after_index"]==candidate,"original exact inverse endpoints")
  for group,_,count in GROUPS:
   need(set(inverse["groups"][group])==set(frozen[group]) and len(inverse["groups"][group])==count,"complete inverse group")
   for n,row in inverse["groups"][group].items():
    need(row["before_utf8"].encode()==before[group][n] and row["after_utf8"].encode()==after[group][n],"every inverse whole member")
    need(row["before"]==pin(before[group][n]) and row["after"]==pin(after[group][n]),"every inverse endpoint identity")
  original_summary=parse(raw["records/original-source/REPORT.json"])
  for key in ("counts_before","counts_after","changed_functions","changed_units","changed_files","blocks_removed","typed_block_relations","excluded_functions","unchanged_function_count","native_ssa_counts","negative_controls","limits"):
   need(original_report[key]==original_summary[key],"exact original source result "+key)
  need(U.read(ip)==input_raw,"actual input index unchanged")
  for group,directory,count in GROUPS:
   for n,b in before[group].items():need(U.read(base/directory/U.relative(n))==b,"all110 parent files unchanged")
  for n,b in raw.items():need(U.read(here/U.relative(n))==b,"all original controls unchanged")
  proof={"schema":"r47.alpha-block-capacity.explicit-path-projection.v1","actual_parent_index":{"path":str(ip),**pin(input_raw)},"frozen_parent_index":pin(raw["PARENT_SOURCE_INDEX.json"]),"frozen_result_index":pin(raw["EXPECTED_SOURCE_INDEX.json"]),"parent_locator_projection":parent_projection,"parent_content_bindings":bindings,"output_locator_projection":output_projection,"all110_parent_exact":True,"all110_result_exact":True,"all_nonlocator_fields_identical":True,"original_SOURCE_B_T_C_unchanged":True,"projection_negative_controls":negative,"original_controls":FIXED}
  proof_pin=U.write(out/"PORTABLE_PATH_PROJECTION.json",proof)
  R.update(status=STATUS,source_index={"path":str(out/"STATIC_SOURCE_INDEX.json"),**pin(ixraw)},assembly=str(out/"candidate"),original_source_report={"path":str(out/"REPORT.json"),**pin(original_report_raw)},original_source_command=argv,path_projection=proof_pin,full_source_inverse=iv,block_relation_proof=actual_relation,complete_parent_files=110,complete_result_files=110,all110_parent_unchanged=True,all110_equal_frozen_result=True,original_controls_unchanged=True,original_source_counts=original_report["counts_after"],projection_negative_controls=len(negative),actual_parent_index={"path":str(ip),**pin(input_raw)})
 except BaseException as e:
  R.update(status="FAIL_PORTABLE_ALPHA_BLOCK_CAPACITY_SOURCE_ONLY",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
 finally:
  if not out.exists():out.mkdir(parents=True)
  R["finished_time_ns"]=time.time_ns();rr=U.write(out/"PORTABLE_REPORT.json",R)
  hp=U.write(out/"PORTABLE_HANDOFF.json",{"schema":"r47.alpha-block-capacity.portable-handoff.v1","status":R["status"],"report":rr,"source_index":R.get("source_index"),"assembly":R.get("assembly"),"path_projection":R.get("path_projection"),"original_source_report":R.get("original_source_report"),"actual_cold":None,"actual_native":None})
  print(json.dumps({"status":R["status"],"handoff":hp},sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
