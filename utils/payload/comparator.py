def flatten_json(obj, path=""):
    """Flatten a JSON structure to {dot.path: leaf_value} for every leaf node."""
    result = {}
    if isinstance(obj, dict):
        for key, val in obj.items():
            child_path = f"{path}.{key}" if path else key
            result.update(flatten_json(val, child_path))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            result.update(flatten_json(item, f"{path}[{idx}]"))
    else:
        result[path] = obj
    return result


def diff_json(original, reconstructed, path=""):
    """Deep-diff two JSON-compatible structures.

    Returns a flat dict keyed by dot-notation path where values differ:
        { "Address.city": {"original": "London", "reconstructed": "LONDON"}, ... }
    """
    diffs = {}

    if isinstance(original, dict) and isinstance(reconstructed, dict):
        for key in set(original) | set(reconstructed):
            child_path = f"{path}.{key}" if path else key
            if key not in original:
                diffs[child_path] = {"original": "<missing>", "reconstructed": reconstructed[key]}
            elif key not in reconstructed:
                diffs[child_path] = {"original": original[key], "reconstructed": "<missing>"}
            else:
                diffs.update(diff_json(original[key], reconstructed[key], child_path))

    elif isinstance(original, list) and isinstance(reconstructed, list):
        if len(original) != len(reconstructed):
            diffs[path] = {
                "original": f"[{len(original)} items]",
                "reconstructed": f"[{len(reconstructed)} items]",
            }
        else:
            for idx, (o, r) in enumerate(zip(original, reconstructed)):
                diffs.update(diff_json(o, r, f"{path}[{idx}]"))

    else:
        o_str = str(original).strip().upper() if original is not None else ""
        r_str = str(reconstructed).strip().upper() if reconstructed is not None else ""
        if o_str != r_str:
            diffs[path] = {"original": original, "reconstructed": reconstructed}

    return diffs


def print_diff(diffs, label="JSON Comparison"):
    print(f"\n--- {label} ---")
    if not diffs:
        print("  All fields match.")
        return
    print(f"  {len(diffs)} difference(s) found:")
    for path, vals in sorted(diffs.items()):
        print(f"  [{path}]")
        print(f"    original     : {vals['original']!r}")
        print(f"    reconstructed: {vals['reconstructed']!r}")