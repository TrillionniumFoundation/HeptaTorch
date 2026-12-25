"""Run the original19 SOURCE routes against the independently derived client variant."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

FIXED = {
    "variant": {
        "path": "tools/current_operator_profile_v1/python/heptatorch_variants/_variant.py",
        "blob_sha": "546604f8e0aeac128e782b3c727054a315f327f0",
        "bytes": 22837,
        "sha256": "1be6b656eff79b66b3bc2f928ec7dddb6d3b7d8a855ce090c4646dd1e3d67e1d"
    },
    "base_loader": {
        "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_client.py",
        "blob_sha": "9043a66add6b1e6d1914ac67d8d52fe368e39f14",
        "bytes": 11423,
        "sha256": "646f5cb1632e0058e62a8d3de8c2358e7393ee7085c183681346d8d5f3218046"
    },
    "source19": {
        "path": "continuation/public_heaviside_i64_v1/source_controls.py",
        "blob_sha": "a6ae3e33014be07bf8ceea3a846c902f8b06bd7a",
        "bytes": 11726,
        "sha256": "a7195e7ab0aefb331c9c312183c6ad1542c18e49afe1cb7d8a0372a767df897c"
    },
    "delta": {
        "path": "continuation/public_heaviside_i64_v1/client-delta.json",
        "blob_sha": "66a72eef0355fe1257d3df5d18dd865c474c7f0a",
        "bytes": 19525,
        "sha256": "2d635db329385e3a3e4f853deecfc2e07dfd4af3bcc3c3888a077d16df5076d9"
    },
    "before14": {
        "heptatorch/__init__.py": {
            "blob_sha": "9be4e4c75a02140dd109ce1f84aab654a870d86c",
            "bytes": 2901,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/__init__.py",
            "sha256": "ae13e1b9a96fd3f2a455108b335023be26f0616cb34d83e4a0368401970a4b48"
        },
        "heptatorch/_functional.py": {
            "blob_sha": "df7f870f28cce8ab072b0f9da2e503a61827a28f",
            "bytes": 26059,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional.py",
            "sha256": "c6ca8c4d77a85b2c25e63ce3e6a2c2a436018ef449dc3f51c217b93aa7b2b808"
        },
        "heptatorch/_functional_binary.py": {
            "blob_sha": "433cf493e2ba3eb70817ef29518ece3471dd3b6e",
            "bytes": 10401,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_binary.py",
            "sha256": "7dd0ff0317d31ad56ffc1538603441227829da4a6b8c027090a711242d4f9a2d"
        },
        "heptatorch/_functional_complex.py": {
            "blob_sha": "42bd25fe42a686ba0227b9e52d700283e67512b7",
            "bytes": 268,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_complex.py",
            "sha256": "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"
        },
        "heptatorch/_functional_ops.py": {
            "blob_sha": "9e5ef46c7ecfb26fadbed4af88571104e045ccc4",
            "bytes": 2555,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_ops.py",
            "sha256": "6547e2d5f48723dd3477b53b2dba2806e986dc46ac1e068aebfa3ed646d0b596"
        },
        "heptatorch/_functional_partition.py": {
            "blob_sha": "11bb36134d9affab334c7e3965add88bfba4702d",
            "bytes": 9086,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_partition.py",
            "sha256": "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"
        },
        "heptatorch/_functional_selection.py": {
            "blob_sha": "ea4df2b900530e54069ed24039d9c033a3487f68",
            "bytes": 733,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_functional_selection.py",
            "sha256": "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"
        },
        "heptatorch/_grad_mode.py": {
            "blob_sha": "a6002b6d68be32c868acb140fa27bcf0741aa4a4",
            "bytes": 3980,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_grad_mode.py",
            "sha256": "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"
        },
        "heptatorch/_hooks.py": {
            "blob_sha": "8dfe4a180fe653e78dff0f0116c9e2231dbb0f64",
            "bytes": 1834,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_hooks.py",
            "sha256": "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"
        },
        "heptatorch/_native.py": {
            "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
            "bytes": 18703,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_native.py",
            "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
        },
        "heptatorch/_rankn.py": {
            "blob_sha": "d43de76314d811e90ee8cd112bb307d76c476314",
            "bytes": 6836,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/_rankn.py",
            "sha256": "a898c511701c600de05c141974bc6386c42543faf6866fd1b2e3b557b7ead1df"
        },
        "heptatorch/_tensor.py": {
            "blob_sha": "9bf8c8b49c9621e6855e2de42f6259f15ef261e7",
            "bytes": 115591,
            "path": "continuation/public_backward_inputs_v1/ordered-targets-v1/after/heptatorch/_tensor.py",
            "sha256": "618f42f1259d30902344fbbcb25e11e900e9d85ab78567a9eacf19e8e7c6e538"
        },
        "heptatorch/nn.py": {
            "blob_sha": "0be2614fd937a8e7e8a0db0b4f0607d44687d975",
            "bytes": 66100,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/nn.py",
            "sha256": "d122cd65a82c3768fa5ed08bb90af889934dd70cb68de7fe58fb163c1d17e34d"
        },
        "heptatorch/optim.py": {
            "blob_sha": "5c777e5190e4a192703359b38607cef0645eccf2",
            "bytes": 20596,
            "path": "continuation/bool_clone_rankn_public_v1/original/heptatorch/optim.py",
            "sha256": "18e07fed7172cd4596c1025eb478b6fbf32e48ecadd9ee3ee485953c7e45f81e"
        }
    },
    "after3": {
        "heptatorch/__init__.py": {
            "path": "continuation/public_heaviside_i64_v1/after/heptatorch/__init__.py",
            "blob_sha": "313f65c5772057f403846671d52e98e06243a4d1",
            "bytes": 2969,
            "sha256": "801d1a7a774d2b68a59ffe9c081fae5f28065fce9a9d09c38a2f793dd0b4c85c"
        },
        "heptatorch/_functional_binary.py": {
            "path": "continuation/public_heaviside_i64_v1/after/heptatorch/_functional_binary.py",
            "blob_sha": "1ef17f641e97aa738d1e6741050c86cc910b13bc",
            "bytes": 10919,
            "sha256": "db9da49e372f00398e582e67446fbfb98f04ed7cf3b6226dfa7741a367f8e7cf"
        },
        "heptatorch/_tensor.py": {
            "path": "continuation/public_heaviside_i64_v1/after/heptatorch/_tensor.py",
            "blob_sha": "6a8d58daaccafd51b1ea1822e87d1738235ce015",
            "bytes": 115794,
            "sha256": "ef38ea4704526ffda89d3f9de768f09893d5ec1da49e20933fb9243c7584a762"
        }
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def run_source(repository, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__,
         "actual isolated CPython3.12 SOURCE entry")
    repository = Path(repository).resolve(strict=True)
    output = Path(output).resolve(strict=False)
    need(not output.exists(), "fresh variant SOURCE output")
    facts = []
    modules = []
    def read(pin):
        path = repository / pin["path"]
        raw = path.read_bytes()
        need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
             "whole fixed SOURCE input " + pin["path"])
        facts.append(dict(path=str(path), **identity(raw)))
        return raw
    def load(pin, name):
        need(name not in sys.modules, "fresh SOURCE module")
        raw = read(pin)
        module = types.ModuleType(name)
        module.__file__ = str(repository / pin["path"])
        sys.modules[name] = module
        modules.append(module)
        exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
        return module
    try:
        V = load(FIXED["variant"], "_heaviside_variant_source_program")
        C = load(FIXED["base_loader"], "_heaviside_variant_original_importer")
        S = load(FIXED["source19"], "_heaviside_variant_original19")
        delta = json.loads(read(FIXED["delta"]))
        before14 = {name: read(pin) for name, pin in FIXED["before14"].items()}
        C.checked_client_sources(before14)
        original_after_constant = json.dumps(C.AFTER, sort_keys=True, allow_nan=False)
        loaded_after3 = {name: read(pin) for name, pin in FIXED["after3"].items()}
        after14, routes = V._derive_variant(dict(before14=before14), repository)
        need(set(loaded_after3) == set(delta["changed_files"])
             and all(after14[name] == raw for name, raw in loaded_after3.items()),
             "complete three derived files equal their fixed physical versions")
        need(json.dumps(C.AFTER, sort_keys=True, allow_nan=False) == original_after_constant,
             "original strict base loader constants were not retargeted")
        complete = S.run(V, C, before14, after14, repository)
        need(complete["schema"] == "heptatorch.public-heaviside-i64.source-controls.v1"
             and complete["status"] == "PASS_COMPLETE_PUBLIC_HEAVISIDE_SOURCE_ONLY"
             and complete["total"] == 19 and len(complete["controls"]) == 19
             and complete["actual_CPython"] is True
             and complete["actual_HIA_executed"] is False
             and complete["actual_Torch_executed"] is False
             and complete["native_numeric_qualification"] is False
             and complete["full_PyTorch_qualification"] is False,
             "complete original19 report without numerical promotion")
        need([row["path"] for row in routes] == [row["path"] for row in delta["routes"]]
             and len(routes) == 3
             and all(row["full_forward_equal"] is True and row["full_inverse_equal"] is True
                     for row in routes),
             "all three complete derivations and inverses executed")
        report = dict(
            schema="heptatorch.explicit-heaviside-client-variant.source.v1",
            status="PASS_COMPLETE_HEAVISIDE_VARIANT_SOURCE_ONLY",
            source_profile=V.SOURCE_PROFILE, client_variant=V.CLIENT_VARIANT,
            complete_inputs=facts, complete_literal_routes=routes,
            before_client14={name: identity(raw) for name, raw in before14.items()},
            after_client14={name: identity(raw) for name, raw in after14.items()},
            complete_original19=complete, original_controls=19,
            original_base_loader_constants_unchanged=True,
            actual_CPython=True, source_only=True,
            base_two_cold_readback_executed=False, new_HIA_compilation=False,
            actual_HIA_executed=False, actual_Torch_executed=False,
            native_numeric_qualification=False, full_PyTorch_qualification=False)
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        output.mkdir()
        with (output / "report.json").open("xb") as stream:
            stream.write(raw)
        need((output / "report.json").read_bytes() == raw, "entire SOURCE report readback")
        return report
    finally:
        for module in reversed(modules):
            need(sys.modules.get(module.__name__) is module, "same SOURCE module")
            del sys.modules[module.__name__]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = run_source(args.repository, args.output)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
