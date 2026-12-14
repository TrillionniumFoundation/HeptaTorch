return function verifyDiagnosticTransport(log, run, jobs, U) {
  "use strict";
  const PREFIX = "HT_OWN1565_ENVIRONMENT_DIAGNOSTIC_V1 ";
  const ZIP = {bytes:42445567,sha256:"43cfd641221c9189db40c76423b500a7d1e975924555de6fa856e904f7915268"};
  const WORKFLOW = ".github/workflows/own1565-ci-source-cold-v3-environment-diagnostics.yml";
  function need(ok,message){if(!ok)throw Error(message);}
  function same(a,b){return U.canonical(a)===U.canonical(b);}
  function actualPin(raw){return {bytes:raw.length,sha256:U.sha256(raw)};}
  function exactPaths(){
    return ["pipeline/artifact/original/after-launch.json","pipeline/artifact/original/after-launch.stderr","pipeline/artifact/original/after-launch.stdout","pipeline/artifact/original/after/cpuinfo.txt","pipeline/artifact/original/after/initial.json","pipeline/artifact/original/after/meminfo.txt","pipeline/artifact/original/after/python-process-maps.txt","pipeline/artifact/original/after/python-stdlib.json","pipeline/artifact/original/after/result.json","pipeline/artifact/original/after/self-cgroup.txt","pipeline/artifact/original/before-launch.json","pipeline/artifact/original/before-launch.stderr","pipeline/artifact/original/before-launch.stdout","pipeline/artifact/original/before/cpuinfo.txt","pipeline/artifact/original/before/initial.json","pipeline/artifact/original/before/meminfo.txt","pipeline/artifact/original/before/python-process-maps.txt","pipeline/artifact/original/before/python-stdlib.json","pipeline/artifact/original/before/result.json","pipeline/artifact/original/before/self-cgroup.txt","pipeline/artifact/original/scope.txt","pipeline/artifact/result-install.json","pipeline/derivation/actual-environment.json","pipeline/derivation/actual-python-stdlib.json","pipeline/derivation/derivation.json","pipeline/execution/finish-environment/fresh-environment-launcher.json","pipeline/execution/finish-environment/fresh-environment.stderr","pipeline/execution/finish-environment/fresh-environment.stdout","pipeline/execution/finish-environment/fresh-environment/cpuinfo.txt","pipeline/execution/finish-environment/fresh-environment/initial.json","pipeline/execution/finish-environment/fresh-environment/meminfo.txt","pipeline/execution/finish-environment/fresh-environment/python-process-maps.txt","pipeline/execution/finish-environment/fresh-environment/python-stdlib.json","pipeline/execution/finish-environment/fresh-environment/result.json","pipeline/execution/finish-environment/fresh-environment/self-cgroup.txt","pipeline/execution/fresh-environment-launcher.json","pipeline/execution/fresh-environment.stderr","pipeline/execution/fresh-environment.stdout","pipeline/execution/fresh-environment/cpuinfo.txt","pipeline/execution/fresh-environment/initial.json","pipeline/execution/fresh-environment/meminfo.txt","pipeline/execution/fresh-environment/python-process-maps.txt","pipeline/execution/fresh-environment/python-stdlib.json","pipeline/execution/fresh-environment/result.json","pipeline/execution/fresh-environment/self-cgroup.txt","pipeline/execution/result.json"];
  }
  need(typeof log==="string"&&U.utf8(log).length<=33554432,"complete bounded original diagnostic job log");
  need(run&&run.status==="completed"&&run.conclusion==="success"&&run.event==="push"
    &&run.path===WORKFLOW&&run.run_attempt===1&&/^[a-f0-9]{40}$/.test(run.head_sha),
    "actual new completed diagnostic workflow; not producer");
  need(jobs.total_count===1&&jobs.jobs.length===1,"one original diagnostic job");
  const job=jobs.jobs[0];
  need(job.run_id===run.id&&job.head_sha===run.head_sha&&job.status==="completed"
    &&job.conclusion==="success","original diagnostic job metadata");
  const frames=[];
  for(const line of log.split("\n")){
    const m=line.match(/^\uFEFF?\d{4}-\d{2}-\d{2}T[0-9:.]+Z (.*)\r?$/);
    if(!m||!m[1].startsWith(PREFIX+"{"))continue;
    const raw=m[1].slice(PREFIX.length).replace(/\r$/,"");
    frames.push(JSON.parse(raw));
  }
  need(frames.length>=3,"original transport framing present");
  const start=frames[0],manifest=frames[1],complete=frames[frames.length-1];
  need(start.kind==="start"&&manifest.kind==="manifest"&&complete.kind==="complete",
    "ordered start, full manifest, final completion");
  need(frames.every(x=>["start","manifest","part","complete"].includes(x.kind))
    &&frames.filter(x=>x.kind==="start").length===1
    &&frames.filter(x=>x.kind==="manifest").length===1
    &&frames.filter(x=>x.kind==="complete").length===1,"no duplicate or failed transport markers");
  need(start.original_run_id===49344264769&&start.original_run_attempt===1&&start.artifact_id===16785514437
    &&same(start.expected_ZIP,ZIP)&&start.chunk_bytes===8192,"fixed original artifact start");
  const context=start.transport_context;
  need(context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"
    &&context.GITHUB_SHA===run.head_sha&&context.GITHUB_RUN_ID===String(run.id)
    &&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_JOB==="original-environment-diagnostics",
    "new original diagnostic execution context");
  for(const key of ["SOURCE","cold","witness_rerun","native","Torch"])
    need(start[key]===false&&complete[key]===false,"no producer execution: "+key);
  need(manifest.authorization_forwarded_to_download_host===false
    &&Array.isArray(manifest.redirect_hosts)&&manifest.redirect_hosts.length<=3,
    "original credential-separation statement");
  need(complete.status==="PASS_READ_ONLY_ORIGINAL_ARTIFACT_DIAGNOSTICS"
    &&complete.original_run_id===49344264769&&complete.artifact_id===16785514437
    &&same(complete.ZIP,ZIP)&&complete.original_ZIP_whole_hash_verified===true
    &&complete.original_ZIP_bytes_emitted===false&&complete.selected_original_contents_complete===true
    &&complete.all_member_contents_read===false&&same(complete.roles,manifest.roles),
    "complete diagnostic scope and unchanged original ZIP identity");
  const bodies={},counts={},offsets={};
  let total=0;
  for(const [name,row] of Object.entries(manifest.roles)){
    need(Number.isSafeInteger(row.bytes)&&row.bytes>=0&&row.bytes<=4194304
      &&/^[a-f0-9]{64}$/.test(row.sha256)&&row.parts===Math.ceil(row.bytes/8192),
      "bounded role extent/hash");
    total+=row.bytes;need(total<=12713984,"complete diagnostic total, directory and metadata");
    bodies[name]=new Uint8Array(row.bytes);counts[name]=0;offsets[name]=0;
  }
  for(const frame of frames.slice(2,-1)){
    need(frame.kind==="part"&&Object.hasOwn(bodies,frame.role),"declared role only");
    const row=manifest.roles[frame.role],raw=U.unbase64(frame.base64);
    need(frame.index===counts[frame.role]&&frame.offset===offsets[frame.role]
      &&frame.bytes===raw.length&&raw.length===Math.min(8192,row.bytes-frame.offset)
      &&U.sha256(raw)===frame.sha256,"every original complete part exact index/offset/bytes/hash");
    bodies[frame.role].set(raw,frame.offset);counts[frame.role]++;offsets[frame.role]+=raw.length;
  }
  for(const [name,row] of Object.entries(manifest.roles)){
    need(counts[name]===row.parts&&offsets[name]===row.bytes
      &&same(actualPin(bodies[name]),{bytes:row.bytes,sha256:row.sha256}),
      "every complete original role reconstructed");
  }
  need(same(counts,complete.emitted_parts),"all completed part counts");
  for(const n of ["original-run.json","original-artifact.json","original-member-directory.json"])
    need(Object.hasOwn(bodies,n),"required metadata role");
  // Selected JSON diagnostics are retained as exact bytes; no lossy ns parsing.
  const old=JSON.parse(U.decode(bodies["original-run.json"]));
  const art=JSON.parse(U.decode(bodies["original-artifact.json"]));
  const directory=JSON.parse(U.decode(bodies["original-member-directory.json"]));
  need(old.id===49344264769&&old.run_attempt===1&&old.head_sha==="cb661b85b272759dbcaa3fcb9b25cdaf10d0ee8b"
    &&old.path===".github/workflows/own1565-ci-source-cold-v3.yml"
    &&old.status==="completed"&&old.conclusion==="failure","original failed product run preserved");
  need(art.id===16785514437&&art.size_in_bytes===ZIP.bytes&&art.digest==="sha256:"+ZIP.sha256
    &&art.expired===false&&art.workflow_run.id===old.id&&art.workflow_run.head_sha===old.head_sha,
    "original immutable artifact metadata");
  need(same(directory.original_ZIP,ZIP)&&directory.directory_entries===directory.entries.length
    &&directory.directory_entries===complete.directory_entries&&directory.entries.length<=20000
    &&directory.no_extraction===true&&directory.no_product_execution===true
    &&directory.selected_contents_complete===true&&directory.all_member_contents_read===false,
    "complete original central directory and explicit semantic boundary");
  const expected=exactPaths(),seen=new Set(),files=new Set(),selected=[];
  let declared=0,ordinary=0,selectedBytes=0;
  for(let i=0;i<directory.entries.length;i++){
    const e=directory.entries[i],n=e.name;
    need(e.index===i&&typeof n==="string"&&!n.startsWith("/")&&!n.includes("\\")&&!n.includes("\0"),
      "complete unique original member path");
    const normalized=e.directory?n.slice(0,-1):n;
    need(normalized&&normalized.split("/").every(x=>x&&x!=="."&&x!=="..")&&!seen.has(normalized),
      "canonical unique original directory member");
    seen.add(normalized);
    need(typeof e.directory==="boolean"
      &&Number.isSafeInteger(e.bytes)&&e.bytes>=0&&e.bytes<=2147483648
      &&Number.isSafeInteger(e.compressed_bytes)&&e.compressed_bytes>=0&&e.compressed_bytes<=ZIP.bytes
      &&Number.isSafeInteger(e.header_offset)&&e.header_offset>=0&&e.header_offset<ZIP.bytes
      &&Number.isSafeInteger(e.CRC32)&&e.CRC32>=0&&e.CRC32<=4294967295
      &&Number.isSafeInteger(e.external_attr)&&e.external_attr>=0&&e.external_attr<=4294967295
      &&[0,8].includes(e.compression)&&!(e.flag_bits&1),"ordinary bounded original ZIP entry");
    const kind=(e.external_attr>>>16)&61440;
    need([0,32768,16384].includes(kind)&&!(e.directory&&kind===32768)
      &&!(!e.directory&&kind===16384)&&(!e.directory||e.bytes===0),
      "no symbolic or special member and exact empty directory");
    declared+=e.bytes;need(declared<=34359738368,"full directory uncompressed bound");
    if(!e.directory){ordinary++;files.add(n);}
    const chosen=expected.includes(n)&&!e.directory;
    need(e.selected===chosen,"every selection follows exact published46-path set");
    if(chosen){
      selected.push(n);selectedBytes+=e.bytes;
      need(e.bytes<=2097152&&Object.hasOwn(bodies,"original-members/"+n)
        &&same(actualPin(bodies["original-members/"+n]),e.complete_body)
        &&e.complete_body.bytes===e.bytes,"full selected original bytes and declaration");
    }
  }
  selected.sort();
  const missing=expected.filter(n=>!files.has(n));
  need(selectedBytes<=8388608&&ordinary===directory.ordinary_files&&ordinary===complete.ordinary_files
    &&declared===directory.declared_uncompressed_bytes,"all complete directory counts");
  need(same(directory.exact_requested_paths,expected)&&same(directory.selected_paths,selected)
    &&same(complete.selected_paths,selected)&&same(directory.absent_requested_paths,missing)
    &&same(complete.absent_requested_paths,missing),"full explicit selected and absent sets");
  const roleNames=["original-run.json","original-artifact.json","original-member-directory.json",
    ...selected.map(n=>"original-members/"+n)].sort();
  need(same(Object.keys(bodies).sort(),roleNames),"no omitted or additional diagnostic roles");
  return {result:{schema:"heptatorch.own1565.failure-diagnostic-readback.v1",
    status:"PASS_COMPLETE_ORIGINAL_DIAGNOSTIC_TRANSPORT_ONLY",original_run:old.id,
    original_product_conclusion:"failure",transport_run:run.id,transport_job:job.id,
    original_ZIP:ZIP,original_ZIP_body_received:false,directory_entries:directory.entries.length,
    ordinary_files:ordinary,selected_files:selected.length,selected_bytes:selectedBytes,
    declared_uncompressed_bytes:declared,exact_requested_paths:expected,
    selected_paths:selected,absent_requested_paths:missing,
    roles:Object.fromEntries(Object.entries(bodies).map(([k,v])=>[k,actualPin(v)])),
    original_log:U.pin(log),metadata_mode_or_inode_not_inferred_from_ZIP:true,
    SOURCE:false,cold:false,native:false,Torch:false},bodies,directory};
};
