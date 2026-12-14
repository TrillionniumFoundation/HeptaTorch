"""Input-only fixed corpus for bounded input-overlap materialized VJPs."""
import hashlib
import importlib.util
from pathlib import Path
p=Path(__file__).with_name("base_cases.py")
assert hashlib.sha256(p.read_bytes()).hexdigest()=="1a9f68fd7e9b49ca9e9c6fe62c9d126b7271e75e87a2c4eac896b378e08aaf30"
s=importlib.util.spec_from_file_location("base210_frozen_inputs",p)
b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
DTYPES,WIDTH,raw,contiguous=b.DTYPES,b.WIDTH,b.raw,b.contiguous
TOTAL,SUPPORTED,DEFERRED,EXHAUSTIVE_WORDS=2452,2436,16,0
g=b.geometry

def geometries():
    rows=[
        g("input-expand-rows",[2,3],[3],[1],base_strides=[0,1],storage=8),
        g("input-diagonal-overlap",[3,3],[5],[1],base_strides=[1,1],storage=7),
        g("input-gapped-overlap",[3,3],[5],[2],base_strides=[2,2],storage=11),
        g("input-conservative-maybe-overlap",[3,2],[8],[1],base_strides=[2,3],storage=10),
        g("input-mixed-overlap",[2,3,2],[3,2],[3,1],base_strides=[3,1,1],storage=11),
        g("view-before-and-after-input",[3,2],[8],[1],base_strides=[1,1],base_offset=4,view_offset=1,storage=13),
        g("view-disjoint-input",[3,2],[2],[1],base_strides=[1,1],base_offset=4,view_offset=0,storage=13),
        g("view-transpose-input-overlap",[2,2,3],[3,2],[1,3],base_strides=[0,3,1],storage=8),
        g("rank64-input-expansion",[2]+[1]*63,[],[],base_strides=[0]+[999]*63,base_offset=2,view_offset=2,storage=5),
        g("empty-output-input-overlap",[3,3],[0,2],[2,1],base_strides=[1,1],view_offset=999,storage=7),
        g("empty-input-nonempty-output",[0,3],[2],[1],base_strides=[0,0],base_offset=999,view_offset=1,storage=5),
    ]
    for n in (2,3,5,15,31,63,127,255,256):
        rows.append(g(f"input-multiplicity-{n}",[n],[],[],base_strides=[0],base_offset=2,view_offset=2,storage=5))
    for n in (15,16,17,31,32,33,63,64,65,127,128):
        rows.append(g(f"division-vector-tail-{n}",[2,n],[n],[1],base_strides=[0,1],base_offset=2,view_offset=2,storage=n+5))
    for offset in (0,30,31,32,33,63,64):
        rows.append(g(f"shared-storage-vector-position-{offset}",[2],[65],[1],base_strides=[0],base_offset=offset,view_offset=0,storage=70))
    assert len(rows)==38
    return rows

def records():
    for dtype in DTYPES:
        for geom in geometries():
            for layout in ("contiguous","gapped","fortran","expanded"):
                for pattern in ("special0","special1","special2","random"):
                    yield b.recipe(dtype,geom,layout,pattern)
    for dtype in DTYPES:
        rows=[
            g("refuse-input-over256",[257],[],[],base_strides=[0],storage=3,supported=False,deferred_reason="input multiplicity bounded to256"),
            g("refuse-output-overlap",[3,3],[3,2],[1,1],base_strides=[1,1],storage=7,supported=False,deferred_reason="output typed index_add not implemented in210"),
            g("refuse-output-expansion",[3,3],[3,2],[0,1],base_strides=[1,1],storage=7,supported=False,deferred_reason="expanded output typed reduction not implemented"),
            g("refuse-output-over4096",[2],[4097],[1],base_strides=[0],storage=4099,supported=False,deferred_reason="output scan bounded to4096"),
            g("bounded-nonoverlapping-copy",[3],[3],[1],storage=5),
        ]
        for geom in rows:
            yield b.recipe(dtype,geom,"contiguous","special2")
