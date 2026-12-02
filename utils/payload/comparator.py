MISSING = "<missing>"            # key sent in the payload but absent from the DB reconstruction
NOT_PROVIDED = "<not provided>"  # extra list item returned by the DB that was not in the payload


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


def _norm(value):
    return str(value).strip().upper() if value is not None else ""


def _leaf_rows(obj, path, side):
    """Rows for every leaf of `obj` when the other side has nothing to compare against."""
    rows = []
    for leaf_path, val in (flatten_json(obj, path) or {path: obj}).items():
        if side == "original":
            rows.append({"path": leaf_path, "original": val, "reconstructed": MISSING, "match": False})
        else:
            rows.append({"path": leaf_path, "original": NOT_PROVIDED, "reconstructed": val, "match": False})
    return rows


def compare_fields(original, reconstructed, path=""):
    """Compare the reconstruction against the original payload, driven by the payload.

    Rules:
      - Only keys present in the original payload are compared; DB-only keys are ignored.
      - Keys sent as null / "" are still compared.
      - A payload key absent from the reconstruction is a mismatch (<missing>).
      - Lists are compared item by item; extra DB items are flagged (<not provided>),
        and payload items with no DB counterpart are flagged (<missing>).

    Returns a list of rows: {"path", "original", "reconstructed", "match"}.
    """
    rows = []

    if isinstance(original, dict) and isinstance(reconstructed, dict):
        for key, o_val in original.items():
            child_path = f"{path}.{key}" if path else key
            if key not in reconstructed:
                rows.extend(_leaf_rows(o_val, child_path, "original"))
            else:
                rows.extend(compare_fields(o_val, reconstructed[key], child_path))

    elif isinstance(original, list) and isinstance(reconstructed, list):
        for idx, (o, r) in enumerate(zip(original, reconstructed)):
            rows.extend(compare_fields(o, r, f"{path}[{idx}]"))
        for idx in range(len(reconstructed), len(original)):
            rows.extend(_leaf_rows(original[idx], f"{path}[{idx}]", "original"))
        for idx in range(len(original), len(reconstructed)):
            rows.extend(_leaf_rows(reconstructed[idx], f"{path}[{idx}]", "reconstructed"))

    else:
        rows.append({
            "path": path,
            "original": original,
            "reconstructed": reconstructed,
            "match": _norm(original) == _norm(reconstructed),
        })

    return rows


def diff_json(original, reconstructed, path=""):
    """Mismatches only, keyed by dot-notation path:
        { "Address.city": {"original": "London", "reconstructed": "LONDON"}, ... }
    """
    return {
        row["path"]: {"original": row["original"], "reconstructed": row["reconstructed"]}
        for row in compare_fields(original, reconstructed, path)
        if not row["match"]
    }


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
