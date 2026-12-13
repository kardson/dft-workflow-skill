"""Offline paired evidence v1. Local trusted workspaces only."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile
import uuid


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def encode(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def digest(x):
    return hashlib.sha256(encode(x)).hexdigest()


def read(p):
    require(p.stat().st_size <= 64 * 1024**2, "artifact too large")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def publish(p, data):
    raw = encode(data)
    require(len(raw) <= 64 * 1024**2, "message too large")
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(tmp, p)
    finally:
        tmp.unlink()


def matrix(rows, n):
    require(isinstance(rows, list) and len(rows) == n and all(
        len(row) == 3 and all(type(v) in (float, int) and math.isfinite(v) for v in row)
        for row in rows), "bad matrix")


def identity(row):
    g = row["geometry"]
    s = row["species"]
    n = len(s)
    require(n and s == g["species"] and row["species_representation"] == "ordinary_atoms",
            "species or representation")
    require(g["labels"] == s and all(re.fullmatch("[A-Z][a-z]?", a) for a in s), "labels")
    require(g["indices"] == list(range(1, n + 1)), "atom order")
    require(len(g["pbc"]) == 3 and all(type(b) is bool for b in g["pbc"]), "pbc")
    mask = g["fixed"]
    require(len(mask) == n and all(len(m) == 3 and all(type(b) is bool for b in m)
                                     for m in mask), "constraints required")
    matrix(g["cell_A"], 3)
    matrix(g["fractional"], n)
    require(row["units"] == ["eV", "angstrom"], "units")
    if "forces_eV_per_angstrom" in row:
        matrix(row["forces_eV_per_angstrom"], n)
    if "energy_eV" in row:
        require(type(row["energy_eV"]) in (float, int) and row["energy_reference"] and row["dft_group"], "energy")
    if "stress" in row:
        matrix(row["stress"], 3)
        require(row["stress_unit"] and row["stress_convention"], "stress")
    return digest(g)


def validate(data):
    require(data["kind"] in ("evaluate", "review", "result", "missing"), "kind")
    require(data.get("production_authorized", False) is False, "no authorization")
    rows = data["records"]
    require(isinstance(rows, list) and (rows or data["kind"] == "missing"), "empty")
    require(data["source"] and data["reason"], "source and reason")
    require(len({r["id"] for r in rows}) == len(rows), "duplicate ID")
    for row in rows:
        require(identity(row) == row["configuration_sha256"], "configuration mismatch")


def bound(config):
    config = config.resolve(strict=True)
    c = read(config)
    require(c["version"] == 1 and c["role"] in ("DFT", "MD"), "unsupported binding")
    peer = (config.parent / c["peer"]).resolve(strict=True)
    other = read(peer)
    require(other["version"] == 1 and {other["role"], c["role"]} == {"DFT", "MD"}
            and (peer.parent / other["peer"]).resolve() == config, "peer mismatch")
    ledger = (config.parent / c["ledger"]).resolve(strict=True)
    require(ledger.is_dir() and ledger == (peer.parent / other["ledger"]).resolve(), "ledger mismatch")
    return c["role"], ledger


def operate(config, action, task=None, payload=None):
    role, folder = bound(config)
    def load(path):
        require(path.resolve().parent == folder, "outside ledger")
        msg = read(path)
        stamp = msg.pop("digest")
        require(stamp == digest(msg) and msg["version"] == 1 and msg["task"] == task
                and msg["from"] in ("DFT","MD"), "invalid message")
        validate(msg["payload"])
        return msg
    if action == "list":
        return sorted(f.name[:32] for f in folder.glob("*.request.json")
                      if re.fullmatch("[0-9a-f]{32}.request.json", f.name))
    if action == "request":
        require(not task, "automatic ID only")
        task = uuid.uuid4().hex
    require(re.fullmatch("[0-9a-f]{32}", task or ""), "task ID")
    req = folder / (task + ".request.json")
    res = folder / (task + ".reply.json")
    original = None if action == "request" else load(req)
    def check(reply):
        require(reply["from"] != original["from"] and reply["parent"] == digest(original)
                and reply["payload"]["kind"] in ("result","missing"), "reply mismatch")
        source = {r["id"]: r for r in original["payload"]["records"]}
        for row in reply["payload"]["records"]:
            ref = source[row["id"]]
            for k in ("configuration_sha256","stress_unit","stress_convention","energy_reference","dft_group"):
                if k in ref:
                    require(row.get(k) == ref[k], "incompatible " + k)
    if action == "show":
        reply = load(res) if res.exists() else None
        if reply:
            check(reply)
        return dict(request=original, reply=reply, status="answered" if reply else "open")
    path = (config.resolve().parent / payload).resolve(strict=True)
    require(path.is_relative_to(config.resolve().parent) and path.suffix == ".json", "outside workspace")
    data = read(path)
    validate(data)
    msg = dict(version=1, task=task, payload=data, parent=digest(original), **{"from":role})
    if original:
        check(msg)
    else:
        require(data["kind"] in ("evaluate","review"), "request expected")
    publish(res if original else req, dict(msg, digest=digest(msg)))
    return task


def export_reference(payload, destination):
    """Normalize explicitly aligned labels only. Keep source beside exported file."""
    data = read(payload)
    require(data["kind"] == "evaluate", "expected reference labels")
    for row in data["records"]:
        row.setdefault("configuration_sha256", identity(row))
    validate(data)
    require(payload.resolve().parent == destination.resolve().parent, "keep source beside dataset")
    publish(destination, dict(schema_version=1, record_type="reference_dataset",
        source_class="artificial_fixture" if data["source"] == "artificial" else "research_candidate", records=data["records"],
        provenance=[dict(path=payload.name,sha256=hashlib.sha256(payload.read_bytes()).hexdigest())]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--action", required=True, choices=["export","list","request","reply","show"])
    parser.add_argument("--task")
    parser.add_argument("--payload")
    args = parser.parse_args()
    try:
        if args.action == "export":
            src = Path(args.payload).resolve(strict=True)
            export_reference(src, src.with_suffix(".reference.json"))
            return
        require(args.config is not None, "explicit binding required")
        print(json.dumps(operate(**vars(args)), allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
