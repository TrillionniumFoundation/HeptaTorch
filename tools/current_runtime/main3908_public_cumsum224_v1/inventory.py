"""Bounded complete output inventory; no numerical or payload transformation."""
from pathlib import Path
import common as C

def build(env,directory):
    root=Path(directory);folder=root/"complete-inventory"
    C.need(not folder.exists(),"fresh bounded inventory namespace")
    originals=sorted(root.rglob("*"))
    folder.mkdir()
    parts=[];batch=[];batch_bytes=2;files=total=0;window=0;window_bytes=0;windows=[]
    def emit():
        nonlocal batch_bytes
        if not batch:return
        name="part-%05d.json"%len(parts)
        raw=(C.canonical(batch)+"\n").encode()
        C.need(len(raw)<=675000,"original bounded metadata storage fragment")
        parts.append(dict(index=len(parts),path="complete-inventory/"+name,files=len(batch),
                          identity=C.write(folder/name,raw)))
        batch.clear();batch_bytes=2
    for path in originals:
        C.need(not path.is_symlink(),"ordinary complete evidence path")
        if path.is_dir():continue
        raw,fact=env["G"].read(path);pin=C.identity(raw)
        C.need(pin["bytes"]<=env["config"]["member_raw_limit"],"every output respects unchanged16MiB member limit")
        if window_bytes and window_bytes+pin["bytes"]>env["config"]["window_raw_limit"]:
            windows.append(dict(index=window,bytes=window_bytes));window+=1;window_bytes=0
        row=dict(index=files,path=path.relative_to(root).as_posix(),identity=pin,
                 physical=fact["physical"],bounded_window=window)
        length=len(C.canonical(row).encode())
        if batch_bytes+length+int(bool(batch))+1>675000:emit()
        batch_bytes+=length+int(bool(batch));batch.append(row)
        files+=1;total+=pin["bytes"];window_bytes+=pin["bytes"]
    emit()
    if files:windows.append(dict(index=window,bytes=window_bytes))
    C.need(all(row["bytes"]<=env["config"]["window_raw_limit"] for row in windows),
           "unchanged64MiB complete raw evidence window cap")
    result=dict(schema="heptatorch.main3908.public-cumsum224.bounded-complete-output-inventory.v1",
        status="PASS_COMPLETE_ORIGINAL_OUTPUT_BYTES_ONLY",files=files,bytes=total,
        parts=parts,windows=windows,member_raw_limit=env["config"]["member_raw_limit"],
        window_raw_limit=env["config"]["window_raw_limit"],storage_fragment_limit=675000,
        native_or_numerical_qualification=False,nested_archives_are_opaque_original_evidence=True,
        original_rows_or_failures_omitted=False,original_files_changed=False,
        excludes_only_own_inventory_and_later_final_report=True)
    C.save(root/"complete-output-inventory.json",result)
    observed=0;observed_bytes=0
    for part in parts:
        values=C.decode(env["G"].read(root/part["path"],part["identity"])[0])
        C.need(len(values)==part["files"],"every inventory row")
        for row in values:
            _,fact=env["G"].read(env["G"].relative(root,row["path"]),row["identity"])
            C.need(row["index"]==observed and C.canonical(fact["physical"])==C.canonical(row["physical"]),
                   "complete output identity, physical fields and ordering unchanged")
            observed+=1;observed_bytes+=row["identity"]["bytes"]
    C.need(observed==files and observed_bytes==total,"complete ordered output EOF")
    return C.identity(env["G"].read(root/"complete-output-inventory.json")[0])
