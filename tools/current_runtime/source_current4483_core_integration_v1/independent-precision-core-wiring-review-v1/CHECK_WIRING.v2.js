function reviewCore4483(current,original,H){
 const checks=[];function need(x,label){if(!x)throw Error(label);checks.push(label);}
 need(H(current).git_blob_sha==="4f13a5aae1871e46a43d0eddde291ccdeac3b797","whole fixed current controller");
 need(H(original).git_blob_sha==="0d77fe1e54e4d4ea78d97569a21dab1dee7190b8","independent whole original prefix");
 need(current.startsWith(original)&&H(original).bytes===137873,"entire137873 original source prefix unchanged");
 const added=current.slice(original.length);
 function fn(name){const begin=added.indexOf("def "+name+"(");need(begin>=0&&added.split("def "+name+"(").length===2,"unique callable present "+name);const tail=added.slice(begin);const m=tail.slice(1).search(/^def |^class /m);return m<0?tail:tail.slice(0,m+1);}
 const bind=fn("bind_current4483"),main=fn("_verify_current4483"),three=fn("three_original_groups_current4483"),wrapper=fn("verify_current4483");
 const one=(text,part,label)=>need(text.split(part).length===2,label);
 one(main," before_models()","exactly one actual physical authorization callback");
 const gate=main.indexOf(" before_models()");
 for(const marker of ["GraphTaskCurrent4483(","ThreeGroupTaskCurrent4483(","current_om=OM.verify("])need(main.indexOf(marker)>gate,"actual model start occurs after callback "+marker);
 need(!bind.includes("OM.verify(")&&!bind.includes("AM.verify("),"binding does not start current Owner or Adjoint model");
 need(bind.includes('reference_current=current')&&bind.includes('new_current=M.parse_source(semantic)')&&bind.includes('reference147_current=reference_current'),"old147 and new4483 parsed definitions retain distinct roles");
 need(bind.includes('len(new_current["definitions"])==4483 and len(new_union["functions"])==157')&&bind.includes('len(new_union["new_helpers"])==27'),"complete4483/157/27 population");
 need(bind.includes('current_semantic_raw=reference_semantic,current_source_relation_raw=layer_inputs["source_relation"]'),"old147 bridge retains reference semantic identity");
 one(main,'current_om,binding["current_owner_reference"]["current"],binding["owner_reference"]["current"],binding["current_owner_reference"]["difference"],\n  binding["current_owner_reference"]["union"],binding["prior47_union_raw"],binding["prior47_current"]["definitions"],\n  binding["reference147_current"]["definitions"],binding["owner_bridge"],binding["owner4483_bridge"])',"Owner exact reference147 union/defs and both distinct bridges");
 need(bind.includes('need(enc(adjoint_request)==enc(Adj4483.CURRENT4483_ADJOINT_ORIGINAL_REQUEST)'),"original eight Adjoint role request stays exact");
 one(three,'prepared=Adj.prepare_current4483(read,binding["adjoint_request"],binding["adjoint4483_bridge"])',"all eight Adjoint reads remain inside post-grant child callable");
 need(three.includes('prepared["model_raw"]==fixed["ADJOINT_MODEL.py"]')&&three.includes('prepared["vm_raw"]==fixed["READ_MODEL.multi.py"]'),"original Adjoint verifier/VM exact bytes");
 need(three.includes('am=AM.verify(adjoint_base,adjoint_spec,fixed["READ_MODEL.multi.py"])'),"actual original Adjoint callable invoked");
 need(three.includes('am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745'),"full1115/745 predicates retained");
 need(three.includes('Adj.negative_controls_current4483(prepared,am)')&&three.includes('["original17_controls"]')&&three.includes('["current14_controls"]'),"old17 and new14 relation refusals retained");
 need(main.includes('current_context=dict(context)')&&main.includes('current_context["counts"]=dict(context["counts"])'),"new context copied with actual post-gate count fields");
 need(bind.includes('current_union=fresh["current_owner_union"],reference_result=layer_inputs["current"]'),"new Owner union is not substituted into historical reference role");
 need(bind.includes('owner_base=owner_base,union=new_union,union_raw=fresh["current_owner_union"]'),"actual Owner model receives entire new union");
 need(bind.includes('all4483_definitions_equal_current=True,all27_helper_owner_ABIs=new_owner_abi'),"full source and helper-owner relations preserved");
 need(bind.includes('Core_grant=False,full_SOURCE_admission=None'),"binding alone grants no qualification");
 need(added.includes('self.cg["memory_max"].strip()=="2147483648"')&&added.includes('self.cg["path"].endswith("/"+CURRENT4483_UNIT)'),"same fixed new source cgroup required");
 need(added.includes('R["initial_cgroup"]==R["final_cgroup"]==self.cg'),"child records and checks same initial/final cgroup");
 need(added.includes('outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648)'),"original180 total and2GiB resource contract");
 need(wrapper.includes('finally:')&&wrapper.includes('task.cleanup()'),"new wrapper retains child cleanup on all outcomes");
 return {schema:"heptatorch.independent-current4483-core-static-wiring-review.v1",status:"PASS_NARROW_SOURCE_BINDING_REVIEW_ONLY",current:H(current),original:H(original),checks,check_count:checks.length,models_executed:false,native_executed:false,actual_parent_authorization_or_cgroup_enforcement_verified:false,new_Core_or_SOURCE_qualification:false};
}
