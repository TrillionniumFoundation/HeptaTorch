function verifyMultiBundleTransport(identity) {
  const need=(ok,label)=>{if(!ok)throw Error(label)};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const parameters={limit:16,part:4,maximumBundles:2,maximumPartsPerBundle:4,maximumParts:8,totalSourceBytes:32};
  const names=["payload-diagnostics-a.bin","payload-diagnostics-b.bin"];
  function streaming(inputs,p=parameters) {
    const files=[],work=[],parts=[];let total=0;
    for(const input of inputs) {
      const raw=input.raw;need(total+raw.length<=p.totalSourceBytes,"original complete ZIP extent");
      const start=total;let cursor=0;
      while(cursor<raw.length) {
        const index=Math.floor(total/p.limit);
        need(index<p.maximumBundles,"bundle maximum");
        if(index===work.length)work.push({member:names[index],offset:total,raw:""});
        const row=work[index],count=Math.min(raw.length-cursor,p.limit-row.raw.length);
        need(count>0,"progress");
        row.raw+=raw.slice(cursor,cursor+count);total+=count;cursor+=count;
      }
      files.push({path:input.path,role:input.role,bundle_offset:start,identity:identity(raw)});
    }
    need(total>0&&work.length<=p.maximumBundles&&files.reduce((s,r)=>s+r.identity.bytes,0)===total,"complete files");
    const bundles=work.map((row,index)=>{
      need(row.raw.length>0&&row.raw.length<=p.limit&&(index===work.length-1||row.raw.length===p.limit),"bundle boundary");
      const local=[];
      for(let offset=0;offset<row.raw.length;offset+=p.part) {
        const part={index:parts.length,offset:row.offset+offset,bundle_index:index,bundle_part_index:local.length,bundle_offset:offset,...identity(row.raw.slice(offset,offset+p.part))};
        local.push(part);parts.push(part);
      }
      need(local.length>=1&&local.length<=p.maximumPartsPerBundle,"local part population");
      return {member:row.member,offset:row.offset,identity:identity(row.raw),parts:local,part_count:local.length};
    });
    const raw=work.map(x=>x.raw).join("");
    need(parts.length>=1&&parts.length<=p.maximumParts&&parts.length===Math.ceil(total/p.part)&&parts.reduce((s,r)=>s+r.bytes,0)===total,"all parts EOF");
    return {plan:{layout:"ordered-complete-file-stream-in-bounded-bundles.v2",identity:identity(raw),files,bundles,parts,part_count:parts.length,part_bytes:p.part},members:Object.fromEntries(work.map(x=>[x.member,x.raw]))};
  }
  function independentVerify(packet,inputs,p=parameters) {
    const q=packet.plan,expected=inputs.map(x=>x.raw).join("");
    need(equal(Object.keys(q).sort(),["layout","identity","files","bundles","parts","part_count","part_bytes"].sort()),"exact plan fields");
    need(q.layout==="ordered-complete-file-stream-in-bounded-bundles.v2"&&q.part_bytes===p.part,"wire identity");
    need(expected.length>0&&expected.length<=p.totalSourceBytes,"expected whole size");
    const expectedBundleCount=Math.ceil(expected.length/p.limit);
    need(q.bundles.length===expectedBundleCount&&expectedBundleCount<=p.maximumBundles,"bundle count");
    need(equal(Object.keys(packet.members).sort(),names.slice(0,expectedBundleCount).sort()),"no missing or extra complete bundle");
    let joined="";
    for(let i=0;i<q.bundles.length;i++){
      const b=q.bundles[i],start=i*p.limit,end=Math.min(expected.length,start+p.limit);
      need(equal(Object.keys(b).sort(),["member","offset","identity","parts","part_count"].sort()),"exact bundle fields");
      need(b.member===names[i]&&b.offset===start,"canonical bundle coordinates");
      need(packet.members[b.member]===expected.slice(start,end)&&equal(identity(packet.members[b.member]),b.identity),"whole bundle exact bytes and SHA");
      const first=Math.floor(start/p.part),last=Math.ceil(end/p.part),local=[];
      for(let n=first;n<last;n++){
        const lo=n*p.part,hi=Math.min((n+1)*p.part,expected.length);
        local.push({index:n,offset:lo,bundle_index:i,bundle_part_index:n-first,bundle_offset:lo-start,...identity(expected.slice(lo,hi))});
      }
      need(equal(b.parts,local)&&b.part_count===local.length&&local.length<=p.maximumPartsPerBundle,"whole local part mapping");
      joined+=packet.members[b.member];
    }
    need(joined===expected&&equal(q.identity,identity(joined)),"whole stream exact bytes and SHA");
    let cursor=0;
    need(q.files.length===inputs.length,"complete original file census");
    for(let i=0;i<inputs.length;i++){
      const e=inputs[i],r=q.files[i];
      need(equal(Object.keys(r).sort(),["path","role","bundle_offset","identity"].sort()),"exact file fields");
      need(r.path===e.path&&r.role===e.role&&r.bundle_offset===cursor&&equal(r.identity,identity(e.raw)),"whole original file binding");
      need(joined.slice(cursor,cursor+r.identity.bytes)===e.raw,"whole original file, including cross-bundle bytes");
      cursor+=r.identity.bytes;
    }
    const expectedParts=[];
    for(let i=0;i<Math.ceil(expected.length/p.part);i++){
      const lo=i*p.part,bi=Math.floor(lo/p.limit);
      expectedParts.push({index:i,offset:lo,bundle_index:bi,bundle_part_index:i-bi*(p.limit/p.part),bundle_offset:lo-bi*p.limit,...identity(expected.slice(lo,Math.min(lo+p.part,expected.length)))});
    }
    need(cursor===joined.length&&equal(q.parts,expectedParts)&&q.part_count===expectedParts.length&&q.part_count<=p.maximumParts,"complete global parts and full EOF");
    return {files:inputs.length,bytes:joined.length,bundles:q.bundles.length,parts:q.part_count,crossing:q.files.filter(r=>r.identity.bytes>0&&Math.floor(r.bundle_offset/p.limit)!==Math.floor((r.bundle_offset+r.identity.bytes-1)/p.limit)).length};
  }
  const raw=(n,seed)=>Array.from({length:n},(_,i)=>String.fromCharCode((i*29+seed)%127)).join("");
  const input=lengths=>lengths.map((n,i)=>({path:"original-"+i+".bin",role:i%2?"whole-original-stderr":"whole-original-report",raw:raw(n,i*17+3)}));
  let accepted=0,crossing=0,zeroFiles=0,twoBundles=0;
  for(let a=0;a<=32;a++)for(let b=0;b<=32-a;b++)for(let c=0;c<=32-a-b;c++){
    if(a+b+c===0)continue;
    const rows=input([a,b,c]),result=independentVerify(streaming(rows),rows);
    accepted++;crossing+=result.crossing;zeroFiles+=rows.filter(r=>!r.raw.length).length;if(result.bundles===2)twoBundles++;
  }
  const representativeInputs=input([0,17,12,0]),representative=streaming(representativeInputs);
  independentVerify(representative,representativeInputs);
  const mutations=[
    ["missing second whole bundle",q=>delete q.members[names[1]]],
    ["extra whole bundle",q=>q.members["unexpected.bin"]="x"],
    ["corrupt complete second bundle",q=>q.members[names[1]]="!"+q.members[names[1]].slice(1)],
    ["truncated complete first bundle",q=>q.members[names[0]]=q.members[names[0]].slice(0,-1)],
    ["wrong complete stream SHA",q=>q.plan.identity.sha256="0".repeat(64)],
    ["wrong complete original file SHA",q=>q.plan.files[1].identity.sha256="0".repeat(64)],
    ["omit empty original stream",q=>q.plan.files.shift()],
    ["omit nonempty original file",q=>q.plan.files.splice(2,1)],
    ["wrong file global interval",q=>q.plan.files[2].bundle_offset--],
    ["wrong second bundle global offset",q=>q.plan.bundles[1].offset--],
    ["rename second bundle",q=>q.plan.bundles[1].member="unexpected.bin"],
    ["wrong global part index",q=>q.plan.parts[4].index=3],
    ["wrong local part index",q=>q.plan.parts[4].bundle_part_index=1],
    ["wrong local byte offset",q=>q.plan.parts[4].bundle_offset=1],
    ["wrong global byte offset",q=>q.plan.parts[4].offset--],
    ["wrong part SHA",q=>q.plan.parts[4].sha256="0".repeat(64)],
    ["omit local part",q=>q.plan.bundles[1].parts.pop()],
    ["omit final global part",q=>q.plan.parts.pop()],
    ["wrong part count",q=>q.plan.part_count--],
    ["wrong bundle count",q=>q.plan.bundles.pop()],
    ["unknown layout",q=>q.plan.layout="v1"],
    ["extra plan field",q=>q.plan.extra=true],
    ["extra original file field",q=>q.plan.files[1].extra=true],
    ["trailing whole bytes",q=>q.members[names[1]]+="x"]
  ];
  const rejected=[];
  for(const [name,mutate]of mutations){const q=clone(representative);mutate(q);let refusal=null;try{independentVerify(q,representativeInputs)}catch(e){refusal=e.message}need(refusal,"mutation accepted: "+name);rejected.push({name,refusal});}
  for(const lengths of [[0,0,0],[33],[16,17]]){let refusal=null;try{streaming(input(lengths))}catch(e){refusal=e.message}need(refusal,"invalid size accepted");rejected.push({name:"invalid complete sizes "+lengths,refusal});}
  const real={limit:64*1048576,part:1048576,totalSourceBytes:120143540,maximumBundles:2};
  const sizes=[1,1048575,1048576,1048577,67108863,67108864,67108865,120143540];
  const actualSizeChecks=sizes.map(total=>{
    const count=Math.ceil(total/real.limit),parts=Math.ceil(total/real.part),bundleSizes=Array.from({length:count},(_,i)=>Math.min(real.limit,total-i*real.limit));
    need(count<=2&&parts<=128&&bundleSizes.reduce((s,x)=>s+x,0)===total&&bundleSizes.every(x=>x>0&&x<=real.limit),"real symbolic extent");
    need(bundleSizes.reduce((s,x)=>s+Math.ceil(x/real.part),0)===parts,"real symbolic no part gaps");
    return {whole_bytes:total,bundle_bytes:bundleSizes,part_count:parts,official_job_pages:Math.ceil((parts+1)/100)};
  });
  const pageChecks=[2,65,100,101,116,129].map(total=>({total_jobs:total,pages:Math.ceil(total/100),page_populations:Array.from({length:Math.ceil(total/100)},(_,i)=>Math.min(100,total-i*100))}));
  need(pageChecks.every(r=>r.pages<=2&&r.page_populations.reduce((a,b)=>a+b,0)===r.total_jobs),"complete jobs-page extent");
  return {schema:"heptatorch.short32.multibundle.source-model.v1",scope:"independent JavaScript byte-copy/interval checks; no Python receiver, GitHub job, compiler or native execution",
    parameters,accepted_complete_cases:accepted+1,exhaustive_three_file_cases:accepted,cross_bundle_whole_file_checks:crossing,complete_empty_files:zeroFiles,two_bundle_cases:twoBundles,
    full_representative_input:representativeInputs,full_representative_plan:representative.plan,representative_member_identities:Object.fromEntries(Object.entries(representative.members).map(([k,v])=>[k,identity(v)])),
    negative_controls:rejected,actual_size_symbolic_checks:actualSizeChecks,all_job_pages_symbolic_checks:pageChecks,
    actual_source_ZIP_directory:{member_count:243,uncompressed_bytes:real.totalSourceBytes},maximum_actual_parts:Math.ceil(real.totalSourceBytes/real.part),
    host_short32_v1_must_not_be_used_for_this_v2_layout:true,actual_short32_compiler_diagnostics_received:false};
}
