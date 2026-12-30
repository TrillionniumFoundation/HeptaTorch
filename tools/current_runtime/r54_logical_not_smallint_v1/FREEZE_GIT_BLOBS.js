async function freezeOne(dir,row,index) {
 const q=s=>"'"+s.replace(/'/g,"'\\''")+"'";
 async function exec(cmd,max=20000){let r=await tools.exec_command({cmd,yield_time_ms:10000,max_output_tokens:max});let output=r.output;while(r.session_id&&r.exit_code===undefined){r=await tools.write_stdin({session_id:r.session_id,chars:"",yield_time_ms:1000,max_output_tokens:max});output+=r.output;}if(r.exit_code!==0)throw Error(output);return output;}
 function utf8base64(s){const t=unescape(encodeURIComponent(s)),a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];for(let i=0;i<t.length;i+=3){const x=t.charCodeAt(i),y=i+1<t.length?t.charCodeAt(i+1):0,z=i+2<t.length?t.charCodeAt(i+2):0;out.push(a[x>>2]+a[((x&3)<<4)|(y>>4)]+(i+1<t.length?a[((y&15)<<2)|(z>>6)]:"=")+(i+2<t.length?a[z&63]:"="));}return out.join("");}
 let off=0,chunks=[];
 while(off<row.bytes){const o=JSON.parse(await exec("python3 -I -S -B /workspace/scratch/d5c0a953b5f8/precision-logical-not-v1/READ_GIT_CHUNK.py "+q(dir)+" "+index+" "+off,26000));chunks.push(o.data_base64);off=o.next_offset;if(o.eof!== (off===row.bytes))throw Error("local EOF");}
 const base64=chunks.join("");
 const create=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"base64",content:base64});
 if(create.structuredContent?.sha!==row.git_blob_sha1)throw Error(JSON.stringify(create));
 const fetched=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:row.git_blob_sha1});
 if(typeof fetched.structuredContent?.content!=="string"||utf8base64(fetched.structuredContent.content)!==base64)throw Error("complete Git readback differs "+row.name);

 const rec={...row,git_blob_sha:row.git_blob_sha1,whole_git_readback:true,original_utf8_content_equal:true,create_response:create,git_fetch_transport_metadata_separately_archived:false};
 const code="import pathlib,sys,json,hashlib;d=pathlib.Path(sys.argv[1]);i=sys.argv[2];r=json.loads(sys.argv[3]);b=pathlib.Path(r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'];(d/('CHECK_'+i+'.json')).write_text(json.dumps(r,sort_keys=True,indent=2)+'\\n');print(json.dumps({'index':int(i),'name':r['name'],'git':r['git_blob_sha'],'bytes':len(b)}))";
 return JSON.parse(await exec("python3 -c "+q(code)+" "+q(dir)+" "+q(String(index).padStart(3,"0"))+" "+q(JSON.stringify(rec)),1000));
}
