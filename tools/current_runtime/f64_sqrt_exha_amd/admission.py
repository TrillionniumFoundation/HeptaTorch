"""Verify every actual object from the two EXHA profile cold builds."""
import hashlib
import json

PARENT_IMAGE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def admit(a, projection, source_admission=None):
    parent = a.parent_source.read_bytes()
    candidate = (a.build / "runtime.hepta").read_bytes()
    report = (source_admission(parent, candidate) if source_admission else projection.verify(parent, candidate))
    if source_admission is None:
        assert sha(parent) == projection.PARENT and len(projection.bodies(candidate)) == 892
    assert candidate == (a.second_build / "runtime.hepta").read_bytes()
    assert sha(a.parent.read_bytes()) == PARENT_IMAGE
    image = (a.build / "heptatorch").read_bytes()
    assert image == (a.second_build / "heptatorch").read_bytes()
    objects = [{path.name: sha(path.read_bytes()) for path in build.glob("*.o")}
               for build in (a.build, a.second_build)]
    assert objects[0] == objects[1] and objects[0]
    if source_admission is None:
        assert len(objects[0]) == 19
    receipts = []
    for path in (a.build, a.second_build):
        receipt = json.loads((path / "build.json").read_bytes())
        assert receipt["status"] == "PASS_NATIVE_BUILD_ONLY"
        assert receipt["source_sha256"] == sha(candidate) and receipt["native_sha256"] == sha(image)
        assert receipt["compiler_sha256"] == COMPILER and receipt["linker_sha256"] == LINKER
        assert receipt["objects_reused"] is False and receipt["all_inputs_unchanged"] is True
        assert receipt["link_exit"] == 0 and receipt["units_planned"] == len(receipt["units"]) == len(objects[0])
        declared = {unit["name"] + ".o": unit["object_sha256"] for unit in receipt["units"]}
        assert declared == objects[0]
        for unit in receipt["units"]:
            assert unit["compiler_exit"] == 0
            assert (path / (unit["name"] + ".o")).stat().st_size == unit["object_bytes"]
        for process in receipt["processes"]:
            assert process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"]
        receipts.append(sha((path / "build.json").read_bytes()))
    return report, sha(candidate), sha(image), objects[0], receipts
