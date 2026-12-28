"""Read-only complete-unit validation and exact 38/3 body composition; not a physical SOURCE gate."""
import copy,hashlib,re
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def indexes(raw):
 result={}
 for match in re.finditer(rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n",raw,re.M):
  name=match[1].decode();start=match.start();stop=raw.index(b"\nend\n",match.end())+5
  need(name not in result,"unique complete aggregate definition")
  result[name]=(start,stop,raw[start:stop])
 return result
def apply38(raw,F,reverse=False):
 idx=indexes(raw);spans=[]
 for name,row in F.items():
  a,z,whole=idx[name]
  before=row["after"if reverse else"before"]["text"].encode()
  after=row["before"if reverse else"after"]["text"].encode()
  need(whole==before and pin(before)==ident(row["after"if reverse else"before"])and pin(after)==ident(row["before"if reverse else"after"]),"complete original38 body "+name)
  spans.append((a,z,after))
 cursor=0;pieces=[]
 for a,z,after in sorted(spans):
  need(cursor<=a,"disjoint full function bodies");pieces.extend((raw[cursor:a],after));cursor=z
 pieces.append(raw[cursor:]);return b"".join(pieces)
def verify(B,T,S,S38,runtime,units,manifest,source_root):
 need(pin(runtime)==S["parent_runtime"]and S38["parent_runtime"]==S["parent_runtime"],"shared exact ef9b runtime")
 need(set(S["functions"]).isdisjoint(S38["functions"])and len(S38["functions"])==38,"whole-function disjoint 3/38")
 need(B.LIMITS==S["limits"]and len(units)==64,"all original limits and complete64")
 expected_paths={"tools/current_runtime/source/"+e["path"]for e in manifest["units"]}
 need(set(units)==expected_paths,"all original unit paths exactly")
 def checked(man,rt,uu):
  source_map={str(source_root/"runtime.hepta"):rt}
  for path,raw in uu.items():source_map[str(source_root/path.removeprefix("tools/current_runtime/source/"))]=raw
  bound={}
  def bind(path,sha):
   key=str(path);need(key in source_map,"declared complete in-memory source")
   raw=source_map[key];need(pin(raw)["sha256"]==sha,"whole projected source identity")
   bound[key]=pin(raw);return raw
  result,parsed,summary=B.check_sources(man,source_root,bind)
  need(result==rt and len(parsed)==64 and len(bound)==65,"whole original builder64 checks")
  return parsed,summary,bound
 before_parsed,before_summary,before_bound=checked(manifest,runtime,units)
 after_runtime,runtime_inverse=T.forward_container(runtime,S)
 after_units,unit_inverses=T.forward_units(units,S)
 need(T.inverse_units(after_units,S,unit_inverses)==units and T.inverse_container(after_runtime,S,runtime_inverse)==runtime,"whole component forward/inverse")
 after_manifest=copy.deepcopy(manifest)
 info=B.parse_source(after_runtime)
 after_manifest["runtime"].update(sha256=pin(after_runtime)["sha256"],**{k:info[k]for k in("functions","blocks","instructions")})
 for entry in after_manifest["units"]:
  entry["sha256"]=pin(after_units["tools/current_runtime/source/"+entry["path"]])["sha256"]
 after_parsed,after_summary,after_bound=checked(after_manifest,after_runtime,after_units)
 need(before_summary["functions"]==after_summary["functions"]==4459,"all4459 definitions")
 need(after_summary["blocks"]-before_summary["blocks"]==-9 and after_summary["instructions"]-before_summary["instructions"]==-39,"exact component source deltas")
 need(after_summary["module_dependencies"]==before_summary["module_dependencies"],"new canonical import adds no new module dependency edge")
 rows=[];changed=[]
 for (be,br,bp),(ae,ar,ap)in zip(before_parsed,after_parsed):
  need(be["name"]==ae["name"]and bp["exports"]==ap["exports"]and set(bp["definitions"])==set(ap["definitions"]),"whole owner identity/export/function domain")
  names=[n for n in bp["definitions"]if bp["definitions"][n]!=ap["definitions"][n]]
  expected=[n for n,e in S["functions"].items()if e["owner"]==be["name"]]
  need(sorted(names)==sorted(expected),"only exact component whole functions change")
  for n in bp["definitions"]:need(bp["signatures"][n]==ap["signatures"][n],"all exact function ABIs")
  if be["name"]=="scan3920v1_01":
   need(len(bp["signatures"])==243 and len(ap["signatures"])==244,"original remaining signature slot")
   need(set(ap["imports"])==set(bp["imports"])|{"getw"}and "getw"not in bp["imports"],"only exact new canonical import")
   need(all(ap["imports"][n]==sig for n,sig in bp["imports"].items()),"all original imports unchanged")
  else:need(bp["imports"]==ap["imports"]and bp["signatures"]==ap["signatures"],"all other owner signatures unchanged")
  if names:changed.append(be["name"])
  else:need(br==ar,"all other61 units byte-identical")
  rows.append(dict(name=be["name"],before=pin(br),after=pin(ar),functions=ap["functions"],blocks=ap["blocks"],instructions=ap["instructions"],signatures=len(ap["signatures"]),before_signatures=len(bp["signatures"]),changed_functions=names,unchanged_exports=True,unchanged_function_ABIs=True))
 need(set(changed)==set(S["owners"]),"exact three changed units")
 runtime38=apply38(runtime,S38["functions"])
 need(pin(runtime38)==S["model38_runtime"],"original model38 complete runtime")
 first,first_inverse=T.forward_container(runtime38,S)
 second=apply38(after_runtime,S38["functions"])
 need(first==second,"both complete aggregate application orders")
 need(T.inverse_container(first,S,first_inverse)==runtime38 and apply38(runtime38,S38["functions"],True)==runtime,"first order complete inverse")
 need(apply38(second,S38["functions"],True)==after_runtime and T.inverse_container(after_runtime,S,runtime_inverse)==runtime,"second order complete inverse")
 idx=indexes(first)
 need(len(idx)==4459 and all(idx[n][2]==e["after"]["text"].encode()for n,e in S38["functions"].items()),"all38 complete feature postimages preserved")
 need(all(idx[n][2]==e["after"]["whole_utf8"].encode()for n,e in S["functions"].items()),"all3 complete forwarding postimages")
 need(idx["getw"][2].decode()==S["canonical"]["whole_utf8"],"canonical whole HIA unchanged")
 proof=dict(schema="r47.three-getter-complete-source-relationship.v1",scope="Read-only in-memory original64 builder predicates for the three-function component on ef9b, plus complete aggregate 38/3 both-order/inverse. Physical SOURCE gate and 38-unit import integration remain pending.",before_runtime=pin(runtime),after_three_runtime=pin(after_runtime),before38_runtime=pin(runtime38),combined38_plus3_runtime=pin(first),original_limits=B.LIMITS,before_summary=before_summary,after_summary=after_summary,owners=rows,aggregate_inverse=runtime_inverse,unit_inverses=unit_inverses,combined_aggregate_inverse=first_inverse,all38_postimages_unchanged=True,both_orders_equal=True,full_inverses_equal=True,all61_other_units_byte_identical=True,added_native_call_frame_per_invocation=1,native_stack_image_qualification=False,physical_SOURCE_executed=False)
 return proof,{n:b.decode()for n,(_,_,b)in idx.items()}
