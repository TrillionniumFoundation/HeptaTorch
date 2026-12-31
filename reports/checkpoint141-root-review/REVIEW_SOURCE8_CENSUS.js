function reviewSource8(get,B) {
 const need=(x,m)=>{if(!x)throw Error(m);},J=s=>JSON.parse(get(s));
 const known=J("0bef1dd5df7f0dcb6a1491c2066f38449863a256"),before=new Set(J("b03423d866a7155884eba0a47c57621d126fd62d")),spec=J("09be5082637612411e6461d6d2c94d5802f18652"),all=new Map();
 for(const r of spec.fixed_inputs){if(!all.has(r.sha256))all.set(r.sha256,{bytes:r.bytes,paths:[]});const x=all.get(r.sha256);need(x.bytes===r.bytes,"same original body size");x.paths.push(r.path);}
 const s=new Set(known);need(known.length===738&&s.size===738&&before.size===735&&[...before].every(x=>s.has(x)),"all original cumulative identities");need([...s].every(x=>all.has(x)),"every recovered body in original population");
 const added=[...s].filter(x=>!before.has(x)),targets=["65f3e6524480c316b4d1f3b541a46bd012585122","4cd39c0968d5c0825da67c5f9a59865a1a5708fe","155a281f1bb63129148a15f1a48c1d306cdacbe9"],actual=[];
 for(const sha of targets){const raw=get(sha),p=B.pin(raw);need(B.gitsha(raw)===sha&&added.includes(p.sha256)&&all.get(p.sha256).bytes===p.bytes,"whole new original fixed body");actual.push({git_blob_sha:sha,...p});}
 need(added.length===3&&new Set(actual.map(x=>x.sha256)).size===3&&actual.reduce((n,x)=>n+x.bytes,0)===317444,"exact whole three-body delta");
 const remaining=J("ea1f76c5582dc4ff5d1f95112b1ec9ed753c177e");need(remaining.schema==="heptatorch.source147.complete-unrecovered-original-fixed-bodies.v1"&&remaining.files.length===477,"exact retained remaining schema");
 const seen=new Set();for(const r of remaining.files){need(!s.has(r.sha256)&&!seen.has(r.sha256),"unique original missing body");const x=all.get(r.sha256);need(x&&x.bytes===r.bytes&&JSON.stringify([...x.paths].sort())===JSON.stringify([...r.paths].sort()),"every exact original missing row");seen.add(r.sha256);}
 const bytes=[...s].reduce((n,k)=>n+all.get(k).bytes,0),mb=[...seen].reduce((n,k)=>n+all.get(k).bytes,0),mp=[...seen].reduce((n,k)=>n+all.get(k).paths.length,0);
 need(seen.size+s.size===all.size&&all.size===1215&&bytes===296873265&&mb===132492613&&mp===628&&remaining.unique_bodies===477&&remaining.unique_bytes===mb&&remaining.logical_paths===mp,"complete fixed census");
 return {schema:"heptatorch.checkpoint141.root-source8-census.v1",status:"PASS",fixed_population:1215,fixed_paths:2564,previous735_retained:true,all3_new_original_full_bytes_checked:true,new_bodies:actual,new_bytes:317444,recovered:738,recovered_bytes:bytes,remaining:477,remaining_bytes:mb,remaining_paths:mp,SOURCE_executed:false};
}
