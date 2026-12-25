TARGET="classweight3471_cascade"
HELPER="capacity_f32_nll_dimensions_r46_v1"
READER="r43_local_getw_scan3920v1_19"
SITES=(("loop",10,25,18,0),("loss",35,50,50,1),("cascade0",57,72,65,0),("cascade1",80,95,88,0),("cascade2",103,118,111,0),("cascade3",126,141,134,0),("cascade4",149,164,157,0),("cascade5",172,187,180,0),("cascade6",195,210,203,0))
def transform(I,before):
 p=I.parse_whole(before);assert p["name"]==TARGET and len(p["blocks"])==22
 after=before;edits=[]
 for bn,first,last,result,mode in SITES:
  ops=p["blocks"][bn]["ops"]
  aa=[i for i,o in enumerate(ops)if o["dst"]=="v"+str(first)]
  zz=[i for i,o in enumerate(ops)if o["dst"]=="v"+str(last)]
  assert len(aa)==len(zz)==1 and zz[0]-aa[0]+1==16
  ss=ops[aa[0]:zz[0]+1];old="\n".join(o["line"]for o in ss)+"\n"
  assert [o["op"]for o in ss]==["call","call","const","compare.eq","const","const","int.add.wrap","call","select","const","int.add.wrap","call","const","int.add.wrap","call","select"]
  assert ss[0]["attrs"]=={"function":"dptr"}and ss[0]["args"]==[bn+"_s",bn+"_input"]
  assert [o["attrs"]for o in ss if o["op"]=="call"]==[{"function":"dptr"}]+[{"function":READER}]*4
  mode_name="weight_dimension_"+bn+"_mode"
  assert all(o["dst"]!=mode_name for b in p["blocks"].values()for o in b["ops"])
  new='  '+mode_name+':u64 = const() {"value":'+str(mode)+'}\n'
  new+='  v'+str(result)+':u64 = call('+bn+'_s,'+bn+'_input,'+mode_name+') {"function":"'+HELPER+'"}\n'
  assert before.count(old)==after.count(old)==1
  e=dict(block=bn,mode=mode,first=ss[0]["dst"],last=ss[-1]["dst"],live_result="v"+str(result),before=old,after=new,old_offset=before.index(old),new_offset=after.index(old),count=1)
  after=after.replace(old,new,1);edits.append(e)
 ap=I.parse_whole(after);assert p["header"]==ap["header"]and p["order"]==ap["order"]
 back=after
 for e in reversed(edits):
  a=e["new_offset"];assert back[a:a+len(e["after"])]==e["after"]
  back=back[:a]+e["before"]+back[a+len(e["after"]):]
 assert back==before
 return after,dict(whole_before=before,whole_after=after,edits=edits,existing_helper_name=HELPER,no_helper_modified_or_added=True,complete_function_forward_reverse_exact=True)
