async function(abs,name){
 if(!abs.startsWith("/workspace/library-files/heptatorch-execution-cp175/")||abs.includes(".download.private")||/[\r\n']/.test(abs))throw Error("unexpected custody path");
 const py="from pathlib import Path\nimport base64,gzip,hashlib,json,os,stat\np=Path("+JSON.stringify(abs)+")\na=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()\nb=p.read_bytes();z=p.lstat();keys=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns');assert tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys)\nb.decode('utf-8');g=gzip.compress(b,mtime=0);assert len(g)<360000\nprint(json.dumps({'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest(),'gzip':base64.b64encode(g).decode(),'source_fields':[str(getattr(a,k))for k in keys]},separators=(',',':')))\n";

 let r=await tools.exec_command({cmd:"python3 - <<'PY'\n"+py+"PY",shell:"bash",workdir:"/",login:false,max_output_tokens:150000,yield_time_ms:10000});
 let output=r.output;
 while(r.session_id!==undefined&&r.exit_code===undefined){
   const next=await tools.write_stdin({session_id:r.session_id,chars:"",yield_time_ms:1000,max_output_tokens:150000});
   output+=next.output;r=next;
 }
 if(r.exit_code!==0)throw Error("whole local text read failed "+name+" exit="+r.exit_code);
 const x=JSON.parse(output),codec=eval("("+load("blob:raw:94f32791a74adb00cb97d7813afa43220571087c")+")")();
 const b=codec.gunzip(codec.b64(x.gzip),x.bytes),raw=codec.utf8(b);
 const H=eval("("+load("source:sha256fn")+")");if(b.length!==x.bytes||H(b).sha256!==x.sha256)throw Error("whole local gzip inverse "+name);
 const fr=eval("("+load("source:freezeRaw:fn")+")");let pin;
 try{pin=await fr(raw,name);}catch(e){store("source:release53174234280:freezeUnknown:"+name,{name,bytes:x.bytes,sha256:x.sha256,git_blob_sha:x.git_blob_sha,error:String(e)});throw e;}
 if(pin.git_blob_sha!==x.git_blob_sha||pin.sha256!==x.sha256||pin.bytes!==x.bytes)throw Error("local/V8/Git full body join "+name);
 store("blob:raw:"+pin.git_blob_sha,null);
 const result={...pin,source_path:abs,source_fields_decimal_strings:x.source_fields};store("source:release53174234280:frozenByName:"+name,result);return result;
}

