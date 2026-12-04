#!/usr/bin/env python3
"""Execute strict native round comparisons, physical ownership and real OOM."""
import argparse
import copy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
PINS = {
    "unified_cpu/qualify.py": "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b",
    "opt_in_integral_prod/qualify.py": "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5",
    "opt_in_count_nonzero/lifecycle.py": "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8",
    "opt_in_count_nonzero/qualify.py": "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2",
    "opt_in_round_rne/project.py": "e7b90d99f230b80cfd7ad9a745374381889671e50990e9e4f62ccf6c00a71bf5",
    "opt_in_round_rne/observe.py": "0dc07f8a121e082ce6bdd9fcc8d0d864e676ae0545bcbedc9952cdd304f3e7c2",
}
OP = 27
# Directly observed on the exact 848 parent: the original F32 dispatcher
# returns unknown-operation status 4; the four typed dispatchers return 7.
PARENT_REFUSALS = {0: 4, 2: 7, 4: 7, 5: 7, 6: 7}


def sha(raw): return hashlib.sha256(raw).hexdigest()
def save(path, value): path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name, pin):
    assert sha(path.read_bytes()) == pin, (path, "source pin")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def delta(before, after, dtype, number):
    expected = copy.deepcopy(before)
    pages = after["descriptor_pages"]
    assert pages[:len(before["descriptor_pages"])] == before["descriptor_pages"]
    added_pages = len(pages) - len(before["descriptor_pages"])
    assert added_pages >= 0
    expected["descriptor_pages"] = pages
    expected["valid_descriptors"] += number
    for index in (0, 1, 2): expected["live_objects"][index] += number
    for index in (1, 5): expected["live_objects"][index] += added_pages
    if number:
        key = str(dtype)
        expected["valid_descriptors_by_dtype"][key] = expected["valid_descriptors_by_dtype"].get(key, 0) + number
        if expected["valid_descriptors_by_dtype"][key] == 0: del expected["valid_descriptors_by_dtype"][key]
    assert after == expected, (before, after, expected)


def tensor(torch, dtype, shape, raw):
    ty = {0: torch.float32, 2: torch.int64, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
    return torch.frombuffer(bytearray(raw), dtype=ty).reshape(shape) if raw else torch.empty(shape, dtype=ty)


def output(prod, w, decoder, session, token, expected, dtype, parents):
    meta = prod.meta(w, session, token)
    raw = bytes(expected.untyped_storage())
    public = session.run([(98, token, 0, expected.numel())])[0]
    physical, node = prod.physical(session, decoder, token, meta)
    assert public["value"] == expected.numel() and public["payload"] == physical == raw
    assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
    assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride())
    assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(raw)
    assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
    assert node[72] == dtype and node[51] == node[5] == 0
    assert all(meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"] for old in parents)
    return meta, raw


def finish(session, life, decoder):
    assert session.run([(53,)])[0]["value"] == 1
    counts = life.counts(session.owner(), decoder)
    assert counts["valid_descriptors"] == 0
    assert all(counts["live_objects"][i] == 0 for i in (0, 2, 3, 6))
    session.finish()
    return counts


def positives(a, prod, observer, count, life, w, decoder, torch, oracle):
    session = w.Session(a.build / "heptatorch", directory=a.output / "positive")
    count.initialize(prod, w, session, decoder, life)
    rows = []
    for spec in oracle["rows"]:
        dtype = spec["dtype"]
        fmt = observer.FORMATS[dtype][0]
        raw = (a.output / "oracle" / f"dtype{dtype}.input.bin").read_bytes()
        fixtures = [("complete_word_corpus", (spec["words"],), raw)]
        values = observer.words(dtype)
        width = struct.calcsize(fmt)
        # Place IEEE and integer boundaries in both vector bodies and short tails.
        pattern = values[:8] + values[len(values)//2-4:len(values)//2+4] + values[-8:]
        if dtype != 2:
            _, fraction, exponent, bias = observer.FORMATS[dtype]
            sign = 1 << (fraction + exponent)
            half = (bias - 1) << fraction
            one = bias << fraction
            infinity = ((1 << exponent) - 1) << fraction
            pattern += [half-1, half, half+1, one+(1 << (fraction-1)),
                        sign|half, sign|(half+1), infinity|1, sign|infinity|1]
        for shape in [(), (0,), (2, 0, 3), (2, 3, 0, 4), (1, 2, 1, 3), (2, 3), (2, 3, 4),
                      *[(n,) for n in (1, 2, 3, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 257)]]:
            n = math.prod(shape)
            data = struct.pack("<" + fmt*n, *(pattern[i % len(pattern)] for i in range(n)))
            fixtures.append(("shape_and_tail", shape, data))
        for label, shape, raw in fixtures:
            reference_input = tensor(torch, dtype, shape, raw)
            expected = torch.round(reference_input)
            expected_raw = bytes(expected.untyped_storage())
            assert bytes(reference_input.untyped_storage()) == raw
            baseline = life.counts(session.owner(), decoder)
            source = prod.create(w, session, dtype, shape, raw)
            source_meta = prod.meta(w, session, source)
            source_physical = prod.physical(session, decoder, source, source_meta)
            assert source_physical[0] == raw
            before = life.counts(session.owner(), decoder)
            result = session.run([(3, OP, source)])[0]["value"]
            after = life.counts(session.owner(), decoder)
            delta(before, after, dtype, 1)
            result_meta, wanted = output(prod, w, decoder, session, result, expected, dtype, [source_meta])
            assert wanted == expected_raw
            assert prod.meta(w, session, source) == source_meta
            assert prod.physical(session, decoder, source, source_meta) == source_physical
            session.run([(41, source)])
            assert session.run([(98, result, 0, expected.numel())])[0]["payload"] == wanted
            assert prod.physical(session, decoder, result, result_meta)[0] == wanted
            session.run([(41, result)])
            delta(baseline, life.counts(session.owner(), decoder), dtype, 0)
            row = {"dtype": dtype, "label": label, "shape": shape, "elements": expected.numel(),
                   "input_sha256": sha(raw), "expected_sha256": sha(expected_raw),
                   "physical_storage_compared": True, "input_unchanged": True,
                   "fresh_storage_and_version": True, "output_survives_input_release": True,
                   "counts_before": before, "counts_after": after}
            rows.append(row)
    return rows, finish(session, life, decoder)


def view_packet(w, source, shape, stride, offset):
    n = len(shape)
    cfg = struct.pack("<10Q", n, *shape, *([0]*(4-n)), *stride, *([0]*(4-n)), offset)
    return (111, source, w.Payload(cfg), 80)


def controls(a, prod, observer, count, life, w, decoder, torch):
    session = w.Session(a.build / "heptatorch", directory=a.output / "controls")
    parent = w.Session(a.parent_build / "heptatorch", directory=a.output / "parent-controls")
    count.initialize(prod, w, session, decoder, life)
    count.initialize(prod, w, parent, decoder, life)
    rows = []
    for bad in (0, 1):
        session.error([(3, OP, bad)], 1)
        rows.append({"label": "invalid_token", "status": 1})
    boolean = prod.create(w, session, 1, (2,), b"\0\1")
    try:
        torch.round(torch.tensor([False, True]))
        raise AssertionError("expected original Torch Bool refusal")
    except RuntimeError as error:
        rows.append({"label": "Bool_refusal", "torch_exception": str(error), "status": 7})
    session.error([(3, OP, boolean)], 7)
    session.run([(41, boolean)])
    grad = prod.create(w, session, 0, (2,), struct.pack("<2f", 0.5, -1.5), requires=1)
    session.error([(3, OP, grad)], 5)
    session.run([(41, grad)])
    rows.append({"label": "F32_gradient_outside_scope", "status": 5})
    for dtype in observer.FORMATS:
        fmt = observer.FORMATS[dtype][0]
        raw = struct.pack("<"+fmt*12, *observer.words(dtype)[:12])
        source = prod.create(w, session, dtype, (12,), raw)
        old = prod.create(w, parent, dtype, (12,), raw)
        parent.error([(3, OP, old)], PARENT_REFUSALS[dtype])
        parent.run([(41, old)])
        rows.append({"label": "parent_original_refusal", "dtype": dtype, "status": PARENT_REFUSALS[dtype]})
        if dtype in (0, 4):
            for shape, stride, offset, admitted in [
                ((2, 3), (3, 1), 2, True), ((), (), 5, True),
                ((0, 3), (3, 1), 12, True),
                ((3, 2), (1, 3), 0, False), ((1, 6), (99, 1), 0, False),
                ((2, 3), (0, 1), 0, False), ((0, 3), (20, 2), 3, False)]:
                token = session.run([view_packet(w, source, shape, stride, offset)])[0]["value"]
                sm = prod.meta(w, session, source); vm = prod.meta(w, session, token)
                assert (vm["storage_id"],vm["version_id"]) == (sm["storage_id"],sm["version_id"])
                reference = torch.as_strided(tensor(torch, dtype, (12,), raw), shape, stride, offset)
                if admitted:
                    result = session.run([(3, OP, token)])[0]["value"]
                    output(prod,w,decoder,session,result,torch.round(reference),dtype,[sm,vm])
                    session.run([(41,result)])
                else: session.error([(3,OP,token)],7)
                assert prod.meta(w,session,source)==sm and prod.meta(w,session,token)==vm
                assert prod.physical(session,decoder,source,sm)[0]==raw
                session.run([(41,token)])
                rows.append({"label":"canonical_offset_view" if admitted else "noncanonical_layout_refusal",
                             "dtype":dtype,"shape":shape,"strides":stride,"offset":offset,"admitted":admitted})
        before = life.counts(session.owner(),decoder)
        chain = session.run([(3,OP,source),(3,OP,w.reference(1))])
        delta(before,life.counts(session.owner(),decoder),dtype,2)
        sm=prod.meta(w,session,source)
        first=torch.round(tensor(torch,dtype,(12,),raw)); second=torch.round(first)
        one,_=output(prod,w,decoder,session,chain[0]["value"],first,dtype,[sm])
        output(prod,w,decoder,session,chain[1]["value"],second,dtype,[sm,one])
        session.error([(3,OP,source),(3,OP,0)],1)
        session.run([(41,chain[0]["value"]),(41,chain[1]["value"]),(41,source)])
        session.error([(3,OP,source)],1)
        rows.append({"label":"chain_prefix_rollback_and_stale","dtype":dtype,"outputs":2})
    return rows, finish(session,life,decoder), finish(parent,life,decoder)


def exhaustion(a,prod,observer,count,life,w,decoder,torch):
    rows=[]
    for dtype in observer.FORMATS:
        directory=a.output/f"resource-dtype{dtype}"
        session=w.Session(a.build/'heptatorch',directory=directory)
        baseline=count.initialize(prod,w,session,decoder,life)
        fmt=observer.FORMATS[dtype][0]; n=16384
        pattern=observer.words(dtype)[-8:]
        raw=struct.pack('<'+fmt*n,*(pattern[i%8] for i in range(n)))
        expected=torch.round(tensor(torch,dtype,(n,),raw))
        source=prod.create(w,session,dtype,(n,),raw)
        old_meta=prod.meta(w,session,source); old_physical=prod.physical(session,decoder,source,old_meta)
        request=w.packet([(3,OP,source)])
        initial=session.owner()
        statm=Path(f'/proc/{session.pid}/statm').read_bytes(); limits=Path(f'/proc/{session.pid}/limits').read_bytes()
        previous=resource.prlimit(session.pid,resource.RLIMIT_AS)
        virtual=int(statm.split()[0])*os.sysconf('SC_PAGE_SIZE')
        page=lambda size:(size+4095)&~4095
        limit=virtual+page(initial['length']+16)+page(5056+16)+65536
        assert previous[1]==resource.RLIM_INFINITY or limit<=previous[1]
        (directory/'before.statm').write_bytes(statm);(directory/'before.limits').write_bytes(limits)
        resource.prlimit(session.pid,resource.RLIMIT_AS,(limit,previous[1]))
        assert resource.prlimit(session.pid,resource.RLIMIT_AS)==(limit,previous[1])
        live=[];attempts=[];refused=None
        try:
            for attempt in range(32):
                before=session.owner();bc=life.counts(before,decoder)
                status,records=w.parse(session.exchange(request));after=session.owner();ac=life.counts(after,decoder)
                attempts.append({'attempt':attempt+1,'status':status,'before':life.save_owner(directory/'owners',before),
                                 'after':life.save_owner(directory/'owners',after),'counts_before':bc,'counts_after':ac})
                if status:
                    assert status==3 and records==[] and before==after and bc==ac
                    refused=attempt+1;break
                assert len(records)==1;delta(bc,ac,dtype,1);live.append(records[0]['value'])
            assert refused is not None
        finally:
            if session.poll() is None:
                resource.prlimit(session.pid,resource.RLIMIT_AS,previous)
                assert resource.prlimit(session.pid,resource.RLIMIT_AS)==previous
        status,records=w.parse(session.exchange(request));assert status==0 and len(records)==1
        live.append(records[0]['value'])
        assert prod.meta(w,session,source)==old_meta and prod.physical(session,decoder,source,old_meta)==old_physical
        parents=[old_meta]
        for token in live:
            meta,wanted=output(prod,w,decoder,session,token,expected,dtype,parents);parents.append(meta)
        session.run([(41,source)])
        for token in live:
            assert session.run([(98,token,0,n)])[0]['payload']==wanted
            session.run([(41,token)])
        delta(baseline,life.counts(session.owner(),decoder),dtype,0)
        terminal=finish(session,life,decoder)
        rows.append({'dtype':dtype,'oom_attempt':refused,'attempts':attempts,'applied_limit':limit,'prior_limit':previous,
                     'request_sha256':sha(request),'restored_limit':previous,'full_owner_rollback':True,
                     'identical_request_succeeds_after_limit_restore':True,'live_outputs_checked':len(live),
                     'terminal_counts':terminal})
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','build','parent-build','parent-source','install-report','output'):
        parser.add_argument('--'+name,type=lambda value:Path(value).absolute(),required=True)
    a=parser.parse_args();assert not sys.flags.optimize
    a.output.mkdir(parents=True,exist_ok=False)
    try:
        prefix=a.repository/'tools/current_runtime'
        modules={name:load(prefix/name,'round_'+str(i),pin) for i,(name,pin) in enumerate(PINS.items())}
        common,prod,life,count,project,observer=[modules[name] for name in PINS]
        build,bound=common.admit_build(a.repository,a.build)
        parent_build,parent_bound=common.admit_build(a.repository,a.parent_build)
        assert parent_build['source_sha256']==project.PARENT
        assert (a.parent_build/'runtime.hepta').read_bytes()==a.parent_source.read_bytes()
        assert project.project(a.parent_source.read_bytes())==(a.build/'runtime.hepta').read_bytes()
        watched={str(prefix/name):pin for name,pin in PINS.items()}
        for path in (Path(__file__),HERE/'round.hepta',a.parent_source,a.install_report):watched[str(path)]=sha(path.read_bytes())
        oracle=observer.observe(a.repository,a.output/'oracle',a.install_report)
        import torch
        w=prod.load(a.repository/'tests/integer_tensor_review/wire/protocol.py','round_wire',prod.WIRE)
        prod.bind(a.repository/'tests/half_logical/native.py',prod.OWNER)
        sys.path.insert(0,str(a.repository/'tests'))
        from half_logical.native import Memory
        rows,terminal=positives(a,prod,observer,count,life,w,Memory,torch,oracle)
        save(a.output/'positive-cases.json',{'cases':len(rows),'rows':rows,'terminal_counts':terminal})
        guards,control_terminal,parent_terminal=controls(a,prod,observer,count,life,w,Memory,torch)
        save(a.output/'control-cases.json',{'controls':guards,'terminal_counts':control_terminal,
                                           'parent_terminal_counts':parent_terminal})
        resources=exhaustion(a,prod,observer,count,life,w,Memory,torch)
        assert common.admit_build(a.repository,a.build)[0]==build
        assert common.admit_build(a.repository,a.parent_build)[0]==parent_build
        assert all(path.read_bytes()==raw for path,raw in {**bound,**parent_bound}.items())
        assert all(sha(Path(path).read_bytes())==digest for path,digest in watched.items())
        assert project.project(a.parent_source.read_bytes())==(a.build/'runtime.hepta').read_bytes()
        transports=[]
        for directory in sorted(a.output.iterdir()):
            path=directory/'transport.json'
            if not path.is_file():continue
            r=json.loads(path.read_bytes());expected=parent_build['native_sha256'] if directory.name=='parent-controls' else build['native_sha256']
            assert r['exit_code']==0 and r['responses_before_stdin_eof'] and r['executable_sha256']==expected
            transports.append({'name':directory.name,'frames':r['frames'],'executable_sha256':expected,
                               'receipt_sha256':sha(path.read_bytes()),
                               'requests_sha256':sha((directory/'requests.frames.bin').read_bytes()),
                               'responses_sha256':sha((directory/'responses.frames.bin').read_bytes())})
        report={'schema':'heptatorch.round-rne-qualification.v1','status':'SCOPED_PASS','canonical_credit':False,
                'native_sha256':build['native_sha256'],'source_sha256':build['source_sha256'],
                'parent_source_sha256':project.PARENT,'parent_native_sha256':parent_build['native_sha256'],
                'oracle_checks':oracle['oracle_checks'],'native_executed':True,'pytorch_executed':True,
                'cases':len(rows),'elements':sum(row['elements'] for row in rows),'rows':rows,'controls':guards,
                'exhaustive_F16_and_BF16_all_65536_encodings':True,'actual_resource_controls':resources,
                'canonical_row_major_strides_only':True,'any_valid_offset_with_canonical_strides':True,
                'autograd_or_decimal_places_supported':False,'full_round_schema_complete':False,
                'positive_terminal_counts':terminal,'control_terminal_counts':control_terminal,
                'parent_terminal_counts':parent_terminal,'input_pins':watched,'transports':transports,
                'frames':sum(row['frames'] for row in transports)}
        save(a.output/'qualification.json',report)
        print(json.dumps({k:report[k] for k in ('status','cases','elements','frames','native_sha256','canonical_credit')},sort_keys=True))
    except BaseException as error:
        save(a.output/'failure.json',{'status':'FAIL','error':str(error),'traceback':traceback.format_exc()})
        raise


if __name__=='__main__':main()
