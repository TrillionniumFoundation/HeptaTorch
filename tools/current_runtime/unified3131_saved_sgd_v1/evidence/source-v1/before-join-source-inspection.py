#!/usr/bin/env python3
"""Capture exact original source deltas; no source emission, native or Torch."""
from pathlib import Path
import hashlib, heapq, json, re, resource, time

ROOT=Path("/tmp/HeptaTorch-current-saved3125-transport-v1/sources")
OUT=Path("/tmp/HeptaTorch-unified3124-3125-review-v1/v2")
EXPECTED={
"3112.hepta":"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17",
"3118.hepta":"2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d",
"3125.hepta":"16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"}
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,value): (OUT/name).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    resource.setrlimit(resource.RLIMIT_AS,(384<<20,384<<20))
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    OUT.mkdir()
    inputs={};maps={};graphs={};tables={}
    for name,wanted in EXPECTED.items():
        p=ROOT/name;raw=p.read_bytes();assert pin(raw)["sha256"]==wanted
        inputs[str(p)]=pin(raw)
        starts=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw))
        assert len(starts)==int(name[:4])
        bodies={};graph={};table={}
        for i,m in enumerate(starts):
            n=m.group(1).decode();assert n not in bodies
            body=raw[m.start():starts[i+1].start() if i+1<len(starts) else len(raw)]
            bodies[n]=body;calls=[]
            for line in body.splitlines():
                if b" = call(" in line:
                    attributes=json.loads(line[line.index(b"{"):])
                    assert isinstance(attributes["function"],str)
                    calls.append(attributes["function"])
            graph[n]=set(calls)
            table[n]=dict(**pin(body),static_calls=sorted(set(calls)),call_instructions=len(calls))
        assert raw[:starts[0].start()]+b"".join(bodies.values())==raw
        external=sorted(set().union(*graph.values())-set(bodies))
        internal={n:deps&set(bodies) for n,deps in graph.items()}
        remaining={n:len(deps) for n,deps in internal.items()}
        reverse={n:set() for n in bodies}
        for caller,deps in internal.items():
            for dep in deps:reverse[dep].add(caller)
        ready=[n for n,count in remaining.items() if count==0];heapq.heapify(ready);top=[]
        while ready:
            n=heapq.heappop(ready);top.append(n)
            for caller in sorted(reverse[n]):
                remaining[caller]-=1
                if remaining[caller]==0:heapq.heappush(ready,caller)
        graphs[name]=dict(functions=len(bodies),static_call_instructions=sum(v["call_instructions"] for v in table.values()),
                          distinct_call_edges=sum(len(v) for v in graph.values()),
                          calls_outside_this_aggregate=external,
                          internal_call_graph_acyclic=len(top)==len(bodies),
                          complete_external_ABI_admission_not_performed=True)
        maps[name]=bodies;tables[name]=table
        save(name+".function-table.json",table)
    old,new=maps["3118.hepta"],maps["3125.hepta"]
    changed=sorted(n for n in old.keys()&new.keys() if old[n]!=new[n])
    added=sorted(new.keys()-old.keys());removed=sorted(old.keys()-new.keys())
    delta=dict(parent=inputs[str(ROOT/"3118.hepta")],candidate=inputs[str(ROOT/"3125.hepta")],
               changed={n:dict(before=old[n].decode(),after=new[n].decode(),before_pin=pin(old[n]),after_pin=pin(new[n])) for n in changed},
               added={n:dict(body=new[n].decode(),pin=pin(new[n])) for n in added},removed=removed)
    save("complete-3118-to-3125-delta.json",delta)
    after={path:pin(Path(path).read_bytes()) for path in inputs};assert inputs==after
    report=dict(schema="heptatorch.unified3124-3125.original-source-cache.v2",
                status="COMPLETE_ORIGINAL_SOURCE_CENSUS_AND_WHOLE_FUNCTION_DELTA_CAPTURED",
                inputs_before=inputs,inputs_after=after,all_complete_source_bytes_unchanged=True,
                graphs=graphs,changed=changed,added=added,removed=removed,
                all_unchanged_original_bodies_byte_equal=True,
                whole_function_split_rejoins_every_original_byte=True,
                external_ABI_or_full_production_source_admission_not_claimed=True,
                native_executed=False,Torch_executed=False,combined3124_with3125_generated=False,
                outputs={p.name:pin(p.read_bytes()) for p in sorted(OUT.iterdir())})
    save("report.json",report)
    print(json.dumps(report))
if __name__=="__main__":main()
