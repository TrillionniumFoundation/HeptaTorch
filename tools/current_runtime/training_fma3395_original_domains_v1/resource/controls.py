"""Reject changes to actual normal-domain proof dependencies, without native execution."""
import hashlib


def run(actual, successor, guard, partition, f64, scalar_basis):
    changes = [
        ("dtype-one-admitted", "ranknmmad3128_dtype",
         b'  v1:u64 = const() {"value":0}\n', b'  v1:u64 = const() {"value":1}\n'),
        ("dtype-wrong-field", "ranknmmad3128_basic",
         b'  v6:u64 = const() {"value":576}\n', b'  v6:u64 = const() {"value":568}\n'),
        ("conjunction-weakened", "ranknmmad3128_basic",
         b'  v258:bool = bool.and(v257,v219)\n', b'  v258:bool = bool.or(v257,v219)\n'),
        ("half-geometry-admits-original-dtype", "halfad2774_geometry",
         b'  v11:u64 = const() {"value":5}\n', b'  v11:u64 = const() {"value":1}\n'),
        ("legacy-valid-return-changed", "rankn_previous_valid",
         b'  v39:u64 = const() {"value":1}\n', b'  v39:u64 = const() {"value":2}\n'),
        ("global-dtype-zero-path-changed", "halfclone2806_global_dtype_audit",
         b'  v94:bool = compare.ne(v88,v93)\n', b'  v94:bool = compare.eq(v88,v93)\n'),
        ("global-counter-address-changed", "halfclone2806_global_dtype_audit",
         b'  v16:u64 = const() {"value":616}\n', b'  v16:u64 = const() {"value":608}\n'),
        ("family-reader-address-changed", "ua_family",
         b'  v1:u64 = const() {"value":4088}\n', b'  v1:u64 = const() {"value":4080}\n')]
    rows = []
    for label,name,before,after in changes:
        original = actual[name]
        if original.count(before) != 1:
            raise ValueError("control must change exactly one observed instruction: " + label)
        changed = original.replace(before,after,1)
        mutant = dict(actual,**{name:changed})
        try:
            successor.prove(mutant,guard,partition,f64,scalar_basis)
        except (ValueError,KeyError) as exc:
            rows.append(dict(name=label,function=name,before=before.decode(),after=after.decode(),
                original_sha256=hashlib.sha256(original).hexdigest(),
                changed_sha256=hashlib.sha256(changed).hexdigest(),
                rejected=True,error_type=type(exc).__name__,error=str(exc)))
        else:
            raise ValueError("source corruption accepted: " + label)
    if len(rows) != 8:
        raise ValueError("all eight independent corruptions are required")
    return dict(status="PASS_ALL_EIGHT_SOURCE_CORRUPTIONS_REJECTED",controls=rows,
                native_executed=False,Torch_executed=False)
