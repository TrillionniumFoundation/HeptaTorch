"""Complete byte/function union discovery for the pinned current110 target; no model or SOURCE execution."""
import ast,copy,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
D=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1")
NP=Path("/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1")
OUT=NP/"semantic-union-factory-v1"
OLD_ROOT=D/"proposal-v5a"/"candidate"
NEW_ROOT=NP/"target110-materialized-v1"/"candidate"
OLD_INDEX=D/"controls-v5a-prep2"/"root_component"/"E09_DIAGNOSTIC_SOURCE_INDEX.original.json"
NEW_INDEX=NP/"target110-materialized-v1"/"ORIGINAL_AI395_SOURCE_INDEX.json"
MAP=NP/"target110-materialized-v1"/"LOCAL_MEMBER_PATH_MAP.json"
REL=D/"proposal-v5a"/"full-semantic-core"/"OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib"
SOURCE=D/"controls-v5a-prep2"/"SOURCE.py"
RP="tools/current_runtime/source/runtime.hepta"
BP="tools/current_runtime/build.py"
MP="tools/current_runtime/source/manifest.json"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
EXPECTED47={"rankn_to_copy_tensor":{"bytes":17563,"sha256":"a4bad698cb60903d6e58c605b0e31500c5c2622456f3ba98c8c6284d900cf2f0","owner":"tools/current_runtime/source/units/scan3920v1_08.hepta"},"rankn_cast_ad_header_r46_v1":{"bytes":42386,"sha256":"84219f2f03ba18187be0827ca13f13d0727c0cadaa8d404d5393966efaf36845","owner":"tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta"},"ranknf64suffix_geometry":{"bytes":22427,"sha256":"4491e130f532f66e493035e9515e7fabf9ecacef37ed6d389f22bc7770f2f912","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"native_half_owned_graph_type_admit_r47_v1":{"bytes":2595,"sha256":"2caa44fe52976f261ca316c9514c426c9f6ed3c63c65bc0426ad0bdef7b4919f","owner":"tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta"},"normalization_cast_selected_r46_v1":{"bytes":7247,"sha256":"418f7d6577f560e0cf2a5cedb6fb27ed34d71671718f8b2076bf45a6900c1968","owner":"tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta"},"retainedlayout_gradient_valid":{"bytes":5569,"sha256":"32713a0dab138fd99ec7201e0747e374912dcc01eb0ba49a4448beccf8355de3","owner":"tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"},"r41_rankn_strided_header":{"bytes":5620,"sha256":"b2217e56cf3b4caba8982bef4344b2dd123763bb3a5ae54d669345f4b2168626","owner":"tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"},"r43_view_edge_epoch_valid":{"bytes":3516,"sha256":"9f89ac1fd4847de6298ad9f24b00ae6ffe3dbc1828161eb312db7ea7f8445a97","owner":"tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta"},"leaf_requires_grad":{"bytes":11924,"sha256":"999ce3b391a8e06d3f73a8c05b641a862971fc6bef0a629340232b01b14461ec","owner":"tools/current_runtime/source/units/scan3920v1_25.hepta"},"strided60015_gradient_structure":{"bytes":22435,"sha256":"bf696c9c38e975613acaf7a236887f5a9567dde9ca5d452dbc069f6c67ca57e0","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"u1542_rankn_adview_geometry_valid":{"bytes":14293,"sha256":"7da7fb6cd829b4b3187fcb3a5f79a52bcff7809208788b465233eabe7da38714","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"scanad3845_basic":{"bytes":27366,"sha256":"4b6eeee65eb0da2d594b62439fdd957a9d92841a82756243f24e05ae34acdc4b","owner":"tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"},"stridedretain60025_root_structure":{"bytes":17793,"sha256":"69607be18f48d8d8de08dde044af590792fcfbf95553bf515b24a0dd8923cd7a","owner":"tools/current_runtime/source/units/scan3920v1_04.hepta"},"stridedretain60025_readonly_root_structure":{"bytes":17035,"sha256":"796155a6390f14d46ee8a98705c8b657190229cb3bcaf345bf0a4f6b066d458f","owner":"tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta"},"rankn_views_tensor":{"bytes":24169,"sha256":"fe116a0b01e6b99bb3bb4172dbf1ac88cf5112e34e6cbc35756d8a17d92d38f2","owner":"tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta"},"native_half_cast_fill_audit_r47_v1":{"bytes":7731,"sha256":"139ec6b9121841cdac4968f846881ee67d0349d4816f34750b2f36238bf2868d","owner":"tools/current_runtime/source/units/scan3920v1_11.hepta"},"capacity_graph_classification_shared_r46_v1":{"bytes":18197,"sha256":"f8408778dc964a5a130188900e9ff1e18e2a2cfe902182e0b922fe8114592264","owner":"tools/current_runtime/source/units/scan3920v1_27.hepta"},"native_f32_owned_graph_query_r46_v1":{"bytes":111519,"sha256":"1ecbfb143a14c141a04027bd64558716a2f697b1729eb731bacc08b26639b811","owner":"tools/current_runtime/source/units/scan3920v1_27.hepta"},"strided60015_allocate_gradient":{"bytes":6365,"sha256":"2ef03477693e874cc9188540bab13ae7e519524defc1020b84799b9d233a1495","owner":"tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta"},"stridedlayout60021_gather":{"bytes":3459,"sha256":"f3be6345365dd7c1cd4407534d78bd7cfb55b04eea3b662200387a5b256aa045","owner":"tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta"},"stridedlayout60021_raw_scatter":{"bytes":9963,"sha256":"3ee0b2ba4cffed546cbeed602739ba7b98cce6bcc160c4d279c29a063bddbbaf","owner":"tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta"},"stridedlayout60021_reduce":{"bytes":9581,"sha256":"2aa18c5aa76e2d91cbc01573d26f98bb1a8cf1bb8069e8daa252e9dfbbea9f05","owner":"tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta"},"strided60015_scatter":{"bytes":8397,"sha256":"f468976a5593c24ab65c49c7c602dbc6ed5505221b48acdd5f98d032f5ad6250","owner":"tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta"},"rankn_clone_ad_identity_fill":{"bytes":1330,"sha256":"5ea5fa6ef40a0c3852cde394679ae7a3934231c2234cdf074f319620d1164b86","owner":"tools/current_runtime/source/units/scan3920v1_08.hepta"},"retainedlayout_leaf_valid":{"bytes":2128,"sha256":"5faafb6c575e317a6987dc6e5b5c995f2670d672379540e59399bb22b42494d5","owner":"tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"},"normalization_cast_backward_r46_v1":{"bytes":14000,"sha256":"5004318269dafeabe345a15face9e1ada52d51b4b14e16b3ea54b1ff3c6280b0","owner":"tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta"},"backward_command":{"bytes":16710,"sha256":"1967b434fc2936f86fbe3283559143cd125561846f464aa053b106c039a37be6","owner":"tools/current_runtime/source/units/scan3920v1_21.hepta"},"strided60015_add_gradient":{"bytes":10416,"sha256":"a7e49e1446f817f05809704c49456c4883a98ff3d80ada2115271184977e1b0e","owner":"tools/current_runtime/source/units/scan3920v1_08.hepta"},"rank_transition_zero_fresh_cast_r46_v1":{"bytes":2346,"sha256":"e5c931a501d7c54144dd4a97873b2555f59caefb679f16ec427aa291c0bced84","owner":"tools/current_runtime/source/units/scan3920v1_14.hepta"},"rank_transition_scatter_body_cast_r46_v1":{"bytes":4481,"sha256":"94abb1139a27192945450744e81714a038a922f2cb98f9a09bdace594b98c8be","owner":"tools/current_runtime/source/units/scan3920v1_14.hepta"},"complex_fill_v1":{"bytes":11322,"sha256":"b8b9a6c466523743baf3d45c52cee14d39c8b666ad5d714a6119317f9fb08551","owner":"tools/current_runtime/source/units/resize_inplace_storage_v1.hepta"},"native_f32_nograd_fill_admit_v1":{"bytes":12689,"sha256":"4728c4694e2481c64ec062751961b79cae7f6304d45fcae6879aee96fe794c41","owner":"tools/current_runtime/source/units/resize_inplace_storage_v1.hepta"},"f32_grad_fill_previous_tensor_v1":{"bytes":9120,"sha256":"dbd6311deea16a66f0a26aebc80a5f46ec58ad786adae0d3ac0147e11ad0bbb0","owner":"tools/current_runtime/source/units/scan3920v1_22.hepta"},"strided60015_shape_equal":{"bytes":2735,"sha256":"36377dfc41735f0e85449c52a379b07e6d331edb00aa654a86638aec22c6d2b8","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"strided60015_span":{"bytes":2951,"sha256":"b876e7ac23f0c88e7bc93b1b2272715dbc76727e80bca627a6e15d1ed3bf0c0c","owner":"tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta"},"strided60015_header":{"bytes":2467,"sha256":"17a6260ddcf021b53d07be001f36087771fe345644de7e18000839d22ab01e0b","owner":"tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta"},"ua2019_tensor_row_release":{"bytes":6614,"sha256":"14cb241f1957a26f3b8574ee56145f8b46e4f9da5b1c33c84efd23a6b2ba9ebd","owner":"tools/current_runtime/source/units/scan3920v1_04.hepta"},"unifiedhalf2876_previous_tensor_row_release":{"bytes":5109,"sha256":"695b9da6dd1351818b33341990db59411b3e7f87911297383b54ee922404dc57","owner":"tools/current_runtime/source/units/scan3920v1_04.hepta"},"native_tensor_contiguous_is_channels_last":{"bytes":257,"sha256":"8a9df8580c34e3aeb3c5084b5d1e9f88e878ecc364eba56b86d88fe2524ea031","owner":"tools/current_runtime/source/units/scan3920v1_22.hepta"},"normalization_cast_guard_retired_token_r46_v1":{"bytes":293,"sha256":"ccf1d5f90df6bdb41101fe9f48bd57bbc69e73b37783d43604a7426105603f04","owner":"tools/current_runtime/source/units/f64_normalization_low_r46_v1.hepta"},"tad218_previous_tensor_row_release":{"bytes":267,"sha256":"120c2f359e7f53958021d3c0c92533c94189a4a51285815b775b382c9c4f6aec","owner":"tools/current_runtime/source/units/scan3920v1_04.hepta"},"typedviewinline2776_header":{"bytes":242,"sha256":"28cf16c87dd598477e564e2f63db67a6a6064b40ff00a3df7038da91c4df3815","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"typedviewinline2776_previous_header":{"bytes":260,"sha256":"5f66e9aac7a35184a083016f35b6a26286885849425cd047f530800b3e2ad48c","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"u1524_rankn_i64_default_dense":{"bytes":243,"sha256":"aa48976d27172a80afb3a9679fbec0ad81677b19d58459c0fdccd45aee18c063","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"ua2019_dtype_original_graph_node_release":{"bytes":255,"sha256":"b31248ea7c26e94c108205fd7672995c8fd13f96e363cfc4076fc189353f9d7c","owner":"tools/current_runtime/source/units/scan3920v1_04.hepta"},"ua2019_gradient_shape_matches":{"bytes":268,"sha256":"b84103466a4f9d55f82d57a086cc31a6725f94e812692ad1d2413fbf6409f8e0","owner":"tools/current_runtime/source/units/scan3920v1_00.hepta"},"ua2019_u1542_rankn_adview_public_state_valid":{"bytes":291,"sha256":"df7415c5110b4b797567264dffa0d7e5da8663c2163e310fb69f1d5430da114d","owner":"tools/current_runtime/source/units/scan3920v1_09.hepta"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(name,b,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
def bounded_unpack(b,e):
 o=zlib.decompressobj();r=o.decompress(b,e["bytes"]+1);need(o.eof and not o.unused_data and not o.unconsumed_tail and pin(r)==e,"whole bounded compressed input");return r
def endpoint(b):return dict(text=b.decode(),**pin(b))
def one(raw,a,b):
 need(a and raw.count(a)==1,"one exact whole function");at=raw.index(a);need(b not in raw[:at]and b not in raw[at+len(a):],"no other postimage")
 out=raw[:at]+b+raw[at+len(a):];need(out.count(b)==1 and out.replace(b,a,1)==raw,"whole exact inverse");return out
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict original interpreter")
need(not OUT.exists(),"fresh union discovery output");OUT.mkdir(parents=True)
t=time.monotonic_ns();cpu=time.process_time_ns();sraw=SOURCE.read_bytes();need(pin(sraw)==dict(bytes=46957,sha256="0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"),"whole original I/O implementation")
S=module("_original_source_byte_io_for_union",sraw,SOURCE)
R=dict(schema="r47.current47-float8.complete-static-semantic-union-factory.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
try:
 oi_raw=S.read(OLD_INDEX,dict(bytes=38509,sha256="7082130c5ff7d8a5cb8f5945699e14e24a1d474151855b10713bbcdf3bd71f73"));ni_raw=S.read(NEW_INDEX,dict(bytes=41555,sha256="2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b"));oi=S.parse(oi_raw);ni=S.parse(ni_raw)
 mapraw=S.read(MAP,dict(bytes=92900,sha256="c107fd88b8b838cab083ceadf459be3c85e0649bb9ced151181524b632a1816b"));mapping=S.parse(mapraw)
 need(mapping["only_locator_changes"]is True and mapping["original_index_bytes"]["sha256"]==pin(ni_raw)["sha256"]and len(mapping["members"])==110,"complete explicit original-to-desktop bijection")
 old={};new={};members=[]
 for g,d,count in GROUPS:
  need(set(oi[g])==set(ni[g])and len(ni[g])==count,"fixed complete common membership")
  need({p.relative_to(OLD_ROOT/d).as_posix()for p in(OLD_ROOT/d).rglob("*")if p.is_file()}==set(oi[g]),"entire old physical member closure")
  need({p.relative_to(NEW_ROOT/d).as_posix()for p in(NEW_ROOT/d).rglob("*")if p.is_file()}==set(ni[g]),"entire new physical member closure")
  old[g]={};new[g]={}
  for n in oi[g]:
   a=S.read(OLD_ROOT/d/n,oi[g][n]);b=S.read(NEW_ROOT/d/n,ni[g][n]);old[g][n]=a;new[g][n]=b
   mr=[r for r in mapping["members"]if r["group"]==g and r["name"]==n];need(len(mr)==1 and mr[0]["original"]==ni[g][n]and mr[0]["desktop"]==dict(path=str(NEW_ROOT/d/n),**pin(b)),"every exact bijective target path")
   members.append(dict(group=g,name=n,before=dict(path=str(OLD_ROOT/d/n),**pin(a)),after=dict(path=str(NEW_ROOT/d/n),**pin(b)),changed=a!=b))
 need(old["source82"][BP]==new["source82"][BP]and pin(new["source82"][BP])==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"entire original builder unchanged")
 M=module("_unchanged_original_complete_source_parser",new["source82"][BP],NEW_ROOT/"source82"/BP)
 need(M.LIMITS==oi["limits"]==ni["limits"]and len(M.LIMITS)==14,"all original14 limits")
 a=old["source82"][RP];b=new["source82"][RP];ap=M.parse_source(a);bp=M.parse_source(b)
 need(ap["functions"]==4460 and bp["functions"]==4461,"both exact actual physical definition counts")
 for p,I in((ap,oi),(bp,ni)):
  need(all(p[k]==I[k]for k in("functions","blocks","instructions")),"whole parsed physical counts")
 common=set(ap["definitions"])&set(bp["definitions"]);added=sorted(set(bp["definitions"])-set(ap["definitions"]));removed=sorted(set(ap["definitions"])-set(bp["definitions"]))
 need(not removed and all(ap["signatures"][n]==bp["signatures"][n]for n in common),"all old names and ABI retained")
 changed=sorted(n for n in common if ap["definitions"][n]!=bp["definitions"][n])
 need(len(EXPECTED47)==47 and all(pin(bp["definitions"][n])=={k:r[k]for k in("bytes","sha256")}for n,r in EXPECTED47.items()),"all47 current full bodies match complete38 and9 specs")
 physical_functions={n:dict(before=endpoint(ap["definitions"][n]),after=endpoint(bp["definitions"][n]),before_calls=sorted(ap["calls"][n]),after_calls=sorted(bp["calls"][n]),ABI_unchanged=True)for n in changed}
 added_functions={n:endpoint(bp["definitions"][n])for n in added}
 owner_records={n:dict(before=[],after=[])for n in sorted(set(changed+added)|set(EXPECTED47))}
 for g,d,count in GROUPS:
  if g!="source82":continue
  for n,row in ni[g].items():
   if not n.startswith("tools/current_runtime/source/units/")or not n.endswith(".hepta"):continue
   for side,groups,parsed in(("before",old,ap),("after",new,bp)):
    u=M.parse_source(groups[g][n],unit=True)
    for fn in owner_records:
     if fn in u["definitions"]:
      need(u["definitions"][fn]==parsed["definitions"][fn],"whole physical owner body equals aggregate")
      owner_records[fn][side].append(dict(path=n,body=pin(u["definitions"][fn]),exported=fn in u["exports"]))
 need(all(len(v["after"])==1 and v["after"][0]["exported"]and len(v["before"])==(0 if n in added else 1)for n,v in owner_records.items()),"unique exact physical owner for all actual changed and added functions")
 for n,r in EXPECTED47.items():need(owner_records[n]["after"][0]["path"]==r["owner"],"all47 original intended owner paths")
 compressed=S.read(REL,dict(bytes=7661914,sha256="7961ac593ec726344339caef32fc9cacddf58586d12fdd2eb82a68a64ca3a14c"));relraw=bounded_unpack(compressed,dict(bytes=34053785,sha256="b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d"));relation=S.parse(relraw)
 base=relation["baseline"]["whole_utf8"].encode();prior=relation["complete_current_semantic_runtime"]["whole_utf8"].encode();ospec_raw=relation["current_spec"]["whole_utf8"].encode()
 need(pin(base)==S.ident(relation["baseline"])==dict(bytes=15614669,sha256="b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a")and pin(prior)==S.ident(relation["complete_current_semantic_runtime"])and pin(ospec_raw)==dict(bytes=574748,sha256="18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad"),"whole actual historical source byte evidence only")
 pp=M.parse_source(prior);basep=M.parse_source(base);ospec=S.parse(ospec_raw)
 need(basep["functions"]==4456 and pp["functions"]==4460 and set(ap["definitions"])==set(pp["definitions"])and len(ospec["functions"])==19 and len(ospec["new_helpers"])==4,"original complete19/4/4456 source factory")
 projection=sorted(n for n in ap["definitions"]if ap["definitions"][n]!=pp["definitions"][n])
 need("native_f32_graph_external_owner_r46_v1"in projection and all(n=="native_f32_graph_external_owner_r46_v1"or n=="getw"or "getw"in n for n in projection),"only original query and complete getter bodies projected")
 projected=b
 for n in projection:
  need(bp["definitions"][n]==ap["definitions"][n],"new feature does not change original projection body")
  projected=one(projected,ap["definitions"][n],pp["definitions"][n])
 back=projected
 for n in reversed(projection):back=one(back,pp["definitions"][n],ap["definitions"][n])
 need(back==b,"whole current physical runtime regenerated from exact old query/getter projection")
 cp=M.parse_source(projected)
 need(cp["functions"]==4461 and set(cp["definitions"])==set(bp["definitions"])and cp["signatures"]==bp["signatures"]and all(cp["definitions"][n]==bp["definitions"][n]and cp["calls"][n]==bp["calls"][n]for n in bp["definitions"]if n not in projection),"every ordinary current HIA body/call and all ABI remain physical")
 need(set(basep["definitions"])<=set(cp["definitions"]),"all4456 original baseline functions retained")
 union=copy.deepcopy(ospec);union["scope"]="Complete4456 original baseline to exact current2a124c projected definitions; all original19 edit chains and four helpers retained as explicit ancestors. Static source factory only."
 preserved=[]
 for n in basep["definitions"]:
  x=basep["definitions"][n];y=cp["definitions"][n]
  if n in ospec["functions"]:
   r=copy.deepcopy(ospec["functions"][n]);need(r["before"]["text"].encode()==x and r["after"]["text"].encode()==pp["definitions"][n],"every original19 complete row")
   q=x
   for e in r["exact_edits"]:q=one(q,e["before"].encode(),e["after"].encode())
   need(q==pp["definitions"][n],"entire original edit prefix")
   if q!=y:r["exact_edits"].append(dict(before=q.decode(),after=y.decode()))
   r["after"]=endpoint(y);union["functions"][n]=r;preserved.append(n)
  elif x!=y:union["functions"][n]=dict(before=endpoint(x),after=endpoint(y),exact_edits=[dict(before=x.decode(),after=y.decode())])
 helpers=sorted(set(cp["definitions"])-set(basep["definitions"]))
 need(set(ospec["new_helpers"])<=set(helpers),"all original four helpers retained")
 union["new_helpers"]={n:dict(text=cp["definitions"][n].decode(),**pin(cp["definitions"][n]))for n in helpers}
 produced=dict(basep["definitions"])
 for n,r in union["functions"].items():
  x=r["before"]["text"].encode();y=r["after"]["text"].encode();need(produced[n]==x and pin(x)==S.ident(r["before"])and pin(y)==S.ident(r["after"]),"complete union endpoints")
  q=x
  for e in r["exact_edits"]:q=one(q,e["before"].encode(),e["after"].encode())
  need(q==y,"whole union forward")
  for e in reversed(r["exact_edits"]):q=one(q,e["after"].encode(),e["before"].encode())
  need(q==x,"whole union inverse");produced[n]=y
 for n,r in union["new_helpers"].items():need(n not in produced and pin(r["text"].encode())==S.ident(r),"complete new union helper");produced[n]=r["text"].encode()
 need(produced==cp["definitions"]and len(preserved)==19,"all current projected definitions and all original nineteen edit prefixes")
 source_delta=S.put(OUT/"COMPLETE_E09_TO_CURRENT_FUNCTION_DELTA.json",dict(schema="r47.current47.complete-e09-to-current-whole-function-delta.v1",old_runtime=pin(a),new_runtime=pin(b),old_function_count=4460,new_function_count=4461,changed=physical_functions,added=added_functions,removed=removed,physical_owners=owner_records,all_original_ABI_preserved=True,original47_body_pins=EXPECTED47,original47_is_a_different_parent_delta=True,member_rows=members,full_SOURCE_admission=None))
 union_pin=S.put(OUT/"OWNER_CURRENT_UNION_SPEC.json",union);base_pin=S.put(OUT/"OWNER_BASELINE.original.hepta",base);semantic_pin=S.put(OUT/"CURRENT_SEMANTIC_VIEW.hepta",projected)
 projection_pin=S.put(OUT/"EXACT_CURRENT_QUERY_GETTER_PROJECTION.json",dict(schema="r47.current47.exact-old-projection-on-new-physical-runtime.v1",physical=pin(b),semantic=pin(projected),whole_forward_reverse_verified=True,functions={n:dict(physical=endpoint(ap["definitions"][n]),semantic=endpoint(pp["definitions"][n]))for n in projection},all_other_current_bodies_and_calls_identical=True,all_current_names_and_ABI_identical=True,model_qualification=None))
 for row in members:
  need(S.read(row["before"]["path"],row["before"])==old[row["group"]][row["name"]]and S.read(row["after"]["path"],row["after"])==new[row["group"]][row["name"]],"all220 final whole physical rereads")
 need(S.read(OLD_INDEX)==oi_raw and S.read(NEW_INDEX)==ni_raw and S.read(MAP)==mapraw and S.read(REL)==compressed and S.read(SOURCE)==sraw,"all complete source-byte evidence unchanged")
 R.update(status="PASS_COMPLETE_STATIC_CURRENT_SOURCE_UNION_FACTORY_ONLY",old_index=dict(path=str(OLD_INDEX),**pin(oi_raw)),current_index=dict(path=str(NEW_INDEX),**pin(ni_raw)),path_map=dict(path=str(MAP),**pin(mapraw)),old_physical_count=4460,current_physical_count=4461,current_semantic_count=cp["functions"],original_baseline_count=basep["functions"],e09_changed_function_count=len(changed),e09_changed_functions=changed,e09_added_functions=added,e09_removed_functions=removed,changed_members={g:[r["name"]for r in members if r["group"]==g and r["changed"]]for g,d,c in GROUPS},projection_functions=projection,union_function_rows=len(union["functions"]),union_helper_count=len(helpers),union_helpers=helpers,original19_full_edit_prefixes_retained=preserved,source_delta=source_delta,union_spec=union_pin,baseline=base_pin,semantic_view=semantic_pin,projection=projection_pin,all220_initial_and_final_physical_reads=True,all_current_ordinary_HIA_bodies_and_calls_preserved=True,original_owner_callable_unchanged=True,original_model_populations_not_executed=True,historical_artifacts_used_only_as_frozen_complete_source_bytes=True)
except BaseException as e:R.update(status="FAIL_COMPLETE_STATIC_CURRENT_SOURCE_UNION_FACTORY_ONLY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=60,alarm_seconds=90,memory_max_bytes=2147483648))
result=S.put(OUT/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=result),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
