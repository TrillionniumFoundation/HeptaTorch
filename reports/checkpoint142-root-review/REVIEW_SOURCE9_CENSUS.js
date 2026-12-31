function reviewSource9(get,B) {
 const need=(v,m)=>{if(!v)throw Error(m);},J=s=>JSON.parse(get(s));
 const spec=J("09be5082637612411e6461d6d2c94d5802f18652"),old=new Set(J("0bef1dd5df7f0dcb6a1491c2066f38449863a256")),known=J("0c6eb1390149b1d056dd771467f44aed9058fe41"),current=new Set(known),all=new Map();
 for(const r of spec.fixed_inputs){if(!all.has(r.sha256))all.set(r.sha256,{bytes:r.bytes,paths:[]});const x=all.get(r.sha256);need(x.bytes===r.bytes,"original duplicate-body size");x.paths.push(r.path);}
 need(spec.fixed_inputs.length===2564&&all.size===1215&&known.length===744&&current.size===744&&old.size===738&&[...old].every(k=>current.has(k)),"complete fixed population and old recovered membership");
 need([...current].every(k=>all.has(k)),"all recovered bodies in original fixed census");
 const shas=["73479c426ffac2232427a5d9cf77dca2e9e5c89e","4ef19dfdddbed34f19dd972d9d142ead643fcb7b","2a8ffdb3fd2d95d6cb01a1cdfbae45e7aefe3dcd","2c08f7d8f583fc167b8b80f7b71eec88a3955206","60caa0b0a10861f0eb8b641281e3a700cc7ec644","a55026e1cdc3a4a5919c17bbaaf638230d4e28e6"];
 const original=get("fe010acfe39b8dc9824038c5c8079f6ae31b23e0");
 need(B.gitsha(original)==="fe010acfe39b8dc9824038c5c8079f6ae31b23e0"&&B.pin(original).sha256==="206dc0f983066f69bde1b7c96871657b8f28ec7a16b949dd9cc57d38b61cd62a","whole original v6 request");
 const block=h=>'    "bytes": '+h.bytes+',\n    "path": '+JSON.stringify(h.path)+',\n    "sha256": '+JSON.stringify(h.sha256);
 const left=block(JSON.parse(original).helper);need(original.split(left).length===2,"exact single full helper declaration");
 const added=[...current].filter(k=>!old.has(k)),actual=[];
 for(let i=0;i<shas.length;i++){const version=i+8,sha=shas[i],raw=get(sha),p=B.pin(raw),prefix="r56-current110-source147-controls-v"+version+"/";
  const helper=spec.fixed_inputs.filter(r=>r.path.endsWith(prefix+"CURRENT_TARGET_INTEGRATION.py")),target=spec.fixed_inputs.filter(r=>r.path.endsWith(prefix+"CURRENT_STATIC_REQUEST.json"));
  need(helper.length===1&&target.length===1&&helper[0].bytes===96198&&helper[0].sha256==="0a01b1998194f6e14c577083e7c921637025535bdf6c16d9d43f77dc5dd58307","exact independent original helper");
  const right=block(helper[0]);need(original.replace(left,right)===raw&&raw.split(right).length===2&&raw.replace(right,left)===original,"whole literal recovery and inverse");
  need(B.gitsha(raw)===sha&&p.bytes===target[0].bytes&&p.sha256===target[0].sha256&&added.includes(p.sha256),"every exact fixed original new body");
  actual.push({version,git_blob_sha:sha,...p,whole_literal_forward_inverse_equal:true});
 }
 need(added.length===6&&new Set(actual.map(r=>r.sha256)).size===6&&actual.reduce((n,r)=>n+r.bytes,0)===4412110,"exact six original body increment");
 const remaining=J("255efda515bfc4221ce4b904f00b57aebfc2de52"),seen=new Set();
 need(remaining.schema==="heptatorch.source147.complete-unrecovered-original-fixed-bodies.v1"&&remaining.files.length===471,"exact remaining schema");
 for(const r of remaining.files){const expected=all.get(r.sha256);need(!current.has(r.sha256)&&!seen.has(r.sha256)&&expected&&expected.bytes===r.bytes&&JSON.stringify([...expected.paths].sort())===JSON.stringify([...r.paths].sort()),"complete original remaining identity and paths");seen.add(r.sha256);}
 const recoveredBytes=[...current].reduce((n,k)=>n+all.get(k).bytes,0),missingBytes=[...seen].reduce((n,k)=>n+all.get(k).bytes,0),missingPaths=[...seen].reduce((n,k)=>n+all.get(k).paths.length,0);
 need(seen.size+current.size===1215&&recoveredBytes===301285375&&missingBytes===128080503&&missingPaths===622&&remaining.unique_bodies===471&&remaining.unique_bytes===missingBytes&&remaining.logical_paths===missingPaths,"complete fixed body census");
 return {schema:"heptatorch.checkpoint142.root-source9-census.v1",status:"PASS",fixed_population:1215,fixed_paths:2564,previous738_retained:true,all6_new_original_full_bytes_and_inverses_checked:true,new_bodies:actual,new_bytes:4412110,recovered:744,recovered_bytes:recoveredBytes,remaining:471,remaining_bytes:missingBytes,remaining_paths:missingPaths,SOURCE_executed:false};
}
