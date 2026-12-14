(function verifyRestoration178be(input,U){
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);};
const parse=U.lossless,eq=(a,b)=>U.canon(a)===U.canon(b);
const exact=x=>typeof x==="string"&&x.startsWith("__exact_integer__")?x.slice(17):String(x);
const sdk=r=>{need(r&&r.isError!==true,"positive original SDK");const texts=r.content.filter(x=>x.type==="text").map(x=>x.text);need(texts.length===1,"one original JSON body");return parse(texts[0]);};
const pin=(t,p,m)=>{const a=U.pin(t);need(a.bytes===p.bytes&&a.sha256===p.sha256&&(p.git_blob_sha1===undefined||a.git_blob_sha1===p.git_blob_sha1),m);return a;};
const A=parse(input.authority_text),R=parse(input.report_text),C=input.config;
need(eq(Object.keys(A).sort(),["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort())&&A.schema==="heptatorch.original-H-authority.v1","original six-field H");
need(eq(A.request,input.request),"complete frozen exact restoration request");
const L=parse(A.launch_raw),T=parse(A.terminal_raw);
need(L.job.id===A.job_id&&T.job_id===A.job_id&&L.reused===false,"one unique original job");
for(const k of ["host","executable","args","cwd","idempotency_key"])need(eq(L.job[k],A.request[k]),"exact launch "+k);
need(eq(L.job.env_keys.slice().sort(),Object.keys(A.request.env).sort()),"exact launch environment keys");
need(T.state==="succeeded"&&T.exit_code===0&&T.output_complete===true&&T.output_durable===true&&T.terminal_publication_confirmed===true&&T.timed_out===false&&T.cancelled===false&&T.automatic_retry===false,"original complete succeeded0 terminal");
const streams={};
for(const ch of ["stdout","stderr"]){
 let offset=0,text="";const total=T.log_bytes[ch].stored;
 need(Number.isSafeInteger(total)&&total===T.log_bytes[ch].seen&&T.log_synced[ch]===true&&T.log_truncated[ch]===false&&T.log_errors[ch]===null,"complete original stream "+ch);
 for(const raw of A.output_pages_raw){const p=parse(raw),r=p[ch];need(p.job_id===A.job_id,"same original page job");const bytes=U.utf8(r.text),hex=bytes.map(v=>v.toString(16).padStart(2,"0")).join("");
  need(hex===r.bytes_hex&&r.offset===offset&&r.next_offset===offset+bytes.length&&r.size===total,"whole original text/hex offsets");
  offset+=bytes.length;need(r.eof===(offset===total),"exact original EOF");text+=r.text;
 }
 need(offset===total,"all original bytes");streams[ch]=text;
}
need(streams.stderr===""&&U.utf8(streams.stdout).length===5774,"actual178be complete streams");
const emitted=parse(streams.stdout.trimEnd().split("\n").at(-1));
need(eq(emitted.result,R),"complete physical report equals original stdout.result");
pin(input.report_text,emitted.report,"full physical report pin");
need(R.status==="PASS_ORIGINAL_PARALLEL_ORACLE_RESTORED"&&R.schema==="heptatorch.overlap-vjp167-original-parallel-oracle-restoration.v1","actual restoration report");
need(eq(R.inspection_actual,C.inspection_actual)&&eq(R.inspection_root_closure,C.inspection_root_closure)&&eq(R.inspection_artifacts,C.inspection_artifacts)&&eq(R.current_trigger,C.current_trigger),"complete inspection/root binding");
const expectedCounts={members:25026,regular_files:23005,directories:2020,internal_symlinks:1,regular_bytes:1090371947,whole_original_physical_files:26687,original_base_members:4949,installed_members:12567,installed_bytes:751277549,original1150a_snapshots_fully_rebound:2,original_reference_inputs_rebound:15,original_input_ledger_files:3694,archive_links_retained_unchanged:2};
for(const[k,v]of Object.entries(expectedCounts))need(R[k]===v,"actual fixed count "+k);
for(const k of ["all_original_archive_paths_bytes_modes_owners_links_verified","all_original_base_and_input_metadata_unchanged","all_original_inspection_table_bytes_and_versions_unchanged","no_existing_target_replaced","original_archive_unchanged","original_lock_same_inode_unchanged","restored_file_inodes_are_new","root_rename_ctime_only_exception","old_failed_jobs_preserved"])need(R[k]===true,"actual restoration invariant "+k);
for(const k of ["original_eleven_checks_reexecuted","numerical_qualification_reexecuted","Torch_executed","HIA_native_executed"])need(R[k]===false,"no unrelated execution "+k);
need(R.archive_sha256===C.original_inspection_config.archive.sha256&&R.archive_version===C.original_inspection_config.archive.version&&R.target===C.original_inspection_config.original_target,"original archive and target");
need(R.historical_original_failed_job===C.original_failed_job,"old failure preserved");
const infos={};
for(const row of input.original_infos){const f=sdk(row.response);need(row.request.host==="ai395"&&row.request.path===f.path&&!infos[f.path],"independent original file_info");need(f.mode===f.metadata.mode,"info mode");infos[f.path]=f;}
need(Object.keys(infos).length===7,"all seven independent infos");
const wanted=[emitted.report,R.startup.stdout,R.startup.stderr,R.restored_members,R.python,
 {path:C.original_inspection_config.archive.path,bytes:C.original_inspection_config.archive.size,sha256:C.original_inspection_config.archive.sha256,mode:C.original_inspection_config.archive.mode},
 C.original_inspection_config.original_lock];
for(const p of wanted){const f=infos[p.path];need(f&&f.size===p.bytes&&f.sha256===p.sha256&&f.mode===p.mode,"whole independent original file pin "+p.path);const links=p.path===C.original_inspection_config.archive.path?2:1;need(f.metadata.link_count===links,"original links "+p.path);}
need(infos[C.original_inspection_config.archive.path].version===C.original_inspection_config.archive.version&&infos[C.original_inspection_config.original_lock.path].version===C.original_inspection_config.original_lock.version,"original archive and lock exact versions");
pin(input.startup_stdout,R.startup.stdout,"startup stdout whole pin");pin(input.startup_stderr,R.startup.stderr,"startup stderr whole pin");
need(input.startup_stderr===""&&eq(parse(input.startup_stdout),R.startup.observed)&&R.startup.exit_code===0,"complete stdlib startup");
need(R.startup.observed.executable===R.python.path&&R.startup.observed.version_info[0]===3&&R.startup.observed.version_info[1]===12&&R.startup.observed.isolated===1&&R.startup.observed.no_site===1&&R.startup.observed.dont_write_bytecode===true,"original interpreter isolated startup");
const tablePin=pin(input.restored_members_text,R.restored_members,"complete actual restored member table");
pin(input.member_index_text,C.inspection_artifacts["member-index.json"],"complete original member index");
pin(input.base_index_text,C.inspection_artifacts["original-base-census.json"],"complete original base index");
const table=parse(input.restored_members_text),index=parse(input.member_index_text),base=parse(input.base_index_text);
need(table.schema==="heptatorch.overlap-vjp167-restored-original-parallel-oracle-members.v1"&&table.root===R.target&&table.original_member_index_sha256===R.member_index_sha256&&table.restored_file_inodes_are_new===true,"complete actual restored member envelope");
need(index.schema==="heptatorch.overlap-vjp167-original-parallel-oracle-archive-member-index.v1"&&index.records.length===25026,"original exact archive index");
need(base.actual_members===4949&&base.expected_members===4949&&base.issues.length===0&&Object.keys(base.records).length===4949,"complete base index");
const baseInodes=new Set();
for(const row of Object.values(base.records)){const m=row.metadata;need(m,"original base metadata");baseInodes.add(exact(m.device)+":"+exact(m.inode));}
const entries=Object.entries(table.members),expected=new Map(index.records.map(x=>[x.name,x]));
need(entries.length===25026&&expected.size===25026&&entries.every(([name])=>expected.has(name)),"whole restored path set");
const newInodes=new Set();let regular=0,dirs=0,symlinks=0,total=0;
for(const[name,row]of entries){
 const old=expected.get(name),m=row.metadata;need(row.name===name&&row.kind===old.kind&&m,"whole member role");
 need(m.mode===old.mode&&m.uid===old.uid&&m.gid===old.gid&&(m.type_mode&4095)===m.mode,"original mode and uid/gid");
 need(m.version===[m.device,m.inode,m.bytes,m.mtime_ns,m.ctime_ns].map(exact).join(":"),"lossless full member metadata version");
 const id=exact(m.device)+":"+exact(m.inode);need(!newInodes.has(id)&&!baseInodes.has(id),"unique newly restored inode independent of original base");newInodes.add(id);
 if(row.kind==="regular"){need((m.type_mode&61440)===32768&&m.links===1&&m.bytes===old.bytes&&row.bytes===old.bytes&&row.sha256===old.sha256,"whole original regular bytes/mode/singlelink");regular++;total+=old.bytes;}
 else if(row.kind==="directory"){need((m.type_mode&61440)===16384,"ordinary directory");dirs++;}
 else{need(row.kind==="symlink"&&(m.type_mode&61440)===40960&&m.links===1&&row.target===old.linkname,"exact original internal symlink");symlinks++;}
}
need(regular===23005&&dirs===2020&&symlinks===1&&total===1090371947,"complete restored member census and byte total");
const pythonRow=table.members["oracle/bin/python"],pythonInfo=infos[R.python.path];
need(pythonRow&&pythonRow.bytes===31062600&&pythonRow.sha256==="4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"&&pythonRow.metadata.mode===493&&pythonRow.metadata.version===pythonInfo.version,"original restored Python full table equals independent whole info");
return{schema:"scope-overlap167-restoration178be-complete-lossless-verification-v1",status:"PASS_FULL_ORIGINAL_H_THREE_SMALL_BODIES_SEVEN_INFOS_AND_ALL25026_RESTORED_MEMBERS",job_id:A.job_id,stdout_bytes:5774,stderr_bytes:0,restored_member_table:tablePin,members:entries.length,regular_files:regular,directories:dirs,internal_symlinks:symlinks,regular_bytes:total,base_members:4949,unique_new_inodes:newInodes.size,archive_links_unchanged:2,original_archive_and_lock_versions_unchanged:true,all_uint64_metadata_lossless:true,original_failed_jobs_preserved:true,Oracle_executed:false,native_executed:false};
})