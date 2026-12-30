import hashlib,json,pathlib,types
P=pathlib.Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge");D=P/"query-unified-v1";E=D/"prepared";F=D/"fixture/current"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def module(n,b):
 m=types.ModuleType(n);m.__file__="/immutable/unified/full-inverse/"+n;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
I=module("integration.py",(E/"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py").read_bytes())
source=json.loads((F/"SOURCE_INDEX.prepared.json").read_bytes());origin=json.loads((F/"ORIGIN_SOURCE_INDEX.prepared.json").read_bytes())
groups={g:{n:(F/"candidate"/("canonical-client14"if g=="canonical_client14"else g)/n).read_bytes()for n in source[g]}for g,_ in I.GROUPS}
packet=json.loads((E/"PAGE_CURSOR_QUERY_INPUTS.json").read_bytes());page=packet["page_inputs"];root=json.loads((D/"INTEGRATION_PREPARATION.json").read_bytes())["query_root"]
raw={}
for n,r in page.items():
 if n in("integration","fixtures"):continue
 b=(E/r["path"][len(root)+1:]).read_bytes();assert pin(b)=={k:r[k]for k in("bytes","sha256")}==I.K[n];raw[n]=b
M=module("original_builder.py",groups["source82"]["tools/current_runtime/build.py"]);current=M.parse_source(groups["source82"][I.RP])
parent,restored,relation,derivation,controls=I.full_inverse(groups,origin,source,raw,page,current)
assert len(controls)==12 and all(r["rejected"]for r in controls)
parsed=M.parse_source(restored["source82"][I.RP]);assert (len(parsed["definitions"]),parsed["blocks"],parsed["instructions"])==(4470,44356,211317)
assert current["signatures"]==parsed["signatures"]and [n for n in sorted(current["definitions"])if current["definitions"][n]!=parsed["definitions"][n]]==[I.TARGET]
virtual=pathlib.Path("/complete-unified-target-before-source")
manifest=json.loads(restored["source82"][I.MP])
def bound(p,sha):
 b=restored["source82"]["tools/current_runtime/source/"+str(p.relative_to(virtual))];assert pin(b)["sha256"]==sha;return b
_,units,summary=M.check_sources(manifest,virtual,bound);assert len(units)==64 and summary["functions"]==4470 and summary["blocks"]==44356 and summary["instructions"]==211317
report=dict(schema="r54.unified-query.full-current-target-inverse-local-check.v1",status="PASS_ALL110_TARGET_ONLY_INVERSE_AND_ORIGINAL64_BUILDER",integration=pin((E/"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py").read_bytes()),full110_inverse=relation,deterministic_factory_proof=pin(enc(derivation)),baseline=pin(restored["source82"][I.RP]),original64_summary=summary,all4470_signatures_equal=True,only_one_whole_runtime_function_changed=True,all28_client_bytes_equal=all(groups[g]==restored[g]for g in("client14","canonical_client14")),original12_factory_refusals=controls,H_executed=False,model_executed=False,full_SOURCE_admission=None)
(D/"TARGET_INVERSE_LOCAL_CHECK.json").write_bytes(enc(report))
print(json.dumps(dict(status=report["status"],report=pin(enc(report)),baseline=report["baseline"],refusals=len(controls)),sort_keys=True))
