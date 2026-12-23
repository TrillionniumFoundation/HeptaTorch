"""Balance only the observation getter's extra owned gradient reference.

Opcode91 and opcode41 execute as two real frames. Complete acquired owner
bytes are preserved; a real release restores the old borrowed observation.
"""
import hashlib
import json
import lzma
import struct

def require(ok, rule):
    if not ok:
        raise AssertionError(rule)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def install(native):
    original_init = native.Driver.__init__
    original_tensor = native.Driver.tensor
    observations = []

    def tensor(driver, token):
        prior = getattr(driver, "_owned_observation_depth", 0)
        driver._owned_observation_depth = prior + 1
        try:
            return original_tensor(driver, token)
        finally:
            driver._owned_observation_depth = prior

    def initialize(driver, args, observer, owner, directory):
        original_init(driver, args, observer, owner, directory)
        n = driver.n
        prior_exchange = n.s.exchange
        cells = dict(zip(prior_exchange.__code__.co_freevars,
                         [x.cell_contents for x in prior_exchange.__closure__]))
        require(prior_exchange.__name__ == "exchange" and cells.get("self") is n
                and set(cells) == {"exchange_original", "self"},
                "exact original complete-frame observer closure")
        raw_exchange = cells["exchange_original"]
        require(getattr(raw_exchange, "__self__", None) is n.s,
                "actual original owned native transport")

        def save_acquired(raw_owner, frame):
            raw = raw_owner["bytes"]
            digest = sha(raw)
            require(raw_owner["pointer"] > 0 and raw_owner["length"] == len(raw),
                    "complete acquired physical owner")
            if digest not in n.owner_blobs:
                folder = n.observation_output / "complete-owner"
                folder.mkdir(exist_ok=True)
                path = folder / (digest + ".bin.xz")
                packed = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
                dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                require(dec.decompress(packed) == raw and dec.eof and not dec.unused_data,
                        "full acquired owner archive round trip")
                with path.open("xb") as stream:
                    stream.write(packed)
                n.owner_blobs[digest] = dict(path=str(path.relative_to(n.observation_output)),
                    bytes=len(raw), sha256=digest, compressed_bytes=len(packed),
                    compressed_sha256=sha(packed), mode=path.stat().st_mode & 0o7777)
            return dict(label="owned-gradient-acquired", frame=frame,
                        pointer=raw_owner["pointer"], length=len(raw), sha256=digest)

        def journal(row):
            n.frame_journal.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
            n.frame_journal.flush()
            n.boundaries.append(row)

        def exchange(body):
            if not getattr(driver, "_owned_observation_depth", 0) or len(body) != 96:
                return prior_exchange(body)
            if body[:8] != b"HTORCH03" or struct.unpack_from("<3Q", body, 8) != (1,96,0):
                return prior_exchange(body)
            command = list(struct.unpack_from("<8Q", body, 32))
            if command[0] != 91 or any(command[2:]):
                return prior_exchange(body)
            before, before_ref, before_raw = n.capture_owner("owned-gradient-before")
            prior = observer.Memory(before_raw)
            target = prior.public_node(command[1])
            target_words = prior.node(target)
            grad = target_words[48] if target_words[45] else 0
            if not grad or not prior.node(grad)[25]:
                return prior_exchange(body)
            gradient_words = prior.node(grad)
            token = gradient_words[24]
            require(command[1] == driver.live.get("result")
                    and driver.live.get("result_grad") == token,
                    "only observer borrow of the exact user-held original result gradient")
            require(gradient_words[25] == 1 and gradient_words[30] == gradient_words[38] == 1
                    and gradient_words[4] == gradient_words[5] == gradient_words[72] == 0,
                    "original owned F32 gradient root has one published reference")
            require(target_words[4] == 1 and target_words[5] == target_words[72] == 0
                    and 0 <= target_words[0] <= 4,
                    "original tracked F32 leaf target domain")
            page = prior.q(4096 + (grad >> 8) * 8)
            offset = prior.start + (page & ((1 << 63)-1)) + (grad & 255)*672 + 200
            require(prior.q(offset) == 1 and prior.public_node(token) == grad,
                    "actual descriptor page and old public owner")
            first = dict(frame=n.s.frames+1, request_sha256=sha(body), request_bytes=len(body),
                         commands=[command], before=before_ref)
            second = None
            try:
                response = raw_exchange(body)
                status, records = n.w.parse(response)
                first.update(frame=n.s.frames, response_sha256=sha(response),
                             response_bytes=len(response), frame_status=status, record_count=len(records))
                require(status == 0 and len(records) == 1 and records[0]["opcode"] == 91
                        and records[0]["value"] == token and records[0]["payload"] == b"",
                        "real owned opcode91 returns the exact existing gradient")
                acquired_owner = n.s.owner()
                acquired_ref = save_acquired(acquired_owner, n.s.frames)
                acquired_raw = acquired_owner["bytes"]
                first["after"] = acquired_ref
                require(len(acquired_raw) == len(before_raw), "owned acquire preserves full owner extent")
                expected = bytearray(before_raw)
                struct.pack_into("<Q", expected, offset, (1 << 32) | 2)
                require(acquired_raw == bytes(expected),
                        "all acquired owner bytes except exactly the tagged count word are unchanged")
                acquired = owner.decode_owner(acquired_raw, acquired_ref["pointer"])
                require(acquired["tables"] == before["tables"] and len(acquired["tables"]) == 8,
                        "all eight complete tables unchanged by the owned acquire")
                require(set(acquired["nodes"]) == set(before["nodes"]),
                        "complete acquired descriptor inventory")
                differences = [(key, i, a, b) for key in before["nodes"]
                    for i, (a,b) in enumerate(zip(before["nodes"][key], acquired["nodes"][key])) if a != b]
                require(differences == [(str(grad),25,1,(1 << 32)|2)],
                        "all complete84 descriptors differ only in actual count1 to count2")
                acquired_ref["owned_contract"] = dict(status="PASS_EXACT_REAL_OWNED_ACQUIRE",
                    gradient_node=grad, descriptor_byte_offset=200, physical_word_offset=offset,
                    before_count=1, acquired_word=(1 << 32)|2,
                    complete_other_owner_bytes_unchanged=True,
                    original_boolean_snapshot_claimed=False)
                first["checks"] = acquired_ref["owned_contract"]
                release = n.w.packet([(41,token)])
                second = dict(frame=n.s.frames+1, request_sha256=sha(release), request_bytes=len(release),
                              commands=[[41,token,0,0,0,0,0,0]], before=acquired_ref)
                release_response = raw_exchange(release)
                release_status, release_records = n.w.parse(release_response)
                second.update(frame=n.s.frames, response_sha256=sha(release_response),
                    response_bytes=len(release_response), frame_status=release_status, record_count=len(release_records))
                require(release_status == 0 and len(release_records) == 1
                        and release_records[0]["opcode"] == 41 and release_records[0]["value"] == 1
                        and release_records[0]["payload"] == b"",
                        "real opcode41 releases only the newly acquired observation reference")
                after, after_ref, after_raw = n.capture_owner("owned-gradient-released")
                second["after"] = after_ref
                require(after_raw == before_raw and len(after_raw) == len(before_raw)
                        and after_ref["pointer"] > 0 and before_ref["pointer"] > 0,
                        "real balanced release restores every owner byte; successful addresses may differ")
                old_checks = owner.verify_frame_boundary(before, after, [command], status, records, body,
                    before_raw=before_raw, after_raw=after_raw)
                second["checks"] = dict(status="PASS_REAL_BALANCED_RELEASE",
                    every_owner_byte_restored=True, original_borrowed_effect_checks=old_checks,
                    original_boolean_predicates_executed_on_real_released_owner=True)
                binding = dict(case=directory.name, target_node=target, gradient_node=grad, gradient_token=token,
                    full_target84=list(target_words), before_gradient84=list(gradient_words),
                    acquired_gradient84=acquired["nodes"][str(grad)], physical_count_offset=offset,
                    before=before_ref, acquired=acquired_ref, released=after_ref,
                    acquire_frame=first["frame"], release_frame=second["frame"],
                    acquire_request_hex=body.hex(), acquire_response_hex=response.hex(),
                    release_request_hex=release.hex(), release_response_hex=release_response.hex(),
                    original_borrowed_effect_checks=old_checks,
                    user_reference_retained=True, native_owner_projection=False)
                observations.append(binding)
                return response
            except BaseException as error:
                import traceback
                row = second if second is not None else first
                row["observer_error"] = dict(type=type(error).__name__, message=str(error),
                                            traceback=traceback.format_exc())
                raise
            finally:
                journal(first)
                if second is not None:
                    journal(second)

        n.s.exchange = exchange

    native.Driver.__init__ = initialize
    native.Driver.tensor = tensor
    return observations
