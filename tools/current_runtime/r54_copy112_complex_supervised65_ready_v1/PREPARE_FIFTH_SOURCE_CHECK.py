"""Retain the production four-source check and explicitly add the fifth."""
import json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent
P=W.parents[1]/'precision-copy112-supervised65-v1'
F=runpy.run_path(str(W/'PREPARE_COMPLEX_COPY_ORIGINAL65.py'))
before=(P/'CHECK_READY_SOURCE_BINDING.py').read_bytes()
changes=[
 ('scope','Run all four original production source gates','Run all five original production source gates'),
 ('fixture','LOCAL_FOUR_SOURCE_FIXTURE.py','LOCAL_FIVE_SOURCE_FIXTURE.py'),
 ('full source binding name',"SB=runpy.run_path(str(W/'ready/COPY112_SOURCE_BINDING.py'))", "SB=runpy.run_path(str(W/'ready/COMPLEX_COPY_SOURCE_BINDING.py'))"),
 ('complete current function and source counts',"assert relation['all104_unchanged']and relation['all28_client_bytes_identical']and relation['changed_functions']==7 and relation['changed_source_files']==6 and relation['both_logical_not_bodies_retained']", "assert relation['all107_unchanged']and relation['all28_client_bytes_identical']and relation['changed_functions']==3 and relation['changed_source_files']==3 and relation['all_seven_copy_bodies_retained']"),
 ('all110 identity relation',"sum(r['byte_equal']for r in relation['complete110_relations'])==104","sum(r['byte_equal']for r in relation['complete110_relations'])==107"),
 ('genuine actual job','1a2c86e1985-49c7-26af9','1a2c8960259-49c7-2721d'),
 ('prior source rejects',"SB['LOGICAL_NOT_FROZEN'][key]","SB['COPY112_FROZEN'][key]"),
 ('prior source reject label','no logical_not endpoint transfer: ','no copy112 endpoint transfer: '),
 ('current actual validation',"SB['verify_actual_copy112_preparation']","SB['verify_actual_complex_copy_preparation']"),
 ('current raw original receipts',"SB['copy112_tool_json']","SB['complex_copy_tool_json']"),
 ('current materializer code',"code=(W/'ready/MATERIALIZE_COPY112_SOURCE110.py').read_bytes();packet=(W/'ready/COPY112_MATERIALIZER_PACKET.json').read_bytes()", "code=(W/'ready/MATERIALIZE_COMPLEX_COPY_SOURCE110.py').read_bytes();packet=(W/'ready/COMPLEX_COPY_MATERIALIZER_PACKET.json').read_bytes()"),
 ('current execution validator',"SB['verify_copy112_execution']","SB['verify_complex_copy_execution']"),
 ('precise actual report',next(l for l in before.splitlines(keepends=True)if l.startswith(b' report=dict(')),b" report=dict(schema='r54.complex-copy.five-complete-source-bindings.local.v1',status='PASS_ALL_FIVE_COMPLETE110_PRODUCTION_SOURCE_BINDINGS',current_job=q['actual_source_job'],source_binding=pin((W/'ready/COMPLEX_COPY_SOURCE_BINDING.py').read_bytes()),actual_reports=[SB['FROZEN']['source_preparation_report'],SB['UNIFIED_FROZEN']['source_preparation_report'],SB['LOGICAL_NOT_FROZEN']['source_preparation_report'],SB['COPY112_FROZEN']['source_preparation_report'],q['source_preparation_report']],actual_source_input_populations=[114,115,115,115,115],actual_source_read_populations=[342,345,345,345,345],complete_source_relation=relation,current_summary=relation['current_summary'],complete_watched_inputs=result['watched_inputs'],complete_ordered_readback=result['ordered_readback'],watched_inputs=len(result['watched_inputs']),ordered_reads=len(result['ordered_readback']),negative_count=len(failures),negative_results=failures,original14_limits=q['limits'],local_scope='All original production source predicates executed on complete pinned local bytes and exact inventory sets; genuine stored H identities checked, no new H observation and no forged positive.',H_operations=0,new_original65_executed=False,new_native=None,original112_native_qualification=None,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)\n")]
after,inverse=F['whole_edits'](before,changes)
(W/'CHECK_READY_SOURCE_BINDING.py').write_bytes(after)
(W/'SOURCE_CHECK_WHOLE_INVERSE.json').write_bytes(F['enc'](inverse))
print(json.dumps(dict(checker=F['pin'](after),whole_inverse_steps=len(inverse['steps'])),sort_keys=True))
