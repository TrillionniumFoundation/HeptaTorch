"""Negative controls for original-rank metadata exclusion and additional read-only proofs."""
import contextlib,hashlib,io,json,sys
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("original resource negative controls: "+m)
def run(a,h,G,contents,Delta,D,L):
 rows=[]
 def rejected(label,bodies,operation,mutation):
  stream=io.StringIO()
  try:
   with contextlib.redirect_stdout(stream):operation(bodies)
  except (ValueError,AssertionError,KeyError)as error:
   rows.append(dict(name=label,rejected=True,error=repr(error),whole_mutation=mutation,complete_progress_stdout=stream.getvalue()))
  else:raise ValueError("corruption accepted: "+label)
 def change(label,name,before,after,operation):
  old=a[name];before=before.encode();after=after.encode()
  need(old.count(before)==1,"single complete control anchor "+label)
  new=old.replace(before,after,1);need(new.replace(after,before,1)==old,"whole control inverse "+label)
  rejected(label,dict(a,**{name:new}),operation,dict(function=name,before_sha256=sha(old),after_sha256=sha(new),before=old.decode(),after=new.decode(),whole_inverse_exact=True))
 descriptor=lambda bodies:D.prove(bodies,G,L)
 full=lambda bodies:Delta.prove(bodies,h,G,contents)
 change("rank4_metadata_boundary","ua2019_rankn_descriptor_valid","compare.gt(rank,four)","compare.ge(rank,four)",descriptor)
 change("inverted_metadata_rank_edge","ua2019_rankn_descriptor_valid","branch extended extended_metadata(md_s,md_node) good()","branch extended good() extended_metadata(md_s,md_node)",descriptor)
 change("metadata_rank_read_replaced","ua2019_rankn_descriptor_valid",'  rank:u64 = call(md_s,pointer) {"function":"getw"}','  rank:u64 = const() {"value":5}',descriptor)
 change("geometry_effect_changed_to_write","rankn_views_geometry_valid",'{"function":"getw"}\n  v5:bool','{"function":"putw"}\n  v5:bool',descriptor)
 change("original_family_header_changed","ua_family",'{"value":4088}','{"value":4080}',descriptor)
 change("descriptor_caller_changes_selected_node","tosgd_previous_descriptor_valid",'  v18:u64 = call(v16,v17) {"function":"ua2019_rankn_descriptor_valid"}','  corrupt_node:u64 = const() {"value":0}\n  v18:u64 = call(v16,corrupt_node) {"function":"ua2019_rankn_descriptor_valid"}',full)
 change("leaf_inserts_error_state_write","scanad3845_leaf",'block start(start_s:mutbuf,start_node:u64)\n','block start(start_s:mutbuf,start_node:u64)\n  corrupt_one:u64 = const() {"value":1}\n  corrupt_write:u64 = call(start_s,corrupt_one) {"function":"terror"}\n',full)
 change("nonfloating_leaf_returns_one","scanad3845_leaf",'  a42:u64 = const() {"value":0}','  a42:u64 = const() {"value":1}',full)
 change("gradient_nonfloating_return_changes","retainedlayout_gradient_valid",'  a122:u64 = const() {"value":0}','  a122:u64 = const() {"value":1}',full)
 old=contents["predicates.py"];anchor=b"(1,2,3),(0,1)"
 need(old.count(anchor)==1,"entire original dtype-denominator anchor")
 altered=old.replace(anchor,b"(1,2),(0,1)",1);bad=dict(contents,**{"predicates.py":altered})
 rejected("original_twelve_partitions_shrunk",a,lambda bodies:Delta.prove(bodies,h,G,bad),dict(file="predicates.py",before=old.decode(),after=altered.decode(),original_sha256=sha(old),corrupt_sha256=sha(altered),whole_inverse_exact=altered.replace(b"(1,2),(0,1)",anchor,1)==old))
 root="resource_unknown_branch_control"
 body=('fn '+root+'(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\n'
 'block start(s:mutbuf,node:u64)\n'
 '  p:u64 = call(s,node) {"function":"dptr"}\n'
 '  o:u64 = const() {"value":664}\n'
 '  at:u64 = int.add.wrap(p,o)\n'
 '  flags:u64 = call(s,at) {"function":"getw"}\n'
 '  zero:u64 = const() {"value":0}\n'
 '  chosen:bool = compare.eq(flags,zero)\n'
 '  branch chosen yes() no()\n'
 'block yes()\n  one:u64 = const() {"value":1}\n  ret(one)\n'
 'block no()\n  zero:u64 = const() {"value":0}\n  ret(zero)\nend\n').encode()
 rejected("unknown_original_flags_both_edges_checked",dict(a,**{root:body}),lambda bodies:Delta.semantic_exclusion(bodies,G,L,root,1,{}),dict(added_function=root,complete_source=body.decode(),sha256=sha(body)))
 good=body.replace(b'  one:u64 = const() {"value":1}',b'  one:u64 = const() {"value":0}')
 positive=Delta.semantic_exclusion(dict(a,**{root:good}),G,L,root,1,{})
 need(positive["unknown_branches_fully_forked"]==1 and len(positive["complete_return_paths"])==2,"complete original arbitrary flag domain preserved")
 scratchroot="resource_wrong_scratch_control"
 scratch=('fn '+scratchroot+'(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\n'
 'block start(s:mutbuf,node:u64)\n  one:u64 = const() {"value":1}\n'
 '  result:u64 = call(s,node,one) {"function":"scanad3845_gradient"}\n'
 '  ret(result)\nend\n').encode()
 rejected("proved_gradient_requires_exact_zero_scratch",dict(a,**{scratchroot:scratch}),lambda bodies:Delta.semantic_exclusion(bodies,G,L,scratchroot,1,{"scanad3845_gradient":0}),dict(added_function=scratchroot,complete_source=scratch.decode(),sha256=sha(scratch)))
 need(len(rows)==12 and all(x["rejected"]for x in rows),"all twelve additional independent negative controls")
 return dict(status="PASS_ALL12_ADDITIONAL_ORIGINAL_RESOURCE_SOURCE_CORRUPTIONS_REJECTED",count=len(rows),rows=rows,positive_unknown_original_flag_control=positive,original_native_and_numeric_tests_unmodified=True)
