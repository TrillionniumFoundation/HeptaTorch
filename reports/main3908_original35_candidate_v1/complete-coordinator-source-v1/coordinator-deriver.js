function deriveMain3908Original35Coordinator(input,U) {
    const need=(v,m)=>{if(!v)throw Error("original35 coordinator source: "+m);};
    const original=input.complete_original_coordinator;
    need(U.identity(original).bytes===120839 &&
         U.identity(original).sha256==="ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618",
         "whole fixed original coordinator");
    function blocks(raw) {
        const rows=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)];
        const out={};
        for(let i=0;i<rows.length;i++)out[rows[i][1]]={
            offset:rows[i].index,raw:raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length)};
        return out;
    }
    function region(raw,scope) {
        if(scope===null)return {offset:0,raw};
        const r=blocks(raw)[scope];need(r,scope+" complete definition");return r;
    }
    let current=original;const edits=[];
    for(const plan of input.complete_edit_plan){
        const {label,scope,before,after,count}=plan;
        need(before && before!==after && Number.isSafeInteger(count)&&count>0,label+" exact edit shape");
        const prior=current,r=region(prior,scope);
        need(r.raw.split(before).length-1===count,label+" exact scoped occurrence count");
        const offsets=[];let at=0;
        for(let i=0;i<count;i++){at=r.raw.indexOf(before,at);offsets.push(r.offset+at);at+=before.length;}
        const changed=r.raw.split(before).join(after);
        current=prior.slice(0,r.offset)+changed+prior.slice(r.offset+r.raw.length);
        let restored=current;
        for(let i=offsets.length-1;i>=0;i--){
            const offset=offsets[i]+i*(after.length-before.length);
            need(restored.slice(offset,offset+after.length)===after,label+" coordinate postimage");
            restored=restored.slice(0,offset)+before+restored.slice(offset+after.length);
        }
        need(restored===prior,label+" complete coordinate inverse");
        const inverseRegion=region(current,scope);
        const unique=after!==""&&inverseRegion.raw.split(after).length-1===count;
        if(unique){
            const local=inverseRegion.raw.split(after).join(before);
            need(current.slice(0,inverseRegion.offset)+local+
                 current.slice(inverseRegion.offset+inverseRegion.raw.length)===prior,label+" complete scoped inverse");
        }
        edits.push({...plan,ordinal:edits.length,original_character_offsets:offsets,
                    complete_input:U.identity(prior),complete_output:U.identity(current),
                    complete_coordinate_inverse:true,complete_scoped_inverse:unique});
    }
    const before=blocks(original),after=blocks(current);
    need(JSON.stringify(Object.keys(before))===JSON.stringify(Object.keys(after)),"all original definitions retained");
    const allowed=["build_binding","cat_source_binding","public_f64_view_binding","runner_command","qualify_resource7","main"];
    const changed=Object.keys(before).filter(name=>before[name].raw!==after[name].raw);
    need(changed.length===allowed.length&&changed.every(name=>allowed.includes(name)),"only six declared coordinator definitions change");
    let restored=current;
    for(const e of [...edits].reverse()){
        need(JSON.stringify(U.identity(restored))===JSON.stringify(e.complete_output),"reverse complete output identity");
        for(let i=e.original_character_offsets.length-1;i>=0;i--){
            const at=e.original_character_offsets[i]+i*(e.after.length-e.before.length);
            need(restored.slice(at,at+e.after.length)===e.after,"reverse exact postimage");
            restored=restored.slice(0,at)+e.before+restored.slice(at+e.after.length);
        }
        need(JSON.stringify(U.identity(restored))===JSON.stringify(e.complete_input),"reverse complete input identity");
    }
    need(restored===original,"whole original coordinator inverse");
    for(const name of ["FORWARD_PROOFS","WHEEL_PROOF","GROUPS","SUITE_TIMEOUT_SECONDS"]){
        const a=original.indexOf(name+" = "),b=current.indexOf(name+" = ");
        const value=raw=>{const q=raw.search(/\n\n(?:[A-Z_]+ = |def )/);return q<0?raw:raw.slice(0,q);};
        need(a>=0&&b>=0&&value(original.slice(a))===value(current.slice(b)),"whole original "+name);
    }
    return {schema:"heptatorch.main3908.original35.complete-coordinator-derivation.v1",
        complete_original_coordinator:original,complete_current_coordinator:current,
        original:U.identity(original),current:U.identity(current),complete_edits:edits,
        complete_unchanged_definitions:Object.keys(before).filter(name=>before[name].raw===after[name].raw).map(name=>({name,...U.identity(before[name].raw)})),
        complete_changed_definitions:changed.map(name=>({name,before:before[name].raw,after:after[name].raw,
            original:U.identity(before[name].raw),current:U.identity(after[name].raw)})),
        complete_whole_inverse:true,original_groups:35,original_comparisons:16365,
        separate_original_F64_view_comparisons:1124,original_group_timeouts_unchanged:true,
        original_process_supervisor_unchanged:true,canonical800_modified:false,
        old_profile_globals_monkeypatched:false,original_numeric_functions_modified:false,
        native_executed:false,Torch_executed:false,CPython_executed:false,
        qualification:"SOURCE_ONLY_PENDING_FULL_CHECK_AND_GENERATOR_ACTUAL_SOURCE"};
}
