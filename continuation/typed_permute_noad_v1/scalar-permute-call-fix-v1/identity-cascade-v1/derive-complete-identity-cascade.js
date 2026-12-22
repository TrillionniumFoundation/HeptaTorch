async function deriveTypedScalarIdentityCascade(I,readWhole,H){
 const checks=[],inputs=[],outputs=[];
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const clone=v=>JSON.parse(JSON.stringify(v));
 const pinEqual=(a,b)=>["path","blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 function ck(name,ok,evidence){if(!ok)throw Error("Typed scalar identity cascade: "+name);checks.push({name,status:"PASS",...(evidence===undefined?{}:{evidence})});}
 async function read(pin,label){const source=await readWhole(pin),id=H.identity(source);ck("whole input "+label,["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),{pin,identity:id});inputs.push({label,pin});return source;}
 function state(role,pin,source){ck("ASCII fixed consumer "+role,H.utf8(source).length===source.length);return{role,before:{pin,source},current:source,edits:[]};}
 function editAt(S,label,offset,before,after){ck("exact edit "+S.role+" "+label,S.current.slice(offset,offset+before.length)===before,{offset_bytes:offset,before:H.identity(before),after:H.identity(after)});S.current=S.current.slice(0,offset)+after+S.current.slice(offset+before.length);S.edits.push({label,offset_bytes:offset,before,after});}
 function literal(S,label,before,after,count){ck("literal population "+S.role+" "+label,S.current.split(before).length-1===count,{occurrences:count});let from=0;for(let n=0;n<count;n++){const at=S.current.indexOf(before,from);editAt(S,label+" "+n,at,before,after);from=at+after.length;}}
 function prettyPin(S,label,oldPin,newPin,count){
   ck("same physical pin path "+label,oldPin.path===newPin.path);
   const needle='"path": '+JSON.stringify(oldPin.path);ck("pretty pin population "+S.role+" "+label,S.current.split(needle).length-1===count);
   let from=0;
   for(let n=0;n<count;n++){
    const at=S.current.indexOf(needle,from),start=S.current.lastIndexOf("{",at),end=S.current.indexOf("}",at)+1;
    ck("complete flat pin span "+S.role+" "+label+" "+n,start>=0&&end>at);
    const raw=S.current.slice(start,end),row=JSON.parse(raw);
    ck("old complete pin "+S.role+" "+label+" "+n,pinEqual(row,oldPin)&&Object.values(row).every(v=>v===null||typeof v!=="object"));
    const line=S.current.lastIndexOf("\n",start)+1,indent=S.current.slice(line,start).match(/^ */)[0];
    const render=x=>JSON.stringify(x,null,2).replaceAll("\n","\n"+indent);
    ck("original pin formatting "+S.role+" "+label+" "+n,render(row)===raw);
    const changed={...row};for(const k of ["blob_sha","bytes","sha256"])changed[k]=newPin[k];
    const updated=render(changed);editAt(S,label+" "+n,start,raw,updated);from=start+updated.length;
   }
 }
 function embeddedRows(S,head){const at=S.current.indexOf(head),end=S.current.indexOf("\n",at);ck("one embedded pin line "+S.role,at>=0&&S.current.indexOf(head,at+head.length)===-1&&end>at);const line=S.current.slice(at,end);ck("embedded json.loads closing "+S.role,line.endsWith(")"));return JSON.parse(JSON.parse(line.slice(head.length,-1)));}
 function escapedPin(S,head,label,oldPin,newPin){
   const rows=embeddedRows(S,head),matches=rows.filter(r=>r.path===oldPin.path);ck("one embedded pin role "+S.role+" "+label,matches.length===1&&pinEqual(matches[0],oldPin));
   const row=matches[0],next={...row};for(const k of ["blob_sha","bytes","sha256"])next[k]=newPin[k];
   const encoded=x=>JSON.stringify(JSON.stringify(x)).slice(1,-1);
   literal(S,label,encoded(row),encoded(next),1);
   const after=embeddedRows(S,head),restored=after.map(r=>r.path===oldPin.path?row:r);
   ck("all other embedded pin rows preserved "+S.role+" "+label,same(restored,rows));
 }
 function seal(S){
   let restored=S.current;
   for(let j=S.edits.length-1;j>=0;j--){const e=S.edits[j];ck("inverse exact span "+S.role+" "+j,restored.slice(e.offset_bytes,e.offset_bytes+e.after.length)===e.after);restored=restored.slice(0,e.offset_bytes)+e.before+restored.slice(e.offset_bytes+e.after.length);}
   ck("whole inverse "+S.role,restored===S.before.source&&H.identity(restored).blob_sha===S.before.pin.blob_sha);
   const row={role:S.role,before:S.before,after:{pin:{path:S.before.pin.path,...H.identity(S.current)},source:S.current},complete_ordered_edits:S.edits,complete_restored:{pin:S.before.pin,source:restored}};
   outputs.push(row);return row.after.pin;
 }
 function steps(raw){const starts=[...raw.matchAll(/^      - name: (.*)$/gm)];return starts.map((m,i)=>({name:m[1],source:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length)}));}
 const scalarRaw=await read(I.scalar_proof,"fixed scalar complete inverse"),scalar=JSON.parse(scalarRaw);
 const suiteBefore=await read(I.suite_before,"original suite"),suiteAfter=await read(I.suite_after,"final scalar suite");
 ck("fixed one-line scalar proof joins both whole suite bodies",scalar.before.source===suiteBefore&&scalar.after.source===suiteAfter&&scalar.complete_inverse.source===suiteBefore&&pinEqual(scalar.before.pin,I.suite_before)&&pinEqual(scalar.after.pin,I.suite_after)&&scalar.complete_ordered_edits.length===1);
 const se=scalar.complete_ordered_edits[0];ck("fixed scalar literal is the only suite change",suiteBefore.slice(0,se.offset_bytes)+se.after+suiteBefore.slice(se.offset_bytes+se.before.length)===suiteAfter&&se.before==="            value = parent.permute(*axes)"&&se.after===se.before+" if axes else parent.permute(axes)");
 const C=state("source_checker",I.before.source_checker,await read(I.before.source_checker,"original26 SOURCE checker"));
 const M=state("source_manifest",I.before.source_manifest,await read(I.before.source_manifest,"original SOURCE declaration"));
 const F=state("native_fixture",I.before.native_fixture,await read(I.before.native_fixture,"original native fixture"));
 const SW=state("source_workflow",I.before.source_workflow,await read(I.before.source_workflow,"original SOURCE workflow"));
 const NW=state("native_workflow",I.before.native_workflow,await read(I.before.native_workflow,"original native workflow"));
 const driver=await read(I.original_driver,"unchanged actual driver");
 ck("actual source stage binds fixture source_controls and executes original CLI",driver.includes('controls_pin=I["programs"]["source_controls"]')&&driver.includes('str(controls_path),"--repository",str(root),"--output",str(controls_output)')&&driver.includes('controlled["positive_controls"]==8 and controlled["negative_controls"]==18'));
 ck("unchanged driver contains no fixed stale suite/checker/fixture identity",[I.suite_before.blob_sha,I.suite_before.sha256,I.before.source_checker.blob_sha,I.before.source_checker.sha256,I.before.native_fixture.sha256].every(v=>!driver.includes(v)));
 escapedPin(C,"PINS = json.loads(","suite identity",I.suite_before,I.suite_after);
 const checkerRows=embeddedRows(C,"PINS = json.loads(");
 ck("ten original source inputs and all checker executable suffix unchanged",checkerRows.length===10&&C.current.slice(C.current.indexOf("\nEDITS ="))===C.before.source.slice(C.before.source.indexOf("\nEDITS =")));
 const cp=seal(C);
 prettyPin(M,"suite identity",I.suite_before,I.suite_after,1);
 prettyPin(M,"checker identity",I.before.source_checker,cp,1);
 const mo=JSON.parse(M.before.source),mn=JSON.parse(M.current);
 ck("SOURCE declaration keeps26/8/18/260/36/5 and compile-only suite",mn.expected_controls===26&&mn.expected_positive_controls===8&&mn.expected_negative_controls===18&&mn.expected_complete_function_examinations===260&&mn.expected_static_guard_rows===36&&mn.expected_compiled_python===5&&mn.actual_suite_compile_only===true&&same(mn.actual_plan_population,{paired:70,native_only:15,executed:false}));
 const mr=clone(mn);mr.files=mr.files.map(row=>row.path===I.suite_before.path?mo.files.find(x=>x.path===row.path):row.path===cp.path?mo.files.find(x=>x.path===row.path):row);
 ck("SOURCE declaration whole object inverse changes exactly two pins",same(mr,mo)&&mn.files.length===11);
 const mp=seal(M);
 prettyPin(F,"suite identity",I.suite_before,I.suite_after,2);
 prettyPin(F,"checker identity",I.before.source_checker,cp,2);
 const fo=JSON.parse(F.before.source),fn=JSON.parse(F.current),fr=clone(fn);
 fr.programs.suite=fo.programs.suite;fr.programs.source_controls=fo.programs.source_controls;
 fr.files=fr.files.map(row=>row.path===I.suite_before.path||row.path===cp.path?fo.files.find(x=>x.path===row.path):row);
 ck("native fixture whole object inverse only four pin records",same(fr,fo));
 ck("native fixture original83 files and70/15/140/16 population",fn.files.length===83&&new Set(fn.files.map(r=>r.path)).size===83&&fn.paired_cases===70&&fn.native_only_controls===15&&fn.full_comparisons_planned===140&&fn.empty_owner_proofs_per_cold_execution===16&&fn.per_child_timeout_seconds===600);
 ck("native program suite and checker are identical to declared file pins",pinEqual(fn.programs.suite,fn.files.find(r=>r.path===I.suite_after.path))&&pinEqual(fn.programs.source_controls,fn.files.find(r=>r.path===cp.path)));
 const fp=seal(F);
 escapedPin(SW,"          pins=json.loads(","manifest identity",I.before.source_manifest,mp);
 escapedPin(SW,"          pins=json.loads(","suite identity",I.suite_before,I.suite_after);
 escapedPin(SW,"          pins=json.loads(","checker identity",I.before.source_checker,cp);
 const swRows=embeddedRows(SW,"          pins=json.loads(");
 ck("SOURCE workflow complete12-pin declaration",swRows.length===12&&new Set(swRows.map(r=>r.path)).size===12&&mn.files.every(r=>swRows.some(p=>pinEqual(p,r)))&&swRows.some(r=>pinEqual(r,mp)));
 const sbs=steps(SW.before.source),sas=steps(SW.current);
 ck("SOURCE workflow six steps, labels, triggers and all nonpin steps preserved",sbs.length===6&&sas.length===6&&sbs.every((s,i)=>s.name===sas[i].name)&&SW.before.source.slice(0,SW.before.source.indexOf("    steps:"))===SW.current.slice(0,SW.current.indexOf("    steps:"))&&sbs.every((s,i)=>s.source.includes("          pins=json.loads(")||s.source===sas[i].source));
 const swp=seal(SW);
 const oldFixtureLiteral=JSON.stringify({path:I.before.native_fixture.path,blob_sha:I.before.native_fixture.blob_sha,bytes:I.before.native_fixture.bytes,sha256:I.before.native_fixture.sha256});
 const newFixtureLiteral=JSON.stringify({path:fp.path,blob_sha:fp.blob_sha,bytes:fp.bytes,sha256:fp.sha256});
 literal(NW,"complete native fixture tuple",oldFixtureLiteral,newFixtureLiteral,1);
 literal(NW,"remaining exact native fixture SHA256",I.before.native_fixture.sha256,fp.sha256,9);
 ck("fixture byte count remains unchanged so original archive byte count is exact",fp.bytes===I.before.native_fixture.bytes&&NW.current.includes("assert len(interface_fixture_raw) == "+fp.bytes));
 ck("native complete dual checkout input count remains84",NW.current.includes('assert len(rows)==len({p["path"] for p in rows})==84'));
 const nbs=steps(NW.before.source),nas=steps(NW.current);
 ck("native49 steps, labels, all original limits and header preserved",nbs.length===49&&nas.length===49&&nbs.every((s,i)=>s.name===nas[i].name)&&NW.before.source.slice(0,NW.before.source.indexOf("    steps:"))===NW.current.slice(0,NW.current.indexOf("    steps:")));
 const unchangedNative=nbs.map((s,i)=>({ordinal:i+1,name:s.name,unchanged:s.source===nas[i].source,identity_before:H.identity(s.source),identity_after:H.identity(nas[i].source)}));
 ck("only native steps containing the exact old fixture identity may change",unchangedNative.every((s,i)=>s.unchanged||nbs[i].source.includes(I.before.native_fixture.sha256)));
 ck("native workflow retains source/prepare/build/collect and whole archive",["source \\","prepare.py \\","--phase build","collect \\","interface_fixture[\"files\"]","TYPED_PERMUTE_SCOPE"].every(t=>NW.before.source.includes(t)===NW.current.includes(t)));
 const nwp=seal(NW);
 ck("no stale live suite/checker/manifest/fixture identities remain",!C.current.includes(I.suite_before.blob_sha)&&!M.current.includes(I.suite_before.blob_sha)&&!M.current.includes(I.before.source_checker.blob_sha)&&!F.current.includes(I.suite_before.blob_sha)&&!F.current.includes(I.before.source_checker.blob_sha)&&!SW.current.includes(I.suite_before.blob_sha)&&!SW.current.includes(I.before.source_checker.blob_sha)&&!SW.current.includes(I.before.source_manifest.blob_sha)&&!NW.current.includes(I.before.native_fixture.blob_sha)&&!NW.current.includes(I.before.native_fixture.sha256));
 ck("all five consumer byte lengths unchanged",outputs.every(o=>o.before.pin.bytes===o.after.pin.bytes));
 return{schema:"heptatorch.typed-permute.scalar-call-identity-cascade.v1",status:"PASS_COMPLETE_MINIMAL_LIVE_IDENTITY_CASCADE_SOURCE_ONLY",complete_inputs:inputs,scalar_implementation:{before:I.suite_before,after:I.suite_after,proof:I.scalar_proof,source:suiteAfter},complete_consumers:outputs,production_files:[I.suite_after,cp,mp,fp,swp,nwp],complete_native_step_readback:unchangedNative,unchanged_programs:Object.fromEntries(Object.entries(fo.programs).filter(([name])=>!["suite","source_controls"].includes(name))),unchanged_native_inputs:fo.files.filter(r=>r.path!==I.suite_before.path&&r.path!==I.before.source_checker.path),complete_live_dependency_evidence:{source_checker_hard_pinned_suite:true,driver_executes_fixture_source_checker:true,source_workflow_reads_checker_and_suite_and_manifest:true,both_native_checkouts_read_all83_plus_fixture:true,original_SOURCE_checks:26,actual_suite_compile_only:true,paired_cases:70,native_controls:15,empty_proofs_per_cold:16,strict_comparisons:140},actual_Hosted_JavaScript_literal_forward_inverse:true,actual_CPython:false,actual_native:false,actual_Torch:false,HIA_source_modified:false,native_status9_fix_included:false,original_failures_preserved:true,qualification_granted:false,ref_mutations:0,check_count:checks.length,complete_checks:checks};
}
