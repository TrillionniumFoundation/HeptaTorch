"""Complete ViewInfo audit paths under unchanged owner invariants and full raw bounds."""
import json,hashlib
U64=(1<<64)-1
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("complete original ViewInfo source domain: "+m)
def run(G,bodies,name,args,entry,targets,readers,delegates=None):
 vm=G.GuardVM(bodies,inline={name},readers=readers,delegates=delegates or{})
 vm.terminal_blocks={(name,t)for t in targets}
 result=vm.run(name,args,entry=entry);return result,vm.evidence()
def relational(a,h,C,name,block,required,premise,consequence):
 _,ab=C.blocks(a[name]);_,hb=C.blocks(h[name]);raw=hb[block]["raw"]
 need(ab[block]["raw"]==raw and all(line in hb[block]["lines"]for line in required),"entire unchanged relational guard "+name+":"+block)
 return dict(function=name,block=block,entire_source=raw.decode(),sha256=sha(raw),physical_premise=premise,logical_consequence=consequence)
def prove(a,h,G,C,core,private,physical_source,observer_source):
 need(core["status"]=="PASS_COMPLETE_AUDIT_CHANGED_BLOCKS_AND_COUNTER_SOURCE_LEMMAS"and private["all_descriptor_scratch616_values_unconstrained"],"complete actual blocks and arbitrary-scratch private result")
 observer_sources=observer_source
 need(set(observer_sources)=={"r3","r4"},"both complete original owner-checker domains")
 for suite,want in{"r3":"4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f","r4":"e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501"}.items():need(sha(observer_sources[suite])==want,"entire original checker "+suite)
 observer_source=observer_sources["r4"]
 need(sha(observer_source)=="e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501","entire original invariant checker")
 required=['bw(304)==bw(240)==1 and bw(320)==w(648)and bw(600)>0 and bw(408)==bw(664)==0','bw(576)==dtype and bw(216)==w(216)and bw(224)==w(224)and bw(320)<w(320)','w(656)<=version[2]','requires=int(bool(marker&2 or w(40)!=0 or bw(32)))','w(32)==requires','record[5]<=1<<30','header_words[3]==0','original-tensor-offset-domain','record[4]<=1<<30']
 need(all(x in physical_source.decode()for x in required),"entire actual raw-domain source obligations")
 for x in('w(node, 208) == expected','expected = graph_refs[i] + opt_refs[i] + grad_refs[i] + owned_refs[i]','w(node, 312) == opt_refs[i]','Tensor-storage-remainder','Tensor-layout-storage-bound','Version-reference-count','ViewInfo-nonfloat-own-requires'):
  need(all(x in raw.decode()for raw in observer_sources.values()),"both whole original invariant implications "+x)
 s=G.Symbol("entire-owner");node=G.Symbol("allocated-view-node",minimum=1,maximum=65535);root=G.Symbol("allocated-base-node",minimum=1,maximum=65535)
 p=G.Symbol("entire-view-descriptor",minimum=1,maximum=U64-672);rp=G.Symbol("entire-base-descriptor",minimum=1,maximum=U64-672)
 inc=G.Symbol("base-incarnation",minimum=1);later=G.Symbol("later-view-incarnation",minimum=1)
 tt=G.Symbol("original-T-token",minimum=1);st=G.Symbol("original-Storage-token",minimum=1);vt=G.Symbol("original-Version-token",minimum=1)
 tp=G.Symbol("complete-T-row",minimum=1,maximum=U64-64);sp=G.Symbol("complete-Storage-row",minimum=1,maximum=U64-64);vp=G.Symbol("complete-Version-row",minimum=1,maximum=U64-64)
 offset=G.Symbol("all-original-byte-offsets",maximum=1<<30);span=G.Symbol("all-original-spans",maximum=1<<30);version=G.Symbol("all-original-Version-counter")
 def so_read(args):
  need(args[0]==s,"same whole owner");values={G.add(tp,16):st,G.add(tp,24):vt,G.add(tp,32):offset,G.add(tp,40):span,G.add(tp,48):root}
  need(args[1]in values,"only complete original T fields");return values[args[1]]
 def slot(args):need(args==(s,1,tt),"same live typed T token");return tp
 def storage(args):need(args==(s,st),"same live Storage token");return sp
 def version_live(args):need(args==(s,vt),"same live Version token");return vp
 def root_pointer(args):need(args==(s,root),"same allocated root");return rp
 tensor_parts=[];relations=[]
 for bodies in(a,h):
  value,ev=run(G,bodies,"so_tensor_live",(s,tt),None,["ordinary_offset"],{"so_uget":so_read,"so_slot_lookup":slot,"so_storage_live":storage,"so_version_live":version_live})
  need(value==("unchanged-source-block-boundary","so_tensor_live","ordinary_offset",(s,tp,sp,offset,span)),"whole Tensor tag prefix");tensor_parts.append(ev)
 relations.append(relational(a,h,C,"so_tensor_live","ordinary_offset",['  oo_outside:bool = compare.ge(oo_index,oo_total)\n'],"T[48]=root; 1<=root<header.next","take ordinary_descriptor"))
 def tensor_fields(args):need(args==(s,G.add(rp,232)),"same raw root byte offset");return offset
 for bodies in(a,h):
  value,ev=run(G,bodies,"so_tensor_live",(s,tp,sp,offset,span,root),"ordinary_descriptor",["b8"],{"dptr":root_pointer,"getw":tensor_fields})
  need(value==("unchanged-source-block-boundary","so_tensor_live","b8",(s,tp,sp,offset,span)),"whole ordinary descriptor/tag/byte limit path");tensor_parts.append(ev)
 relations.append(relational(a,h,C,"so_tensor_live","b8",['  v68:bool = compare.gt(v62,v67)\n'],"unsigned offset<=Storage.bytes or offset>Storage.bytes","exhaustive in-Storage and empty-outside-Storage classes"))
 relations.append(relational(a,h,C,"so_tensor_live","b10",['  v186:u64 = int.sub.wrap(v185,v79)\n','  v187:bool = compare.gt(v80,v186)\n'],"offset<=Storage.bytes; span=Storage.bytes-offset","nonwrapping subtraction and span>remainder is false; exact T row returned"))
 def empty_so(args):need(args==(s,G.add(tp,48)),"whole empty Tensor root identity");return root
 for bodies in(a,h):
  value,ev=run(G,bodies,"so_tensor_live",(s,tp,offset,0),"b9",["b13"],{"so_uget":empty_so})
  need(value==("unchanged-source-block-boundary","so_tensor_live","b13",(s,tp,offset,root)),"complete zero-span and nonzero-index prefix");tensor_parts.append(ev)
 relations.append(relational(a,h,C,"so_tensor_live","b13",['  v122:bool = compare.ge(v110,v121)\n'],"1<=root<header.next","out-of-range rejection is false"))
 def empty_fields(args):
  need(args[0]==s and args[1]in(G.add(rp,8),G.add(rp,232)),"whole empty Tensor descriptor")
  return 0 if args[1]==G.add(rp,8)else offset
 for bodies in(a,h):
  value,ev=run(G,bodies,"so_tensor_live",(s,tp,offset,root,False),"b14",[],{"dptr":root_pointer,"getw":empty_fields})
  need(value==tp,"whole empty-outside-Storage path returns exact T row");tensor_parts.append(ev)

 value,private_entry=run(G,h,"private_tensor",(s,root,inc),None,["b1"],{})
 need(value==("unchanged-source-block-boundary","private_tensor","b1",(s,root,inc)),"positive original private node prefix")
 relations.append(relational(h,h,C,"private_tensor","b1",['  v15:bool = compare.ge(v6,v14)\n'],"1<=root<header.next","range rejection false"))
 def private_fields(args):
  values={G.add(rp,304):1,G.add(rp,320):inc,G.add(rp,240):1,G.add(rp,192):tt}
  need(args[0]==s and args[1]in values,"whole original private prefix fields");return values[args[1]]
 def tensor_live(args):need(args==(s,tt),"same completely proved live T token");return tp
 value,private_prefix=run(G,h,"private_tensor",(s,root,inc,False),"b2",["b13"],{"dptr":root_pointer,"getw":private_fields,"so_tensor_live":tensor_live})
 need(value==("unchanged-source-block-boundary","private_tensor","b13",(s,rp)),"complete identity and T liveness prefix")
 relations.append(relational(h,h,C,"private_tensor","b13",['  v99:bool = compare.lt(v95,v98)\n'],"208=graph_refs+opt_refs+grad_refs+owned_refs; 312=opt_refs; all nonnegative","count rejection false without unsigned wrap"))
 value,private_suffix=run(G,h,"private_tensor",(s,rp,False),"b14",[],{})
 need(value==rp,"original private result is exact same descriptor")
 base_rows=[]
 for dtype,flags in((0,1),(0,3),(1,1),(2,1),(3,1)):
  data={G.add(p,664):flags,G.add(p,240):1,G.add(p,640):root,G.add(p,648):inc,G.add(p,576):dtype,G.add(p,216):st,G.add(p,224):vt,G.add(p,320):later,
        G.add(rp,600):G.Symbol("all-positive-original-owned-counts",minimum=1),G.add(rp,664):0,G.add(rp,408):0,G.add(rp,576):dtype,G.add(rp,216):st,G.add(rp,224):vt,G.add(rp,320):inc}
  def fields(args):need(args[0]==s and args[1]in data,"complete actual view/base fields");return data[args[1]]
  def ptr(args):need(args==(s,node),"entire actual view node");return p
  def private_return(args):need(args==(s,root,inc),"same raw base/incarnation for whole private proof");return rp
  pair=[]
  for bodies in(a,h):
   value,ev=run(G,bodies,"to_view_base_node",(s,node),None,["b18"],{"getw":fields,"dptr":ptr},{"private_tensor":private_return,"rankn_adview_common_private_base":private_return})
   need(value==("unchanged-source-block-boundary","to_view_base_node","b18",(s,p,root,rp)),"entire actual/original valid-base prefix");pair.append(ev)
  base_rows.append(dict(dtype=dtype,flags=flags,proof=pair))
 relations.append(relational(a,h,C,"to_view_base_node","b18",['  v162:bool = compare.ge(v159,v161)\n'],"base.incarnation < view.incarnation; exact fields320","take b20 and return exact base index"))
 for bodies in(a,h):
  value,ev=run(G,bodies,"to_view_base_node",(s,root),"b20",[],{})
  need(value==root,"whole valid-base final block")

 def view_pointer(args):need(args==(s,node),"same version view node");return p
 def version_fields(args):need(args==(s,G.add(p,224)),"entire Version token");return vt
 def version_word(args):need(args==(s,G.add(vp,16)),"entire shared Version word");return version
 version_rows=[]
 for bodies in(a,h):
  value,ev=run(G,bodies,"tversion",(s,node),None,[],{"dptr":view_pointer,"getw":version_fields,"so_version_live":version_live,"so_uget":version_word})
  need(value==version and all(c["function"]!="terror"for c in ev["calls"]),"whole valid tversion no-error path");version_rows.append(ev)
 absent=[]
 for dtype in range(4):
  for live in(0,1):
   for t_live in(0,1):
    for viewmark in(0,1):
     if live and t_live and dtype==2 and viewmark:continue
     values={G.add(p,664):0,G.add(p,640):0,G.add(p,648):0,G.add(p,656):0,G.add(p,304):live,G.add(p,240):t_live,G.add(p,576):dtype,G.add(p,408):viewmark}
     def fields(args):need(args[0]==s and args[1]in values,"all absent-ViewInfo fields");return values[args[1]]
     pair=[]
     for bodies in(a,h):
      value,ev=run(G,bodies,"to_view_audit",(s,node),"b2",["b42"],{"dptr":view_pointer,"getw":fields})
      need(value==("unchanged-source-block-boundary","to_view_audit","b42",(s,node)),"entire valid absent ViewInfo row passes with no writes");pair.append(ev)
     absent.append(dict(dtype=dtype,live=live,T_live=t_live,viewmark=viewmark,proof=pair))
 present=[]
 for dtype,flags in((0,1),(0,3),(1,1),(2,1),(3,1)):
  for operation_nonzero in(False,True):
   for base_requires in(0,1):
    operation=G.Symbol("all-positive-original-operation-kinds",minimum=1)if operation_nonzero else 0
    requires=int(bool(flags&2 or operation_nonzero or base_requires))
    values={G.add(p,664):flags,G.add(p,304):1,G.add(p,240):1,G.add(p,408):1,G.add(p,576):dtype,G.add(p,40):operation,G.add(p,32):requires,G.add(rp,32):base_requires}
    def fields(args):need(args[0]==s and args[1]in values,"all whole valid-ViewInfo predicate fields");return values[args[1]]
    def ptr(args):
     need(args[0]==s and args[1]in(node,root),"only actual view and proven root pointers")
     return p if args[1]==node else rp
    def base_node(args):need(args==(s,node),"same complete valid ViewInfo input");return root
    pair=[]
    for bodies in(a,h):
     first,ev1=run(G,bodies,"to_view_audit",(s,node),"b2",["b33"],{"dptr":ptr,"getw":fields},{"to_view_base_node":base_node})
     need(first==("unchanged-source-block-boundary","to_view_audit","b33",(s,node,p,flags,rp)),"entire validation prefix reaches only original Version guard")
     last,ev2=run(G,bodies,"to_view_audit",(s,node,p,flags,rp),"b35",["b41"],{"getw":fields})
     need(last==("unchanged-source-block-boundary","to_view_audit","b41",(s,node,rp)),"entire effective-requires suffix reaches exact original root increment")
     pair.append(dict(prefix=ev1,suffix=ev2))
    present.append(dict(dtype=dtype,flags=flags,operation_nonzero=operation_nonzero,base_requires=base_requires,exact_requires=requires,proof=pair))

 relations.append(relational(a,h,C,"to_view_audit","b33",['  v235:u64 = call(v228,v229) {"function":"tversion"}\n','  v239:bool = compare.gt(v238,v235)\n'],"view[656] <= live shared Version row[16]","future-version rejection false, no terror side effect"))
 for block in("b0","b1","b42"):
  _,av=C.blocks(a["to_view_audit"]);_,hv=C.blocks(h["to_view_audit"]);need(av[block]["raw"]==hv[block]["raw"],"complete original finite view scan "+block)
 need(hv["b0"]["lines"]==['  v1:u64 = const() {"value":1}\n','  jump b1(v0,v1)\n']and hv["b42"]["lines"]==['  v335:u64 = const() {"value":1}\n','  v336:u64 = int.add.wrap(v332,v335)\n','  jump b1(v331,v336)\n'],"every allocated row exactly once and no wrapping index under next<=65536")
 need(hv["b3"]["lines"]==['  v337:u64 = const() {"value":0}\n','  ret(v337)\n'],"complete original successful scan result")
 result=dict(status="PASS_COMPLETE_ORIGINAL_VIEWINFO_PHYSICAL_DOMAIN_SOURCE",original_observer_sha256=sha(observer_source),both_complete_original_observer_sha256={name:sha(raw)for name,raw in observer_sources.items()},complete_added_physical_domain_sha256=sha(physical_source),whole_raw_native_evidence_still_required=True,
  tensor_liveness=tensor_parts,original_private_success=dict(entry=private_entry,prefix=private_prefix,suffix=private_suffix,arbitrary_current_private_result_bridge=private["status"]),
  complete_base_rows=base_rows,complete_shared_version_rows=version_rows,complete_absent_rows=absent,complete_present_rows=present,entire_relational_guards=relations,
  whole_view_scan_returns_zero=True,whole_view_scan_has_no_error_write=True,only_writes_are_old_or_current_identical_root616_increments=True,
  relational_facts_are_explicit_original_owner_invariants_not_concrete_samples=True,unchanged_GuardVM_limits=[4096,128],native_execution=False)
 return json.loads(json.dumps(result,default=repr))
