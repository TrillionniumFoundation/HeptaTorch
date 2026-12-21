"""Original full CI acceptance blocks; only explicit extra predecessor F64 session changes 7 to8."""

def half_tanh(result):
    if (result["status"] != "SCOPED_PASS" or result["case_count"] != 1120 or result["different_cases"] != 0 or
            len(result["mutation_controls"]) != 2 or len(result["resource_controls"]) != 2 or
            len(result["non_half_fallbacks"]) != 2 or len(result["transports"]) != 8 or
            result["legacy_case_count"] != 72 or result["legacy_accepted"] != 0 or result["legacy_refused"] != 72 or
            len(result["budget_controls"]) != 2 or
            not result["two_cold_builds_identical"] or len(result["oracle_checks"]) != 11 or
            not all(result["oracle_checks"].values())):
        raise ValueError("incomplete native Half tanh qualification")
    census = result["actual_input_encoding_census"]
    if len(census) != 6 or not all(row["each_encoding_once"] and row["unique_encodings"] == 65536 for row in census):
        raise ValueError("incomplete observed encoding census")
    expected_paths = {"all-encodings-vector", "all-encodings-scalar", "all-encodings-31-element-tails"}
    for dtype in (5,6):
        rows = [r for r in result["cases"] if r["dtype"] == dtype]
        if {r["geometry"]["name"] for r in rows if r["geometry"]["name"] in expected_paths} != expected_paths:
            raise ValueError("missing exhaustive path")
        for path in ("all-encodings-vector", "all-encodings-scalar"):
            selected = [r for r in rows if r["geometry"]["name"] == path]
            if (sum(r["elements"] for r in selected) != 65536 or
                    {r["geometry"]["all_words_start"] for r in selected} != {0,32768}):
                raise ValueError("incomplete 16-bit encoding census")
        tails = [r for r in rows if r["geometry"]["name"] == "all-encodings-31-element-tails"]
        if len(tails) != 1 or tails[0]["elements"] != 65565 or tails[0]["geometry"]["strides"] != [32,1]:
            raise ValueError("incomplete scalar-tail encoding census")
    if result["elements"] != 977418 or result["mathematical_reference_checked"] < 900000:
        raise ValueError("incomplete numerical reference corpus")
    if not all(all(row.values()) for row in result["mathematical_self_checks"].values()):
        raise ValueError("independent mathematical self-check failed")


def half_sigmoid(result):
    if (result["status"] != "SCOPED_PASS" or result["case_count"] != 916 or result["different_cases"] != 0 or
            len(result["mutation_controls"]) != 2 or len(result["resource_controls"]) != 2 or
            len(result["non_half_fallbacks"]) != 2 or len(result["transports"]) != 8 or
            result["legacy_case_count"] != 72 or result["legacy_accepted"] != 0 or result["legacy_refused"] != 72 or
            len(result["budget_controls"]) != 2 or
            not result["two_cold_builds_identical"] or len(result["oracle_checks"]) != 11 or
            not all(result["oracle_checks"].values())):
        raise ValueError("incomplete native Half sigmoid qualification")
    census = result["actual_input_encoding_census"]
    if len(census) != 6 or not all(row["each_encoding_once"] and row["unique_encodings"] == 65536 for row in census):
        raise ValueError("incomplete observed encoding census")
    expected_paths = {"all-encodings-vector", "all-encodings-scalar", "all-encodings-31-element-tails"}
    for dtype in (5,6):
        rows = [r for r in result["cases"] if r["dtype"] == dtype]
        if {r["geometry"]["name"] for r in rows if r["geometry"]["name"] in expected_paths} != expected_paths:
            raise ValueError("missing exhaustive path")
        for path in ("all-encodings-vector", "all-encodings-scalar"):
            selected = [r for r in rows if r["geometry"]["name"] == path]
            if (sum(r["elements"] for r in selected) != 65536 or
                    {r["geometry"]["all_words_start"] for r in selected} != {0,32768}):
                raise ValueError("incomplete 16-bit encoding census")
        tails = [r for r in rows if r["geometry"]["name"] == "all-encodings-31-element-tails"]
        if len(tails) != 1 or tails[0]["elements"] != 65565 or tails[0]["geometry"]["strides"] != [32,1]:
            raise ValueError("incomplete scalar-tail encoding census")
    if result["elements"] != 970686 or result["mathematical_reference_checked"] < 900000:
        raise ValueError("incomplete numerical reference corpus")
    if not all(all(row.values()) for row in result["mathematical_self_checks"].values()):
        raise ValueError("independent mathematical self-check failed")


def half_exp(result):
    if (result["status"] != "SCOPED_PASS" or result["case_count"] != 871 or result["different_cases"] != 0 or
            len(result["mutation_controls"]) != 2 or len(result["resource_controls"]) != 2 or
            len(result["non_half_fallbacks"]) != 2 or len(result["transports"]) != 8 or
            result["legacy_case_count"] != 72 or result["legacy_accepted"] != 0 or result["legacy_refused"] != 72 or
            len(result["budget_controls"]) != 2 or
            not result["two_cold_builds_identical"] or len(result["oracle_checks"]) != 11 or
            not all(result["oracle_checks"].values())):
        raise ValueError("incomplete native Half exp qualification")
    census = result["actual_input_encoding_census"]
    if len(census) != 6 or not all(row["each_encoding_once"] and row["unique_encodings"] == 65536 for row in census):
        raise ValueError("incomplete observed encoding census")
    expected_paths = {"all-encodings-vector", "all-encodings-scalar", "all-encodings-31-element-tails"}
    for dtype in (5,6):
        rows = [r for r in result["cases"] if r["dtype"] == dtype]
        if {r["geometry"]["name"] for r in rows if r["geometry"]["name"] in expected_paths} != expected_paths:
            raise ValueError("missing exhaustive path")
        for path in ("all-encodings-vector", "all-encodings-scalar"):
            selected = [r for r in rows if r["geometry"]["name"] == path]
            if (sum(r["elements"] for r in selected) != 65536 or
                    {r["geometry"]["all_words_start"] for r in selected} != {0,32768}):
                raise ValueError("incomplete 16-bit encoding census")
        tails = [r for r in rows if r["geometry"]["name"] == "all-encodings-31-element-tails"]
        if len(tails) != 1 or tails[0]["elements"] != 65565 or tails[0]["geometry"]["strides"] != [32,1]:
            raise ValueError("incomplete scalar-tail encoding census")
    if result["elements"] != 969201 or result["mathematical_reference_checked"] < 900000:
        raise ValueError("incomplete numerical reference corpus")
    if not all(all(row.values()) for row in result["mathematical_self_checks"].values()):
        raise ValueError("independent mathematical self-check failed")


CHECKS={"tanh":half_tanh,"sigmoid":half_sigmoid,"exp":half_exp}
