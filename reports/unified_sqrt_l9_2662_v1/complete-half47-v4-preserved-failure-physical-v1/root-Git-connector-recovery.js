return async function(cfg){
 function un(r){if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent??JSON.parse(r.content[0].text);}
 if(!/^[a-zA-Z0-9_]+$/.test(cfg.prefix)||!/^\/home\/agent\/[a-zA-Z0-9_\/.-]+$/.test(cfg.root)||!Array.isArray(cfg.rows)||!cfg.rows.length)throw Error("bounded recovery config");
 const rows=cfg.rows.map(r=>({path:r.path??r.repo_path,blob:r.blob??r.blob_sha??r.git_sha,bytes:r.bytes,sha256:r.sha256,mode:r.mode??420}));
 if(new Set(rows.map(x=>x.path)).size!==rows.length||rows.some(x=>!x.path||x.path.startsWith("/")||x.path.split("/").some(z=>z===".."||z==="")||!/^[a-f0-9]{40}$/.test(x.blob)||!/^[a-f0-9]{64}$/.test(x.sha256)))throw Error("exact bounded rows");
 const meta={schema:"heptatorch.root.complete-Github-connector-to-cloud.v1",repository:cfg.repository??"TrillionniumFoundation/HeptaTorch",ref:cfg.ref,root:cfg.root,files:rows};
 store(cfg.prefix+"_config",meta);
 await tools.apply_patch("*** Begin Patch\n*** Add File: "+cfg.root+"/recovery-config.json\n+"+JSON.stringify(meta)+"\n*** End Patch");
 for(let number=0;number<rows.length;number++){
  const row=rows[number],chunks=[];
  if(row.bytes<=1048576){
   const raw=await tools.mcp__codex_apps__github_fetch_file({repository_full_name:meta.repository,ref:cfg.ref,path:row.path,encoding:"base64"});
   store(cfg.prefix+"_fetch_"+number,raw);const value=un(raw);
   if(value.sha!==row.blob||value.encoding!=="base64"||typeof value.content!=="string"||value.git_lfs_pointer)throw Error("full pinned text response "+number);
   chunks.push(value.content);
  } else {
   const encodedLength=Math.ceil(row.bytes/3)*4,lineCount=Math.ceil(encodedLength/60),pages=Math.ceil(lineCount/10000);
   for(let start=0;start<pages;start+=4){
    const indices=Array.from({length:Math.min(4,pages-start)},(_,k)=>start+k);
    const got=await Promise.allSettled(indices.map(k=>tools.mcp__codex_apps__github_fetch_file({repository_full_name:meta.repository,ref:cfg.ref,path:row.path,encoding:"base64",start_line:k*10000+1,end_line:(k+1)*10000})));
    got.forEach((z,j)=>store(cfg.prefix+"_fetch_"+number+"_page_"+indices[j],z));
    for(let j=0;j<got.length;j++){
     const z=got[j];if(z.status!=="fulfilled")throw Error(String(z.reason));const value=un(z.value);
     if(value.sha!==row.blob||value.encoding!=="base64"||typeof value.content!=="string"||value.git_lfs_pointer)throw Error("complete pinned base64 page "+number+":"+indices[j]);
     const compact=value.content.replace(/\s/g,""),expected=Math.min(600000,encodedLength-indices[j]*600000);
     if(compact.length!==expected)throw Error("exact base64 page character count "+number+":"+indices[j]+":"+compact.length+"/"+expected);
     chunks.push(value.content);
    }
   }
  }
  const parts=[];for(const raw of chunks){
   for(let k=0;k<Math.max(raw.length,1);k+=786432){
    const path=cfg.root+"/transport/"+String(number).padStart(5,"0")+"."+String(parts.length).padStart(3,"0")+".b64";
    const content=raw.slice(k,k+786432);
    await tools.apply_patch("*** Begin Patch\n*** Add File: "+path+"\n"+content.split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch");parts.push(path);
   }
  }
  store(cfg.prefix+"_response_"+number,{sha:row.blob,encoding:"base64",parts,expected_original_bytes:row.bytes});
  store(cfg.prefix+"_fetched",number+1);text({recovery:cfg.prefix,fetched:number+1,total:rows.length,transport_parts:parts.length});
 }
 const script="import base64,hashlib,json,stat\nfrom pathlib import Path\nroot=Path("+JSON.stringify(cfg.root)+")\nconfig=json.loads((root/'recovery-config.json').read_bytes());files=[]\nfor number,row in enumerate(config['files']):\n parts=sorted((root/'transport').glob('%05d.*.b64'%number));assert parts\n encoded=b''.join(p.read_bytes() for p in parts);compact=b''.join(encoded.split());raw=base64.b64decode(compact,validate=True)\n assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],('full size/SHA256',row['path'],len(raw))\n assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\\0'+raw).hexdigest()==row['blob'],('full Git blob',row['path'])\n target=root/'repository'/row['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);target.chmod(row['mode']);assert target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==row['mode']\n files.append(dict(row,complete_original_and_Git_equal=True,complete_local_readback_equal=True))\nresult=dict(status='PASS_COMPLETE_PINNED_GIT_FILES_AND_LOCAL_READBACK',files=files,repository=config['repository'],ref=config['ref'],complete_bytes=sum(r['bytes'] for r in files),native_executed=False,Torch_executed=False)\n(root/'root-complete-readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\\n');print(json.dumps({k:v for k,v in result.items() if k!='files'},sort_keys=True))\n";
 store(cfg.prefix+"_decode_code",script);
 await tools.apply_patch("*** Begin Patch\n*** Add File: "+cfg.root+"/decode.py\n"+script.split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch");
 const terminal=await tools.exec_command({cmd:"python3 -I -S -B "+cfg.root+"/decode.py",yield_time_ms:1000,max_output_tokens:2000});
 store(cfg.prefix+"_decode_terminal",terminal);text(terminal);return terminal;
};