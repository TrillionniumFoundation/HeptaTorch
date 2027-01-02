function buildRepeatGeometryHelpers() {
"use strict";
const P="sum32_repeat_";
class F{
constructor(name,params){this.name=P+name+"_v1";this.params=params;this.blocks=[];this.next=0;}
b(name,params){const b={name,params,lines:[],end:null,vars:{}};for(const[k,t]of params)b.vars[k]={n:name+"_"+k,t};this.blocks.push(b);return b;}
v(b,k){if(!b.vars[k])throw Error(this.name+" variable "+k);return b.vars[k];}
op(b,t,op,args,attr){const x={n:"rpt"+this.next++,t};b.lines.push("  "+x.n+":"+t+" = "+op+"("+args.map(x=>x.n).join(",")+")"+(attr?" "+attr:""));return x;}
c(b,value){return this.op(b,"u64","const",[],'{"value":'+String(value)+'}');}
call(b,name,args){return this.op(b,"u64","call",args,JSON.stringify({function:name}));}
add(b,a,c){return this.op(b,"u64","int.add.wrap",[a,c]);}
sub(b,a,c){return this.op(b,"u64","int.sub.wrap",[a,c]);}
mul(b,a,c){return this.op(b,"u64","int.mul.wrap",[a,c]);}
div(b,a,c){return this.op(b,"u64","int.div.checked",[a,c]);}
rem(b,a,c){return this.op(b,"u64","int.rem.checked",[a,c]);}
cmp(b,kind,a,c){return this.op(b,"bool","compare."+kind,[a,c]);}
and(b,a,c){return this.op(b,"bool","bool.and",[a,c]);}
or(b,a,c){return this.op(b,"bool","bool.or",[a,c]);}
sel(b,c,a,d){return this.op(b,a.t,"select",[c,a,d]);}
j(b,name,args){b.end={text:"  jump "+name+"("+args.map(x=>x.n).join(",")+")",edges:[[name,args]]};}
br(b,c,n1,a1,n2,a2){b.end={text:"  branch "+c.n+" "+n1+"("+a1.map(x=>x.n).join(",")+") "+n2+"("+a2.map(x=>x.n).join(",")+")",edges:[[n1,a1],[n2,a2]]};}
ret(b,x){b.end={text:"  ret("+x.n+")",edges:[]};}
fields(b,keys){return keys.map(k=>this.v(b,k));}
axis(b,s,p,a,what){return this.call(b,P+"axis_value_v1",[s,p,a,this.c(b,what)]);}
factor(b,i){const z=this.c(b,0),o=this.c(b,1),two=this.c(b,2);return this.sel(b,this.cmp(b,"eq",i,z),o,this.sel(b,this.cmp(b,"eq",i,o),this.c(b,4),this.sel(b,this.cmp(b,"eq",i,two),this.c(b,16),this.c(b,64))));}
text(){const by=new Map(this.blocks.map(b=>[b.name,b]));if(by.size!==this.blocks.length)throw Error("duplicate block");if(!by.has("entry")||JSON.stringify(by.get("entry").params)!==JSON.stringify(this.params))throw Error("entry ABI");
for(const b of this.blocks){if(!b.end||b.params.length>16)throw Error(this.name+" incomplete/cap "+b.name);for(const[n,args]of b.end.edges){const d=by.get(n);if(!d||args.length!==d.params.length||args.some((x,i)=>x.t!==d.params[i][1]))throw Error(this.name+" edge "+b.name+" -> "+n);}}
const reached=new Set(),todo=["entry"];while(todo.length){const n=todo.pop();if(reached.has(n))continue;reached.add(n);for(const[e]of by.get(n).end.edges)todo.push(e);}if(reached.size!==by.size)throw Error(this.name+" unreachable block");
const params=this.params.map(([n,t])=>"entry_"+n+":"+t).join(",");
return "fn "+this.name+"("+params+") -> (u64) effects(read,write,trap) entry(entry)\n"+this.blocks.map(b=>"block "+b.name+"("+b.params.map(([n,t])=>b.name+"_"+n+":"+t).join(",")+")\n"+b.lines.join("\n")+(b.lines.length?"\n":"")+b.end.text+"\n").join("")+"end\n";}
}
const u=k=>[k,"u64"],m=k=>[k,"mutbuf"],out=[];
{
const f=new F("axis_value",[m("s"),u("p"),u("axis"),u("base")]),b=f.b("entry",f.params);
const[s,p,a,base]=f.fields(b,["s","p","axis","base"]),at=f.add(b,f.add(b,p,base),f.mul(b,a,f.c(b,8)));
f.ret(b,f.call(b,"r43_local_getw_scan3920v1_19",[s,at]));out.push(f.text());
}
{
const f=new F("eligible",[m("s"),u("node")]);let b=f.b("entry",f.params);let[s,node]=f.fields(b,["s","node"]);
const p=f.call(b,"dptr",[s,node]),rank=f.call(b,"r43_local_getw_scan3920v1_19",[s,p]);
const ok=f.or(b,f.cmp(b,"eq",rank,f.c(b,3)),f.cmp(b,"eq",rank,f.c(b,4)));f.br(b,ok,"count",[s,p,rank],"no",[]);
b=f.b("count",[m("s"),u("p"),u("rank")]);[s]=f.fields(b,["s"]);let pp=f.v(b,"p"),r=f.v(b,"rank");const zz=f.c(b,0);
const count=f.call(b,"r43_local_getw_scan3920v1_19",[s,f.add(b,pp,f.c(b,8))]);f.br(b,f.cmp(b,"gt",count,zz),"loop",[s,pp,r,zz,zz],"no",[]);
b=f.b("loop",[m("s"),u("p"),u("rank"),u("i"),u("found")]);let vs=f.fields(b,["s","p","rank","i","found"]);f.br(b,f.cmp(b,"lt",vs[3],vs[2]),"axis",vs,"finish",[vs[4]]);
b=f.b("axis",[m("s"),u("p"),u("rank"),u("i"),u("found")]);vs=f.fields(b,["s","p","rank","i","found"]);
const size=f.axis(b,vs[0],vs[1],vs[3],96),stride=f.axis(b,vs[0],vs[1],vs[3],128),cap=f.c(b,"2305843009213693951"),one=f.c(b,1),zero=f.c(b,0);
const finite=f.and(b,f.cmp(b,"le",stride,cap),f.cmp(b,"gt",size,zero)),repeated=f.and(b,f.cmp(b,"gt",size,one),f.cmp(b,"eq",stride,zero));
const found=f.sel(b,repeated,one,vs[4]),next=f.add(b,vs[3],one);f.br(b,finite,"loop",[vs[0],vs[1],vs[2],next,found],"no",[]);
b=f.b("finish",[u("found")]);f.ret(b,f.v(b,"found"));b=f.b("no",[]);f.ret(b,f.c(b,0));out.push(f.text());
}
{
const f=new F("permutation",[m("s"),u("node")]);let b=f.b("entry",f.params);const[s,node]=f.fields(b,["s","node"]);
const p=f.call(b,"dptr",[s,node]),rank=f.call(b,"r43_local_getw_scan3920v1_19",[s,p]);
const perm=f.sel(b,f.cmp(b,"eq",rank,f.c(b,3)),f.c(b,198),f.c(b,27)),one=f.c(b,1);f.j(b,"outer",[s,p,rank,perm,one]);
const outer=[m("s"),u("p"),u("rank"),u("perm"),u("i")];
b=f.b("outer",outer);let a=f.fields(b,["s","p","rank","perm","i"]);f.br(b,f.cmp(b,"lt",a[4],a[2]),"start",a,"finish",[a[3]]);
b=f.b("start",outer);a=f.fields(b,["s","p","rank","perm","i"]);f.j(b,"inner",[...a,a[4],f.sub(b,a[4],f.c(b,1))]);
const inner=[...outer,u("dim1"),u("dim0")];
b=f.b("inner",inner);a=f.fields(b,["s","p","rank","perm","i","dim1","dim0"]);
const fac0=f.factor(b,a[6]),fac1=f.factor(b,a[5]),four=f.c(b,4),ax0=f.rem(b,f.div(b,a[3],fac0),four),ax1=f.rem(b,f.div(b,a[3],fac1),four);
const st0=f.axis(b,a[0],a[1],ax0,128),st1=f.axis(b,a[0],a[1],ax1,128),sh0=f.axis(b,a[0],a[1],ax0,96),sh1=f.axis(b,a[0],a[1],ax1,96),zero=f.c(b,0);
const nz=f.and(b,f.cmp(b,"ne",st0,zero),f.cmp(b,"ne",st1,zero)),gt=f.or(b,f.cmp(b,"gt",st0,st1),f.and(b,f.cmp(b,"eq",st0,st1),f.cmp(b,"gt",sh0,sh1)));
const less=f.and(b,nz,f.cmp(b,"lt",st0,st1)),swap=f.and(b,nz,gt);
const stripped=f.sub(b,f.sub(b,a[3],f.mul(b,ax0,fac0)),f.mul(b,ax1,fac1)),swapped=f.add(b,f.add(b,stripped,f.mul(b,ax0,fac1)),f.mul(b,ax1,fac0));
const newperm=f.sel(b,swap,swapped,a[3]),newdim1=f.sel(b,swap,a[6],a[5]);f.br(b,less,"advance",a.slice(0,5),"inner_next",[a[0],a[1],a[2],newperm,a[4],newdim1,a[6]]);
b=f.b("inner_next",inner);a=f.fields(b,["s","p","rank","perm","i","dim1","dim0"]);const isfirst=f.cmp(b,"eq",a[6],f.c(b,0)),prev=f.sub(b,a[6],f.c(b,1));f.br(b,isfirst,"advance",a.slice(0,5),"inner",[...a.slice(0,6),prev]);
b=f.b("advance",outer);a=f.fields(b,["s","p","rank","perm","i"]);f.j(b,"outer",[...a.slice(0,4),f.add(b,a[4],f.c(b,1))]);
b=f.b("finish",[u("perm")]);f.ret(b,f.v(b,"perm"));out.push(f.text());
}
{
const f=new F("geometry",[m("s"),u("node"),u("perm"),u("which")]);let b=f.b("entry",f.params);
const[s,node,perm,which]=f.fields(b,["s","node","perm","which"]),p=f.call(b,"dptr",[s,node]),rank=f.call(b,"r43_local_getw_scan3920v1_19",[s,p]);
const four=f.c(b,4),axis=f.rem(b,perm,four),size=f.axis(b,s,p,axis,96),stride=f.axis(b,s,p,axis,128),one=f.c(b,1),zero=f.c(b,0);
f.j(b,"loop",[s,p,rank,f.div(b,perm,four),which,one,size,stride,one,zero,one]);
const keys=["s","p","rank","remaining","which","i","n0","s0","n1","s1","groups"],pars=keys.map(k=>k==="s"?m(k):u(k));
b=f.b("loop",pars);let a=f.fields(b,keys);f.br(b,f.cmp(b,"lt",a[5],a[2]),"axis",a,"finish",[a[4],a[6],a[7],a[8],a[9]]);
b=f.b("axis",pars);a=f.fields(b,keys);const four1=f.c(b,4),ax=f.rem(b,a[3],four1),rem=f.div(b,a[3],four1),nn=f.axis(b,a[0],a[1],ax,96),ss=f.axis(b,a[0],a[1],ax,128),on=f.c(b,1),ze=f.c(b,0);
const first=f.cmp(b,"eq",a[10],on),lastn=f.sel(b,first,a[6],a[8]),lasts=f.sel(b,first,a[7],a[9]),szero=f.cmp(b,"eq",lasts,ze),divisor=f.sel(b,szero,on,lasts);
const ratio=f.div(b,ss,divisor),mod=f.rem(b,ss,divisor),contiguous=f.sel(b,szero,f.cmp(b,"eq",ss,ze),f.and(b,f.cmp(b,"eq",ratio,lastn),f.cmp(b,"eq",mod,ze)));
const merge=f.or(b,f.or(b,f.cmp(b,"eq",lastn,on),f.cmp(b,"eq",nn,on)),contiguous),extended=[...a,nn,ss,rem];f.br(b,merge,"merge",extended,"split",extended);
const ext=[...pars,u("nextn"),u("nexts"),u("nextrem")];
b=f.b("merge",ext);a=f.fields(b,keys);const ns=f.v(b,"nextn"),st=f.v(b,"nexts"),nr=f.v(b,"nextrem"),o=f.c(b,1),first1=f.cmp(b,"eq",a[10],o);
const n0=f.sel(b,first1,f.mul(b,a[6],ns),a[6]),s0=f.sel(b,first1,f.sel(b,f.cmp(b,"eq",a[6],o),st,a[7]),a[7]);
const n1=f.sel(b,first1,a[8],f.mul(b,a[8],ns)),s1=f.sel(b,first1,a[9],f.sel(b,f.cmp(b,"eq",a[8],o),st,a[9]));f.j(b,"loop",[a[0],a[1],a[2],nr,a[4],f.add(b,a[5],o),n0,s0,n1,s1,a[10]]);
b=f.b("split",ext);a=f.fields(b,keys);const nf=f.v(b,"nextn"),sf=f.v(b,"nexts"),rf=f.v(b,"nextrem"),oo=f.c(b,1),two=f.c(b,2);
f.br(b,f.cmp(b,"eq",a[10],oo),"loop",[a[0],a[1],a[2],rf,a[4],f.add(b,a[5],oo),a[6],a[7],nf,sf,two],"finish",[a[4],a[6],a[7],a[8],a[9]]);
b=f.b("finish",[u("which"),u("n0"),u("s0"),u("n1"),u("s1")]);a=f.fields(b,["which","n0","s0","n1","s1"]);const zz=f.c(b,0),oo2=f.c(b,1),ee=f.c(b,8);
const vi=f.and(b,f.cmp(b,"eq",a[2],oo2),f.cmp(b,"ge",a[1],ee)),vo=f.and(b,f.cmp(b,"eq",a[4],oo2),f.cmp(b,"ge",a[3],ee)),si=f.cmp(b,"lt",a[2],a[4]);
const kind=f.sel(b,vi,zz,f.sel(b,vo,oo2,f.sel(b,si,f.c(b,2),f.c(b,3))));f.ret(b,f.sel(b,f.cmp(b,"eq",a[0],zz),a[1],f.sel(b,f.cmp(b,"eq",a[0],oo2),a[3],kind)));out.push(f.text());
}
{
const f=new F("element",[m("s"),u("node"),u("index"),u("perm")]);let b=f.b("entry",f.params);
const[s,node,index,perm]=f.fields(b,["s","node","index","perm"]),p=f.call(b,"dptr",[s,node]),rank=f.call(b,"r43_local_getw_scan3920v1_19",[s,p]);
const d0=f.axis(b,s,p,f.c(b,0),96),d1=f.axis(b,s,p,f.c(b,1),96),d2=f.axis(b,s,p,f.c(b,2),96);f.br(b,f.cmp(b,"eq",rank,f.c(b,4)),"four",[s,node,index,perm,p,d0,d1,d2],"dims",[s,node,index,perm,d0,d1,d2,f.c(b,1)]);
b=f.b("four",[m("s"),u("node"),u("index"),u("perm"),u("p"),u("d0"),u("d1"),u("d2")]);let a=f.fields(b,["s","node","index","perm","p","d0","d1","d2"]);const d3=f.axis(b,a[0],a[4],f.c(b,3),96);f.j(b,"dims",[...a.slice(0,4),...a.slice(5),d3]);
const dims=[m("s"),u("node"),u("index"),u("perm"),u("d0"),u("d1"),u("d2"),u("d3")];b=f.b("dims",dims);a=f.fields(b,["s","node","index","perm","d0","d1","d2","d3"]);
const w2=a[7],w1=f.mul(b,a[6],w2),w0=f.mul(b,a[5],w1),zero=f.c(b,0);f.j(b,"loop",[a[0],a[1],a[2],a[3],zero,a[4],a[5],a[6],a[7],w0,w1,w2,zero]);
const keys=["s","node","remaining","perm","i","d0","d1","d2","d3","w0","w1","w2","logical"],pars=keys.map(k=>k==="s"?m(k):u(k));
b=f.b("loop",pars);a=f.fields(b,keys);f.br(b,f.cmp(b,"lt",a[4],f.c(b,4)),"axis",a,"finish",[a[0],a[1],a[12]]);
b=f.b("axis",pars);a=f.fields(b,keys);const four=f.c(b,4),ax=f.rem(b,a[3],four),z=f.c(b,0),o=f.c(b,1),two=f.c(b,2),is0=f.cmp(b,"eq",ax,z),is1=f.cmp(b,"eq",ax,o),is2=f.cmp(b,"eq",ax,two);
const size=f.sel(b,is0,a[5],f.sel(b,is1,a[6],f.sel(b,is2,a[7],a[8]))),weight=f.sel(b,is0,a[9],f.sel(b,is1,a[10],f.sel(b,is2,a[11],o)));
const coord=f.rem(b,a[2],size),remaining=f.div(b,a[2],size),logical=f.add(b,a[12],f.mul(b,coord,weight));f.j(b,"loop",[a[0],a[1],remaining,f.div(b,a[3],four),f.add(b,a[4],o),...a.slice(5,12),logical]);
b=f.b("finish",[m("s"),u("node"),u("logical")]);f.ret(b,f.call(b,"tget",f.fields(b,["s","node","logical"])));out.push(f.text());
}
{
const f=new F("level_step",[u("rows")]);let b=f.b("entry",f.params),rows=f.v(b,"rows"),one=f.c(b,1),zero=f.c(b,0),r=f.sel(b,f.cmp(b,"gt",rows,one),rows,one);f.j(b,"log",[f.sub(b,r,one),zero]);
b=f.b("log",[u("remaining"),u("bits")]);let a=f.fields(b,["remaining","bits"]);f.br(b,f.cmp(b,"gt",a[0],f.c(b,0)),"next",a,"power",[a[1]]);
b=f.b("next",[u("remaining"),u("bits")]);a=f.fields(b,["remaining","bits"]);f.j(b,"log",[f.div(b,a[0],f.c(b,2)),f.add(b,a[1],f.c(b,1))]);
b=f.b("power",[u("bits")]);f.j(b,"step",[f.div(b,f.v(b,"bits"),f.c(b,4)),f.c(b,4),f.c(b,16)]);
b=f.b("step",[u("power"),u("exponent"),u("value")]);a=f.fields(b,["power","exponent","value"]);f.br(b,f.cmp(b,"lt",a[1],a[0]),"double",a,"finish",[a[2]]);
b=f.b("double",[u("power"),u("exponent"),u("value")]);a=f.fields(b,["power","exponent","value"]);f.j(b,"step",[a[0],f.add(b,a[1],f.c(b,1)),f.mul(b,a[2],f.c(b,2))]);
b=f.b("finish",[u("value")]);f.ret(b,f.v(b,"value"));out.push(f.text());
}
{
const f=new F("row",[m("s"),u("node"),u("n0"),u("kind"),u("n1"),u("j"),u("origin"),u("perm")]);let b=f.b("entry",f.params),a=f.fields(b,["s","node","n0","kind","n1","j","origin","perm"]),z=f.c(b,0);
f.br(b,f.cmp(b,"eq",a[3],z),"vector",[a[0],a[1],a[2],a[6],a[7]],"nonvector",a);
b=f.b("vector",[m("s"),u("node"),u("n0"),u("origin"),u("perm")]);f.ret(b,f.call(b,P+"logical_sum_v1",f.fields(b,["s","node","n0","origin","perm"])));
b=f.b("nonvector",f.params);a=f.fields(b,["s","node","n0","kind","n1","j","origin","perm"]);const vi=f.cmp(b,"eq",a[3],f.c(b,1)),so=f.cmp(b,"eq",a[3],f.c(b,3)),width=f.sel(b,vi,f.c(b,32),f.c(b,4)),groups=f.mul(b,f.div(b,a[4],width),width),direct=f.and(b,f.or(b,vi,so),f.cmp(b,"lt",a[5],groups));
f.br(b,direct,"direct",[a[0],a[1],a[2],a[6],a[7]],"scalar",[a[0],a[1],a[2],a[6],a[7]]);
const ps=[m("s"),u("node"),u("n0"),u("origin"),u("perm")];
b=f.b("direct",ps);a=f.fields(b,["s","node","n0","origin","perm"]);const step=f.call(b,P+"level_step_v1",[a[2]]);f.ret(b,f.call(b,P+"logical_cascade_v1",[a[0],a[1],f.c(b,0),a[2],step,f.c(b,1),a[3],a[4]]));
b=f.b("scalar",ps);a=f.fields(b,["s","node","n0","origin","perm"]);const rows=f.div(b,a[2],f.c(b,4)),step2=f.call(b,P+"level_step_v1",[rows]);f.ret(b,f.call(b,P+"logical_lane_v1",[a[0],a[1],a[2],rows,f.c(b,0),step2,f.c(b,1),a[3],a[4]]));out.push(f.text());
}
{
const f=new F("sum",[m("s"),u("node"),u("count")]);let b=f.b("entry",f.params);const[s,node,count]=f.fields(b,["s","node","count"]),perm=f.call(b,P+"permutation_v1",[s,node]);
const n0=f.call(b,P+"geometry_v1",[s,node,perm,f.c(b,0)]),n1=f.call(b,P+"geometry_v1",[s,node,perm,f.c(b,1)]),kind=f.call(b,P+"geometry_v1",[s,node,perm,f.c(b,2)]),plane=f.mul(b,n0,n1),z=f.c(b,0);
f.j(b,"tiles",[s,node,count,perm,n0,n1,kind,plane,z,z]);
const keys=["s","node","count","perm","n0","n1","kind","plane","base","acc"],pars=keys.map(k=>k==="s"?m(k):u(k));
b=f.b("tiles",pars);let a=f.fields(b,keys);f.br(b,f.cmp(b,"lt",a[8],a[2]),"rows",[...a,f.c(b,0)],"finish",[a[9]]);
b=f.b("rows",[...pars,u("j")]);a=f.fields(b,keys);let j=f.v(b,"j");f.br(b,f.cmp(b,"lt",j,a[5]),"row",[...a,j],"next_tile",a);
b=f.b("row",[...pars,u("j")]);a=f.fields(b,keys);j=f.v(b,"j");const origin=f.add(b,a[8],f.mul(b,j,a[4])),val=f.call(b,P+"row_v1",[a[0],a[1],a[4],a[6],a[5],j,origin,a[3]]),nextacc=f.call(b,"native_softmax_exact_add",[a[9],val]);f.j(b,"rows",[...a.slice(0,9),nextacc,f.add(b,j,f.c(b,1))]);
b=f.b("next_tile",pars);a=f.fields(b,keys);f.j(b,"tiles",[...a.slice(0,8),f.add(b,a[8],a[7]),a[9]]);
b=f.b("finish",[u("acc")]);f.ret(b,f.v(b,"acc"));out.push(f.text());
}
return out;
}

