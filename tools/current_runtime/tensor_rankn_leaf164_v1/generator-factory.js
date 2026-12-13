return function buildStrictLeaf(parent, coreFiles, pin) {
  const changes=[], added={}, origins={};
  function derive(name, edits, newName=name) {
    let text=parent[name];
    if(typeof text!=="string") throw new Error("missing parent "+name);
    const original=text, history=[];
    for(const [label,before,after] of edits) {
      if(!before || text.split(before).length!==2) throw new Error("one whole edit "+name+" "+label);
      text=text.replace(before,after);history.push({label,before,after,count:1});
    }
    let inverse=text;
    for(const e of [...history].reverse()){
      if(inverse.split(e.after).length!==2) throw new Error("one inverse "+name+" "+e.label);
      inverse=inverse.replace(e.after,e.before);
    }
    if(inverse!==original) throw new Error("whole inverse "+name);
    const item={name:newName,origin_name:name,before:{text:original,...pin(original)},after:{text,...pin(text)},edits:history};
    if(newName===name) changes.push(item); else {added[newName]=text;origins[newName]=item;}
    return text;
  }
  for(const f of coreFiles){if(parent[f.name])throw new Error("new core collision");added[f.name]=f.text;}
  added.rankn_leaf_or_original_descriptor_valid=
'fn rankn_leaf_or_original_descriptor_valid(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\n'+
'block start(s:mutbuf,node:u64)\n'+
'  old:u64 = call(s,node) {"function":"rankn_descriptor_valid"}\n'+
'  one:u64 = const() {"value":1}\n'+
'  accepted:bool = compare.eq(old,one)\n'+
'  branch accepted yes() leaf(s,node)\n'+
'block leaf(ls:mutbuf,lnode:u64)\n'+
'  valid:u64 = call(ls,lnode) {"function":"rankn_leaf_descriptor_valid"}\n'+
'  ret(valid)\n'+
'block yes()\n'+
'  result:u64 = const() {"value":1}\n'+
'  ret(result)\nend\n';
  derive("rankn_lookup",[
    ["new fill-only public lookup name","fn rankn_lookup(","fn rankn_fill_lookup("],
    ["exact original or strict leaf validation",'"function":"rankn_descriptor_valid"','"function":"rankn_leaf_or_original_descriptor_valid"']
  ],"rankn_fill_lookup");
  derive("rankn_lookup",[
    ["new strict leaf lookup name","fn rankn_lookup(","fn rankn_leaf_lookup("],
    ["strict leaf only",'"function":"rankn_descriptor_valid"','"function":"rankn_leaf_descriptor_valid"']
  ],"rankn_leaf_lookup");
  derive("rankn_drop_tensor",[
    ["new leaf release name","fn rankn_drop_tensor(","fn rankn_leaf_drop_tensor("],
    ["strict leaf lookup",'"function":"rankn_lookup"','"function":"rankn_leaf_lookup"']
  ],"rankn_leaf_drop_tensor");
  derive("rankn_emit_response",[
    ["new leaf response name","fn rankn_emit_response(","fn rankn_leaf_emit_response("],
    ["unique new opcode",'const() {"value":147}','const() {"value":164}']
  ],"rankn_leaf_emit_response");
  derive("rankn_create_from_wire",[
    ["new detached alias constructor name","fn rankn_create_from_wire(","fn rankn_leaf_alias_from_wire("],
    ["entry parameter names match strict leaf entry block","fn rankn_leaf_alias_from_wire(r:readbuf,s:mutbuf,goff:u64,glen:u64,doff:u64,dlen:u64,source:u64)","fn rankn_leaf_alias_from_wire(lr:readbuf,ls:mutbuf,lgoff:u64,lglen:u64,ldoff:u64,ldlen:u64,lsource:u64)"],
    ["strict leaf-only alias entry",') -> (u64) effects(read,write,trap) entry(start)\n',
     ') -> (u64) effects(read,write,trap) entry(leaf_start)\n'+
     'block leaf_start(lr:readbuf,ls:mutbuf,lgoff:u64,lglen:u64,ldoff:u64,ldlen:u64,lsource:u64)\n'+
     '  leaf_valid:u64 = call(ls,lsource) {"function":"rankn_leaf_descriptor_valid"}\n'+
     '  leaf_one:u64 = const() {"value":1}\n'+
     '  leaf_zero:u64 = const() {"value":0}\n'+
     '  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)\n'+
     '  leaf_data_bits:u64 = bit.or(ldoff,ldlen)\n'+
     '  leaf_no_data:bool = compare.eq(leaf_data_bits,leaf_zero)\n'+
     '  leaf_allowed:bool = bool.and(leaf_ok,leaf_no_data)\n'+
     '  branch leaf_allowed start(lr,ls,lgoff,lglen,ldoff,ldlen,lsource) format(ls)\n'],
    ["parent source requires grad is exactly one",'  v67:bool = compare.eq(v66,v62)\n',
     '  leaf_source_one:u64 = const() {"value":1}\n  v67:bool = compare.eq(v66,leaf_source_one)\n']
  ],"rankn_leaf_alias_from_wire");
  derive("rankn_fill_command",[
    ["only fill lookup adds strictly validated leaves",'"function":"rankn_lookup"','"function":"rankn_fill_lookup"']
  ]);
  derive("rankn_fill_admit",[
    ["geometry admits original or strict leaf",'"function":"rankn_descriptor_valid"','"function":"rankn_leaf_or_original_descriptor_valid"'],
    ["nonzero AD flags require exact strict leaf",
     '  branch noad_n accepted() format(ns)\nblock accepted()\n',
     '  branch noad_n accepted() leaf(ns,nnode)\n'+
     'block leaf(ls:mutbuf,lnode:u64)\n'+
     '  leaf_valid:u64 = call(ls,lnode) {"function":"rankn_leaf_descriptor_valid"}\n'+
     '  leaf_one:u64 = const() {"value":1}\n'+
     '  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)\n'+
     '  branch leaf_ok accepted() format(ls)\nblock accepted()\n']
  ]);
  for(const name of ["so_audit","retained_row_release_original","rankn_geometry_hold_valid"])
    derive(name,[["preserve old descriptor or require complete strict leaf",'"function":"rankn_descriptor_valid"','"function":"rankn_leaf_or_original_descriptor_valid"']]);
  for(const name of ["f64_dtype_audit","half_dtype_audit"]){
    const edits=[
      ["retain forbidden-state failure except exact strict leaf",
       '  branch forbidden5 invalid() view_state(s5,index5,node5)\nblock view_state',
       '  branch forbidden5 strict_leaf(s5,index5,node5) view_state(s5,index5,node5)\n'+
       'block strict_leaf(leaf_s:mutbuf,leaf_index:u64,leaf_node:u64)\n'+
       '  leaf_valid:u64 = call(leaf_s,leaf_index) {"function":"rankn_leaf_descriptor_valid"}\n'+
       '  leaf_one:u64 = const() {"value":1}\n'+
       '  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)\n'+
       '  branch leaf_ok view_state(leaf_s,leaf_index,leaf_node) invalid()\nblock view_state']
    ];
    if(name==="half_dtype_audit")edits.push(["full half geometry accepts exact strict leaf",'"function":"rankn_descriptor_valid"','"function":"rankn_leaf_or_original_descriptor_valid"']);
    derive(name,edits);
  }
  derive("scalar_previous_dtype_audit",[
    ["ancestral wide-dtype AD rejection recognizes only exact strict leaf",
     '  branch v111 b18(v95,v96,v97,v98,v111) b19(v95,v96,v97,v98)\nblock b18',
     '  branch v111 strict_leaf(v95,v96,v97,v98,v111) b19(v95,v96,v97,v98)\n'+
     'block strict_leaf(leaf_s:mutbuf,leaf_result:u64,leaf_index:u64,leaf_node:u64,leaf_reject:bool)\n'+
     '  leaf_valid:u64 = call(leaf_s,leaf_index) {"function":"rankn_leaf_descriptor_valid"}\n'+
     '  leaf_one:u64 = const() {"value":1}\n'+
     '  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)\n'+
     '  branch leaf_ok b19(leaf_s,leaf_result,leaf_index,leaf_node) b18(leaf_s,leaf_result,leaf_index,leaf_node,leaf_reject)\nblock b18']
  ]);
  added.rankn_leaf_command=
'fn rankn_leaf_command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)\n'+
'block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)\n'+
'  c8:u64 = const() {"value":8}\n'+
'  version_at:u64 = int.add.wrap(rec,c8)\n'+
'  version:u64 = call(r,version_at) {"function":"getr"}\n'+
'  c16:u64 = const() {"value":16}\n'+
'  action_at:u64 = int.add.wrap(rec,c16)\n'+
'  action:u64 = call(r,action_at) {"function":"getr"}\n'+
'  one:u64 = const() {"value":1}\n'+
'  five:u64 = const() {"value":5}\n'+
'  version_ok:bool = compare.eq(version,one)\n'+
'  action_low:bool = compare.ge(action,one)\n'+
'  action_high:bool = compare.le(action,five)\n'+
'  action_ok:bool = bool.and(action_low,action_high)\n'+
'  header_ok:bool = bool.and(version_ok,action_ok)\n'+
'  branch header_ok arguments(r,o,s,rec,at,floor,action) bad(s,o,at)\n'+
'block arguments(ar:readbuf,ao:mutbuf,as:mutbuf,arec:u64,aat:u64,afloor:u64,aaction:u64)\n'+
'  a24:u64 = const() {"value":24}\n'+
'  ahat:u64 = int.add.wrap(arec,a24)\n'+
'  ahandle:u64 = call(ar,ahat) {"function":"getr"}\n'+
'  a32:u64 = const() {"value":32}\n'+
'  aw4at:u64 = int.add.wrap(arec,a32)\n'+
'  aw4:u64 = call(ar,aw4at) {"function":"getr"}\n'+
'  a40:u64 = const() {"value":40}\n'+
'  aw5at:u64 = int.add.wrap(arec,a40)\n'+
'  aw5:u64 = call(ar,aw5at) {"function":"getr"}\n'+
'  a48:u64 = const() {"value":48}\n'+
'  aw6at:u64 = int.add.wrap(arec,a48)\n'+
'  aw6:u64 = call(ar,aw6at) {"function":"getr"}\n'+
'  a56:u64 = const() {"value":56}\n'+
'  aw7at:u64 = int.add.wrap(arec,a56)\n'+
'  aw7:u64 = call(ar,aw7at) {"function":"getr"}\n'+
'  abits:u64 = bit.or(aw6,aw7)\n'+
'  azero:u64 = const() {"value":0}\n'+
'  areserved:bool = compare.eq(abits,azero)\n'+
'  branch areserved classify(ar,ao,as,aat,afloor,aaction,ahandle,aw4,aw5) bad(as,ao,aat)\n'+
'block classify(cr:readbuf,co:mutbuf,cs:mutbuf,cat:u64,cfloor:u64,caction:u64,chandle:u64,cw4:u64,cw5:u64)\n'+
'  cfive:u64 = const() {"value":5}\n'+
'  calias:bool = compare.eq(caction,cfive)\n'+
'  branch calias alias_range(cr,co,cs,cat,cfloor,chandle,cw4,cw5) generic(co,cs,cat,caction,chandle,cw4,cw5)\n'+
'block generic(go:mutbuf,gs:mutbuf,gat:u64,gaction:u64,ghandle:u64,gw4:u64,gw5:u64)\n'+
'  gbits:u64 = bit.or(gw4,gw5)\n'+
'  gzero:u64 = const() {"value":0}\n'+
'  greserved:bool = compare.eq(gbits,gzero)\n'+
'  branch greserved choose(go,gs,gat,gaction,ghandle) bad(gs,go,gat)\n'+
'block choose(cho:mutbuf,chs:mutbuf,chat:u64,chaction:u64,chhandle:u64)\n'+
'  chone:u64 = const() {"value":1}\n'+
'  chenable:bool = compare.eq(chaction,chone)\n'+
'  branch chenable enable(cho,chs,chat,chhandle) lookup(cho,chs,chat,chaction,chhandle)\n'+
'block enable(eo:mutbuf,es:mutbuf,eat:u64,ehandle:u64)\n'+
'  e8:u64 = const() {"value":8}\n'+
'  estart:u64 = call(es,e8) {"function":"getw"}\n'+
'  eresult:u64 = call(es,ehandle) {"function":"rankn_leaf_enable"}\n'+
'  ezero:u64 = const() {"value":0}\n'+
'  eerror:u64 = call(es,ezero) {"function":"getw"}\n'+
'  eok:bool = compare.eq(eerror,ezero)\n'+
'  branch eok enable_finish(eo,es,eat,estart,eresult) failed(es,eo,eat)\n'+
'block enable_finish(efo:mutbuf,efs:mutbuf,efat:u64,efstart:u64,efresult:u64)\n'+
'  efcollected:u64 = call(efs,efstart) {"function":"finish_command"}\n'+
'  efzero:u64 = const() {"value":0}\n'+
'  efnext:u64 = call(efs,efo,efat,efresult,efzero) {"function":"rankn_leaf_emit_response"}\n'+
'  ret(efnext)\n'+
'block lookup(lo:mutbuf,ls:mutbuf,lat:u64,laction:u64,lhandle:u64)\n'+
'  lnode:u64 = call(ls,lhandle) {"function":"rankn_leaf_lookup"}\n'+
'  lzero:u64 = const() {"value":0}\n'+
'  llive:bool = compare.ne(lnode,lzero)\n'+
'  branch llive query_or_read(lo,ls,lat,laction,lhandle,lnode) failed(ls,lo,lat)\n'+
'block query_or_read(qro:mutbuf,qrs:mutbuf,qrat:u64,qraction:u64,qrhandle:u64,qrnode:u64)\n'+
'  qrfour:u64 = const() {"value":4}\n'+
'  qrrelease:bool = compare.eq(qraction,qrfour)\n'+
'  branch qrrelease release(qro,qrs,qrat,qrhandle) payload(qro,qrs,qrat,qraction,qrhandle,qrnode)\n'+
'block release(ro:mutbuf,rs:mutbuf,rat:u64,rhandle:u64)\n'+
'  released:u64 = call(rs,rhandle) {"function":"rankn_leaf_drop_tensor"}\n'+
'  rzero:u64 = const() {"value":0}\n'+
'  rnext:u64 = call(rs,ro,rat,released,rzero) {"function":"rankn_leaf_emit_response"}\n'+
'  ret(rnext)\n'+
'block payload(po:mutbuf,ps:mutbuf,pat:u64,paction:u64,phandle:u64,pnode:u64)\n'+
'  pp:u64 = call(ps,pnode) {"function":"dptr"}\n'+
'  ptwo:u64 = const() {"value":2}\n'+
'  pquery:bool = compare.eq(paction,ptwo)\n'+
'  branch pquery query_size(po,ps,pat,phandle,pnode,pp) read_size(po,ps,pat,phandle,pnode,pp)\n'+
'block query_size(qo:mutbuf,qs:mutbuf,qat:u64,qhandle:u64,qnode:u64,qp:u64)\n'+
'  qrank:u64 = call(qs,qp) {"function":"getw"}\n'+
'  q16:u64 = const() {"value":16}\n'+
'  qdims:u64 = int.mul.wrap(qrank,q16)\n'+
'  q112:u64 = const() {"value":112}\n'+
'  qbytes:u64 = int.add.wrap(q112,qdims)\n'+
'  qspace:u64 = call(qs,qo,qat,qbytes) {"function":"rankn_response_space"}\n'+
'  qzero:u64 = const() {"value":0}\n'+
'  qok:bool = compare.ne(qspace,qzero)\n'+
'  branch qok query_write(qo,qs,qat,qhandle,qnode,qbytes) failed(qs,qo,qat)\n'+
'block query_write(qwo:mutbuf,qws:mutbuf,qwat:u64,qwhandle:u64,qwnode:u64,qwbytes:u64)\n'+
'  qw32:u64 = const() {"value":32}\n'+
'  qwstart:u64 = int.add.wrap(qwat,qw32)\n'+
'  qwritten:u64 = call(qws,qwo,qwnode,qwstart) {"function":"rankn_write_query"}\n'+
'  qwnext:u64 = call(qws,qwo,qwat,qwhandle,qwbytes) {"function":"rankn_leaf_emit_response"}\n'+
'  ret(qwnext)\n'+
'block read_size(rdo:mutbuf,rds:mutbuf,rdat:u64,rdhandle:u64,rdnode:u64,rdp:u64)\n'+
'  rd8:u64 = const() {"value":8}\n'+
'  rdcountat:u64 = int.add.wrap(rdp,rd8)\n'+
'  rdcount:u64 = call(rds,rdcountat) {"function":"getw"}\n'+
'  rd576:u64 = const() {"value":576}\n'+
'  rddtypeat:u64 = int.add.wrap(rdp,rd576)\n'+
'  rddtype:u64 = call(rds,rddtypeat) {"function":"getw"}\n'+
'  rdwidth:u64 = call(rddtype) {"function":"dtype_width"}\n'+
'  rdbytes:u64 = int.mul.wrap(rdcount,rdwidth)\n'+
'  rdspace:u64 = call(rds,rdo,rdat,rdbytes) {"function":"rankn_response_space"}\n'+
'  rdzero:u64 = const() {"value":0}\n'+
'  rdok:bool = compare.ne(rdspace,rdzero)\n'+
'  branch rdok read_write(rdo,rds,rdat,rdhandle,rdnode,rdbytes) failed(rds,rdo,rdat)\n'+
'block read_write(rwo:mutbuf,rws:mutbuf,rwat:u64,rwhandle:u64,rwnode:u64,rwbytes:u64)\n'+
'  rw32:u64 = const() {"value":32}\n'+
'  rwstart:u64 = int.add.wrap(rwat,rw32)\n'+
'  rwritten:u64 = call(rws,rwo,rwnode,rwstart) {"function":"rankn_read_values"}\n'+
'  rwnext:u64 = call(rws,rwo,rwat,rwhandle,rwbytes) {"function":"rankn_leaf_emit_response"}\n'+
'  ret(rwnext)\n'+
'block alias_range(alr:readbuf,alo:mutbuf,als:mutbuf,alat:u64,alfloor:u64,alhandle:u64,algoff:u64,alglen:u64)\n'+
'  alrange:u64 = call(alr,algoff,alglen,alfloor) {"function":"rankn_wire_range"}\n'+
'  alone:u64 = const() {"value":1}\n'+
'  alrangeok:bool = compare.eq(alrange,alone)\n'+
'  branch alrangeok alias_lookup(alr,alo,als,alat,alhandle,algoff,alglen) bad(als,alo,alat)\n'+
'block alias_lookup(allr:readbuf,allo:mutbuf,alls:mutbuf,allat:u64,allhandle:u64,allgoff:u64,allglen:u64)\n'+
'  allnode:u64 = call(alls,allhandle) {"function":"rankn_leaf_lookup"}\n'+
'  allzero:u64 = const() {"value":0}\n'+
'  alllive:bool = compare.ne(allnode,allzero)\n'+
'  branch alllive alias_create(allr,allo,alls,allat,allnode,allgoff,allglen) failed(alls,allo,allat)\n'+
'block alias_create(acr:readbuf,aco:mutbuf,acs:mutbuf,acat:u64,acnode:u64,acgoff:u64,acglen:u64)\n'+
'  ac8:u64 = const() {"value":8}\n'+
'  acstart:u64 = call(acs,ac8) {"function":"getw"}\n'+
'  aczero:u64 = const() {"value":0}\n'+
'  acnew:u64 = call(acr,acs,acgoff,acglen,aczero,aczero,acnode) {"function":"rankn_leaf_alias_from_wire"}\n'+
'  acresult:u64 = call(acs,acnew,acstart) {"function":"rankn_created_result"}\n'+
'  acnext:u64 = call(acs,aco,acat,acresult,aczero) {"function":"rankn_leaf_emit_response"}\n'+
'  ret(acnext)\n'+
'block bad(bs:mutbuf,bo:mutbuf,bat:u64)\n'+
'  b7:u64 = const() {"value":7}\n'+
'  brejected:u64 = call(bs,b7) {"function":"terror"}\n'+
'  jump failed(bs,bo,bat)\n'+
'block failed(fs:mutbuf,fo:mutbuf,fat:u64)\n'+
'  fzero:u64 = const() {"value":0}\n'+
'  fnext:u64 = call(fs,fo,fat,fzero,fzero) {"function":"rankn_leaf_emit_response"}\n'+
'  ret(fnext)\nend\n';
  derive("command",[["complete unchanged predecessor dispatcher","fn command(","fn rankn_leaf_previous_command("]],"rankn_leaf_previous_command");
  derive("command",[
    ["select only new 164",'const() {"value":163}','const() {"value":164}'],
    ["new strict leaf command",'"function":"rankn_fill_command"','"function":"rankn_leaf_command"'],
    ["complete original dispatcher fallback",'"function":"rankn_fill_previous_command"','"function":"rankn_leaf_previous_command"']
  ]);
  for(const name of Object.keys(added))if(parent[name])throw new Error("added collision "+name);
  return {changes,added,origins};
};