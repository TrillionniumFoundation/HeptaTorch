async function freezeUtf8Batch(key,dkey,prefix,dir,count){
 if(!prefix.endsWith("/")||!dir.endsWith("/"))throw Error("directory separator required");
 const inventory=load(key),done=load(dkey)||[],u=eval("("+load("r67:upload")+")"),r=eval("("+load("source:readLocalUtf8")+")");
 for(let i=0;i<done.length;i++)if(done[i].name!==inventory[i].name)throw Error("existing complete prefix mismatch");
 const end=Math.min(done.length+count,inventory.length);
 for(let i=done.length;i<end;i+=4){
  const q=await Promise.allSettled(inventory.slice(i,Math.min(i+4,end)).map(async row=>{
   const z=await r(row.path,row.bytes);
   if(z.pin.sha!==row.git_blob_sha||z.pin.bytes!==row.bytes||z.pin.sha256!==row.sha256)throw Error("complete inventory pin "+row.name);
   return {name:row.name,install_target:prefix+row.name,...await u(z.raw)};
  }));
  const bad=q.find(x=>x.status!=="fulfilled");
  if(bad){store("source:lastUtf8BatchFailure",{at:i,results:q.map(x=>x.status==="fulfilled"?{status:x.status,value:x.value}:{status:x.status,error:String(x.reason)})});throw bad.reason;}
  done.push(...q.map(x=>x.value));store(dkey,done);
 }
 const raw=JSON.stringify({files:done,total:inventory.length},null,2)+"\n";
 await tools.apply_patch("*** Begin Patch\n*** Add File: "+dir+"TRANSPORT_GIT_PROGRESS_"+String(done.length).padStart(4,"0")+".json\n"+raw.trimEnd().split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch");
 return {done:done.length,total:inventory.length};
}
