"""Typed semantic mutations and effect-model regressions for complete caller equations."""
import argparse,copy,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'basis'))
import prove_callers as P
import release_callers as C
def run(root,out):
 paths=sorted(list((root/'inputs').rglob('*.hepta'))+[root/'source-capture.json']+list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py')));before=P.snap(paths);P.put(out/'inputs-before.json',P.enc(before))
 for p in list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py')):P.put(out/'executed-source'/p.relative_to(HERE),P.read(p))
 b={p.stem:P.read(p)for p in(root/'inputs/current').glob('*.hepta')};E,L=C.E,C.L;tests=[
 ('storage-raw-size','so_storage_release','  v34:u64 = const() {"value":32}\n','  v34:u64 = const() {"value":24}\n',C.storage_release),
 ('storage-swallowed-status','so_storage_release','  ret(v44)\n','  swallowed:u64 = const() {"value":0}\n  ret(swallowed)\n',C.storage_release),
 ('storage-lastref-guard','so_storage_release','  v16:bool = compare.gt(v14,v15)\n','  v16:bool = compare.ge(v14,v15)\n',C.storage_release),
 ('storage-owners-increment','so_storage_release','  v82:u64 = int.sub.wrap(v66,v81)\n','  v82:u64 = int.add.wrap(v66,v81)\n',C.storage_release),
 ('trim-reversed-tail','dview_trim_preserve','  v292:u64 = int.sub.wrap(v276,v277)\n','  v292:u64 = int.sub.wrap(v277,v276)\n',C.trim),
 ('trim-missing-error-effect','dview_trim_preserve','  v317:u64 = call(v296,v316) {"function":"terror"}\n','  v317:u64 = const() {"value":0}\n',C.trim),
 ('trim-two-refs','dview_trim_preserve','  v109:u64 = const() {"value":1}\n','  v109:u64 = const() {"value":2}\n',C.trim),
 ('migration-seven-families','so_state_migrate','  v32:u64 = const() {"value":8}\n','  v32:u64 = const() {"value":7}\n',C.migration),
 ('migration-copy-new-capacity','so_state_migrate','  v56:u64 = int.mul.wrap(v38,v50)\n','  v56:u64 = int.mul.wrap(v36,v50)\n',C.migration),
 ('migration-wrong-suffix','so_state_migrate','  v90:u64 = call(v76,v80,v89) {"function":"so_extent_release"}\n','  v90:u64 = call(v76,v78,v89) {"function":"so_extent_release"}\n',C.migration),
 ('migration-epoch-double','so_state_migrate','  v23:u64 = int.add.wrap(v22,v13)\n','  v23:u64 = int.add.wrap(v22,v22)\n',C.migration),
 ('drop-clears-64','so_slot_drop','  v17:u64 = const() {"value":56}\n','  v17:u64 = const() {"value":64}\n',C.helpers),
 ('drop-clears-generation','so_slot_drop','  v15:u64 = const() {"value":8}\n','  v15:u64 = const() {"value":0}\n',C.helpers),
 ('live-accepts-dead','so_storage_live','  v43:bool = compare.ne(v41,v42)\n','  v43:bool = compare.eq(v41,v42)\n',C.helpers),
 ('live-zero-owners','so_storage_live','  v30:bool = compare.eq(v28,v29)\n','  v30:bool = compare.ne(v28,v29)\n',C.helpers),
 ('unknown-fill-effect','so_slot_drop','{"function":"so_fill_range"}','{"function":"unknown_fill_effect"}',C.helpers)]
 rows=[]
 for name,fn,old,new,prove in tests:
  old=old.encode();new=new.encode();E.need(b[fn].count(old)==1,'unique semantic source mutation');changed=b[fn].replace(old,new);P.put(out/'mutations'/name/(fn+'.hepta'),changed);variant=dict(b);variant[fn]=changed
  typed=True
  try:L.validate(changed,L.callsignatures(C.scalars(variant)))
  except ValueError:
   typed=False;E.need(name=='unknown-fill-effect','all semantic controls remain well-typed')
  try:prove(variant)
  except ValueError as e:rows.append(dict(name=name,function=fn,source=P.pin(changed),whole_typed_source=typed,rejected=True,reason=str(e),source_hash_gate_used=False))
  else:raise ValueError('accepted incorrect complete source '+name)
 src=E.variable('source','readbuf');dst=E.variable('destination','mutbuf');at=E.constant(144);value=E.variable('old-word');payload=('word',E.constant(7).term)
 memory=C.Memory([(src,at,value)]);memory.write(dst,at,E.constant(8),payload,'control-write');retained=memory.read(src,at);E.need(not L.same(retained,value),'distinct names do not prove nonalias')
 separated=C.Memory([(src,at,value)],[(src,dst)]);separated.write(dst,at,E.constant(8),payload,'control-write');E.need(L.same(separated.read(src,at),value),'explicit fresh owner premise establishes separation')
 w=E.variable('owner','mutbuf');initial=C.Memory([(w,at,value)]);C.SUMMARY('so_extent_release',(w,E.constant(0),E.constant(16)),initial);newword=initial.read(w,at);E.need(not L.same(newword,value),'unknown release write prevents moving old reads')
 try:C.SUMMARY('unknown_effectful_callee',(w,),C.Memory())
 except ValueError:unknown=True
 else:raise ValueError('unknown effect admitted')
 E.need(L.same(E.add(E.constant(E.MAX),E.constant(1)),E.constant(0)),'epoch wrap semantics')
 proof=dict(status='PASS_FULL_TYPED_CALLER_CONTROLS',source_controls=rows,effect_controls=dict(symbolic_names_not_nonalias=L.payload(retained),explicit_fresh_premise=separated.alias_checks,release_havoc_retained=L.payload(newword),unknown_callee_rejected=unknown,modular_epoch_preserved=True),global_ownership_proved=False)
 P.put(out/'proof.json',P.enc(proof));after=P.snap(paths);P.put(out/'inputs-after.json',P.enc(after));E.need(before==after,'all control inputs unchanged');report=dict(status=proof['status'],semantic_sources=len(rows),typed_semantic_sources=sum(r['whole_typed_source']for r in rows),effect_controls=5,proof=P.pin(P.enc(proof)),inputs_unchanged=True);P.put(out/'report.json',P.enc(report));return report
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(P.audit)
 try:print(json.dumps(run(args.inputs.resolve(),out),sort_keys=True))
 except BaseException as e:P.put(out/'failure.json',P.enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
