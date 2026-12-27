import ast,hashlib,json,pathlib,sys,traceback,types
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):
 return (json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
payload=json.loads("".join(sys.argv[1:]))
root=pathlib.Path(payload["root"])
root.mkdir(exist_ok=False)
for name,row in payload["files"].items():
 raw=row["text"].encode("utf-8")
 assert pin(raw)==row["pin"],name
 path=root/name
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
(root/"REQUEST.json").write_bytes(enc({"schema":"r47.half-saved-query.readonly-verification-request.v1","files":{n:r["pin"] for n,r in payload["files"].items()},"root":str(root),"native_executed":False,"original_source_gate_executed":False}))
try:
 for name in ("TRANSFORM.py","VERIFY.py","QUERY_MODEL.py"):
  src=(root/name).read_bytes()
  ast.parse(src,filename=name)
  compile(src,name,"exec")
 V=types.ModuleType("independent_query_verify")
 exec(compile((root/"VERIFY.py").read_bytes(),"VERIFY.py","exec"),V.__dict__)
 M=types.ModuleType("bounded_query_model")
 exec(compile((root/"QUERY_MODEL.py").read_bytes(),"QUERY_MODEL.py","exec"),M.__dict__)
 spec=(root/"SPEC.json").read_bytes();ev=(root/"SOURCE_EVIDENCE.json").read_bytes()
 result=V.verify(spec,ev)
 modeled=M.verify(V,spec,ev,(root/"ACTUAL_CASE397_CENSUS.json").read_bytes())
 (root/"SOURCE_STRUCTURE_REPORT.json").write_bytes(enc(result))
 (root/"BOUNDED_MODEL_REPORT.json").write_bytes(enc(modeled))
 p=pathlib.Path("/home/qq/HeptaTorch-work/r47-status9-leaf-census-original318-numeric-v1/prepared-v1/native/canonical/DIFFERENCES.json")
 raw=p.read_bytes()
 assert pin(raw)=={"bytes":81646,"sha256":"817c754d25722377250bb379e8ec0a1b1d33e958356abc572764027c727665a4"}
 d=json.loads(raw);assert len(d)==1
 (root/"ORIGINAL_DIFFERENCES.json").write_bytes(raw)
 selected={"case":d[0]["case"],"fields":d[0]["fields"],"source":{"path":str(p),**pin(raw)}}
 (root/"ORIGINAL_CASE397_FIELDS.json").write_bytes(enc(selected))
 report={"schema":"r47.half-saved-query.independent-readonly-report.v1","status":"PASS_SOURCE_STRUCTURE_AND_BOUNDED_MODEL_ONLY","source_structure":result,"bounded_model_summary":{k:v for k,v in modeled.items() if k!="rows"},"original_difference":{"case":d[0]["case"],"fields":len(d[0]["fields"])},"files":{p.name:{"path":str(p),**pin(p.read_bytes())} for p in root.iterdir() if p.is_file()},"native_executed":False,"original_source_gate_executed":False}
 (root/"REPORT.json").write_bytes(enc(report))
 print(json.dumps({"status":report["status"],"report":{"path":str(root/"REPORT.json"),**pin(enc(report))},"structure":result,"bounded":report["bounded_model_summary"],"original_fields_count":len(d[0]["fields"])}),flush=True)
except BaseException as exc:
 failure={"schema":"r47.half-saved-query.independent-readonly-failure.v1","exception":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc(),"native_executed":False,"original_source_gate_executed":False}
 (root/"FAILURE.json").write_bytes(enc(failure))
 print(json.dumps(failure),file=sys.stderr,flush=True)
 raise
