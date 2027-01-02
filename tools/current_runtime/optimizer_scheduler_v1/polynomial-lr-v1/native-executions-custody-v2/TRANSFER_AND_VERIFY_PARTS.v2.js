(async function(count){
const read=eval(load("owner-fast-local-read-v2")),freeze=eval(load("owner-freeze-pure-v3")),hash=eval(load("owner-pure-pin-v3"));
const prefix="tools/current_runtime/optimizer_scheduler_v1/polynomial-lr-v1/native-executions-custody-v2",root="/tmp/heptatorch-owner-polynomial-native-custody-v2";
const idx=load("owner-polynomial-native-custody-index");let done=load("owner-polynomial-native-custody-parts-progress")||[];
const equal=(a,b)=>["bytes","sha256","git_blob_sha"].every(k=>a[k]===b[k]);
function decode(s){if(s.length%4!==0||!/^[A-Za-z0-9+/]*={0,2}$/.test(s))throw Error("base64");const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",a=new Uint8Array(s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0));let z=0;for(let i=0;i<s.length;i+=4){let n=(abc.indexOf(s[i])<<18)|(abc.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:abc.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:abc.indexOf(s[i+3]));if(z<a.length)a[z++]=(n>>>16)&255;if(z<a.length)a[z++]=(n>>>8)&255;if(z<a.length)a[z++]=n&255;}return a;}
const pending=idx.parts.filter(p=>!done.some(x=>x.index===p.index)).slice(0,count);
for(let start=0;start<pending.length;start+=4){const batch=pending.slice(start,start+4),got=await Promise.allSettled(batch.map(x=>read(root+"/"+x.file)));
for(let i=0;i<batch.length;i++){if(got[i].status!=="fulfilled")throw got[i].reason;const p=batch[i],r=got[i].value;if(!equal(r.pin,p.content))throw Error("full JSON pin "+p.index);const j=JSON.parse(r.raw);if(j.index!==p.index||j.offset!==p.offset||j.bytes!==p.decoded.bytes||j.sha256!==p.decoded.sha256||!equal(hash.pin(decode(j.base64)),p.decoded))throw Error("decoded transport "+p.index);const row=await freeze(r.raw,prefix+"/"+p.file);done.push({index:p.index,...row});done.sort((a,b)=>a.index-b.index);store("owner-polynomial-native-custody-parts-progress",done);}
const receipt=JSON.stringify({schema:"heptatorch.polynomial.native-custody-upload-progress.v2",index:load("owner-polynomial-native-custody-index-Git"),done,total:idx.part_count,previous_transport_checker_failure:{execution_cell:"g5:71",error:"part pin 0",reason:"object key insertion order comparison; no bytes changed; v2 compares explicit identity fields"}},null,2)+"\n";
const q=s=>"'"+s.replace(/'/g,"'\\''")+"'",py="import pathlib,sys,os; p=pathlib.Path(sys.argv[1]); b=sys.argv[2].encode(); t=p.with_suffix('.next'); t.write_bytes(b); assert t.read_bytes()==b; os.replace(t,p); print(len(b))";
const save=await tools.exec_command({cmd:"python3 -I -S -B -c "+q(py)+" "+q("/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/NATIVE_CUSTODY_UPLOAD_PROGRESS.v2.json")+" "+q(receipt),workdir:"/",shell:"bash",login:false,max_output_tokens:200});if(save.exit_code!==0)throw Error("progress persistence");
notify({full_Git_verified_parts:done.length,total:idx.part_count});
}
return{whole_Git_parts:done.length,total:idx.part_count};
})