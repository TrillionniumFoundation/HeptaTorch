"""Whole original binary cases with a separately proven current geometry guard."""
import hashlib,json,types,sys
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("original resource binary current source: "+m)
def geometry(a,G):
 body=a["resize_inplace_geometry_admit_v1"];root="resize_inplace_geometry_admit_v1";state=G.Symbol("complete-original-state");pointer=G.Symbol("complete-original-descriptor");rows=[]
 cases=[(rank,empty,None)for rank in range(5)for empty in(False,True)]
 cases += [(rank,False,bad)for rank in range(1,5)for bad in range(rank)]
 for rank,empty,bad in cases:
  reads=[];errors=[];count=0 if empty else G.Symbol("arbitrary-nonzero-original-numel",minimum=1)
  def getw(args):
   need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==pointer.name,"all original descriptor field origins")
   offset=args[1].offset;reads.append(offset)
   if offset==0:return rank
   if offset==8:return count
   need(offset in tuple(96+8*i for i in range(rank)),"only all original in-rank dimensions")
   i=(offset-96)//8
   if bad is None or i<bad:return G.Symbol("arbitrary-nonnegative-original-dimension-"+str(i),maximum=(1<<63)-1)
   if i==bad:return G.Symbol("all-negative-dimension-bit-patterns",minimum=1<<63)
   raise ValueError("first negative dimension must stop without later reads")
  def terror(args):need(args==(state,7),"exact added negative-geometry rejection");errors.append(7);return 0
  vm=G.GuardVM(a,readers={"getw":getw},delegates={"terror":terror},inline={root})
  got=vm.run(root,(state,pointer));need(got==(0 if bad is not None else 1)and errors==([7]if bad is not None else[]),"all symbolic geometry outcomes and side effects")
  want=[8,0]+([]if empty else[96+8*i for i in range(rank if bad is None else bad+1)])
  need(reads==want,"entire geometry field read order")
  rows.append(dict(rank=rank,numel_domain="zero"if empty else"all_nonzero_u64",first_negative_dimension=bad,result=got,error_writes=errors,read_offsets=reads,evidence=vm.evidence()))
 need(len(rows)==20,"all original rank/count and first-negative position partitions")
 return dict(status="PASS_COMPLETE_CURRENT_RESIZE_GEOMETRY_SOURCE_DOMAIN",function_sha256=sha(body),body=body.decode(),cases=rows,all_original_numel_values_retained=True,accepted_rank_domain=[0,4],accepted_nonempty_dimension_maximum=(1<<63)-1,actual_full_owner_dimension_obligation_required=True,original_case_or_expected_values_modified=False)
def prove(a,h,G,C,contents):
 domain=geometry(a,G);raw=contents["binary.py"]
 need(sha(raw)=="ab44b023efcb0f880c2962e475362b6ca3448eb41d93dbce880853f82b5df701","entire original binary proof")
 anchor=b"            readers={'dptr':dptr,'getw':getw};delegates={'putw':putw,'public_f64_binary':compute}\n"
 replacement=b"""            def current_geometry(args):
                need(args[0]==state and args[1]in(lp,rp),'same complete original descriptor for actual resize-geometry contract')
                need(CURRENT_GEOMETRY['status']=='PASS_COMPLETE_CURRENT_RESIZE_GEOMETRY_SOURCE_DOMAIN','whole current geometry contract proved')
                return 1
            readers={'dptr':dptr,'getw':getw};delegates={'putw':putw,'public_f64_binary':compute,'resize_inplace_geometry_admit_v1':current_geometry}
"""
 need(raw.count(anchor)==1 and replacement not in raw,"one original complete callee binding")
 derived=raw.replace(anchor,replacement,1);edits=[dict(before=anchor.decode(),after=replacement.decode())]
 finite_edits=[
  ("cases=itertools.product((1,2,3,4),range(4),range(4),kinds,kinds,(0,9))","cases=itertools.product((1,2,3,4),range(4),range(4),kinds,kinds,(0,9),(0,1),(0,1))"),
  ("for opcode,ld,rd,lc,rc,initial in cases:","for opcode,ld,rd,lc,rc,initial,lreq,rreq in cases:"),
  ("32:G.Symbol('arbitrary-original-requires',minimum=0,maximum=1),","32:lreq if left else rreq,"),
  ("initial_error=initial,actual_evidence_sha256=","initial_error=initial,left_requires=lreq,right_requires=rreq,actual_evidence_sha256=")]
 for before,after in finite_edits:
  x,y=before.encode(),after.encode();need(derived.count(x)==1,"unique full finite requirement partition")
  derived=derived.replace(x,y,1);edits.append(dict(before=before,after=after))
 restored=derived
 for edit in reversed(edits):
  x,y=edit["before"].encode(),edit["after"].encode();need(restored.count(y)==1,"unique whole original binary inverse");restored=restored.replace(y,x,1)
 need(restored==raw,"whole original binary proof inverse, all original assertions retained")
 module=types.ModuleType("_s4_complete_original_binary_with_current_geometry");module.__file__="<complete-original-binary-geometry-contract>";module.CURRENT_GEOMETRY=domain;sys.modules[module.__name__]=module
 exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 result=module.prove(a,h,G,C)
 need(result["cases"]==8192,"all original binary partitions times both independent complete requirement bits")
 groups={}
 for row in result["rows"]:
  key=tuple(row[k]for k in("opcode","left_dtype","right_dtype","left_class","right_class","initial_error"))
  groups.setdefault(key,set()).add((row["left_requires"],row["right_requires"]))
 need(len(groups)==2048 and all(v=={(0,0),(0,1),(1,0),(1,1)}for v in groups.values()),"entire exact old2048 partition domain expanded without omission")
 result["original_partitions"]=2048
 result["both_original_requires_domains_fully_partitioned"]=[0,1]
 result["original_partition_requirements_coverage"]=[dict(original_partition=list(k),requires=[list(x)for x in sorted(v)])for k,v in groups.items()]
 result["complete_current_geometry_domain"]=domain
 result["whole_original_binary_helper_inverse"]=dict(original_bytes=len(raw),original_sha256=sha(raw),derived_bytes=len(derived),derived_sha256=sha(derived),edits=edits,whole_file_inverse_exact=True,all_old_assertions_retained=True,all_old_symbolic_requirements_exhaustively_partitioned=True)
 result["additional_physical_obligation"]=dict(all_original_live_binary_operands_complete84_words=True,nonempty_rank0_to4_dimensions_below_2pow63=True,not_yet_discharged=True)
 return result
