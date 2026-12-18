(async function readLocalText(path){
 if(!/^\/dev\/shm\/heptatorch-[A-Za-z0-9_.\/-]+$/.test(path))throw Error("owned ordinary output path");
 const B=eval(load("byte_helper"))(),q=s=>"'"+s.replace(/'/g,"'\\''")+"'";
 const metaCode="import pathlib,hashlib,json,stat; p=pathlib.Path("+JSON.stringify(path)+"); a=p.lstat(); assert p.resolve()==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1; raw=p.read_bytes(); b=p.lstat(); fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'); assert all(getattr(a,k)==getattr(b,k) for k in fields); print(json.dumps(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),version=[str(getattr(a,k)) for k in fields])))";
 let r=await tools.exec_command({cmd:"python3 -I -S -B -c "+q(metaCode),workdir:"/tmp",max_output_tokens:2000});
 if(r.exit_code!==0)throw Error(JSON.stringify(r));const meta=JSON.parse(r.output);if(meta.bytes>16777216)throw Error("bounded text size");const bytes=new Uint8Array(meta.bytes);
 for(let off=0;off<meta.bytes;off+=24000){
  const size=Math.min(24000,meta.bytes-off),py="import pathlib,base64; p=pathlib.Path("+JSON.stringify(path)+"); fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'); expected="+JSON.stringify(meta.version)+"; a=p.lstat(); assert [str(getattr(a,k)) for k in fields]==expected; f=p.open('rb'); f.seek("+off+"); data=f.read("+size+"); f.close(); b=p.lstat(); assert len(data)=="+size+" and [str(getattr(b,k)) for k in fields]==expected; print(base64.b64encode(data).decode())";
  r=await tools.exec_command({cmd:"python3 -I -S -B -c "+q(py),workdir:"/tmp",max_output_tokens:30000});
  if(r.exit_code!==0)throw Error(JSON.stringify(r));const chunk=B.unbase64(r.output.trim());if(chunk.length!==size)throw Error("complete local range");bytes.set(chunk,off);
 }
 if(B.sha256(bytes)!==meta.sha256)throw Error("whole file SHA");return {path,pin:{bytes:meta.bytes,sha256:meta.sha256},text:B.utf8(bytes),version:meta.version};
})