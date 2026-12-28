"""Read-only original64 four-function predicates and full41/4 aggregate relation.
No physical SOURCE, model-population or native qualification is created here."""
import copy,hashlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def apply_features(T,raw,rows,reverse=False):
 idx=T.index(raw);spans=[]
 for name,row in rows.items():
  a,z,whole=idx[name];src=row["after"if reverse else"before"];dst=row["before"if reverse else"after"]
  before=src["text"].encode();after=dst["text"].encode()
  need(whole==before and pin(before)==ident(src)and pin(after)==ident(dst),"complete original feature endpoint "+name)
  spans.append((a,z,after))
 pieces=[];cursor=0
 for a,z,after in sorted(spans):
  need(cursor<=a,"disjoint whole feature bodies");pieces.extend((raw[cursor:a],after));cursor=z
 pieces.append(raw[cursor:]);return b"".join(pieces)
def verify(B,T,S,S41,runtime,units,manifest,source_root):
 need(len(units)==64 and len(S41["functions"])==41 and len(S["functions"])==4,"full64 and original41 plus four disjoint functions")
 need(set(S["functions"]).isdisjoint(S41["functions"]),"whole-function-disjoint guard and feature layers")
 need(pin(runtime)==S41["parent_runtime"],"complete original ef9b runtime")
 expected_paths={"tools/current_runtime/source/"+e["path"]for e in manifest["units"]}
 need(set(units)==expected_paths,"exact64 manifest domain")
 def checked(man,rt,uu):
  source_map={str(source_root/"runtime.hepta"):rt}
  for path,raw in uu.items():source_map[str(source_root/path.removeprefix("tools/current_runtime/source/"))]=raw
  bound={}
  def bind(path,sha):
   key=str(path);need(key in source_map,"declared complete in-memory source")
   raw=source_map[key];need(pin(raw)["sha256"]==sha,"complete source identity")
   bound[key]=pin(raw);return raw
  result,parsed,summary=B.check_sources(man,source_root,bind)
  need(result==rt and len(parsed)==64 and len(bound)==65,"whole original builder64 checks")
  return parsed,summary,bound
 before_parsed,before_summary,before_bound=checked(manifest,runtime,units)
 after_runtime,runtime_inverse=T.apply_container(runtime,S)
 after_units={};unit_inverses={}
 for path,raw in units.items():
  result,proof=T.apply_container(raw,S,path);after_units[path]=result;unit_inverses[path]=proof
  need(T.restore(result,S,proof)==raw,"each complete unit inverse")
 need(T.restore(after_runtime,S,runtime_inverse)==runtime,"complete aggregate inverse")
 after_manifest=copy.deepcopy(manifest);info=B.parse_source(after_runtime)
 after_manifest["runtime"].update(sha256=pin(after_runtime)["sha256"],**{k:info[k]for k in("functions","blocks","instructions")})
 for entry in after_manifest["units"]:entry["sha256"]=pin(after_units["tools/current_runtime/source/"+entry["path"]])["sha256"]
 after_parsed,after_summary,after_bound=checked(after_manifest,after_runtime,after_units)
 need(before_summary["functions"]==after_summary["functions"]==4459,"all4459 original definitions")
 need(after_summary["blocks"]-before_summary["blocks"]==-10 and after_summary["instructions"]-before_summary["instructions"]==22,"exact three-guard plus free-tail static deltas")
 need(before_summary["module_dependencies"]==after_summary["module_dependencies"],"whole module DAG unchanged")
 owners=[];changed=[]
 for (be,br,bp),(ae,ar,ap)in zip(before_parsed,after_parsed):
  need(be["name"]==ae["name"]and set(bp["definitions"])==set(ap["definitions"]),"exact unit identity and complete function domain")
  need(bp["imports"]==ap["imports"]and bp["exports"]==ap["exports"]and bp["signatures"]==ap["signatures"],"complete imports exports and all ABIs unchanged")
  names=[n for n in bp["definitions"]if bp["definitions"][n]!=ap["definitions"][n]]
  path="tools/current_runtime/source/"+be["path"]
  expected=[n for n,e in S["functions"].items()if e["owner"]==path]
  need(sorted(names)==sorted(expected),"only four specified complete definitions change")
  if names:changed.append(path)
  else:need(br==ar,"other62 units whole-byte-identical")
  owners.append(dict(name=be["name"],path=path,before=pin(br),after=pin(ar),functions=ap["functions"],blocks=ap["blocks"],instructions=ap["instructions"],signatures=len(ap["signatures"]),changed_functions=names,all_ABIs_equal=True))
 need(changed==["tools/current_runtime/source/units/scan3920v1_00.hepta","tools/current_runtime/source/units/scan3920v1_21.hepta"],"exact two owners")
 need(set(S["original_units"])==set(changed),"exact full owner pin domain")
 for path in changed:need(pin(units[path])==ident(S["original_units"][path]),"original whole owner pin")
 runtime41=apply_features(T,runtime,S41["functions"])
 need(pin(runtime41)==S["parent_41_runtime"],"complete original41 runtime")
 first,combined_inverse=T.apply_container(runtime41,S)
 second=apply_features(T,after_runtime,S41["functions"])
 need(first==second,"both complete aggregate application orders")
 need(T.restore(first,S,combined_inverse)==runtime41 and apply_features(T,runtime41,S41["functions"],True)==runtime,"first order full inverse")
 need(apply_features(T,second,S41["functions"],True)==after_runtime and T.restore(after_runtime,S,runtime_inverse)==runtime,"second order full inverse")
 idx=T.index(first);need(len(idx)==4459,"complete final aggregate domain")
 need(all(idx[n][2]==e["after"]["text"].encode()for n,e in S41["functions"].items()),"all41 complete feature/getter postimages unchanged")
 need(all(idx[n][2]==e["after"]["whole_utf8"].encode()for n,e in S["functions"].items()),"all4 complete refinement postimages")
 for name,e in S["dependencies"].items():need(idx[name][2]==e["whole_utf8"].encode(),"whole original dependency preserved")
 proof=dict(schema="r47.owner-guards-and-free-tail.complete-source-relation.v1",scope="Read-only in-memory original64/14 predicates for four disjoint refinements on ef9b plus full41/4 aggregate both-order/inverse. Physical full45 SOURCE and native remain pending.",before_runtime=pin(runtime),after_guard_runtime=pin(after_runtime),original41_runtime=pin(runtime41),combined45_runtime=pin(first),original_limits=B.LIMITS,before_summary=before_summary,after_summary=after_summary,owners=owners,aggregate_inverse=runtime_inverse,unit_inverses=unit_inverses,combined_aggregate_inverse=combined_inverse,both_orders_equal=True,both_full_inverses_equal=True,all41_feature_postimages_unchanged=True,all62_other_units_byte_identical=True,all_ABIs_and_DAG_unchanged=True,physical_SOURCE_executed=False,Owner196_qualification=None,native_qualification=None)
 return proof,{n:body.decode()for n,(_,_,body)in idx.items()}
