function makeRangeMetadataLoop(raw,cfg){
 const begin=raw.indexOf(cfg.begin),end=raw.indexOf(cfg.end,begin),tail=raw.indexOf(cfg.tail,end);if(begin<0||end<0||tail<0)throw Error("regions");
 const prefix=raw.slice(0,begin),old=raw.slice(begin,end),middle=raw.slice(end,tail),suffix=raw.slice(tail);
 const ls=old.trimEnd().split("\n"),reads=[];let acc=cfg.initialAcc;
 if(ls.length%4)throw Error("original four-instruction groups");
 for(let i=0;i<ls.length;i+=4){
  const a=ls[i].match(/^  (\w+):u64 = const\(\) \{"value":([0-9]+)\}$/),b=ls[i+1].match(/^  (\w+):u64 = int.add.wrap\((\w+),(\w+)\)$/),c=ls[i+2].match(/^  (\w+):u64 = call\((\w+),(\w+)\) \{"function":"(\w+)"\}$/),d=ls[i+3].match(/^  (\w+):u64 = bit.or\((\w+),(\w+)\)$/);
  if(!a||!b||!c||!d||b[2]!==cfg.oldPointer||b[3]!==a[1]||c[2]!==cfg.oldState||c[3]!==b[1]||c[4]!==cfg.reader||d[2]!==acc||(d[3]!==c[1]&&d[3]!==cfg.oldZero))throw Error("complete original read/OR structure");
  reads.push({offset:Number(a[2]),include:d[3]===c[1],constant:a[1],address:b[1],result:c[1],accumulator:d[1]});acc=d[1];
 }
 if(acc!==cfg.oldAccumulator||reads.length!==cfg.count)throw Error("whole selected population");
 const offsets=reads.map(x=>x.offset);if(offsets.some((x,i)=>!Number.isSafeInteger(x)||i&&x<=offsets[i-1]))throw Error("ordered offsets");
 const gaps=[];for(let i=0;i<offsets.length-1;i++)if(offsets[i+1]!==offsets[i]+8)gaps.push([offsets[i],offsets[i+1]]);
 const tag=cfg.tag,params=cfg.carry.map(x=>tag+"_"+x.name+":"+x.type),names=cfg.carry.map(x=>tag+"_"+x.name),start=cfg.carry.map(x=>x.old);
 const constants=new Set([0,8,offsets.at(-1),...gaps.flat(),...(cfg.includeConstants||[])]);
 let loop='  '+tag+'_first:u64 = const() {"value":'+offsets[0]+'}\n  jump '+tag+'_loop('+[...start,tag+'_first',cfg.initialAcc].join(",")+')\n';
 loop+='block '+tag+'_loop('+[...params,tag+'_offset:u64',tag+'_acc:u64'].join(",")+')\n';
 loop+='  '+tag+'_address:u64 = int.add.wrap('+tag+'_ptr,'+tag+'_offset)\n  '+tag+'_word:u64 = call('+tag+'_s,'+tag+'_address) {"function":"'+cfg.reader+'"}\n';
 for(const n of [...constants].sort((a,b)=>a-b))loop+='  '+tag+'_c'+n+':u64 = const() {"value":'+n+'}\n';
 let word=tag+'_word';
 if(cfg.includeCode){loop+=cfg.includeCode.replaceAll("$",tag);word=tag+'_selected';}
 loop+='  '+tag+'_joined:u64 = bit.or('+tag+'_acc,'+word+')\n  '+tag+'_done:bool = compare.eq('+tag+'_offset,'+tag+'_c'+offsets.at(-1)+')\n  '+tag+'_step:u64 = int.add.wrap('+tag+'_offset,'+tag+'_c8)\n';
 let next=tag+'_step';
 gaps.forEach(([a,b],i)=>{loop+='  '+tag+'_gap'+i+':bool = compare.eq('+tag+'_offset,'+tag+'_c'+a+')\n  '+tag+'_next'+i+':u64 = select('+tag+'_gap'+i+','+tag+'_c'+b+','+next+')\n';next=tag+'_next'+i;});
 const afterTag=tag+'a',afterParams=cfg.carry.map(x=>afterTag+'_'+x.name+':'+x.type),afterNames=cfg.carry.map(x=>afterTag+'_'+x.name);
 loop+='  branch '+tag+'_done '+tag+'_after('+[...names,tag+'_joined'].join(",")+') '+tag+'_loop('+[...names,next,tag+'_joined'].join(",")+')\nblock '+tag+'_after('+[...afterParams,afterTag+'_acc:u64'].join(",")+')\n';
 const mapping={};for(let i=0;i<cfg.carry.length;i++)mapping[cfg.carry[i].old]=afterNames[i];mapping[cfg.oldAccumulator]=afterTag+'_acc';mapping[cfg.oldZero]=afterTag+'_zero';
 loop+='  '+afterTag+'_zero:u64 = const() {"value":0}\n';
 if(cfg.oldOne){mapping[cfg.oldOne]=afterTag+'_one';loop+='  '+afterTag+'_one:u64 = const() {"value":1}\n';}
 const renamed=middle.replace(/\b[A-Za-z_][A-Za-z_0-9]*\b/g,n=>mapping[n]||n);
 return{before:raw,after:prefix+loop+renamed+suffix,prefix,old_region:old,new_region:loop,old_middle:middle,new_middle:renamed,suffix,mapping,reads,gaps,cfg};
}