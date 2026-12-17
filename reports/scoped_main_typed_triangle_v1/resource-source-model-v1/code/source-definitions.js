function source_model_definitions(candidate,support,expectedResolution,identity) {
 const need=(v,m)=>{if(!v)throw Error("whole resource source definitions: "+m);};
 need(JSON.stringify(identity(candidate))===JSON.stringify({bytes:9367458,sha256:"fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab"}),"complete unchanged fbf4 source");
 need(JSON.stringify(identity(support))===JSON.stringify({bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"}),"whole frozen rng03 support");
 function split(text){const defs={};for(const m of text.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n/gm)){need(!(m[1]in defs),"unique complete definition");defs[m[1]]=m[0];}need(Object.keys(defs).length===(text.match(/^fn /gm)||[]).length,"every whole function consumed");return defs;}
 const core=split(candidate),extra=split(support),all={...extra,...core};
 need(Object.keys(core).length===2877&&Object.keys(extra).length===18&&Object.keys(all).length===2889,"exact original definition population");
 const duplicates=Object.keys(extra).filter(n=>core[n]).sort().map(name=>({name,core:identity(core[name]),support:identity(extra[name]),same:core[name]===extra[name],chosen:"core"}));
 need(JSON.stringify(duplicates)===JSON.stringify(expectedResolution.duplicate_names),"all six exact whole-body duplicate choices");
 const added=Object.keys(extra).filter(n=>!core[n]).sort();need(JSON.stringify(added)===JSON.stringify(expectedResolution.added_support_names),"all twelve original added support bodies");
 let calls=0;for(const body of Object.values(all))for(const m of body.matchAll(/= call\([^\n]*\) \{"function":"([^"]+)"\}/g)){need(m[1]in all,"every actual HIA callee resolved");calls++;}
 return {definitions:all,proof:{core_functions:2877,support_functions:18,resolved_functions:2889,complete_core_source:identity(candidate),complete_support_source:identity(support),complete_duplicate_choices:duplicates,complete_added_support_names:added,all_named_call_occurrences:calls,core_bodies_unchanged:true,native_executed:false}};
}