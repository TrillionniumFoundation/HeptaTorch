function reviewSqrtEightFixtureWords(additions) {
  "use strict";
  const checks=[],cases=[],operations=[];
  const need=(ok,label,detail)=>{checks.push({label,pass:!!ok,...(detail===undefined?{}:{detail})});if(!ok)throw Error("sqrt fixture SOURCE: "+label);};
  const buffer=new ArrayBuffer(4),view=new DataView(buffer);
  const fromNumber=x=>{view.setFloat32(0,x,true);return view.getUint32(0,true);};
  const wordHex=w=>{view.setUint32(0,w>>>0,true);return Array.from(new Uint8Array(buffer),x=>x.toString(16).padStart(2,"0")).join("");};
  const hex=words=>words.map(wordHex).join("");
  function rat(w) {
    const sign=(w>>>31)?-1n:1n,e=(w>>>23)&255,m=BigInt((w&0x7fffff)+(e?0x800000:0));
    if(e===255)throw Error("nonfinite outside finite fixture model");
    const p=e?e-150:-149;
    return p>=0?{n:sign*(m<<BigInt(p)),d:1n}:{n:sign*m,d:1n<<BigInt(-p)};
  }
  function evenRound(n,d){const q=n/d,r=n%d;return r*2n>d||(r*2n===d&&(q&1n))?q+1n:q;}
  function rounded(n,d,negativeZero) {
    if(d<=0n)throw Error("positive denominator required");
    let negative=n<0n; if(negative)n=-n;
    if(n===0n)return negativeZero?0x80000000:0;
    let e=n.toString(2).length-d.toString(2).length;
    const cmp=e>=0?n-(d<<BigInt(e)):(n<<BigInt(-e))-d;
    if(cmp<0n)e--;
    let m;
    if(e<-126){m=evenRound(n<<149n,d);return ((negative?0x80000000:0)+Number(m))>>>0;}
    const shift=23-e;
    m=shift>=0?evenRound(n<<BigInt(shift),d):evenRound(n,d<<BigInt(-shift));
    if(m===0x1000000n){m>>=1n;e++;}
    if(e>127)return ((negative?0x80000000:0)+0x7f800000)>>>0;
    return ((negative?0x80000000:0)+((e+127)*0x800000)+Number(m-0x800000n))>>>0;
  }
  function add(a,b){const x=rat(a),y=rat(b);return rounded(x.n*y.d+y.n*x.d,x.d*y.d,a===0x80000000&&b===0x80000000);}
  function mul(a,b){const x=rat(a),y=rat(b);return rounded(x.n*y.n,x.d*y.d,!!((a^b)>>>31));}
  function div(a,b){const x=rat(a),y=rat(b);if(y.n===0n)throw Error("zero-input backward outside finite model");let n=x.n*y.d,d=x.d*y.n;if(d<0n){n=-n;d=-d;}return rounded(n,d,!!((a^b)>>>31));}
  function root(w) {
    if((w&0x7fffffff)===0)return w;
    if(w>>>31)throw Error("negative finite input outside new fixture");
    const x=rat(w);let lo=0,hi=0x7f7fffff;
    while(lo<hi){const mid=Math.floor((lo+hi+1)/2),v=rat(mid);if(v.n*v.n*x.d<=x.n*v.d*v.d)lo=mid;else hi=mid-1;}
    const a=rat(lo);if(a.n*a.n*x.d===x.n*a.d*a.d)return lo;
    const b=rat(lo+1),mn=a.n*b.d+b.n*a.d,md=2n*a.d*b.d;
    const difference=x.n*md*md-mn*mn*x.d;
    return difference<0n?lo:difference>0n?lo+1:((lo&1)?lo+1:lo);
  }
  const product=shape=>shape.reduce((a,b)=>a*b,1);
  const strides=shape=>{let n=1;const out=[];for(let i=shape.length-1;i>=0;i--){out[i]=n;n*=Math.max(shape[i],1);}return out;};
  need(additions.cases.length===8,"exact eight newly appended cases");
  need(additions.zero_input_backward_cases===false||additions.zero_input_backward_cases===0,"zero-input backward not claimed",additions.zero_input_backward_cases);
  for(const [ci,c] of additions.cases.entries()){
    const objects=new Map(),nodes=[],observations=[];let generation=0,backwards=0,forgets=0;
    const get=id=>{const v=objects.get(id);need(!!v&&!v.closed,c.name+": live fixture object "+id);return v;};
    const make=(id,kind,shape,words,requires,parents=[])=>{
      const v={id,kind,shape:shape.slice(),words:words.slice(),requires,parents,grad:null,closed:false,freed:false,generation:++generation};
      objects.set(id,v);nodes.push(v);return v;};
    function expect(value,e,label){
      if(e===null){need(value===null,label+": explicit None");observations.push({label,expected:null,observed:null});return;}
      need(!!value,label+": value present");
      const observed={shape:value.shape,requires_grad:value.requires,strides:e.strides===null?null:strides(value.shape),values_binary32_hex:hex(value.words)};
      need(JSON.stringify(observed.shape)===JSON.stringify(e.shape),label+": shape");
      need(observed.requires_grad===e.requires_grad,label+": requires_grad");
      need(e.strides!==null||value.words.length===0,label+": null strides are an explicit empty-fixture omission");
      need(JSON.stringify(observed.strides)===JSON.stringify(e.strides),label+": non-null stride assertion");
      need(observed.values_binary32_hex===e.values_binary32_hex,label+": every binary32 bit including zero sign",{expected:e.values_binary32_hex,observed:observed.values_binary32_hex});
      need(e.values.length===value.words.length&&hex(e.values.map(fromNumber))===e.values_binary32_hex,label+": decimal values agree with exact hex");
      observations.push({label,expected:e,observed});
    }
    function backward(action,ai){
      backwards++;const r=get(action.root),seed=action.seed===null?[0x3f800000]:get(action.seed).words.slice();
      need(r.requires,c.name+": backward requires gradient");
      need(seed.length===r.words.length,c.name+": exact seed extent");
      const seen=new Set(),topo=[];
      function visit(n){if(seen.has(n)||!n.requires)return;seen.add(n);for(const p of n.parents)visit(p);topo.push(n);}
      visit(r);const incoming=new Map([[r,seed]]);
      function accumulate(n,words){if(!n.requires)return;const old=incoming.get(n);incoming.set(n,old?old.map((w,i)=>add(w,words[i])):words.slice());}
      for(const n of topo.slice().reverse()){
        need(!n.freed,c.name+": retained graph precedes second backward "+n.id);
        const gradient=incoming.get(n);if(!gradient)continue;
        if(n.kind==="leaf"){
          if(n.grad)n.grad.words=n.grad.words.map((w,i)=>add(w,gradient[i]));
          else n.grad={id:"gradient-"+(++generation),kind:"gradient",shape:n.shape.slice(),words:gradient.slice(),requires:false,closed:false,generation};
        }else if(n.kind==="sqrt"){
          const values=gradient.map((g,i)=>{
            const denominator=mul(0x40000000,n.words[i]),out=div(g,denominator);
            operations.push({case:c.name,action:ai,node:n.id,index:i,upstream:wordHex(g),rounded_forward_output:wordHex(n.words[i]),rounded_two_times_output:wordHex(denominator),gradient:wordHex(out),order:"divf(g,mulf(0x40000000,rounded_forward_output))"});
            return out;});
          accumulate(n.parents[0],values);
        }else if(n.kind==="sum"){
          accumulate(n.parents[0],n.parents[0].words.map(()=>gradient[0]));
        }else if(n.kind==="add"){
          accumulate(n.parents[0],gradient);accumulate(n.parents[1],gradient);
        }else throw Error("new fixture operation outside exact bounded graph");
        if(n.kind!=="leaf"&&!action.retain_graph)n.freed=true;
      }
    }
    for(const [ai,a] of c.actions.entries()){
      const label=c.name+" action "+ai+" "+a.op;let v;
      if(a.op==="create"){
        need(a.shape.length<=4&&product(a.shape)===a.values.length,label+": finite original shape extent");
        v=make(a.id,"leaf",a.shape,a.values.map(fromNumber),a.requires_grad);expect(v,a.expected,label);
      }else if(a.op==="sqrt"){
        const p=get(a.input);v=make(a.id,"sqrt",p.shape,p.words.map(root),p.requires,[p]);expect(v,a.expected,label);
      }else if(a.op==="add"){
        const l=get(a.left),r=get(a.right);need(JSON.stringify(l.shape)===JSON.stringify(r.shape),label+": fixture same-shape branch");
        v=make(a.id,"add",l.shape,l.words.map((w,i)=>add(w,r.words[i])),l.requires||r.requires,[l,r]);expect(v,a.expected,label);
      }else if(a.op==="sum"){
        const p=get(a.input);v=make(a.id,"sum",[],[p.words.reduce((s,w)=>add(s,w),0)],p.requires,[p]);expect(v,a.expected,label);
      }else if(a.op==="backward"){backward(a,ai);
      }else if(a.op==="grad"){
        v=get(a.target).grad;expect(v,a.expected,label);if(v){objects.set(a.id,v);if(a.distinct_gradient_from)need(v!==get(a.distinct_gradient_from),label+": explicit cleared binding generation differs");}
      }else if(a.op==="same_grad"){need(get(a.target).grad===get(a.existing),label+": fixture repeated getter identity intent");
      }else if(a.op==="clear"){get(a.target).grad=null;
      }else if(a.op==="capture"){expect(get(a.target),a.expected,label);
      }else if(a.op==="close"){for(const id of a.targets){const n=objects.get(id);need(!!n,label+": original fixture close target exists "+id);n.closed=true;}
      }else if(a.op==="forget"){get(a.target);objects.delete(a.target);forgets++;
      }else if(a.op==="collect"){need(forgets>0,label+": collection follows explicit wrapper forget");
      }else throw Error("unsupported new case action "+a.op);
    }
    cases.push({name:c.name,actions:c.actions.length,backwards,wrapper_forgets:forgets,complete_expected_observation_checks:observations});
  }
  return {schema:"heptatorch.sqrt-component.independent-new-eight-word-review.v1",status:"PASS_SOURCE_FIXTURE_WORDS_ONLY",case_count:cases.length,check_count:checks.length,complete_checks:checks,complete_new_case_observations:cases,complete_ordered_backward_words:operations,scope:{actual_native:false,actual_Torch:false,actual_Owner_lifecycle:false,old_cases_rerun:false,nonfinite_or_zero_input_backward_qualified:false,model:"Exact rational binary32 RNE and rational midpoint sqrt; source fixture consistency only"}};
}