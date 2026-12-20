"""Collect public-entry observations and inventory every generated product."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def selected(path):
    parts = path.parts
    if len(parts) == 1 or parts[0] in ("controls", "executed-sources", "tests"):
        return True
    if parts[0] == "native":
        return path.suffix == ".json" or path.name.endswith(".stderr")
    if parts[0] != "basis3924":
        return False
    if len(parts) == 2 or any(part.endswith("-control") for part in parts):
        return True
    if len(parts) >= 3 and parts[1] == "paired-native":
        return path.suffix == ".json" or path.name.endswith(".stderr")
    return False


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--fresh", type=Path, required=True)
    parser.add_argument("--final", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    groups, elf_members = [], []
    for name, directory, rebuilt in (("fresh-public-entry", args.fresh, True),
                                      ("final-public-entry", args.final, False)):
        directory = directory.resolve(strict=True)
        report = json.loads((directory / "report.json").read_text())
        assert report["status"] == "PASS_BUILD_AND_FINITE_REGRESSIONS"
        assert report["basis_rebuilt_here"] is rebuilt
        assert report["all_observed_inputs_unchanged"] is True
        assert [item["cases"] for item in report["finite_matrices"]] == [50, 24, 26, 21]
        members, retained, omitted_bytes = [], 0, 0
        for source in sorted(directory.rglob("*")):
            info = source.lstat()
            if stat.S_ISDIR(info.st_mode):
                continue
            assert stat.S_ISREG(info.st_mode), str(source)
            relative = source.relative_to(directory)
            raw = source.read_bytes()
            mode = stat.S_IMODE(info.st_mode)
            copied = selected(relative)
            members.append(dict(path=relative.as_posix(), mode=mode,
                                archived_observation=copied, **pin(raw)))
            if copied:
                if raw.startswith(b"\x7fELF"):
                    elf_members.append(name + "/" + relative.as_posix())
                destination = output / name / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
                destination.chmod(mode)
                assert destination.read_bytes() == raw
                retained += 1
            else:
                omitted_bytes += len(raw)
            assert source.read_bytes() == raw and stat.S_IMODE(source.stat().st_mode) == mode
        groups.append(dict(name=name, original=str(directory), members=members,
                           original_files=len(members), archived_observation_files=retained,
                           generated_product_bytes_recorded_by_identity=omitted_bytes,
                           report=pin((directory / "report.json").read_bytes())))
    collection = dict(schema="heptatorch.detached-leaf3924.observation-collection.v1",
                      status="PASS_COMPLETE_EXECUTION_RECORD_COLLECTION",
                      groups=groups, native_executable_embedded=bool(elf_members),
                      elf_members=elf_members,
                      generated_products_referenced_by_identity=True,
                      complete_generated_product_archive=False,
                      physical_qualification_transferred=False,
                      notes=["Every source path is inventoried by full bytes, SHA256 and mode.",
                             "All controller streams, execution sources and test traces are archived.",
                             "Generated HIA, objects, link packets and executables are inventoried, not duplicated.",
                             "The original public source entry and the committed complete-v3 archive retain reconstruction inputs."])
    (output / "collection.json").write_text(json.dumps(collection, indent=2, sort_keys=True) + "\n")
    shutil.copyfile(Path(__file__).resolve(), output / "collector.executed.py")
    print(json.dumps(dict(status=collection["status"],
                          original_files=sum(g["original_files"] for g in groups),
                          archived_observation_files=sum(g["archived_observation_files"] for g in groups)),
                     sort_keys=True))


if __name__ == "__main__":
    main()
