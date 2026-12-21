function createLinearF64PublicAdapter(U){
"use strict";
const clone=x=>JSON.parse(JSON.stringify(x)),id=x=>{const p=U(x);return{bytes:p.bytes,sha256:p.sha256};};
function need(x,m){if(!x)throw new Error(m);}
function change(S,b,a,label){
 need(b!==a&&b.length&&S.raw.includes(b),label+": before present");
 const positions=[];let at=0;while((at=S.raw.indexOf(b,at))>=0){positions.push(at);at+=b.length;}
 const previous=S.raw;S.raw=S.raw.split(b).join(a);
 let inverse=S.raw;for(let j=positions.length-1;j>=0;j--){const p=positions[j]+j*(a.length-b.length);
 need(inverse.slice(p,p+a.length)===a,label+": after coordinate");inverse=inverse.slice(0,p)+b+inverse.slice(p+a.length);}
 need(inverse===previous,label+": whole inverse");
 S.edits.push({label,before:b,after:a,positions,occurrences:positions.length});
}
function method(S,name,fn){const at=S.raw.indexOf("    def "+name+"(");need(at>=0,"method "+name);
 let end=S.raw.indexOf("\n    def ",at+8);if(end<0)end=S.raw.length;
 const before=S.raw.slice(at,end),after=fn(before);change(S,before,after,"complete method "+name);}
function derive(I){
 const nn={raw:I.nn,edits:[]},init={raw:I.initialization,edits:[]},runtime={raw:I.runtime,edits:[]};
 change(nn,'"""F32 affine layer using original native15 and same-Owner CPU initialization."""',
 '"""F32 or binary64 affine using native15 and same-Owner typed initialization."""',"Linear dtype documentation");
 change(nn,'if dtype is not None and dtype is not owner.dtypes.float32:\n            raise NotImplementedError("native15 Linear and native68 initialization are F32")',
 'if dtype is not None and dtype is not owner.dtypes.float32 and dtype is not owner.dtypes.float64:\n            raise NotImplementedError("this image provides native F32 and Float64 Linear; F16/BF16 remain pending")',"only genuinely implemented Linear dtypes");
 change(init,'"""F32 initialization through the existing native CPU Generator and uniform68.',
 '"""F32 and binary64 initialization through the original CPU Generator and uniform68.',"typed native initialization documentation");
 change(runtime,'The independently admitted3924 image combines repaired Exp, explicit no-grad',
 'The independently admitted3940 image adds genuine binary64 affine and uniform to\nrepaired Exp, explicit no-grad',"own source documentation");
 change(runtime,'"_matmul_operand", "_grad_acquires", "__weakref__")',
 '"_matmul_operand", "_grad_acquires", "_linear_f64", "__weakref__")',"separate admitted F64 Linear marker");
 change(runtime,'self._matmul_operand, self._grad_acquires = False, False',
 'self._matmul_operand, self._grad_acquires, self._linear_f64 = False, False, False',"separate marker starts false");
 method(runtime,"linear",s=>s.replace('                self._metadata_locked(result)\n                return result',
 '                fact = self._metadata_locked(result)\n                result._linear_f64 = fact["dtype_code"] == 4\n                result._grad_acquires = False\n                return result'));
 method(runtime,"_retain_grad",s=>s.replace(
 '            if not value._matmul_operand:\n                raise NotImplementedError("retain_grad currently accepts created leaves and tracked matmul results")',
 '            if not value._matmul_operand and not value._linear_f64:\n                fact = self._metadata_locked(value)\n                if fact["dtype_code"] != 4 or not fact["is_leaf"]:\n                    raise NotImplementedError("retain_grad accepts admitted leaves, matmul, and the own-image F64 Linear result")')
 .replace('            _need(record["value"] == 1 and not record["payload"],\n                  "complete original public93 retain-grad result")',
 '            self._postcondition(record["value"] == 1 and not record["payload"],\n                  "complete original public93 retain-grad result",\n                  stage="retain-grad-commit-ack", committed=True)'));
 method(runtime,"_uniform",s=>{
 const before='        maximum = float.fromhex("0x1.fffffep+127")\n        if not math.isfinite(low) or not math.isfinite(high):\n            raise ValueError("uniform bounds must be finite")\n        if low < -maximum or high > maximum or low > high or high - low > maximum:\n            raise ValueError("uniform bounds must describe the original finite F32 interval")\n        low_word = struct.unpack("<I", struct.pack("<f", low))[0]\n        high_word = struct.unpack("<I", struct.pack("<f", high))[0]\n';
 need(s.includes(before),"original uniform scalar bounds");
 s=s.replace(before,'        if not math.isfinite(low) or not math.isfinite(high):\n            raise ValueError("uniform bounds must be finite")\n');
 const guard='            if before["dtype_code"] != 0:\n                raise NotImplementedError("original native68 uniform is F32; typed uniform needs its own kernel")';
 need(s.includes(guard),"original uniform dtype guard");
 return s.replace(guard,[
 '            code = before["dtype_code"]',
 '            if code not in (0, 4):',
 '                raise NotImplementedError("this native68 image implements F32 and binary64 uniform")',
 '            maximum = float.fromhex("0x1.fffffep+127" if code == 0 else "0x1.fffffffffffffp+1023")',
 '            if low < -maximum or high > maximum or low > high or high - low > maximum:',
 '                raise ValueError("uniform bounds must describe the finite destination-dtype interval")',
 '            integer, floating = ("<I", "<f") if code == 0 else ("<Q", "<d")',
 '            low_word = struct.unpack(integer, struct.pack(floating, low))[0]',
 '            high_word = struct.unpack(integer, struct.pack(floating, high))[0]'
 ].join("\n"));
 });

 const S=clone(JSON.parse(I.spec));
 S.schema="heptatorch.public.linear3940.source-spec.v1";S.profile="main3908-linear-f64-v1";
 S.source=clone(I.source);S.native_variant="main3908-exp-state60200-optimizer60201-60202-linear-f64";
 S.native_contract_template={path:"profiles/linear-f64-native-source-contract.json",identity:id(I.native_contract)};
 S.helper_sources.admit={path:"_linear_f64_admit.py",identity:id(I.admission)};
 S.helper_sources.initialization.identity=id(init.raw);S.module_source=id(nn.raw);
 S.scope.Linear.dtype=["F32","F64"];S.scope.Linear.backward="native64 matmul and own63291 vector-leaf bias; general F64 DAG remains separately unqualified";
 S.scope.Linear.arbitrary_F64_DAG_qualification=false;S.scope.Linear.multilayer_F64_qualification=false;
 S.scope.CPU_Generator.uniform_dtype=["F32","F64"];S.scope.CPU_Generator.binary64_draw_bits=53;
 S.new_population={core_functions:3940,all_calls:43937,external_calls:32758,
  probe_external_calls:32765,changed_units:6,whole_unchanged_units:58};
 S.qualification.actual_Linear_F64_Torch=null;S.qualification.general_F64_DAG=false;
 S.publication={own_HIA:null,parent_Linear_SOURCE:"297d0433dd21be05cdb374dd7c802938ab8bd50b",
  parent_optimizer_SOURCE:"16dcd48c6f5a58fcfd2dc81f234ea73c3157be76",Module_native_result_inherited:false};
 S.linear_f64_component={parent_runtime:U(I.runtime),parent_nn:U(I.nn),parent_initialization:U(I.initialization),
  core_functions:3940,bias_kind:63291,new_node_element_work_limit:16777216,
  original_f64binary_256_validator_unchanged:true,actual_source:null,actual_native:null,actual_Torch:null};
 const specRaw=JSON.stringify(S,null,2)+"\n",specId=id(specRaw);
 method(runtime,"_load",s=>{
 const replacements=[
 ["optimizer-state-source-spec.json","linear-f64-source-spec.json"],
 ["optimizer-state-runtime.json","linear-f64-runtime.json"],
 ["optimizer3924","linear3940"],
 ["main3908-optimizer-state-v1","main3908-linear-f64-v1"],
 ['"main3908-exp-state60200-optimizer60201-60202"','"main3908-exp-state60200-optimizer60201-60202-linear-f64"'],
 ["OWN3924","OWN3940"],["own3924","own3940"],
 ['{"bytes":12901676,"sha256":"ee3eabee9e9c7007a8f4f56096313d70609cdcfa3d06ac33056fb881298d9293"}',JSON.stringify(I.source)],
 ["32638","32758"],["43728","43937"]];
 for(const[a,b]of replacements){need(s.includes(a),"load exact original "+a);s=s.split(a).join(b);}
 return s;
 });
 const oldLine='_SPEC = '+JSON.stringify(id(I.spec));
 need(runtime.raw.includes(oldLine),"old complete source-spec identity");
 change(runtime,oldLine,'_SPEC = '+JSON.stringify(specId),"exact new source-spec identity");
 const inactive={schema:"heptatorch.public.linear3940.runtime-profile.v1",profile:S.profile,
  spec:specId,activation:null,native:null};
 change(runtime,'        if not math.isfinite(low) or not math.isfinite(high):\n            raise ValueError("uniform bounds must be finite")\n',
 '        if not math.isfinite(low) or not math.isfinite(high):\n            raise ValueError("uniform bounds must be finite")\n        if low > high:\n            raise ValueError("uniform bounds must be ordered")\n',
 "preserve reversed interval rejection before any metadata request");
 const files={runtime:runtime.raw,nn:nn.raw,initialization:init.raw,spec:specRaw,
  inactive_profile:JSON.stringify(inactive,null,2)+"\n",admission:I.admission,native_contract:I.native_contract};
 return{schema:"heptatorch.linear-f64.public-adapter-derivation.v1",status:"SOURCE_ONLY",
 complete_files:files,complete_runtime_edits:runtime.edits,complete_nn_edits:nn.edits,
 complete_init_edits:init.edits,complete_before:{runtime:I.runtime,nn:I.nn,initialization:I.initialization,spec:I.spec},
 complete_source_spec:S,actual_CPython:false,actual_native:false,actual_Torch:false};
}
return{derive};
}
