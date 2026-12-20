function createGenerator64SemanticSupport(U, parseJSON) {
  "use strict";
  const audit={check_count:0, stages:[], complete_JSON_parses:[]};
  const has=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  function need(ok,label){audit.check_count++;if(!ok){const e=new Error("Generator64 actual source semantics: "+label);e.semantic_audit={check_count:audit.check_count,stages:audit.stages};throw e;}}
  function sorted(value){if(Array.isArray(value))return value.map(sorted);if(value!==null&&typeof value==="object"){const out=Object.create(null);for(const k of Object.keys(value).sort())out[k]=sorted(value[k]);return out;}return value;}
  const canonical=value=>JSON.stringify(sorted(value));
  function equal(a,b,label){need(canonical(a)===canonical(b),label);}
  function keys(o,names,label){need(o!==null&&typeof o==="object"&&!Array.isArray(o),label+" object");equal(Object.keys(o).sort(),names.slice().sort(),label+" complete keys");}
  function integer(v,min,max,label){need(Number.isSafeInteger(v)&&v>=min&&v<=max,label+" exact bounded integer");return v;}
  function digest(v,label){need(typeof v==="string"&&/^[a-f0-9]{64}$/.test(v),label+" complete SHA256");}
  function identity(v,label){keys(v,["bytes","sha256"],label);integer(v.bytes,0,67108864,label+" bytes");digest(v.sha256,label);}
  function physical(v,bytes,label){keys(v,["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"],label);
    for(const k of Object.keys(v))need(typeof v[k]==="string"&&/^(?:0|-?[1-9][0-9]*)$/.test(v[k]),label+" "+k+" preserved decimal");
    need(BigInt(v.st_dev)>=0n&&BigInt(v.st_ino)>0n&&(BigInt(v.st_mode)&0o170000n)===0o100000n&&BigInt(v.st_nlink)===1n,label+" actual regular single-link object");
    need(BigInt(v.st_size)===BigInt(bytes),label+" complete physical bytes");
    return v;
  }
  function relative(v,label){need(typeof v==="string"&&v.length>0&&!v.startsWith("/")&&!v.includes("\\")&&v.split("/").every(p=>p&&p!=="."&&p!==".."),label+" exact safe relative path");}
  function parse(raw,label){const result=parseJSON(raw);need(result.stats.complete_parse===true&&result.stats.complete_characters===raw.length&&result.stats.duplicate_keys_rejected===true&&result.stats.all_unsafe_numeric_lexemes_preserved===true,label+" entire lossless JSON");
    audit.complete_JSON_parses.push({name:label,identity:U.identity(raw),stats:result.stats});return result.value;}
  function stage(name,begin,result){audit.stages.push({name,checks:audit.check_count-begin,result});return result;}
  const idName=/^[A-Za-z_][A-Za-z_0-9]*$/;
  function abi(value,label){need(Array.isArray(value)&&value.length===3&&value.every(Array.isArray),label+" complete triple");
    value.forEach((part,i)=>{for(const t of part)need(typeof t==="string"&&idName.test(t),label+" token "+i);});
    need(value[0].length<=16&&value[1].length<=3,label+" original parameter/result caps");
    equal(value[2],[...new Set(value[2])].sort(),label+" original unique sorted effects");return value;}
  function hia(raw,name,path){
    const mark=audit.check_count;need(typeof raw==="string"&&/^[\x00-\x7f]*$/.test(raw),name+" complete ASCII source");
    need(raw.length<=1048576,name+" source cap");
    const head=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z_0-9]*)\n/.exec(raw);
    need(!!head,name+" original module envelope");
    let cursor=head[0].length;const exportsMatch=/^exports\(([A-Za-z_][A-Za-z_0-9]*(?:,[A-Za-z_][A-Za-z_0-9]*)*)\)\n/.exec(raw.slice(cursor));
    need(!!exportsMatch,name+" complete exports envelope");
    const exports=exportsMatch[1].split(",");equal([...new Set(exports)],exports,name+" export uniqueness");
    const exportsRaw=exportsMatch[0];cursor+=exportsRaw.length;
    const definitions=Object.create(null),imports=Object.create(null),signatures=Object.create(null),calls=Object.create(null),records=[];
    const header=/fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/y;
    let sawBody=false,blocks=0,instructions=0;
    while(cursor<raw.length){
      header.lastIndex=cursor;const m=header.exec(raw);need(!!m,name+" complete declaration at "+cursor);
      const fname=m[1];need(!has(signatures,fname),name+" unique declaration "+fname);
      const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
      for(const p of params)need(/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(p),name+" exact parameter "+fname);
      need(new Set(effects).size===effects.length,name+" unique effects "+fname);
      const sig=abi([params.map(p=>p.split(":")[1]),results,effects.slice().sort()],name+"/"+fname);
      signatures[fname]=sig;
      let end=header.lastIndex,kind;
      if(m[5]==="external()"){need(!sawBody,name+" externals precede full bodies");imports[fname]=sig;kind="external";}
      else {sawBody=true;const stop=raw.indexOf("\nend\n",end);need(stop>=end,name+" complete function EOF "+fname);end=stop+5;kind="definition";
        const body=raw.slice(cursor,end),bh=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
        integer(bh.length,1,256,name+" blocks/function "+fname);for(const b of bh)need(!b[1]||b[1].split(",").length<=16,name+" block params "+fname);
        const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
        equal(targets.length,body.split(" = call(").length-1,name+" full call envelope "+fname);
        definitions[fname]=body;calls[fname]=targets;blocks+=bh.length;instructions+=body.split(" = ").length-1;
      }
      records.push({kind,name:fname,start:cursor,end,raw:raw.slice(cursor,end),ABI:sig});cursor=end;
    }
    need(cursor===raw.length&&Object.keys(definitions).length>0,name+" whole source EOF");
    for(const x of exports)need(has(definitions,x),name+" local export "+x);
    need(Object.keys(signatures).length<=256&&blocks<=2560&&instructions<=8192,name+" original unit budgets");
    const bodies=[];let all=0,external=0;
    for(const [fname,body] of Object.entries(definitions)){
      const targets=calls[fname],counts=Object.create(null);let ext=0;
      for(const target of targets){need(has(signatures,target),name+" complete callee "+fname+" -> "+target);counts[target]=(counts[target]||0)+1;if(has(imports,target))ext++;}
      all+=targets.length;external+=ext;bodies.push({name:fname,source:U.identity(body),ABI:signatures[fname],all_call_sites:targets.length,external_call_sites:ext,complete_callee_multiset:sorted(counts)});
    }
    const row={name,path,source:U.identity(raw),functions:Object.keys(definitions).length,signatures:Object.keys(signatures).length,blocks,instructions,exports,imports:sorted(imports),complete_defined_function_order:Object.keys(definitions)};
    return {row,calls:{name,all_call_sites:all,predicted_external_call_sites:external},bodies,definitions,imports,signatures,targets:calls,records,module:head[0],exportsRaw,checks:audit.check_count-mark};
  }
  function facts(value,label,packing,limits,topological){
    const begin=audit.check_count;
    keys(value,["actual_image","actual_objects_created","complete_body_bindings","complete_provider_ABIs","complete_unit_call_metrics","complete_unit_roster","global_exports","module_dependencies","qualification","source_call_prediction","total_native_defined_functions"],label);
    const rows=value.complete_unit_roster, metrics=value.complete_unit_call_metrics, bindings=value.complete_body_bindings;
    need(Array.isArray(rows)&&rows.length===64&&Array.isArray(metrics)&&metrics.length===64&&Array.isArray(bindings)&&bindings.length===64,label+" exact64 complete tables");
    need(value.actual_image===null&&value.actual_objects_created===0&&value.qualification==="HOLD",label+" source-only boundary");
    const names=rows.map(x=>x.name);need(names.every(n=>typeof n==="string"&&idName.test(n))&&new Set(names).size===64,label+" complete64 unique unit names");
    const providers=Object.create(null),deps=Object.create(null),unitAudits=[];
    const topo=topological?new Map(topological.map((n,i)=>[n,i])):null;
    if(topo)need(topological.length===3908&&topo.size===3908,label+" independent core topological population");
    let all=0,external=0,defs=0,coreNames=[];
    for(let i=0;i<64;i++){
      const ub=audit.check_count,r=rows[i],metric=metrics[i],bb=bindings[i],local=new Map();
      keys(r,["name","path","source","functions","signatures","blocks","instructions","exports","imports","complete_defined_function_order"],label+" unit "+i);
      relative(r.path,label+" unit "+i);identity(r.source,label+" unit "+i);
      integer(r.source.bytes,1,limits.source_bytes,label+" source cap "+i);
      for(const k of ["functions","blocks","instructions"])integer(r[k],1,Math.min(packing[k],limits[k]),label+" packing "+i+"/"+k);
      integer(r.signatures,1,limits.functions,label+" signature cap "+i);
      need(Array.isArray(r.complete_defined_function_order)&&r.complete_defined_function_order.length===r.functions&&new Set(r.complete_defined_function_order).size===r.functions,label+" full function order "+i);
      need(Array.isArray(r.exports)&&new Set(r.exports).size===r.exports.length,label+" full export uniqueness "+i);
      keys(bb,["ordinal","unit","complete_bodies"],label+" body table "+i);need(bb.ordinal===i&&bb.unit===r.name&&Array.isArray(bb.complete_bodies)&&bb.complete_bodies.length===r.functions,label+" complete body population "+i);
      equal(bb.complete_bodies.map(b=>b.name),r.complete_defined_function_order,label+" exact body order "+i);
      need(r.signatures===r.functions+Object.keys(r.imports).length,label+" signatures and imports "+i);
      for(const [n,a] of Object.entries(r.imports)){need(idName.test(n),label+" import name "+i+"/"+n);abi(a,label+" import ABI "+i+"/"+n);}
      for(const b of bb.complete_bodies){
        keys(b,["ABI","all_call_sites","complete_callee_multiset","external_call_sites","name","source"],label+" body "+i+"/"+b.name);
        need(idName.test(b.name)&&!local.has(b.name)&&!has(r.imports,b.name),label+" local name "+i+"/"+b.name);
        identity(b.source,label+" body "+i+"/"+b.name);integer(b.source.bytes,1,r.source.bytes,label+" complete body bytes "+i+"/"+b.name);abi(b.ABI,label+" body ABI "+i+"/"+b.name);local.set(b.name,b);
      }
      let unitAll=0,unitExternal=0;
      for(const b of bb.complete_bodies){
        let n=0,e=0;need(b.complete_callee_multiset&&typeof b.complete_callee_multiset==="object"&&!Array.isArray(b.complete_callee_multiset),label+" complete call map "+i+"/"+b.name);
        for(const [target,count] of Object.entries(b.complete_callee_multiset)){
          need(idName.test(target),label+" callee identifier "+i+"/"+b.name);integer(count,1,8192,label+" full call multiplicity "+i+"/"+b.name+"/"+target);
          need(local.has(target)||has(r.imports,target),label+" fully resolved callee "+i+"/"+b.name+"/"+target);
          if(topo&&i>0&&i<63){need(topo.has(b.name),label+" core caller in original DAG "+b.name);if(topo.has(target))need(topo.get(target)<topo.get(b.name),label+" original full function DAG "+b.name+"/"+target);}
          n+=count;if(has(r.imports,target))e+=count;
        }
        equal(b.all_call_sites,n,label+" all calls "+i+"/"+b.name);equal(b.external_call_sites,e,label+" external calls "+i+"/"+b.name);unitAll+=n;unitExternal+=e;
      }
      keys(metric,["name","all_call_sites","predicted_external_call_sites"],label+" complete metric "+i);
      equal(metric,{name:r.name,all_call_sites:unitAll,predicted_external_call_sites:unitExternal},label+" full unit metric recomputation "+i);
      for(const name of r.exports){need(local.has(name)&&!has(providers,name),label+" unique global export "+i+"/"+name);providers[name]={unit:r.name,ordinal:i,ABI:local.get(name).ABI};}
      if(i>0&&i<63){equal(r.exports.slice().sort(),r.complete_defined_function_order.slice().sort(),label+" every core definition exported "+i);coreNames.push(...r.complete_defined_function_order);}
      all+=unitAll;external+=unitExternal;defs+=r.functions;
      unitAudits.push({ordinal:i,name:r.name,source:r.source,unit_row_identity:U.identity(canonical(r)+"\n"),complete_bodies_identity:U.identity(canonical(bb)+"\n"),complete_metric:metric,functions:r.functions,imports:Object.keys(r.imports).length,exports:r.exports.length,checks:audit.check_count-ub});
    }
    for(let i=0;i<64;i++){const r=rows[i],set=new Set();for(const [name,a] of Object.entries(r.imports)){need(has(providers,name),label+" provider exists "+i+"/"+name);const p=providers[name];need(p.ordinal<i,label+" strict original provider order "+i+"/"+name);equal(a,p.ABI,label+" entire import/provider ABI "+i+"/"+name);set.add(p.unit);}deps[r.name]=[...set].sort();}
    equal(value.complete_provider_ABIs,providers,label+" complete provider table");equal(value.module_dependencies,deps,label+" entire dependency graph");
    if(topo){need(coreNames.length===3908&&new Set(coreNames).size===3908,label+" all3908 core definitions");equal(coreNames.slice().sort(),topological.slice().sort(),label+" all original core names");}
    equal(value.total_native_defined_functions,defs,label+" full native-definition count");equal(value.global_exports,Object.keys(providers).length,label+" full global-export count");
    equal(value.source_call_prediction,{all_calls:all,external_calls:external,strict_limit:32768,actual_ELF_rows_received:false},label+" full call prediction");
    need(external<32768,label+" unchanged strict external limit");
    return stage(label,begin,{complete_unit_audits:unitAudits,total_native_defined_functions:defs,global_exports:Object.keys(providers).length,source_call_prediction:value.source_call_prediction,complete_provider_table_identity:U.identity(canonical(providers)+"\n"),complete_dependency_identity:U.identity(canonical(deps)+"\n"),core_definitions:coreNames.length});
  }
  return {audit,need,equal,keys,integer,digest,identity,physical,relative,parse,stage,canonical,sorted,abi,hia,facts,has};
}
