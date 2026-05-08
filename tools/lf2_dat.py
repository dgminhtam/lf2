from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath
from typing import Iterable

KEY = b"SiuHungIsAGoodBearBecauseHeIsVeryGood"
STANDARD_PREFIX_LENGTH = 123
TEXT_ENCODING = "big5"
WORKING_ENCODING = "utf-8"
METADATA_FILE_NAME = ".lf2_dat_metadata.json"

EXPECTED_MARKERS = (
    b"<bmp_begin>",
    b"<stage>",
    b"<object>",
    b"<file_editing>",
    b"name:",
)


class Lf2DatError(Exception):
    """Raised when an LF2 dat workflow step cannot continue safely."""


@dataclass
class DatRecord:
    relative_path: str
    source_sha256: str
    source_size: int
    text_path: str
    prefix_length: int
    prefix_plain_hex: str
    marker: str | None
    suspicious: bool
    decoded_replacements: int


def decrypt_bytes(data: bytes) -> bytes:
    return bytes((byte - KEY[index % len(KEY)]) % 256 for index, byte in enumerate(data))


def encrypt_bytes(data: bytes) -> bytes:
    return bytes((byte + KEY[index % len(KEY)]) % 256 for index, byte in enumerate(data))


def file_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def posix_path(path: Path | PurePosixPath | str) -> str:
    return PurePosixPath(str(path).replace("\\", "/")).as_posix()


def discover_dat_files(origin: Path) -> list[Path]:
    if not origin.exists():
        raise Lf2DatError(f"Origin directory does not exist: {origin}")
    return sorted(path for path in origin.rglob("*.dat") if path.is_file())


def readable_path_for(relative_path: Path) -> Path:
    return Path(str(relative_path) + ".txt")


def dat_path_for_readable(relative_path: Path) -> Path:
    text = str(relative_path)
    if not text.endswith(".txt"):
        raise Lf2DatError(f"Readable path must end with .txt: {relative_path}")
    return Path(text[:-4])


def find_marker(plain: bytes) -> tuple[int, bytes | None, bool]:
    for marker in EXPECTED_MARKERS:
        if plain.startswith(marker, STANDARD_PREFIX_LENGTH):
            return STANDARD_PREFIX_LENGTH, marker, False

    marker_positions = [
        (plain.find(marker), marker)
        for marker in EXPECTED_MARKERS
        if plain.find(marker) != -1
    ]
    if marker_positions:
        offset, marker = min(marker_positions, key=lambda item: item[0])
        return offset, marker, offset != STANDARD_PREFIX_LENGTH

    return STANDARD_PREFIX_LENGTH, None, True


def decode_editable_text(data: bytes) -> tuple[str, int]:
    text = data.decode(TEXT_ENCODING, errors="replace")
    return text, text.count("\ufffd")


def encode_editable_text(text: str, relative_path: str) -> bytes:
    try:
        return text.encode(TEXT_ENCODING, errors="strict")
    except UnicodeEncodeError as exc:
        raise Lf2DatError(
            f"{relative_path} contains characters that cannot be encoded as {TEXT_ENCODING}: {exc}"
        ) from exc


def decrypt_file(source: Path, origin: Path, decrypted_root: Path) -> DatRecord:
    relative_path = source.relative_to(origin)
    encrypted = source.read_bytes()
    plain = decrypt_bytes(encrypted)
    offset, marker, suspicious = find_marker(plain)
    editable = plain[offset:]
    text, replacements = decode_editable_text(editable)

    text_relative = readable_path_for(relative_path)
    output = decrypted_root / text_relative
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(text.encode(WORKING_ENCODING))

    return DatRecord(
        relative_path=posix_path(relative_path),
        source_sha256=file_sha256(source),
        source_size=len(encrypted),
        text_path=posix_path(text_relative),
        prefix_length=offset,
        prefix_plain_hex=plain[:offset].hex(),
        marker=marker.decode("ascii", errors="replace") if marker else None,
        suspicious=suspicious or replacements > 0,
        decoded_replacements=replacements,
    )


def metadata_path(decrypted_root: Path) -> Path:
    return decrypted_root / METADATA_FILE_NAME


def write_metadata(decrypted_root: Path, origin: Path, records: list[DatRecord]) -> Path:
    decrypted_root.mkdir(parents=True, exist_ok=True)
    payload = {
        "format": "lf2-dat-workflow",
        "version": 1,
        "origin": str(origin),
        "key_sha256": sha256(KEY).hexdigest(),
        "text_encoding": TEXT_ENCODING,
        "working_encoding": WORKING_ENCODING,
        "files": [asdict(record) for record in records],
    }
    path = metadata_path(decrypted_root)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding=WORKING_ENCODING)
    return path


def load_metadata(decrypted_root: Path) -> dict:
    path = metadata_path(decrypted_root)
    if not path.exists():
        raise Lf2DatError(f"Metadata file is missing: {path}")
    return json.loads(path.read_text(encoding=WORKING_ENCODING))


def decrypt_all(origin: Path, decrypted_root: Path) -> dict:
    files = discover_dat_files(origin)
    records = [decrypt_file(path, origin, decrypted_root) for path in files]
    meta_path = write_metadata(decrypted_root, origin, records)
    suspicious = [record.relative_path for record in records if record.suspicious]
    return {
        "processed": len(records),
        "success": len(records),
        "failures": 0,
        "suspicious": suspicious,
        "metadata": str(meta_path),
        "output": str(decrypted_root),
    }


def encrypt_one(record: dict, decrypted_root: Path, build_root: Path) -> Path:
    text_relative = Path(record["text_path"])
    source_relative = Path(record["relative_path"])
    input_path = decrypted_root / text_relative
    if not input_path.exists():
        raise Lf2DatError(f"Readable file is missing: {input_path}")

    text = input_path.read_bytes().decode(WORKING_ENCODING)
    editable = encode_editable_text(text, record["relative_path"])
    prefix = bytes.fromhex(record["prefix_plain_hex"])
    plain = prefix + editable
    encrypted = encrypt_bytes(plain)

    output_path = build_root / source_relative
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(encrypted)
    return output_path


def encrypt_all(decrypted_root: Path, build_root: Path) -> dict:
    metadata = load_metadata(decrypted_root)
    outputs = []
    errors = []
    for record in metadata["files"]:
        try:
            outputs.append(str(encrypt_one(record, decrypted_root, build_root)))
        except Lf2DatError as exc:
            errors.append(str(exc))

    if errors:
        raise Lf2DatError("\n".join(errors))

    return {
        "processed": len(outputs),
        "success": len(outputs),
        "failures": 0,
        "output": str(build_root),
    }


def verify_round_trip(origin: Path, build_root: Path, decrypted_root: Path) -> dict:
    metadata = load_metadata(decrypted_root)
    mismatches = []
    missing = []
    for record in metadata["files"]:
        relative_path = Path(record["relative_path"])
        source = origin / relative_path
        built = build_root / relative_path
        if not built.exists():
            missing.append(posix_path(relative_path))
            continue
        if source.read_bytes() != built.read_bytes():
            mismatches.append(posix_path(relative_path))

    return {
        "checked": len(metadata["files"]),
        "missing": missing,
        "mismatches": mismatches,
        "success": not missing and not mismatches,
    }


def parse_manifest_references(manifest: Path) -> list[str]:
    references = []
    for raw_line in manifest.read_text(encoding=WORKING_ENCODING).splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if "file:" not in line:
            continue
        value = line.split("file:", 1)[1].strip()
        if value.lower().endswith(".dat"):
            references.append(posix_path(value))
    return references


def validate_manifest(origin: Path, decrypted_root: Path | None = None) -> dict:
    manifest = origin / "data" / "data.txt"
    if not manifest.exists():
        raise Lf2DatError(f"Manifest does not exist: {manifest}")

    references = parse_manifest_references(manifest)
    missing = [reference for reference in references if not (origin / Path(reference)).exists()]
    result = {
        "references": len(references),
        "missing": missing,
        "suspicious": [],
        "success": not missing,
    }

    if decrypted_root and metadata_path(decrypted_root).exists():
        metadata = load_metadata(decrypted_root)
        result["suspicious"] = [
            record["relative_path"]
            for record in metadata["files"]
            if record.get("suspicious")
        ]
        result["success"] = result["success"] and not result["suspicious"]

    return result


def print_json(payload: dict) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LF2 .dat decrypt/encrypt workflow")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    subparsers = parser.add_subparsers(dest="command", required=True)

    decrypt_parser = subparsers.add_parser("decrypt-all")
    decrypt_parser.add_argument("--origin", type=Path)
    decrypt_parser.add_argument("--out", type=Path)

    encrypt_parser = subparsers.add_parser("encrypt-all")
    encrypt_parser.add_argument("--decrypted", type=Path)
    encrypt_parser.add_argument("--out", type=Path)

    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--origin", type=Path)
    verify_parser.add_argument("--decrypted", type=Path)
    verify_parser.add_argument("--build", type=Path)

    manifest_parser = subparsers.add_parser("validate-manifest")
    manifest_parser.add_argument("--origin", type=Path)
    manifest_parser.add_argument("--decrypted", type=Path)

    return parser


def resolve_under_root(root: Path, value: Path | None, default: str) -> Path:
    return (value if value is not None else root / default).resolve()


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    root = args.root.resolve()

    try:
        if args.command == "decrypt-all":
            origin = resolve_under_root(root, args.origin, "origin")
            out = resolve_under_root(root, args.out, "decrypted")
            print_json(decrypt_all(origin, out))
            return 0

        if args.command == "encrypt-all":
            decrypted = resolve_under_root(root, args.decrypted, "decrypted")
            out = resolve_under_root(root, args.out, "build")
            print_json(encrypt_all(decrypted, out))
            return 0

        if args.command == "verify":
            origin = resolve_under_root(root, args.origin, "origin")
            decrypted = resolve_under_root(root, args.decrypted, "decrypted")
            build = resolve_under_root(root, args.build, "build")
            result = verify_round_trip(origin, build, decrypted)
            print_json(result)
            return 0 if result["success"] else 1

        if args.command == "validate-manifest":
            origin = resolve_under_root(root, args.origin, "origin")
            decrypted = resolve_under_root(root, args.decrypted, "decrypted")
            result = validate_manifest(origin, decrypted)
            print_json(result)
            return 0 if result["success"] else 1

    except Lf2DatError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
