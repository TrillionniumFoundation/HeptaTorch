function reviewSource7(get,B,parseLossless){
 const need=(x,m)=>{if(!x)throw Error(m)},J=x=>JSON.parse(get(x));
 const spec=J("09be5082637612411e6461d6d2c94d5802f18652"),all=new Map(),paths=new Set();
 for(const r of spec.fixed_inputs){need(!paths.has(r.path),"duplicate original path");paths.add(r.path);if(!all.has(r.sha256))all.set(r.sha256,{bytes:r.bytes,paths:[]});const b=all.get(r.sha256);need(b.bytes===r.bytes,"same-body size");b.paths.push(r.path);}
 need(paths.size===2564&&all.size===1215&&[...all.values()].reduce((s,x)=>s+x.bytes,0)===429365878,"whole original fixed population");
 const old=new Set(J("54cdecb6406cb73ad440572bf84ae6a4981bbd4f")),knownList=J("b03423d866a7155884eba0a47c57621d126fd62d"),known=new Set(knownList);
 need(old.size===730&&known.size===735&&knownList.length===735,"exact old/new body counts");for(const k of old)need(known.has(k),"no earlier body lost");for(const k of known)need(all.has(k),"no new population member invented");
 const plan=J("c284c68c5065bbbcd798a76d5a9d7ceb3009c406"),delta=[...known].filter(k=>!old.has(k)).sort();
 need(JSON.stringify(delta)===JSON.stringify([...plan.fixed_new_targets].sort()),"exact five fixed-body delta");need(delta.length===5&&delta.reduce((n,k)=>n+all.get(k).bytes,0)===54398446,"complete delta byte count");
 const rec=[...known].reduce((n,k)=>n+all.get(k).bytes,0),missing=[...all].filter(([k])=>!known.has(k)),mb=missing.reduce((n,[k,v])=>n+v.bytes,0),mp=missing.reduce((n,[k,v])=>n+v.paths.length,0);
 need(rec===296555821&&missing.length===480&&mb===132810057&&mp===631,"whole recovered/missing byte and path census");
 const rem=J("469d6bed3be3c521d87b745ee981d2d633dab0ed"),rows=rem.remaining,seen=new Set();
 need(Array.isArray(rows)&&rows.length===480,"complete remaining480 rows");
 for(const r of rows){const a=all.get(r.sha256);need(a&&!known.has(r.sha256)&&!seen.has(r.sha256),"original unique missing body");seen.add(r.sha256);need(a.bytes===r.bytes&&JSON.stringify([...a.paths].sort())===JSON.stringify([...r.paths].sort()),"all original missing paths and sizes");}
 const reportSha="a228c076be31bf3d67c23ed0714e72bad0f61ef5",raw=get(reportSha),report=parseLossless(raw);
 need(report.status==="PASS_COMPLETE_PERSISTED_BYTES"&&report.complete_outputs===9&&report.complete_output_bytes===118466010&&report.reads.length===9,"complete original observed readback report");
 need(plan.files.length===9&&plan.expected_count===9&&plan.expected_bytes===118466010,"entire original plan");
 for(let i=0;i<plan.files.length;i++){const p=plan.files[i],r=report.reads[i];need(p.path===r.path&&p.bytes===r.bytes&&p.sha256===r.sha256&&!r.raw_Git_upload_claimed,"exact plan / original report target");for(const k of Object.keys(r.before))need(r.before[k]===r.after[k],"lossless original physical before/after field "+k);}
 for(const k of delta)need(report.reads.some(r=>r.sha256===k&&r.bytes===all.get(k).bytes),"every new fixed body in entire recorded readback");
 for(const r of plan.source_reports){const s=get(r.git_blob_sha),p=B.pin(s);need(p.bytes===r.bytes&&p.sha256===r.sha256&&B.gitsha(s)===r.git_blob_sha,"whole original reconstruction report");}
 return {schema:"heptatorch.cp140.root-source7-fixed-population-review.v1",status:"PASS",fixed_original_population:{unique_bodies:1215,paths:2564,unique_bytes:429365878},previous_recovered_bodies:730,new_fixed_bodies:5,new_fixed_bytes:54398446,cumulative_recovered_bodies:735,cumulative_recovered_bytes:rec,remaining_bodies:480,remaining_bytes:mb,remaining_paths:mp,complete_original_report:{git_blob_sha:reportSha,...B.pin(raw)},all_original_nanosecond_metadata_compared_losslessly:true,complete9_output_report_bound_to_fixed_plan:true,root_reexecuted_large_reconstruction:false,root_read_large_original_outputs:false,SOURCE_executed:false,full_SOURCE_admission:false};
}
