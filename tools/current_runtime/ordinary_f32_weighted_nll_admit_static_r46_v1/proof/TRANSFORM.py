TARGET="classweight3471_admit"
HELPER="capacity_f32_nll_dimensions_r46_v1"
OLD="  v8:u64 = call(shape_s,shape_input) {\"function\":\"dptr\"}\n  v9:u64 = call(shape_s,v8) {\"function\":\"r43_local_getw_scan3920v1_19\"}\n  v10:u64 = const() {\"value\":1}\n  v11:bool = compare.eq(v9,v10)\n  v13:u64 = const() {\"value\":96}\n  v14:u64 = int.add.wrap(v8,v13)\n  v15:u64 = call(shape_s,v14) {\"function\":\"r43_local_getw_scan3920v1_19\"}\n  v19:u64 = call(shape_s,v14) {\"function\":\"r43_local_getw_scan3920v1_19\"}\n  v20:u64 = const() {\"value\":104}\n  v21:u64 = int.add.wrap(v8,v20)\n  v22:u64 = call(shape_s,v21) {\"function\":\"r43_local_getw_scan3920v1_19\"}\n  v23:u64 = select(v11,v19,v22)\n"
NEW="  v10:u64 = const() {\"value\":1}\n  v13:u64 = const() {\"value\":96}\n  v23:u64 = call(shape_s,shape_input,v10) {\"function\":\"capacity_f32_nll_dimensions_r46_v1\"}\n"
def transform(I,before):
 p=I.parse_whole(before)
 assert p["name"]==TARGET and len(p["blocks"])==8
 shape=p["blocks"]["shape"]
 assert len([o for o in shape["ops"] if o["dst"]=="v8"])==1
 assert before.count(OLD)==1 and before.count(NEW)==0
 pos=before.index(OLD);after=before.replace(OLD,NEW,1)
 assert after.count(NEW)==1 and after.replace(NEW,OLD,1)==before
 ap=I.parse_whole(after)
 assert ap["header"]==p["header"]and ap["order"]==p["order"]
 assert len(OLD.splitlines())==12 and len(NEW.splitlines())==3
 return after,dict(before=OLD,after=NEW,count=1,position=pos,after_position=after.index(NEW),whole_before=before,whole_after=after,mode=1,block="shape",existing_mode_constant="v10",retained_weight_offset_constant="v13")
