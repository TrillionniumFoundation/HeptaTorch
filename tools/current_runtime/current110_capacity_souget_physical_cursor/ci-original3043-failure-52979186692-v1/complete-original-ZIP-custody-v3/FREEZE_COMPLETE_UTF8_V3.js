async function(row){
 const q=s=>"'"+s.replace(/'/g,"'\\''")+"'";
 let raw="", version=null;
 for(let off=0;;off+=300000){
  const py="from pathlib import Path\nimport hashlib,json,os,stat\np=Path("+JSON.stringify(row.path)+")\nwith p.open('rb') as f:\n a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())\nv=lambda s:[str(getattr(s,'st_'+k))for k in ('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')]\nassert stat.S_ISREG(a.st_mode) and v(a)==v(z)\nassert len(b)=="+row.bytes+" and hashlib.sha256(b).hexdigest()=="+JSON.stringify(row.sha256)+"\nassert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest()=="+JSON.stringify(row.git_blob_sha)+"\ns=b.decode('utf-8');assert s.encode('utf-8')==b\nprint(json.dumps({'part':s["+off+":"+ (off+300000)+"],'done':"+(off+300000)+">=len(s),'version':v(a)},ensure_ascii=True))";
  const r=await tools.exec_command({cmd:"python -I -S -B -c "+q(py),workdir:"/tmp",yield_time_ms:10000,max_output_tokens:200000});
  if(r.exit_code!==0||r.session_id)throw Error("exact local read failed: "+row.name);
  const j=JSON.parse(r.output);
  if(version&&JSON.stringify(version)!==JSON.stringify(j.version))throw Error("physical version changed between chunks");
  version=j.version;raw+=j.part;if(j.done)break;
 }
 const made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"utf-8",content:raw});
 if(made.isError||made.structuredContent?.sha!==row.git_blob_sha)throw Error("Git create SHA mismatch: "+row.name);
 const got=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:row.git_blob_sha});
 if(got.isError||got.structuredContent?.content!==raw)throw Error("whole Git readback mismatch: "+row.name);
 const result={...row,whole_git_readback_equal:true,whole_local_pins_checked_for_every_chunk:true,receipt_transport:"immutable-Git-batch-journal"};
 store("numeric:physical_failure:frozen:"+row.name,result);
 return result;
}
