import re
NAMES=("layernorm","batchnorm_eval")
HELPER="capacity_f32_normalization_affine_tail_r46_v1"
PARAMS={
 "normalize":"s x v eps w b r m",
 "weight_mode":"s x w b r m",
 "weight_view":"s x w b r m",
 "multiply":"s x w b r m",
 "bias_test":"s x b r m",
 "bias_mode":"s x b r m",
 "bias_view":"s x b r m",
 "add":"s x b m",
 "layout_mode":"s x m",
 "batch_layout":"s x",
 "layout":"s x l"}
def ps(name):return ",".join(name+"_"+x+(":mutbuf"if x=="s"else":u64")for x in PARAMS[name].split())
def blk(name,body):return "block "+name+"("+ps(name)+")\n"+re.sub(r"\$(\w+)",lambda m:name+"_"+m[1],body)+"\n"
def helper_body():
 blocks=[]
 blocks.append(blk("normalize",'''  $eps_tensor:u64 = call($s,$eps) {"function":"constant_tensor"}
  $one:u64 = const() {"value":1}
  $shifted:u64 = call($s,$one,$v,$eps_tensor) {"function":"binary"}
  $sqrt:u64 = const() {"value":11}
  $denominator:u64 = call($s,$sqrt,$shifted) {"function":"unary"}
  $divide:u64 = const() {"value":4}
  $out:u64 = call($s,$divide,$x,$denominator) {"function":"binary"}
  $zero:u64 = const() {"value":0}
  $weighted:bool = compare.ne($w,$zero)
  branch $weighted weight_mode($s,$out,$w,$b,$r,$m) bias_test($s,$out,$b,$r,$m)'''))
 blocks.append(blk("weight_mode",'''  $zero:u64 = const() {"value":0}
  $direct:bool = compare.eq($m,$zero)
  branch $direct multiply($s,$x,$w,$b,$r,$m) weight_view($s,$x,$w,$b,$r,$m)'''))
 blocks.append(blk("weight_view",'''  $view:u64 = call($s,$w,$r) {"function":"channel_view"}
  jump multiply($s,$x,$view,$b,$r,$m)'''))
 blocks.append(blk("multiply",'''  $operation:u64 = const() {"value":3}
  $out:u64 = call($s,$operation,$x,$w) {"function":"binary"}
  jump bias_test($s,$out,$b,$r,$m)'''))
 blocks.append(blk("bias_test",'''  $zero:u64 = const() {"value":0}
  $biased:bool = compare.ne($b,$zero)
  branch $biased bias_mode($s,$x,$b,$r,$m) layout_mode($s,$x,$m)'''))
 blocks.append(blk("bias_mode",'''  $zero:u64 = const() {"value":0}
  $direct:bool = compare.eq($m,$zero)
  branch $direct add($s,$x,$b,$m) bias_view($s,$x,$b,$r,$m)'''))
 blocks.append(blk("bias_view",'''  $view:u64 = call($s,$b,$r) {"function":"channel_view"}
  jump add($s,$x,$view,$m)'''))
 blocks.append(blk("add",'''  $operation:u64 = const() {"value":1}
  $out:u64 = call($s,$operation,$x,$b) {"function":"binary"}
  jump layout_mode($s,$out,$m)'''))
 blocks.append(blk("layout_mode",'''  $zero:u64 = const() {"value":0}
  $direct:bool = compare.eq($m,$zero)
  branch $direct layout($s,$x,$zero) batch_layout($s,$x)'''))
 blocks.append(blk("batch_layout",'''  $one:u64 = const() {"value":1}
  jump layout($s,$x,$one)'''))
 blocks.append(blk("layout",'''  $out:u64 = call($s,$x,$l) {"function":"normalization_output_layout"}
  ret($out)'''))
 return "fn "+HELPER+"("+ps("normalize")+") -> (u64) effects(read,write,trap) entry(normalize)\n"+"".join(blocks)+"end\n"
def transform(I,before):
 assert set(before)==set(NAMES);after={};records={}
 for idx,name in enumerate(NAMES):
  text=before[name];p=I.parse_whole(text)
  if idx==0:
   cut="b20";marker="v204";removed=["b21","b23","b24","b26"];args=["v187","v200","v203","v191","v189","v190","v193"]
   prefix_calls=["reduce_axis","binary","binary","reduce_axis"]
  else:
   cut="b28";marker="v341";removed=["b29","b31","b32","b34"];args=["v327","v340","v338","v333","v331","v332","v335"]
   prefix_calls=["channel_view","channel_view","binary"]
  at=p["order"].index(cut);assert p["order"][at+1:]==removed
  block=p["blocks"][cut];indices=[i for i,o in enumerate(block["ops"])if o["dst"]==marker];assert len(indices)==1;k=indices[0]
  first=block["ops"][k];assert first["op"]=="call"and first["attrs"]=={"function":"constant_tensor"}
  assert [o["attrs"]["function"]for o in block["ops"][:k]if o["op"]=="call"]==prefix_calls
  line=first["line"];assert block["raw"].count(line)==1
  prefix_in_block=block["raw"].split(line,1)[0];prefix=p["header"]+"\n"+"".join(p["blocks"][b]["raw"]for b in p["order"][:at])+prefix_in_block
  suffix='  normalization_shared_mode:u64 = const() {"value":'+str(idx)+'}\n  normalization_shared_result:u64 = call('+",".join(args+["normalization_shared_mode"])+') {"function":"'+HELPER+'"}\n  ret(normalization_shared_result)\n'
  new=prefix+suffix+"end\n";a=I.parse_whole(new)
  assert a["header"]==p["header"]and a["order"]==p["order"][:at+1]and a["blocks"][cut]["params"]==block["params"]
  for bn in p["order"][:at]:assert a["blocks"][bn]["raw"]==p["blocks"][bn]["raw"]
  assert [o["line"]for o in a["blocks"][cut]["ops"][:-2]]==[o["line"]for o in block["ops"][:k]]
  old_suffix=block["raw"][len(prefix_in_block):]+"".join(p["blocks"][b]["raw"]for b in removed)
  assert prefix+old_suffix+"end\n"==text
  after[name]=new;records[name]=dict(whole_before=text,whole_after=new,cut=cut,first_shared_operation=first["line"],
   whole_retained_prefix=prefix,whole_original_tail=old_suffix,whole_new_tail=suffix,original_suffix_blocks=[cut]+removed,
   prefix_opaque_calls=prefix_calls,fixed_mode=idx,helper_call_arguments=args+["normalization_shared_mode"],
   whole_forward_reverse_exact=True)
 helper=helper_body();I.parse_whole(helper)
 return after,helper,dict(names=list(NAMES),helper=HELPER,whole_helper=helper,records=records,
  all_validation_and_shape_eps_mean_variance_paths_unchanged=True,all_existing_math_and_layout_callees_unchanged=True)
