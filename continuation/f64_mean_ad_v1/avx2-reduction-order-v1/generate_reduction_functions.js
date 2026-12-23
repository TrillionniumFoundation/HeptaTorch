function buildMeanAvx2Functions() {
  const functions = {}, metadata = {};
  class Fn {
    constructor(name) { this.name=name; this.blocks=[]; this.seq=0; this.current=null; this.calls=[]; }
    variable() { return "v"+(this.seq++); }
    block(name, fields, action) {
      const args=fields.map(x=>typeof x==="string"?{key:x,type:x==="s"?"mutbuf":"u64"}:x);
      if(args.length>16)throw Error("block arity "+this.name+"."+name);
      const b={name,args:args.map(a=>({...a,value:this.variable()})),lines:[]};this.blocks.push(b);this.current=b;
      action(Object.fromEntries(b.args.map(a=>[a.key,a.value])));this.current=null;
    }
    emit(op,args=[],type="u64",attrs=null) { const v=this.variable();this.current.lines.push("  "+v+":"+type+" = "+op+"("+args.join(",")+")"+(attrs?" "+JSON.stringify(attrs):""));return v; }
    constant(n){return this.emit("const",[],"u64",{value:n});}
    op(op,a,b){return this.emit(op,[a,b]);}
    cmp(op,a,b){return this.emit("compare."+op,[a,b],"bool");}
    bool(op,a,b){return this.emit("bool."+op,[a,b],"bool");}
    select(c,a,b){return this.emit("select",[c,a,b]);}
    call(name,args){this.calls.push(name);return this.emit("call",args,"u64",{function:name});}
    fadd(a,b){return this.call("half_addsub_f64",[a,b,this.constant(1),this.constant(0)]);}
    jump(label,vars){this.current.lines.push({jump:label,vars});}
    branch(c,a,av,b,bv){this.current.lines.push({branch:c,a,av,b,bv});}
    ret(v){this.current.lines.push("  ret("+v+")");}
    field(pack,index,width,base=0) {
      const shift=this.op("int.add.wrap",this.op("int.mul.wrap",index,this.constant(width)),this.constant(base));
      return this.op("bit.and",this.op("int.shr.checked",pack,shift),this.constant((2**width)-1));
    }
    setField(pack,index,value,width,base=0) {
      const shift=this.op("int.add.wrap",this.op("int.mul.wrap",index,this.constant(width)),this.constant(base));
      const old=this.op("bit.and",this.op("int.shr.checked",pack,shift),this.constant((2**width)-1));
      const removed=this.op("int.sub.wrap",pack,this.op("int.shl.checked",old,shift));
      return this.op("int.add.wrap",removed,this.op("int.shl.checked",value,shift));
    }
    stride(s,p,axis) {
      const at=this.op("int.add.wrap",p,this.op("int.add.wrap",this.constant(128),this.op("int.mul.wrap",axis,this.constant(8))));
      return this.call("getw",[s,at]);
    }
    finish() {
      const blockMap=new Map(this.blocks.map(b=>[b.name,b]));
      const target=(label,vars)=>{
        const b=blockMap.get(label);if(!b)throw Error("unknown target "+label);
        const vs=b.args.map(a=>{if(typeof vars[a.key]!=="string")throw Error("missing "+this.name+"."+label+"."+a.key);return vars[a.key];});
        if(vs.length>16)throw Error("edge arity");return label+"("+vs.join(",")+")";
      };
      const first=this.blocks[0],lines=["fn "+this.name+"("+first.args.map(a=>a.value+":"+a.type).join(",")+") -> (u64) effects(read,write,trap) entry("+first.name+")"];
      for(const b of this.blocks){
        lines.push("block "+b.name+"("+b.args.map(a=>a.value+":"+a.type).join(",")+")");
        for(const l of b.lines){
          if(typeof l==="string")lines.push(l);
          else if(l.jump)lines.push("  jump "+target(l.jump,l.vars));
          else lines.push("  branch "+l.branch+" "+target(l.a,l.av)+" "+target(l.b,l.bv));
        }
      }
      lines.push("end");const raw=lines.join("\n")+"\n";functions[this.name]=raw;
      metadata[this.name]={blocks:this.blocks.length,max_block_arguments:Math.max(...this.blocks.map(b=>b.args.length)),instructions:this.blocks.reduce((n,b)=>n+b.lines.filter(l=>typeof l==="string"&&l.includes(" = ")).length,0),calls:this.calls,unique_callees:[...new Set(this.calls)].sort()};
    }
  }
  const same=(v,changes={})=>({...v,...changes});
  {
    const f=new Fn("f64mean_avx2_layout_v1");
    f.block("layout_start",["s","input"],v=>{
      const p=f.call("dptr",[v.s,v.input]),rank=f.call("getw",[v.s,p]);
      const ones=(1+2**9+2**18+2**27),axes=(0+1*4+2*16+3*64)*2**36;
      const pack=f.op("int.add.wrap",f.constant(ones+axes),f.op("int.shl.checked",rank,f.constant(44)));
      f.jump("layout_fill",{s:v.s,p,rank,pack,i:f.constant(0)});
    });
    const fill=["s","p","rank","pack","i"];
    f.block("layout_fill",fill,v=>f.branch(f.cmp("lt",v.i,v.rank),"layout_dimension",v,"layout_sort_outer",same(v,{i:f.constant(1)})));
    f.block("layout_dimension",fill,v=>{
      const axis=f.op("int.sub.wrap",f.op("int.sub.wrap",v.rank,f.constant(1)),v.i);
      const at=f.op("int.add.wrap",v.p,f.op("int.add.wrap",f.constant(96),f.op("int.mul.wrap",axis,f.constant(8))));
      const size=f.call("getw",[v.s,at]);
      let pack=f.setField(v.pack,v.i,size,9);pack=f.setField(pack,v.i,axis,2,36);
      f.jump("layout_fill",same(v,{pack,i:f.op("int.add.wrap",v.i,f.constant(1))}));
    });
    f.block("layout_sort_outer",fill,v=>f.branch(f.cmp("lt",v.i,v.rank),"layout_sort_compare",same(v,{j:f.op("int.sub.wrap",v.i,f.constant(1)),m:v.i}),"layout_done",{pack:v.pack}));
    const sort=[...fill,"j","m"];
    f.block("layout_sort_compare",sort,v=>{
      const aj=f.field(v.pack,v.j,2,36),am=f.field(v.pack,v.m,2,36);
      const sj=f.stride(v.s,v.p,aj),sm=f.stride(v.s,v.p,am),z=f.constant(0);
      f.branch(f.bool("and",f.cmp("ne",sj,z),f.cmp("ne",sm,z)),"layout_sort_order",same(v,{sj,sm}),"layout_sort_advance",v);
    });
    f.block("layout_sort_order",[...sort,"sj","sm"],v=>f.branch(f.cmp("gt",v.sj,v.sm),"layout_sort_swap",v,"layout_sort_less",v));
    f.block("layout_sort_less",[...sort,"sj","sm"],v=>f.branch(f.cmp("lt",v.sj,v.sm),"layout_sort_outer",same(v,{i:f.op("int.add.wrap",v.i,f.constant(1))}),"layout_sort_size",v));
    f.block("layout_sort_size",sort,v=>f.branch(f.cmp("gt",f.field(v.pack,v.j,9),f.field(v.pack,v.m,9)),"layout_sort_swap",v,"layout_sort_advance",v));
    f.block("layout_sort_swap",sort,v=>{
      let pack=v.pack;
      for(const [width,base] of [[9,0],[2,36]]){
        const left=f.field(v.pack,v.j,width,base),right=f.field(v.pack,v.m,width,base);
        pack=f.setField(pack,v.j,right,width,base);pack=f.setField(pack,v.m,left,width,base);
      }
      f.jump("layout_sort_advance",same(v,{pack,m:v.j}));
    });
    f.block("layout_sort_advance",sort,v=>f.branch(f.cmp("gt",v.j,f.constant(0)),"layout_sort_compare",same(v,{j:f.op("int.sub.wrap",v.j,f.constant(1))}),"layout_sort_outer",same(v,{i:f.op("int.add.wrap",v.i,f.constant(1))})));
    f.block("layout_done",["pack"],v=>f.ret(v.pack));f.finish();
  }
  {
    const f=new Fn("f64mean_avx2_load_v1");
    f.block("load_start",["s","input","geometry","index"],v=>{
      const sizes=[],axes=[],coordinates=[];let remaining=v.index;
      for(let i=0;i<4;i++){
        const n=f.constant(i),size=f.field(v.geometry,n,9),axis=f.field(v.geometry,n,2,36);
        const coordinate=f.op("int.rem.checked",remaining,size);remaining=f.op("int.div.checked",remaining,size);
        sizes.push(size);axes.push(axis);coordinates.push(coordinate);
      }
      let logical=f.constant(0);
      for(let a=0;a<4;a++){
        let size=f.constant(1),coordinate=f.constant(0);const axis=f.constant(a);
        for(let i=0;i<4;i++){const equal=f.cmp("eq",axes[i],axis);size=f.select(equal,sizes[i],size);coordinate=f.select(equal,coordinates[i],coordinate);}
        logical=f.op("int.add.wrap",f.op("int.mul.wrap",logical,size),coordinate);
      }
      f.ret(f.call("tget",[v.s,v.input,logical]));
    });f.finish();
  }

  {
    const f=new Fn("f64mean_avx2_partial_v1");
    const core=["s","input","geometry","start","step","size"],acc=[...core,"i","a0","a1","a2","a3"];
    f.block("partial_start",core,v=>{const z=f.constant(0);f.jump("partial_chunks",same(v,{i:z,a0:z,a1:z,a2:z,a3:z}));});
    f.block("partial_chunks",acc,v=>{const stop=f.op("int.add.wrap",v.i,f.constant(16));f.branch(f.cmp("le",stop,v.size),"partial_chunk_loop",same(v,{stop}),"partial_tail_loop",v);});
    f.block("partial_chunk_loop",[...acc,"stop"],v=>f.branch(f.cmp("lt",v.i,v.stop),"partial_chunk_value",v,"partial_carry_one",v));
    f.block("partial_chunk_value",[...acc,"stop"],v=>{
      const index=f.op("int.add.wrap",v.start,f.op("int.mul.wrap",v.i,v.step)),value=f.call("f64mean_avx2_load_v1",[v.s,v.input,v.geometry,index]);
      f.jump("partial_chunk_loop",same(v,{a0:f.fadd(v.a0,value),i:f.op("int.add.wrap",v.i,f.constant(1))}));
    });
    f.block("partial_carry_one",acc,v=>{
      const a1=f.fadd(v.a1,v.a0),z=f.constant(0),carry=same(v,{a0:z,a1});
      f.branch(f.cmp("ne",f.op("bit.and",v.i,f.constant(240)),z),"partial_chunks",carry,"partial_carry_two",carry);
    });
    f.block("partial_carry_two",acc,v=>{
      const a2=f.fadd(v.a2,v.a1),z=f.constant(0),carry=same(v,{a1:z,a2});
      f.branch(f.cmp("ne",f.op("bit.and",v.i,f.constant(3840)),z),"partial_chunks",carry,"partial_carry_three",carry);
    });
    f.block("partial_carry_three",acc,v=>f.jump("partial_chunks",same(v,{a2:f.constant(0),a3:f.fadd(v.a3,v.a2)})));
    f.block("partial_tail_loop",acc,v=>f.branch(f.cmp("lt",v.i,v.size),"partial_tail_value",v,"partial_done",v));
    f.block("partial_tail_value",acc,v=>{
      const index=f.op("int.add.wrap",v.start,f.op("int.mul.wrap",v.i,v.step)),value=f.call("f64mean_avx2_load_v1",[v.s,v.input,v.geometry,index]);
      f.jump("partial_tail_loop",same(v,{a0:f.fadd(v.a0,value),i:f.op("int.add.wrap",v.i,f.constant(1))}));
    });
    f.block("partial_done",["a0","a1","a2","a3"],v=>{let sum=f.fadd(v.a0,v.a1);sum=f.fadd(sum,v.a2);sum=f.fadd(sum,v.a3);f.ret(sum);});f.finish();
  }
  {
    const f=new Fn("f64mean_avx2_scalar_row_v1"),core=["s","input","geometry","start","size"];
    f.block("scalar_start",core,v=>{
      const blocks=f.op("int.div.checked",v.size,f.constant(4)),ps=[];
      for(let g=0;g<4;g++)ps.push(f.call("f64mean_avx2_partial_v1",[v.s,v.input,v.geometry,f.op("int.add.wrap",v.start,f.constant(g)),f.constant(4),blocks]));
      f.jump("scalar_tail",same(v,{i:f.op("int.mul.wrap",blocks,f.constant(4)),p0:ps[0],p1:ps[1],p2:ps[2],p3:ps[3]}));
    });
    const tail=[...core,"i","p0","p1","p2","p3"];
    f.block("scalar_tail",tail,v=>f.branch(f.cmp("lt",v.i,v.size),"scalar_tail_value",v,"scalar_done",v));
    f.block("scalar_tail_value",tail,v=>{
      const value=f.call("f64mean_avx2_load_v1",[v.s,v.input,v.geometry,f.op("int.add.wrap",v.start,v.i)]);
      f.jump("scalar_tail",same(v,{i:f.op("int.add.wrap",v.i,f.constant(1)),p0:f.fadd(v.p0,value)}));
    });
    f.block("scalar_done",["p0","p1","p2","p3"],v=>{let sum=f.fadd(v.p0,v.p1);sum=f.fadd(sum,v.p2);sum=f.fadd(sum,v.p3);f.ret(sum);});f.finish();
  }
  {
    const f=new Fn("f64mean_avx2_vector_lane_v1");
    f.block("lane_start",["s","input","geometry","start","blocks","vecs","lane"],v=>{
      const ps=[];
      for(let g=0;g<4;g++){
        const start=f.op("int.add.wrap",v.start,f.op("int.add.wrap",f.constant(g*4),v.lane));
        ps.push(f.call("f64mean_avx2_partial_v1",[v.s,v.input,v.geometry,start,f.constant(16),v.blocks]));
      }
      f.jump("lane_tail",same(v,{i:f.op("int.mul.wrap",v.blocks,f.constant(4)),p0:ps[0],p1:ps[1],p2:ps[2],p3:ps[3]}));
    });
    const tail=["s","input","geometry","start","vecs","lane","i","p0","p1","p2","p3"];
    f.block("lane_tail",tail,v=>f.branch(f.cmp("lt",v.i,v.vecs),"lane_tail_value",v,"lane_done",v));
    f.block("lane_tail_value",tail,v=>{
      const index=f.op("int.add.wrap",v.start,f.op("int.add.wrap",f.op("int.mul.wrap",v.i,f.constant(4)),v.lane));
      const value=f.call("f64mean_avx2_load_v1",[v.s,v.input,v.geometry,index]);
      f.jump("lane_tail",same(v,{i:f.op("int.add.wrap",v.i,f.constant(1)),p0:f.fadd(v.p0,value)}));
    });
    f.block("lane_done",["p0","p1","p2","p3"],v=>{let sum=f.fadd(v.p0,v.p1);sum=f.fadd(sum,v.p2);sum=f.fadd(sum,v.p3);f.ret(sum);});f.finish();
  }
  {
    const f=new Fn("f64mean_avx2_vector_row_v1"),core=["s","input","geometry","start","size"];
    f.block("vector_start",core,v=>{
      const vecs=f.op("int.div.checked",v.size,f.constant(4)),blocks=f.op("int.div.checked",vecs,f.constant(4));
      f.jump("vector_scalar_tail",same(v,{vecs,blocks,i:f.op("int.mul.wrap",vecs,f.constant(4)),total:f.constant(0)}));
    });
    const tail=[...core,"vecs","blocks","i","total"];
    f.block("vector_scalar_tail",tail,v=>f.branch(f.cmp("lt",v.i,v.size),"vector_scalar_value",v,"vector_lanes",same(v,{lane:f.constant(0)})));
    f.block("vector_scalar_value",tail,v=>{
      const word=f.call("f64mean_avx2_load_v1",[v.s,v.input,v.geometry,f.op("int.add.wrap",v.start,v.i)]);
      f.jump("vector_scalar_tail",same(v,{i:f.op("int.add.wrap",v.i,f.constant(1)),total:f.fadd(v.total,word)}));
    });
    const lanes=["s","input","geometry","start","vecs","blocks","lane","total"];
    f.block("vector_lanes",lanes,v=>f.branch(f.cmp("lt",v.lane,f.constant(4)),"vector_lane_value",v,"vector_done",v));
    f.block("vector_lane_value",lanes,v=>{
      const partial=f.call("f64mean_avx2_vector_lane_v1",[v.s,v.input,v.geometry,v.start,v.blocks,v.vecs,v.lane]);
      f.jump("vector_lanes",same(v,{lane:f.op("int.add.wrap",v.lane,f.constant(1)),total:f.fadd(v.total,partial)}));
    });
    f.block("vector_done",["total"],v=>f.ret(v.total));f.finish();
  }

  {
    const f=new Fn("f64mean_avx2_sum_v1");
    f.block("sum_start",["s","input","count"],v=>f.branch(f.cmp("eq",v.count,f.constant(0)),"sum_empty",{},"sum_layout",v));
    f.block("sum_empty",[],()=>f.ret(f.constant(0)));
    f.block("sum_layout",["s","input","count"],v=>{
      const geometry=f.call("f64mean_avx2_layout_v1",[v.s,v.input]),p=f.call("dptr",[v.s,v.input]);
      const actual=f.field(geometry,f.constant(0),3,44),one=f.constant(1),zero=f.constant(0);
      const rank=f.select(f.cmp("eq",actual,zero),one,actual);
      f.jump("sum_coalesce",same(v,{geometry,p,rank,dim:one,previous:zero,packed:geometry}));
    });
    const coalesce=["s","input","count","geometry","p","rank","dim","previous","packed"];
    f.block("sum_coalesce",coalesce,v=>f.branch(f.cmp("lt",v.dim,v.rank),"sum_coalesce_pair",v,"sum_rows_setup",v));
    f.block("sum_coalesce_pair",coalesce,v=>{
      const previousSize=f.field(v.packed,v.previous,9),currentSize=f.field(v.geometry,v.dim,9);
      const previousAxis=f.field(v.packed,v.previous,2,36),currentAxis=f.field(v.geometry,v.dim,2,36);
      const previousStride=f.stride(v.s,v.p,previousAxis),currentStride=f.stride(v.s,v.p,currentAxis);
      const one=f.constant(1),isOne=f.cmp("eq",previousSize,one);
      const contiguous=f.cmp("eq",f.op("int.mul.wrap",previousSize,previousStride),currentStride);
      const can=f.bool("or",f.bool("or",isOne,f.cmp("eq",currentSize,one)),contiguous);
      let joined=f.setField(v.packed,v.previous,f.op("int.mul.wrap",previousSize,currentSize),9);
      joined=f.setField(joined,v.previous,f.select(isOne,currentAxis,previousAxis),2,36);
      const nextPrevious=f.op("int.add.wrap",v.previous,one);
      let separate=f.setField(v.packed,nextPrevious,currentSize,9);separate=f.setField(separate,nextPrevious,currentAxis,2,36);
      const next=f.op("int.add.wrap",v.dim,one);
      f.branch(can,"sum_coalesce",same(v,{packed:joined,dim:next}),"sum_coalesce",same(v,{packed:separate,dim:next,previous:nextPrevious}));
    });
    f.block("sum_rows_setup",coalesce,v=>{
      const zero=f.constant(0),one=f.constant(1),hasSecond=f.cmp("gt",v.previous,zero);
      const size0=f.field(v.packed,zero,9),size1=f.select(hasSecond,f.field(v.packed,one,9),one);
      const stride0=f.stride(v.s,v.p,f.field(v.packed,zero,2,36));
      const stride1=f.select(hasSecond,f.stride(v.s,v.p,f.field(v.packed,one,2,36)),zero);
      f.jump("sum_rows",same(v,{size0,size1,stride0,stride1,row:zero,total:zero}));
    });
    const rows=["s","input","count","geometry","size0","size1","stride0","stride1","row","total"];
    f.block("sum_rows",rows,v=>f.branch(f.cmp("lt",v.row,f.op("int.div.checked",v.count,v.size0)),"sum_choose_inner",v,"sum_done",v));
    f.block("sum_choose_inner",rows,v=>{
      const contiguous=f.cmp("eq",v.stride0,f.constant(1)),wide=f.cmp("ge",v.size0,f.constant(4));
      f.branch(f.bool("and",contiguous,wide),"sum_vector_row",v,"sum_choose_scalar",v);
    });
    f.block("sum_choose_scalar",rows,v=>{
      const j=f.op("int.rem.checked",v.row,v.size1),one=f.constant(1),four=f.constant(4),sixteen=f.constant(16);
      const outerVector=f.bool("and",f.cmp("eq",v.stride1,one),f.cmp("ge",v.size1,four));
      const vectorLimit=f.op("int.mul.wrap",f.op("int.div.checked",v.size1,sixteen),sixteen);
      const scalarLimit=f.op("int.mul.wrap",f.op("int.div.checked",v.size1,four),four);
      const vectorCascade=f.cmp("lt",j,vectorLimit);
      const scalarCascade=f.bool("and",f.cmp("ge",v.stride0,v.stride1),f.cmp("lt",j,scalarLimit));
      const outerFalse=f.bool("or",f.cmp("ne",v.stride1,one),f.cmp("lt",v.size1,four));
      const useVector=f.bool("and",outerVector,vectorCascade),useScalar=f.bool("and",outerFalse,scalarCascade);
      f.branch(f.bool("or",useVector,useScalar),"sum_cascade_row",v,"sum_scalar_row",v);
    });
    function next(v,word) {
      const total=f.fadd(v.total,word),row=f.op("int.add.wrap",v.row,f.constant(1));
      f.jump("sum_rows",same(v,{total,row}));
    }
    f.block("sum_vector_row",rows,v=>next(v,f.call("f64mean_avx2_vector_row_v1",[v.s,v.input,v.geometry,f.op("int.mul.wrap",v.row,v.size0),v.size0])));
    f.block("sum_scalar_row",rows,v=>next(v,f.call("f64mean_avx2_scalar_row_v1",[v.s,v.input,v.geometry,f.op("int.mul.wrap",v.row,v.size0),v.size0])));
    f.block("sum_cascade_row",rows,v=>next(v,f.call("f64mean_avx2_partial_v1",[v.s,v.input,v.geometry,f.op("int.mul.wrap",v.row,v.size0),f.constant(1),v.size0])));
    f.block("sum_done",["total"],v=>f.ret(v.total));f.finish();
  }
  return {functions,metadata};
}
