"""Connect integer intervals to the actual complete typed caller event arguments."""
import caller_frame_composition as F
E,L,P,C=F.E,F.L,F.P,F.C
def val(x):return E.V(x['type'],F.tup(x['expression']),*x['conservative_range'])
def same(a,b):return F.same_json(a['expression'],L.payload(b)['expression'])
def prove(proof):
 rows=[]
 def check(name,event,index,polynomial):
  E.need(F.same_json(event['arguments'][index]['expression'],F.expr(polynomial)),'complete source/integer event link '+name);rows.append(dict(name=name,actual_argument=event['arguments'][index],integer_polynomial=polynomial.record(),same_modulo_2_64=True))
 S0,S1,P0,P1,J,FC=[P.var(n)for n in('old_slots','new_slots','old_pool','new_pool','family_index','old_free_count')]
 mig=proof['so_state_migrate']['segments'];prefix=mig['prefix']['paths'][0];fill=next(e for e in prefix['events']if e['callee']=='so_fill_range');check('migration clears exact new free table start',fill,1,128+512*S1);check('migration clears all new free entries',fill,2,16*(S1+1))
 loop=next(p for p in mig['family_loop']['paths']if p['target']=='b1');event=next(e for e in loop['events']if e['callee']=='so_copy_range');check('migration new family prefix start',event,2,128+64*J*S1);check('migration old family source start',event,3,128+64*J*S0);check('migration copies old family width',event,4,64*S0)
 finish=next(p for p in mig['finish']['paths']if any(e['callee']=='so_extent_release'for e in p['events']));copies=[e for e in finish['events']if e['callee']=='so_copy_range'];E.need(len(copies)==2,'complete free and data copies');check('migration free destination',copies[0],2,128+512*S1);check('migration free source',copies[0],3,128+512*S0);check('migration old free count bytes',copies[0],4,16*FC);check('migration data destination',copies[1],2,144+552*S1);check('migration data source',copies[1],3,144+552*S0);check('migration old pool copy length',copies[1],4,P0);release=next(e for e in finish['events']if e['callee']=='so_extent_release');check('migration release old endpoint',release,1,P0);check('migration release new suffix',release,2,P1-P0)
 for path in proof['so_storage_release']['source']['paths']:
  calls=[e for e in path['events']if e['callee']=='so_extent_release']
  if not calls:continue
  row=val(path['events'][0]['result']);reads=[e for e in path['events']if e['callee']=='so_uget'];q=next(e for e in reads if same(e['arguments'][1],E.add(row,E.constant(16))));z=next(e for e in reads if same(e['arguments'][1],E.add(row,E.constant(32))));E.need(same(calls[0]['arguments'][1],val(q['result']))and same(calls[0]['arguments'][2],val(z['result'])),'actual storage release uses allocated interval')
  for e in path['events']:
   if e['callee']=='so_slot_drop':E.need(same(e['arguments'][1],E.constant(2)),'actual storage release drops only family2')
 rows.append(dict(name='all actual storage release branches use row16/row32 and family2 drop',checked=True))
 for path in proof['dview_trim_preserve']['source']['paths']:
  calls=[e for e in path['events']if e['callee']=='so_extent_release']
  if not calls:continue
  storage=val(next(e for e in path['events']if e['callee']=='so_slot_lookup'and same(e['arguments'][1],E.constant(2)))['result']);reads=[e for e in path['events']if e['callee']=='so_uget'];q=val(next(e for e in reads if same(e['arguments'][1],E.add(storage,E.constant(16))))['result']);z=val(next(e for e in reads if same(e['arguments'][1],E.add(storage,E.constant(32))))['result']);aligned=val(next(e for e in path['events']if e['callee']=='so_align16')['result']);E.need(same(calls[0]['arguments'][1],E.add(q,aligned))and same(calls[0]['arguments'][2],E.subtract(z,aligned)),'actual trim releases exactly its suffix')
 rows.append(dict(name='all actual trim branches release Q+A,Z-A',checked=True))
 drop=next(p for p in proof['helpers']['so_slot_drop']['paths']if p['writes']);row=val(drop['events'][0]['result']);clear=drop['events'][-1];E.need(clear['callee']=='so_fill_range'and same(clear['arguments'][1],E.add(row,E.constant(8)))and same(clear['arguments'][2],E.constant(56))and same(clear['arguments'][3],E.constant(0)),'drop exact generation-preserving interval');rows.append(dict(name='complete slot drop only clears row bytes8..63',checked=True))
 return dict(status='PASS_ACTUAL_CALLER_SOURCE_INTERVAL_LINKS',links=rows)
