function compare3434Active122CompleteStates(baseRaw,actualRaw,identity){
let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error("3434 complete-state differential: "+m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
same(identity(baseRaw),{bytes:4952203,sha256:"9260a0fab04145f20336fb63ef3242a97223459f3f2ddb0f37cd3cbade504620"},"whole base110");
same(identity(actualRaw),{bytes:5036478,sha256:"8de1cda371f64b1cc5048a541d26fd474e71aebc228576e30500f1ce2bd97705"},"whole active122");
const base=JSON.parse(baseRaw),actual=JSON.parse(actualRaw),a=base.complete_states,b=actual.complete_states,keys=Object.keys(a),other=Object.keys(b);
same(keys,other,"same exact58 state identities and insertion order");need(keys.length===58,"58 states");
same(base.original_initial,actual.original_initial,"same whole original initial");same(base.complete_original_initial_state_hex,actual.complete_original_initial_state_hex,"same all initial bytes");
const addedPattern=/^(first|second)-active-binding:[abc]:(query|read):(before|cloned-committed|complete-entry-trial|committed-after)$/;
const rows=[];let newRoles=0,encodedDeltaBytes=0;
for(const key of keys){
 const old=a[key],cur=b[key];same(cur.identity,old.identity,"whole state identity "+key);need(cur.identity.sha256===key,"state map identity key");
 const before=JSON.stringify(old.complete_delta_from_initial),after=JSON.stringify(cur.complete_delta_from_initial);
 need(before===after,"entire complete original delta unchanged "+key);
 const removed=old.roles.filter(x=>!cur.roles.includes(x)),added=cur.roles.filter(x=>!old.roles.includes(x));need(removed.length===0,"all original roles retained");
 need(added.every(x=>addedPattern.test(x)),"only complete new observational roles");
 same(cur.roles.filter(x=>!addedPattern.test(x)),old.roles,"all original role order unchanged");
 need(new Set(cur.roles).size===cur.roles.length,"unique roles");newRoles+=added.length;const delta=identity(after);encodedDeltaBytes+=delta.bytes;
 rows.push({state:cur.identity,complete_delta_identity:delta,complete_delta_bytes_equal:true,original_roles:old.roles,added_roles:added,all_original_roles_preserved_in_order:true});
}
need(newRoles===48,"four exact state roles for each of12 added commands");same(base.final,actual.final,"whole final Owner unchanged");
return {schema:"heptatorch.legacy2023434.active122.complete-state-differential.v1",status:"PASS_ALL58_COMPLETE_STATE_IDENTITIES_AND_DELTAS_UNCHANGED",checks,base:identity(baseRaw),actual:identity(actualRaw),initial:actual.original_initial,final:actual.final,complete_states:58,all58_complete_delta_documents_equal:true,total_encoded_delta_bytes:encodedDeltaBytes,additional_roles:48,complete_state_comparisons:rows,scope:{no_HIA_execution:true,no_new_native_execution:true,complete_delta_documents_compared_byte_for_byte:true,Owner_reconstruction_not_repeated_in_this_function:true,original_base_and_actual_raw_pinned:true,actual_computation_not_replaced:true}};
}