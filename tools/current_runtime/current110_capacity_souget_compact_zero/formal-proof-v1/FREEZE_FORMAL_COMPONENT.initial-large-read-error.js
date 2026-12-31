async function(row){
 const q=s=>"'"+s.replace(/'/g,"'\"'\"'")+"'";
 const receipt_root=row.receipt_root;if(typeof receipt_root!=="string")throw Error("explicit receipt root required");
 const py="from pathlib import Path\nimport json,hashlib\np=Path("+JSON.stringify(row.path)+");b=p.read_bytes()\nr=Path("+JSON.stringify(receipt_root)+")/"+JSON.stringify(row.git_blob_sha+".json")+"\nreceipt=json.loads(r.read_bytes())if r.exists()else None\nprint(json.dumps({'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest(),'raw':b.decode('utf-8'),'receipt':receipt},ensure_ascii=True))";
 const rr=await tools.exec_command({cmd:"python -c "+q(py),workdir:"/tmp",max_output_tokens:2000000,yield_time_ms:10000});
 if(rr.exit_code!==0)throw Error("full local transport read failed");
 const d=JSON.parse(rr.output);
 if(d.bytes!==row.bytes||d.sha256!==row.sha256||d.git_blob_sha!==row.git_blob_sha)throw Error("whole local transport pin differs");
 if(d.receipt){if(d.receipt.whole_utf8_equal!==true||d.receipt.fetched_blob_sha!==row.git_blob_sha)throw Error("existing custody receipt mismatch");return{...row,whole_git_readback_equal:true,previous_receipt_reused:true};}
 const made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"utf-8",content:d.raw});
 if(made.isError||made.structuredContent?.sha!==row.git_blob_sha)throw Error("created transport SHA differs");
 const fetched=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:row.git_blob_sha});
 if(fetched.isError||fetched.structuredContent?.content!==d.raw)throw Error("whole transport Git readback differs");
 const receipt={schema:"heptatorch.immutable-blob-full-readback.v1",row:{...row,encoding:"utf-8",receipt_root},created:{structuredContent:made.structuredContent},fetched_blob_sha:row.git_blob_sha,whole_utf8_equal:true};
 const save="from pathlib import Path\nimport json\np=Path("+JSON.stringify(receipt_root)+");p.mkdir(parents=True,exist_ok=True)\nr=p/"+JSON.stringify(row.git_blob_sha+".json")+"\nd=json.loads("+JSON.stringify(JSON.stringify(receipt))+")\nb=(json.dumps(d,sort_keys=True,indent=2)+'\\n').encode()\nwith r.open('xb')as f:f.write(b)\nassert r.read_bytes()==b\nprint(len(b))";
 const wrote=await tools.exec_command({cmd:"python -c "+q(save),workdir:"/tmp",max_output_tokens:1000,yield_time_ms:10000});
 if(wrote.exit_code!==0)throw Error("durable transport receipt failed");
 return{...row,whole_git_readback_equal:true};
}
