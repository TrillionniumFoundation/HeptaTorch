function reviewIntegrated3924(input,pin){
 function need(v,m){if(!v)throw Error(m);}
 function equal(a,b,m){need(JSON.stringify(a)===JSON.stringify(b),m);}
 function check(raw,w,m){const p=pin(raw);need(p.bytes===w.bytes&&p.sha256===w.sha256&&(!(w.git_blob||w.git_sha)||p.git_sha===(w.git_blob||w.git_sha)),m);return p;}
 const source=input.source,control=input.control,projection=input.projection;
 check(source["source-index.json"],{bytes:1385,sha256:"eee8668c71263bb4e8d4b24eae0a29191e91ec1e2e5daaa09b78a06eabf96943"},"fixed integrated index");
 const index=JSON.parse(source["source-index.json"]);need(Object.keys(index.files).length===9,"all9 plus index");
 for(const[n,w]of Object.entries(index.files))check(source[n],w,"whole source "+n);
 const current=JSON.parse(source["functions.json"]),previous=JSON.parse(source["predecessor-functions.json"]),d=JSON.parse(source["derivation.json"]),di=JSON.parse(source["predecessor-inverse.json"]);
 need(Object.keys(current).length===78&&Object.keys(previous).length===77&&d.hooks.length===17&&d.forks.length===40,"full common census");
 const inverse={...current};for(const n of di.added_functions){need(n in inverse&&!(n in previous),"added helper");delete inverse[n];}
 for(const e of [...di.edits].reverse()){need(inverse[e.name].split(e.after).length===2,"single previous inverse");inverse[e.name]=inverse[e.name].replace(e.after,e.before);}
 need(JSON.stringify(inverse,null,2)+"\n"===source["predecessor-functions.json"],"entire predecessor77");
 const forks=[];
 for(const r of d.forks){let old=current[r.name];need(pin(old).sha256===r.derived_sha256,"derived fork");for(const[a,b]of[...r.edits].reverse()){need(old.includes(b),"inverse context");old=old.split(b).join(a);}
  need(pin(old).sha256===r.original_sha256,"full original fork");let f=old;for(const[a,b]of r.edits){need(f.includes(a),"forward context");f=f.split(a).join(b);}need(f===current[r.name],"full40 forward/reverse");forks.push({name:r.name,original:pin(old),derived:pin(f)});}
 function bodies(raw){const m=[...raw.matchAll(/^fn (\w+)\(/gm)];need(m.length&&m[0].index===0,"complete math prefix");return Object.fromEntries(m.map((r,i)=>[r[1],raw.slice(r.index,i+1<m.length?m[i+1].index:raw.length)]));}
 const mi=JSON.parse(source["math-inverse.json"]),before=source["math-before.hepta"],after=source["math-after.hepta"],old=bodies(before),now=bodies(after),name=mi.function;
 equal(Object.keys(old),Object.keys(now),"all18 ordered names");need(Object.keys(old).length===18&&name==="cumprodad3845_lane","whole18 population");
 check(before,mi.complete_functions_before,"whole18before");check(after,mi.complete_functions_after,"whole18after");check(old[name],mi.before,"whole lane before");check(now[name],mi.after,"whole lane after");
 need(old[name].split(mi.edit.old).length===2&&now[name].split(mi.edit.new).length===2&&mi.edit.occurrences===1,"one operand swap");
 need(old[name].replace(mi.edit.old,mi.edit.new)===now[name]&&now[name].replace(mi.edit.new,mi.edit.old)===old[name],"whole lane bidirectional inverse");
 need(before.replace(old[name],now[name])===after&&after.replace(now[name],old[name])===before,"whole18 inverse");
 equal(Object.keys(old).filter(n=>old[n]!==now[n]),[name],"all17 other bodies");need(old[name].split("\n")[0]===now[name].split("\n")[0],"full ABI unchanged");
 function wholeInverse(raw,proof,original){check(raw,proof.derived,"derived full program");let b=raw;for(const e of[...proof.edits].reverse()){const count=e.occurrences??1;need(b.split(e.after).length-1===count,"entire inverse context");b=b.split(e.after).join(e.before);}
  check(b,proof.basis,"original full program");if(original!==undefined)need(b===original,"complete supplied basis");let f=b;for(const e of proof.edits){need(f.split(e.before).length-1===(e.occurrences??1),"entire forward context");f=f.split(e.before).join(e.after);}need(f===raw,"entire forward program");return{basis:pin(b),derived:pin(raw),edits:proof.edits.length,whole_forward_reverse:true};}
 const stage=wholeInverse(control["stage-a.py"],JSON.parse(control["stage-a-inverse.json"]),control["basis-stage-a.py"]);
 const preparer=wholeInverse(projection["prepare.py"],JSON.parse(projection["whole-preparation-inverse.json"]));
 const cm=JSON.parse(input.control_manifest);need(cm.files.length===12,"whole12 control publication");
 for(const row of cm.files)check(control[row.path.split("/").at(-1)],row,"full control publication");
 const ci=JSON.parse(control["control-index.json"]);need(Object.keys(ci.files).length===9,"nine indexed controls");
 for(const[n,w]of Object.entries(ci.files))check(control[n],w,"complete control index");
 const req=JSON.parse(control["install-and-project-request.json"]),payload=JSON.parse(req.stdin);
 need(Object.keys(payload).length===10&&req.host==="desktop"&&req.timeout_seconds===3600,"original exact install request");
 for(const[n,s]of Object.entries(payload))need(control[n]===s,"every installed control byte");
 equal(req.args.slice(0,3),["-I","-S","-B"],"original interpreter options");
 check(input.original_portable,{bytes:18771,sha256:"1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e",git_blob:"6b3a32c5b96d51bde4dc381b09291ca0a56c1844"},"full old portable");
 const oldLimits=JSON.parse(input.original_portable.match(/LIMITS = (\{[\s\S]*?\})\n/)[1]),newLimits=JSON.parse(control["build-paired.py"].match(/NATIVE_LIMITS=(\{[^\n]+\})\n/)[1]);
 need(Object.keys(oldLimits).length===13&&Object.keys(newLimits).length===14,"full14 limits");
 for(const[k,v]of Object.entries(oldLimits))need(newLimits[k]===v,"unchanged original limit "+k);
 need(newLimits.image_bytes===16777216,"original image16 tightened bound");
 need(control["basis-portable-image16.py"].includes('len(image) <= LIMITS["link_bytes"]')&&control["basis-portable-image16.py"].includes('len(image) <= LIMITS["image_bytes"]'),"original image16 wrapper exact operation");
 return{schema:"heptatorch.scan3924.integrated-source-control-independent-review.v2",status:"PASS_COMPLETE_SOURCE_INVERSES_AND_STATIC_CONTROL_REVIEW_ONLY",source_index:pin(source["source-index.json"]),source_files:10,common:78,hooks:17,whole_forks:forks,full_functions:3924,complete_original77_recovered:true,math_before:pin(before),math_after:pin(after),math_functions:18,unchanged_math_functions:17,changed_math_function:name,whole18_math_forward_reverse:true,stage_inverse:stage,projection_preparer_inverse:preparer,all_control_files:12,all_installed_control_files:10,original_portable:pin(input.original_portable),original_limits:oldLimits,native_limits:newLimits,all13_original_limits_unchanged:true,original_image16_preserved:true,outer_install_timeout_seconds:3600,phase_timeout_seconds:1200,source_template_status:"PREPARED_NOT_EXECUTED",actual_Python_execution:false,actual_projection_or_partition_execution:false,compiler_executed:false,native_executed:false,Torch_executed:false,numeric_qualification_granted:false};
}
