"""Compose the published public interfaces against one fully bound native build."""
import ast,copy,hashlib,json,sys,types
TN="heptatorch/_tensor.py"
GROUPS=("client14","canonical_client14")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(read,e,name):
 m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def method(raw,cn,mn):
 tree=ast.parse(raw);c=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name==cn];assert len(c)==1
 f=[n for n in c[0].body if isinstance(n,ast.FunctionDef)and n.name==mn];assert len(f)==1;f=f[0]
 lines=raw.decode().splitlines(keepends=True)
 return "".join(lines[min([f.lineno]+[d.lineno for d in f.decorator_list])-1:f.end_lineno]).encode()
def apply(raw,edits,inverse=False):
 for e in(reversed(edits)if inverse else edits):
  a,b=(e["after"],e["before"])if inverse else(e["before"],e["after"])
  a=a.encode();b=b.encode();assert a and raw.count(a)==1
  raw=raw.replace(a,b,1)
 return raw
def inventory(groups):return{g:{n:pin(b)for n,b in group.items()}for g,group in groups.items()}
def method_edit(raw,e):
 assert method(raw,e["class_name"],e["method_name"])==e["before"].encode()
 out=apply(raw,[e]);assert method(out,e["class_name"],e["method_name"])==e["after"].encode()
 assert apply(out,[e],True)==raw
 def projection(b):
  t=ast.parse(b)
  for c in t.body:
   if isinstance(c,ast.ClassDef)and c.name==e["class_name"]:c.body=[f for f in c.body if not(isinstance(f,ast.FunctionDef)and f.name==e["method_name"])]
  return ast.dump(t,include_attributes=False)
 assert projection(raw)==projection(out)
 return out
def compose(read,I,S):
 before={g:{n:read(e)for n,e in I[g].items()}for g in GROUPS};assert all(len(x)==14 for x in before.values())
 D=json.loads(read(S["default_spec"]));DI=json.loads(read(S["default_index"]))
 DP=[dict(before="class MulBackward0(_NativeGradNode):\n    __slots__ = ()\n",after="class MulBackward0(_NativeGradNode):\n    __slots__ = ()\n\nclass ToCopyBackward0(_NativeGradNode):\n    __slots__ = ()\n"),dict(before="    5: MulBackward0,\n",after="    5: MulBackward0,\n    25: ToCopyBackward0,\n")]
 assert D["canonical_public_cast_pairs"]==2 and D["canonical_public_cast_bytes"]==85
 DV=module(read,S["default_verifier"],"_unified_default_verifier");original=read(S["original_int64"])
 pairs=DV.original_pairs(original)
 assert D["original_pairs"]=={n:[dict(before=a.decode(),after=b.decode())for a,b in es]for n,es in pairs.items()}
 default=copy.deepcopy(before)
 default["canonical_client14"][TN]=apply(default["canonical_client14"][TN],DP)
 for g in GROUPS:
  for n,es in D["original_pairs"].items():default[g][n]=apply(default[g][n],es)
 assert default=={g:{n:read(e)for n,e in DI[g].items()}for g in GROUPS}
 restored=copy.deepcopy(default)
 for g in GROUPS:
  for n,es in D["original_pairs"].items():restored[g][n]=apply(restored[g][n],es,True)
 restored["canonical_client14"][TN]=apply(restored["canonical_client14"][TN],DP,True)
 assert restored==before
 GS0=json.loads(read(S["original_graph_spec"]));GS=copy.deepcopy(GS0)
 ge=GS["edits"][TN][1];oldbig=ge["before"];oldafter=ge["after"]
 ge["before"]=apply(oldbig.encode(),DP).decode()
 ge["after"]=apply(oldafter.encode(),[DP[1]]).decode()
 SE=json.loads(read(S["strided_edit"]))
 assert method(before["client14"][TN],"_NativeGradNode","_strided_saved_metadata")==SE["after"]["whole_utf8"].encode()
 assert ge["after"].count(SE["before"]["whole_utf8"])==1
 ge["after"]=ge["after"].replace(SE["before"]["whole_utf8"],SE["after"]["whole_utf8"],1)
 assert ge["after"].count("class ToCopyBackward0(")==1
 reverted=ge["after"].replace(SE["after"]["whole_utf8"],SE["before"]["whole_utf8"],1)
 assert apply(reverted.encode(),[DP[1]],True).decode()==oldafter
 assert apply(ge["before"].encode(),DP,True).decode()==oldbig
 GS["before"]=inventory(default)
 graph=copy.deepcopy(default)
 for n,es in GS["edits"].items():graph["canonical_client14"][n]=apply(graph["canonical_client14"][n],es)
 GS["after"]=inventory(graph)
 alternate=copy.deepcopy(default)
 for g in GROUPS:
  for n,es in D["original_pairs"].items():alternate[g][n]=apply(alternate[g][n],es,True)
 for n,es in GS["edits"].items():alternate["canonical_client14"][n]=apply(alternate["canonical_client14"][n],es)
 for g in GROUPS:
  for n,es in D["original_pairs"].items():alternate[g][n]=apply(alternate[g][n],es)
 assert alternate==graph
 GT=module(read,S["graph_transform"],"_unified_graph_transform");GV=module(read,S["graph_verifier"],"_unified_graph_verifier")
 assert GT.forward(default,GS)==graph and GT.inverse(graph,GS)==default
 gf=GV.verify(default,graph,GS)
 errors=json.loads(read(S["canonical_errors"]));assert len(errors)==2
 final=copy.deepcopy(graph)
 for e in errors:final["canonical_client14"][TN]=method_edit(final["canonical_client14"][TN],e)
 assert method(final["canonical_client14"][TN],"TensorSession","from_bytes")==method(before["client14"][TN],"TensorSession","from_bytes")
 SS=json.loads(read(S["matching_seed_spec"]))
 ST=module(read,S["matching_seed_transform"],"_unified_matching_seed_transform");SV=module(read,S["matching_seed_verifier"],"_unified_matching_seed_verifier")
 initial_matching=final["client14"][TN]
 final["client14"][TN]=ST.apply(initial_matching,SS)
 sf=SV.verify(initial_matching,final["client14"][TN],SS)
 assert ST.inverse(final["client14"][TN],SS)==initial_matching
 CE=json.loads(read(S["canonical_seed"]));final["canonical_client14"][TN]=method_edit(final["canonical_client14"][TN],CE)
 CV=module(read,S["canonical_seed_verifier"],"_unified_canonical_seed_verifier");cf=CV.verify(CE,SS)
 reverse=copy.deepcopy(final)
 reverse["canonical_client14"][TN]=apply(reverse["canonical_client14"][TN],[CE],True)
 reverse["client14"][TN]=ST.inverse(reverse["client14"][TN],SS)
 for e in reversed(errors):reverse["canonical_client14"][TN]=apply(reverse["canonical_client14"][TN],[e],True)
 assert reverse==graph
 reverse=GT.inverse(reverse,GS)
 for g in GROUPS:
  for n,es in D["original_pairs"].items():reverse[g][n]=apply(reverse[g][n],es,True)
 reverse["canonical_client14"][TN]=apply(reverse["canonical_client14"][TN],DP,True)
 assert reverse==before
 for g in GROUPS:
  for n,b in final[g].items():compile(b,n,"exec")
 assert not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
 facts=dict(status="PASS_UNIFIED_DEFAULT_GRAPH_AND_SEED_INTERFACES_STATIC_ONLY",before=inventory(before),default=inventory(default),graph=inventory(graph),after=inventory(final),graph_fact=gf,matching_seed_fact=sf,canonical_seed_fact=cf,all28_complete_forward_inverse=True,canonical_ToCopy_single_class=True,legacy_and_owned_ToCopy25_preserved=True,strided_saved_None_method_exact_matching=True,HIA_source_and_native_unchanged=True,native_executed=False,Torch_executed=False)
 proof=dict(before={g:{n:b.decode()for n,b in x.items()}for g,x in before.items()},default={g:{n:b.decode()for n,b in x.items()}for g,x in default.items()},graph={g:{n:b.decode()for n,b in x.items()}for g,x in graph.items()},after={g:{n:b.decode()for n,b in x.items()}for g,x in final.items()},effective_graph_spec=GS,default_literal_edits=DP,strided_method=SE,canonical_error_methods=errors,canonical_seed_method=CE,matching_seed_spec=SS)
 return final,facts,proof
