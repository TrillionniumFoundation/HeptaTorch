async function(role, groupsToRead=1) {
  const durable='/workspace/heptatorch-current110-scalartype-profile-v1/r53-original-recovery';
  const temporary='/dev/shm/heptatorch-scalartype-r53-original-recovery/'+role;
  const quote=s=>"'"+s.replace(/'/g,"'\\''")+"'";
  const run=async(code,args=[],budget=2000)=>{const r=await tools.exec_command({cmd:'python3 -c '+quote(code)+args.map(x=>' '+quote(x)).join(''),workdir:'/tmp',shell:'/bin/bash',login:false,max_output_tokens:budget});if(r.exit_code!==0)throw Error(r.output);return r.output;};
  const get=async path=>JSON.parse(await run("from pathlib import Path;import sys;p=Path(sys.argv[1]);print(p.read_text() if p.exists() else 'null')",[path],100000));
  const put=async(path,raw)=>{const existing=await get(path);if(existing===null){const r=await tools.apply_patch('*** Begin Patch\n*** Add File: '+path+'\n'+raw.slice(0,-1).split('\n').map(x=>'+'+x).join('\n')+'\n*** End Patch');if(r?.isError)throw Error('original response persistence');}else if(JSON.stringify(existing)!==JSON.stringify(JSON.parse(raw)))throw Error('existing original response differs');};
  const decode=response=>{if(response.isError)throw Error('original H error');const texts=response.content.filter(x=>x.type==='text');if(texts.length!==1)throw Error('one entire original response');return JSON.parse(texts[0].text);};
  if(!['build','readback'].includes(role))throw Error('fixed original role');
  const info=load('scalartype:r53-original-info:'+role),source=decode(info);
  const expected=role==='build'?[51152768,'06867c28ded242d6a7444b8926304ec2e9ba5488d9ec677405dd4bf68cde5a3e']:[658903,'dc5f7f5a48f06bd2ce73a61c97e9ad8fd413719d8ff8df4421aa1775d93144ac'];
  if(source.size!==expected[0]||source.sha256!==expected[1])throw Error('original frozen role');
  await put(durable+'/'+role+'-FILE_INFO.raw.json',JSON.stringify(info,null,2)+'\n');
  const progressPath=durable+'/'+role+'-PROGRESS.json';
  let progress=await get(progressPath);
  if(progress===null)progress={schema:'heptatorch.current110.scalartype.exact-old-r53-transport.v1',host:'desktop',role,source,groups:[]};
  if(JSON.stringify(progress.source)!==JSON.stringify(source)||progress.role!==role)throw Error('same whole original source');
  const totalPages=Math.ceil(source.size/65536),end=Math.min(progress.groups.length+groupsToRead,Math.ceil(totalPages/8));
  for(let i=0;i<progress.groups.length;i++)if(progress.groups[i].first_page!==i*8||progress.groups[i].last_page!==Math.min((i+1)*8,totalPages)-1)throw Error('contiguous frozen pages');
  for(let group=progress.groups.length;group<end;group++) {
    const first=group*8,last=Math.min(first+8,totalPages),responses=[];
    for(let at=first;at<last;at+=2){
      const pages=Array.from({length:Math.min(2,last-at)},(_,i)=>at+i);
      const results=await Promise.allSettled(pages.map(async page=>{
        const request={host:'desktop',path:source.path,expected_version:source.version,offset:page*65536,limit:65536};
        const path=temporary+'/pages/PAGE_'+String(page).padStart(4,'0')+'.raw.json';
        let row=load('scalartype:r53-original-page:'+role+':'+page)||await get(path);
        if(!row){row={page,request,original_response:await tools.mcp__codex_apps__h_binary_read(request)};store('scalartype:r53-original-page:'+role+':'+page,row);}
        await put(path,JSON.stringify(row,null,2)+'\n');const d=decode(row.original_response);
        if(JSON.stringify(row.request)!==JSON.stringify(request)||row.page!==page||d.path!==source.path||d.version!==source.version||d.size!==source.size||d.offset!==page*65536||d.next_offset!==Math.min((page+1)*65536,source.size)||d.eof!==(d.next_offset===source.size))throw Error('whole original page '+page);
        return row;
      }));
      for(let i=0;i<results.length;i++){if(results[i].status!=='fulfilled')throw Error('page '+pages[i]+': '+results[i].reason);responses.push(results[i].value);}
    }
    const name=role+'-MCP_GROUP_'+String(group).padStart(3,'0')+'.json',path=temporary+'/groups/'+name;
    const raw=JSON.stringify({schema:'heptatorch.current110.scalartype.exact-old-r53-page-group.v1',host:'desktop',role,source,responses},null,2)+'\n';
    await put(path,raw);
    const row=JSON.parse(await run("from pathlib import Path;import sys,json,hashlib,base64;p=Path(sys.argv[1]);b=p.read_bytes();q=json.loads(b)\nfor row in q['responses']:\n d=json.loads(next(x['text'] for x in row['original_response']['content'] if x['type']=='text'));r=base64.b64decode(d['data_base64'],validate=True);assert len(r)==d['next_offset']-d['offset'];assert hashlib.sha256(r).hexdigest()==d['chunk_sha256']\nprint(json.dumps({'name':p.name,'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest(),'first_page':q['responses'][0]['page'],'last_page':q['responses'][-1]['page'],'pages':len(q['responses'])}))",[path]));
    const created=await tools.mcp__codex_apps__github_create_blob({repository_full_name:'TrillionniumFoundation/HeptaTorch',content:raw,encoding:'utf-8'});
    if(created.structuredContent?.sha!==row.git_blob_sha)throw Error('whole original group Git creation');
    const back=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:'TrillionniumFoundation/HeptaTorch',blob_sha:row.git_blob_sha});
    if(back.structuredContent?.content!==raw)throw Error('full original group Git readback');
    store('blob:raw:'+row.git_blob_sha,raw);row.immutable_git_complete_readback=true;progress.groups.push(row);
    await run("from pathlib import Path;import sys,os;p=Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True);r=sys.argv[2].encode();temp=p.with_suffix('.pending');f=temp.open('wb');f.write(r);f.flush();os.fsync(f.fileno());f.close();assert temp.read_bytes()==r;os.replace(temp,p)",[progressPath,JSON.stringify(progress,null,2)+'\n']);
    notify({role,groups:progress.groups.length,completed_pages:last,total_pages:totalPages,latest_git:row.git_blob_sha});
  }
  return {role,groups:progress.groups.length,completed_pages:progress.groups.reduce((n,r)=>n+r.pages,0),total_pages:totalPages,complete:progress.groups.length===Math.ceil(totalPages/8)};
}
