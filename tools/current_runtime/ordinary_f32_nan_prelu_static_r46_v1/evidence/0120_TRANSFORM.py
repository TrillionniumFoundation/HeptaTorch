import copy,re
NAMES=("native_f32_nan_to_num","native_f32_prelu")
HELPER="capacity_f32_nan_prelu_output_body_r46_v1"
PARAMS={
 "layout":"s x y r p0 p1 p2 m",
 "failure":"",
 "prepare":"s x y r p0 p1 p2 m",
 "nan_prepare":"s x y r p0 p1 p2 m yp i",
 "prelu_prepare":"s x y r p0 p1 p2 m yp i",
 "count":"s x y r p0 p1 p2 m yp xp i",
 "loop":"s x y r p0 p1 p2 m yp xp n i",
 "element":"s x y r p0 p1 p2 m yp xp n i",
 "nan_element":"s x y r p0 p1 p2 m yp xp n i",
 "prelu_element":"s x y r p0 p1 p2 m yp xp n i",
 "write":"s x y r p0 p1 p2 m yp xp n i value",
 "complete":"s x y r p0 m",
 "result":"y",
 "record_select":"s x y p0 m",
 "record_nan":"s x y",
 "record_prelu":"s x y p0"}
def ps(name):
 return ",".join(name+"_"+x+(":mutbuf"if x=="s"else":u64")for x in PARAMS[name].split())
def blk(name,body):
 return "block "+name+"("+ps(name)+")\n"+re.sub(r"\$(\w+)",lambda m:name+"_"+m[1],body)+"\n"
def helper_body():
 blocks=[]
 blocks.append(blk("layout",'''  $ready:u64 = call($s,$y,$x) {"function":"native_clamp_empty_layout"}
  $zero:u64 = const() {"value":0}
  $bad:bool = compare.eq($ready,$zero)
  branch $bad failure() prepare($s,$x,$y,$r,$p0,$p1,$p2,$m)'''))
 blocks.append(blk("failure",'''  $zero:u64 = const() {"value":0}
  ret($zero)'''))
 blocks.append(blk("prepare",'''  $i:u64 = const() {"value":0}
  $yp:u64 = call($s,$y) {"function":"dptr"}
  $nan:bool = compare.eq($m,$i)
  branch $nan nan_prepare($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$i) prelu_prepare($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$i)'''))
 blocks.append(blk("nan_prepare",'''  $xp:u64 = const() {"value":0}
  jump count($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$i)'''))
 blocks.append(blk("prelu_prepare",'''  $xp:u64 = call($s,$x) {"function":"dptr"}
  jump count($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$i)'''))
 blocks.append(blk("count",'''  $eight:u64 = const() {"value":8}
  $at:u64 = int.add.wrap($yp,$eight)
  $n:u64 = call($s,$at) {"function":"r43_local_getw_scan3920v1_16"}
  jump loop($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$i)'''))
 blocks.append(blk("loop",'''  $more:bool = compare.lt($i,$n)
  branch $more element($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$i) complete($s,$x,$y,$r,$p0,$m)'''))
 blocks.append(blk("element",'''  $zero:u64 = const() {"value":0}
  $nan:bool = compare.eq($m,$zero)
  branch $nan nan_element($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$i) prelu_element($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$i)'''))
 blocks.append(blk("nan_element",'''  $word:u64 = call($s,$x,$i) {"function":"tget"}
  $value:u64 = call($word,$p0,$p1,$p2) {"function":"native_f32_nan_to_num_word"}
  jump write($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$i,$value)'''))
 blocks.append(blk("prelu_element",'''  $wi:u64 = call($s,$xp,$p0,$i) {"function":"native_prelu_weight_index"}
  $xword:u64 = call($s,$x,$i) {"function":"tget"}
  $wword:u64 = call($s,$p0,$wi) {"function":"tget"}
  $phase:u64 = call($s,$yp,$xp,$p0,$i) {"function":"native_prelu_forward_phase"}
  $value:u64 = call($xword,$wword,$phase) {"function":"native_f32_prelu_word"}
  jump write($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$i,$value)'''))
 blocks.append(blk("write",'''  $address:u64 = call($s,$y,$i) {"function":"taddr"}
  $written:u64 = call($s,$address,$value) {"function":"put4"}
  $one:u64 = const() {"value":1}
  $next:u64 = int.add.wrap($i,$one)
  jump loop($s,$x,$y,$r,$p0,$p1,$p2,$m,$yp,$xp,$n,$next)'''))
 blocks.append(blk("complete",'''  $zero:u64 = const() {"value":0}
  $none:bool = compare.eq($r,$zero)
  branch $none result($y) record_select($s,$x,$y,$p0,$m)'''))
 blocks.append(blk("result",'''  ret($y)'''))
 blocks.append(blk("record_select",'''  $zero:u64 = const() {"value":0}
  $nan:bool = compare.eq($m,$zero)
  branch $nan record_nan($s,$x,$y) record_prelu($s,$x,$y,$p0)'''))
 blocks.append(blk("record_nan",'''  $zero:u64 = const() {"value":0}
  $op:u64 = const() {"value":78}
  $recorded:u64 = call($s,$y,$op,$x,$zero) {"function":"record"}
  ret($recorded)'''))
 blocks.append(blk("record_prelu",'''  $op:u64 = const() {"value":77}
  $recorded:u64 = call($s,$y,$op,$x,$p0) {"function":"record"}
  ret($recorded)'''))
 return "fn "+HELPER+"("+ps("layout")+") -> (u64) effects(read,write,trap) entry(layout)\n"+"".join(blocks)+"end\n"
def transform(I,before):
 assert set(before)==set(NAMES)
 after={};records={}
 for idx,name in enumerate(NAMES):
  text=before[name];p=I.parse_whole(text);cut="layout";pos=p["order"].index(cut)
  prefix=p["order"][:pos];tail=p["order"][pos:]
  assert tail==["layout","prepare","loop","element","complete","result","record_node"]
  assert "failure"in prefix
  if idx==0:
   expected=[("ls","mutbuf"),("lx","u64"),("ly","u64"),("lr","u64"),("lnan","u64"),("lpos","u64"),("lneg","u64")]
   body='  shared_mode:u64 = const() {"value":0}\n  shared_result:u64 = call(ls,lx,ly,lr,lnan,lpos,lneg,shared_mode) {"function":"'+HELPER+'"}\n  ret(shared_result)\n'
  else:
   expected=[("ls","mutbuf"),("lx","u64"),("lw","u64"),("ly","u64"),("lr","u64")]
   body='  shared_zero:u64 = const() {"value":0}\n  shared_mode:u64 = const() {"value":1}\n  shared_result:u64 = call(ls,lx,ly,lr,lw,shared_zero,shared_zero,shared_mode) {"function":"'+HELPER+'"}\n  ret(shared_result)\n'
  assert p["blocks"][cut]["params"]==expected
  retained=p["header"]+"\n"+"".join(p["blocks"][bn]["raw"]for bn in prefix)
  newcut=p["blocks"][cut]["raw"].splitlines()[0]+"\n"+body
  new=retained+newcut+"end\n";ap=I.parse_whole(new)
  assert ap["header"]==p["header"]and ap["order"]==prefix+[cut]
  for bn in prefix:assert ap["blocks"][bn]["raw"]==p["blocks"][bn]["raw"]
  assert retained+"".join(p["blocks"][bn]["raw"]for bn in tail)+"end\n"==text
  after[name]=new
  records[name]=dict(whole_before=text,whole_after=new,all_prefix_blocks=prefix,whole_prefix=retained,removed_tail_blocks=tail,
   complete_tail_before="".join(p["blocks"][bn]["raw"]for bn in tail),complete_cut_after=newcut,whole_reverse_exact=True,fixed_mode=idx,
   allocate_and_all_input_weight_validation_and_refresh_bytes_unchanged=True)
 helper=helper_body();I.parse_whole(helper)
 return after,helper,dict(names=list(NAMES),helper=HELPER,whole_helper=helper,records=records,original_parameter_helper_unmodified=True,
  no_inlining_or_change_to_existing_scalar_math_or_geometry=True)
