
function buildRetainedMseSavedPrefix(before) {
  const oldHeader = "fn saved6prefix_v1_prepare(q:readbuf,s:mutbuf,capacity:u64) -> (u64) effects(read,write,trap) entry(start)\n";
  if (!before.startsWith(oldHeader) || !before.endsWith("\nend\n")) throw Error("unexpected complete parent");
  const blocks = [];
  function block(name, parameters, body) {
    const prefix = "ms6_" + name + "_";
    const p = Object.fromEntries(parameters.map(([n,t]) => [n,prefix+n]));
    const lines = ["block ms6_" + name + "(" + parameters.map(([n,t])=>p[n]+":"+t).join(",") + ")"];
    let count = 0;
    function value(type, op, args=[], attrs=null) {
      const n = prefix+"v"+(++count);
      lines.push("  "+n+":"+type+" = "+op+"("+args.join(",")+")"+(attrs?" "+JSON.stringify(attrs):""));
      return n;
    }
    const c = x => value("u64","const",[],{value:x});
    const call = (name,...args) => value("u64","call",args,{function:name});
    const cmp = (kind,a,b) => value("bool","compare."+kind,[a,b]);
    const and = (a,b) => value("bool","bool.and",[a,b]);
    const or = (a,b) => value("u64","bit.or",[a,b]);
    const add = (a,b) => value("u64","int.add.wrap",[a,b]);
    const read = (base,offset) => call("getw",p.s,add(base,c(offset)));
    const qread = offset => call("getr",p.q,c(offset));
    const state = offset => call("getw",p.s,c(offset));
    const dst = (n,args=[])=>n+"("+args.join(",")+")";
    const branch = (test,a,aa,b,bb)=>lines.push("  branch "+test+" "+dst(a,aa)+" "+dst(b,bb));
    const jump = (n,args)=>lines.push("  jump "+dst(n,args));
    const old = ()=>[p.q,p.s,p.capacity];
    const restore = ()=>[p.q,p.s,p.capacity];
    body({p,c,call,cmp,and,or,add,read,qread,state,branch,jump,old,restore});
    blocks.push(lines.join("\n")+"\n");
  }
  const qsc=[["q","readbuf"],["s","mutbuf"],["capacity","u64"]];
  const root=[...qsc,["root","u64"]];
  const seed=[...root,["seed","u64"]];
  block("start",qsc,({p,c,call,cmp,branch,old})=>{
    const requested=call("retainedfreed57_v1_request",p.q,p.capacity);
    branch(cmp("eq",requested,c(1)),"ms6_clean",old(),"start",old());
  });
  block("clean",qsc,({p,c,state,cmp,branch,old})=>{
    branch(cmp("eq",state(0),c(0)),"ms6_canonical",old(),"start",old());
  });
  block("canonical",qsc,({p,c,call,state,cmp,and,or,branch,old})=>{
    const z=c(0);
    const a=or(state(80),state(96)), b=or(state(104),state(4088));
    const slots=call("so_uget",p.s,c(16));
    const ok=and(and(cmp("eq",or(a,b),z),cmp("gt",slots,z)),cmp("le",slots,c(4096)));
    branch(ok,"ms6_root",old(),"start",old());
  });
  block("root",qsc,({p,c,call,qread,cmp,branch,old,restore})=>{
    const node=call("rankn_previous_public_node",p.s,qread(40));
    branch(cmp("ne",node,c(0)),"ms6_kind",[...old(),node],"ms6_restore",restore());
  });
  block("kind",root,({p,c,call,read,cmp,and,branch,old,restore})=>{
    const d=call("dptr",p.s,p.root);
    const kind=read(d,40), req=read(d,32), freed=read(d,328);
    const dtype=call("tensor_dtype",p.s,p.root);
    const ok=and(and(cmp("eq",kind,c(63292)),cmp("eq",req,c(1))),and(cmp("eq",freed,c(0)),cmp("eq",dtype,c(4))));
    branch(ok,"ms6_node",[...old(),p.root],"ms6_restore",restore());
  });
  block("node",root,({p,c,call,cmp,branch,old,restore})=>{
    const valid=call("mse_f64_v1_node_valid",p.s,p.root);
    branch(cmp("eq",valid,c(1)),"ms6_retained",[...old(),p.root],"ms6_restore",restore());
  });
  block("retained",root,({p,c,call,cmp,branch,old,restore})=>{
    const row=call("retained_row",p.s,p.root);
    branch(cmp("ne",row,c(0)),"ms6_flag",[...old(),p.root,row],"ms6_restore",restore());
  });
  block("flag",[...root,["row","u64"]],({p,c,call,add,cmp,branch,old,restore})=>{
    const flag=call("so_uget",p.s,add(p.row,c(56)));
    branch(cmp("eq",flag,c(1)),"ms6_empty_binding",[...old(),p.root],"ms6_restore",restore());
  });
  block("empty_binding",root,({p,c,call,state,cmp,and,branch,old,restore})=>{
    const binding=call("gradient_binding",p.s,p.root), z=c(0);
    const clean=and(cmp("eq",binding,z),cmp("eq",state(0),z));
    branch(clean,"ms6_seed",[...old(),p.root],"ms6_restore",restore());
  });
  block("seed",root,({p,c,call,qread,cmp,branch,old,restore})=>{
    const seed=call("rankn_previous_public_node",p.s,qread(48));
    branch(cmp("ne",seed,c(0)),"ms6_seed_live",[...old(),p.root,seed],"ms6_restore",restore());
  });
  block("seed_live",seed,({p,c,call,cmp,branch,old,restore})=>{
    const valid=call("valid",p.s,p.seed);
    branch(cmp("ne",valid,c(0)),"ms6_seed_shape",[...old(),p.root,p.seed],"ms6_restore",restore());
  });
  block("seed_shape",seed,({p,c,call,state,cmp,and,branch,old,restore})=>{
    const shape=call("gradient_shape_matches",p.s,p.root,p.seed);
    const dtype=call("tensor_dtype",p.s,p.seed);
    const good=and(and(cmp("eq",shape,c(1)),cmp("eq",dtype,c(4))),cmp("eq",state(0),c(0)));
    branch(good,"ms6_preaudit",[...old(),p.root,p.seed],"ms6_restore",restore());
  });
  block("preaudit",seed,({p,c,call,cmp,branch,old})=>{
    const status=call("retainedfreed57_v1_audit",p.s);
    branch(cmp("eq",status,c(0)),"ms6_saved",[...old(),p.root,p.seed],"refuse",[p.s,status]);
  });
  block("saved",seed,({p,c,call,state,cmp,and,branch,restore})=>{
    const checked=call("mse_f64_v1_check",p.s,p.root,c(1));
    const selected=and(cmp("eq",checked,c(0)),cmp("eq",state(0),c(6)));
    branch(selected,"ms6_capture",[p.s,p.root,p.seed],"ms6_restore",restore());
  });
  block("restore",qsc,({p,c,call,jump,old})=>{
    const z=c(0); call("putw",p.s,z,z);
    jump("start",old());
  });
  block("capture",[["s","mutbuf"],["root","u64"],["seed","u64"]],({p,c,call,state,cmp,and,branch})=>{
    const z=c(0); call("putw",p.s,z,z);
    const floor=state(8);
    const retained=call("f64binaryad_retain",p.s,p.root,p.seed);
    const good=and(cmp("eq",retained,c(1)),cmp("eq",state(0),z));
    branch(good,"ms6_cleanup",[p.s,p.root,p.seed,floor],"failed",[p.s]);
  });
  block("cleanup",[["s","mutbuf"],["root","u64"],["seed","u64"],["floor","u64"]],({p,c,call,state,cmp,and,branch})=>{
    const finished=call("finish_command",p.s,p.floor);
    const good=and(cmp("eq",finished,c(1)),cmp("eq",state(0),c(0)));
    branch(good,"ms6_clear_alias",[p.s,p.root,p.seed],"failed",[p.s]);
  });
  block("clear_alias",[["s","mutbuf"],["root","u64"],["seed","u64"]],({p,c,call,cmp,and,branch})=>{
    const z=c(0); call("putw",p.s,c(80),z);
    const binding=call("gradient_binding",p.s,p.root);
    const fresh=and(and(cmp("ne",binding,z),cmp("ne",binding,p.root)),cmp("ne",binding,p.seed));
    branch(fresh,"ms6_binding",[p.s,p.root,binding],"failed",[p.s]);
  });
  block("binding",[["s","mutbuf"],["root","u64"],["gradient","u64"]],({p,c,call,state,cmp,and,branch})=>{
    const shape=call("gradient_shape_matches",p.s,p.root,p.gradient);
    const dtype=call("tensor_dtype",p.s,p.gradient);
    const good=and(and(cmp("eq",shape,c(1)),cmp("eq",dtype,c(4))),cmp("eq",state(0),c(0)));
    branch(good,"ms6_still_saved",[p.s,p.root],"failed",[p.s]);
  });
  block("still_saved",[["s","mutbuf"],["root","u64"]],({p,c,call,state,cmp,and,branch})=>{
    const checked=call("mse_f64_v1_check",p.s,p.root,c(1));
    const still=and(cmp("eq",checked,c(0)),cmp("eq",state(0),c(6)));
    branch(still,"ms6_clear_error",[p.s],"failed",[p.s]);
  });
  block("clear_error",[["s","mutbuf"]],({p,c,call,jump})=>{
    const z=c(0); call("putw",p.s,z,z);
    jump("audit",[p.s]);
  });
  const header="fn saved6prefix_v1_prepare(ms6_start_q:readbuf,ms6_start_s:mutbuf,ms6_start_capacity:u64) -> (u64) effects(read,write,trap) entry(ms6_start)\n";
  const prefix=blocks.join("");
  const after=header+prefix+before.slice(oldHeader.length);
  return {before,after,old_header:oldHeader,new_header:header,inserted_prefix:prefix,original_blocks:before.slice(oldHeader.length),source_only:true};
}
