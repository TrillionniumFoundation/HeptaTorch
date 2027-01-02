(async function(path){
 const q=s=>"'"+s.replace(/'/g,"'\\''")+"'";
 const script=load("owner-fast-local-read-script-v2");if(typeof script!=="string")throw Error("read script missing");
 let r=await tools.exec_command({cmd:"python3 -I -S -B -c "+q(script)+" "+q(path),workdir:"/",shell:"bash",login:false,yield_time_ms:1000,max_output_tokens:1000000});
 let output=r.output;if(r.session_id){const sid=r.session_id;do{r=await tools.write_stdin({session_id:sid,chars:"",yield_time_ms:1000,max_output_tokens:1000000});output+=r.output}while(r.session_id)}
 if(r.exit_code!==0)throw Error("complete transport read process failed "+path);
 const o=JSON.parse(output),p=eval(load("owner-pure-pin-v3")).pin(o.raw);
 if(JSON.stringify(p)!==JSON.stringify(o.pin)||o.physical.length!==9||o.physical.some(x=>typeof x!=="string"))throw Error("whole read identity");
 return o;
})