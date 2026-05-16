from __future__ import annotations

import argparse
import json
import re
import shutil
import struct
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
MANAGED_PLAIN_FILES = (Path("data/data.txt"),)
SUPPORTED_ASSET_EXTENSIONS = frozenset({".bmp", ".wav", ".wma"})
ORIGIN_SOURCE_TYPE = "origin"
MOD_SOURCE_TYPE = "mod-created"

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
    source_type: str = ORIGIN_SOURCE_TYPE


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


def normalize_relative_path(value: Path | str) -> Path:
    raw = str(value).strip().replace("\\", "/")
    if not raw:
        raise Lf2DatError("Path cannot be empty")
    path = PurePosixPath(raw)
    if (
        path.is_absolute()
        or path.drive
        or any(part in ("", ".", "..") or ":" in part for part in path.parts)
    ):
        raise Lf2DatError(f"Path must be a safe relative path: {value}")
    return Path(*path.parts)


def is_supported_asset_path(path: Path | str) -> bool:
    relative = normalize_relative_path(path)
    return relative.suffix.lower() in SUPPORTED_ASSET_EXTENSIONS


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


def discover_readable_dat_files(decrypted_root: Path) -> list[Path]:
    if not decrypted_root.exists():
        raise Lf2DatError(f"Decrypted directory does not exist: {decrypted_root}")
    return sorted(path for path in decrypted_root.rglob("*.dat.txt") if path.is_file())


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


def deterministic_mod_prefix(relative_path: str) -> bytes:
    seed = sha256(relative_path.encode("utf-8")).digest()
    letters = bytearray()
    counter = 0
    while len(letters) < STANDARD_PREFIX_LENGTH:
        block = sha256(seed + counter.to_bytes(4, "big")).digest()
        letters.extend(ord("A") + (byte % 26) for byte in block)
        counter += 1
    return bytes(letters[:STANDARD_PREFIX_LENGTH])


def build_record_for_mod_created_readable(text_relative: Path) -> dict:
    source_relative = dat_path_for_readable(text_relative)
    relative = posix_path(source_relative)
    return {
        "relative_path": relative,
        "source_sha256": "",
        "source_size": 0,
        "text_path": posix_path(text_relative),
        "prefix_length": STANDARD_PREFIX_LENGTH,
        "prefix_plain_hex": deterministic_mod_prefix(relative).hex(),
        "marker": None,
        "suspicious": False,
        "decoded_replacements": 0,
        "source_type": MOD_SOURCE_TYPE,
    }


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


def write_metadata_payload(decrypted_root: Path, payload: dict) -> Path:
    decrypted_root.mkdir(parents=True, exist_ok=True)
    path = metadata_path(decrypted_root)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding=WORKING_ENCODING)
    return path


def load_metadata(decrypted_root: Path) -> dict:
    path = metadata_path(decrypted_root)
    if not path.exists():
        raise Lf2DatError(f"Metadata file is missing: {path}")
    return json.loads(path.read_text(encoding=WORKING_ENCODING))


def prepare_mod_source(origin: Path, decrypted_root: Path, overwrite: bool = False) -> dict:
    copied = []
    skipped = []
    missing = []
    for relative in MANAGED_PLAIN_FILES:
        source = origin / relative
        output = decrypted_root / relative
        if not source.exists():
            missing.append(posix_path(relative))
            continue
        if output.exists() and not overwrite:
            skipped.append(posix_path(relative))
            continue
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(source.read_bytes())
        copied.append(posix_path(relative))

    return {
        "copied": copied,
        "skipped": skipped,
        "missing": missing,
        "success": not missing,
        "output": str(decrypted_root),
    }


def prepare_assets(
    origin: Path,
    decrypted_root: Path,
    asset_paths: Iterable[Path | str],
    overwrite: bool = False,
) -> dict:
    copied = []
    skipped = []
    missing = []
    rejected = []

    for value in asset_paths:
        try:
            relative = normalize_relative_path(value)
            if not is_supported_asset_path(relative):
                rejected.append(
                    {
                        "path": posix_path(relative),
                        "reason": "unsupported asset extension",
                    }
                )
                continue
        except Lf2DatError as exc:
            rejected.append({"path": str(value), "reason": str(exc)})
            continue

        source = origin / relative
        output = decrypted_root / relative
        if not source.exists():
            missing.append(posix_path(relative))
            continue
        if output.exists() and not overwrite:
            skipped.append(posix_path(relative))
            continue
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, output)
        copied.append(posix_path(relative))

    return {
        "copied": copied,
        "skipped": skipped,
        "missing": missing,
        "rejected": rejected,
        "success": not missing and not rejected,
        "output": str(decrypted_root),
    }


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

    try:
        text = input_path.read_bytes().decode(WORKING_ENCODING)
    except UnicodeDecodeError as exc:
        raise Lf2DatError(
            f"{record['relative_path']} cannot be decoded as {WORKING_ENCODING}: {exc}"
        ) from exc
    editable = encode_editable_text(text, record["relative_path"])
    prefix = bytes.fromhex(record["prefix_plain_hex"])
    plain = prefix + editable
    encrypted = encrypt_bytes(plain)

    output_path = build_root / source_relative
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(encrypted)
    return output_path


def copy_managed_plain_files(decrypted_root: Path, build_root: Path) -> list[str]:
    outputs = []
    for relative in MANAGED_PLAIN_FILES:
        source = decrypted_root / relative
        if not source.exists():
            continue
        output = build_root / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(source.read_bytes())
        outputs.append(str(output))
    return outputs


def discover_asset_overlay_files(decrypted_root: Path) -> list[Path]:
    if not decrypted_root.exists():
        return []
    return sorted(
        path
        for path in decrypted_root.rglob("*")
        if path.is_file() and is_supported_asset_path(path.relative_to(decrypted_root))
    )


def copy_asset_overlay_files(decrypted_root: Path, build_root: Path) -> list[str]:
    outputs = []
    for source in discover_asset_overlay_files(decrypted_root):
        relative = source.relative_to(decrypted_root)
        output = build_root / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, output)
        outputs.append(str(output))
    return outputs


def encrypt_all(decrypted_root: Path, build_root: Path) -> dict:
    metadata = load_metadata(decrypted_root)
    records_by_text_path = {
        posix_path(record["text_path"]): record
        for record in metadata.get("files", [])
    }
    mod_created = []
    for readable in discover_readable_dat_files(decrypted_root):
        text_relative = readable.relative_to(decrypted_root)
        text_key = posix_path(text_relative)
        if text_key in records_by_text_path:
            continue
        record = build_record_for_mod_created_readable(text_relative)
        records_by_text_path[text_key] = record
        mod_created.append(record["relative_path"])

    metadata["files"] = sorted(
        records_by_text_path.values(),
        key=lambda record: record["relative_path"],
    )
    for record in metadata["files"]:
        record.setdefault("source_type", ORIGIN_SOURCE_TYPE)

    outputs = []
    errors = []
    for record in metadata["files"]:
        try:
            outputs.append(str(encrypt_one(record, decrypted_root, build_root)))
        except Lf2DatError as exc:
            errors.append(str(exc))

    if errors:
        raise Lf2DatError("\n".join(errors))

    metadata_output = write_metadata_payload(decrypted_root, metadata)
    plain_outputs = copy_managed_plain_files(decrypted_root, build_root)
    asset_outputs = copy_asset_overlay_files(decrypted_root, build_root)

    return {
        "processed": len(outputs),
        "success": len(outputs),
        "failures": 0,
        "mod_created": mod_created,
        "metadata": str(metadata_output),
        "plain_outputs": plain_outputs,
        "asset_outputs": asset_outputs,
        "output": str(build_root),
    }


def verify_round_trip(origin: Path, build_root: Path, decrypted_root: Path) -> dict:
    metadata = load_metadata(decrypted_root)
    mismatches = []
    missing = []
    for record in metadata["files"]:
        if record.get("source_type", ORIGIN_SOURCE_TYPE) != ORIGIN_SOURCE_TYPE:
            continue
        relative_path = Path(record["relative_path"])
        source = origin / relative_path
        built = build_root / relative_path
        if not built.exists():
            missing.append(posix_path(relative_path))
            continue
        if not source.exists():
            continue
        if source.read_bytes() != built.read_bytes():
            mismatches.append(posix_path(relative_path))

    return {
        "checked": len(
            [
                record
                for record in metadata["files"]
                if record.get("source_type", ORIGIN_SOURCE_TYPE) == ORIGIN_SOURCE_TYPE
            ]
        ),
        "missing": missing,
        "mismatches": mismatches,
        "success": not missing and not mismatches,
    }


def parse_manifest_entries(manifest: Path) -> dict:
    entries = []
    current_section = None
    for line_number, raw_line in enumerate(
        manifest.read_text(encoding=WORKING_ENCODING).splitlines(),
        start=1,
    ):
        stripped = raw_line.strip()
        if stripped == "<object>":
            current_section = "object"
            continue
        if stripped == "<object_end>":
            current_section = None
            continue
        if stripped == "<background>":
            current_section = "background"
            continue
        if stripped == "<background_end>":
            current_section = None
            continue

        line = raw_line.split("#", 1)[0].strip()
        if "file:" not in line:
            continue
        value = line.split("file:", 1)[1].strip()
        if value.lower().endswith(".dat"):
            id_value = None
            parts = line.split()
            for index, part in enumerate(parts):
                if part == "id:" and index + 1 < len(parts):
                    try:
                        id_value = int(parts[index + 1])
                    except ValueError:
                        id_value = None
                    break
            entries.append(
                {
                    "section": current_section or "unknown",
                    "id": id_value,
                    "path": posix_path(value),
                    "line": line_number,
                    "raw": raw_line,
                }
            )
    return {"entries": entries, "references": [entry["path"] for entry in entries]}


def parse_manifest_references(manifest: Path) -> list[str]:
    return parse_manifest_entries(manifest)["references"]


def duplicate_manifest_ids(entries: list[dict]) -> dict:
    duplicates: dict[str, list[dict]] = {}
    for section in ("object", "background"):
        seen: dict[int, dict] = {}
        repeated: list[dict] = []
        for entry in entries:
            if entry["section"] != section or entry["id"] is None:
                continue
            if entry["id"] in seen:
                if seen[entry["id"]] not in repeated:
                    repeated.append(seen[entry["id"]])
                repeated.append(entry)
            else:
                seen[entry["id"]] = entry
        duplicates[section] = repeated
    return duplicates


def resolve_manifest(origin: Path, decrypted_root: Path | None = None) -> Path:
    editable = decrypted_root / "data" / "data.txt" if decrypted_root else None
    manifest = editable if editable and editable.exists() else origin / "data" / "data.txt"
    if not manifest.exists():
        raise Lf2DatError(f"Manifest does not exist: {manifest}")
    return manifest


def validate_manifest(
    origin: Path,
    decrypted_root: Path | None = None,
    build_root: Path | None = None,
) -> dict:
    manifest = resolve_manifest(origin, decrypted_root)
    parsed = parse_manifest_entries(manifest)
    entries = parsed["entries"]
    references = parsed["references"]

    if decrypted_root and (decrypted_root / "data" / "data.txt").exists():
        missing = [
            reference
            for reference in references
            if not (decrypted_root / readable_path_for(Path(reference))).exists()
        ]
    else:
        missing = [reference for reference in references if not (origin / Path(reference)).exists()]

    duplicate_ids = duplicate_manifest_ids(entries)
    missing_build = []
    if build_root:
        missing_build = [
            reference
            for reference in references
            if not (build_root / Path(reference)).exists()
        ]

    unbuildable = []
    warnings = []
    if decrypted_root and decrypted_root.exists():
        try:
            metadata = load_metadata(decrypted_root)
            metadata_paths = {
                posix_path(record["text_path"])
                for record in metadata.get("files", [])
            }
        except Lf2DatError:
            metadata_paths = set()
        referenced_readables = {
            posix_path(readable_path_for(Path(reference)))
            for reference in references
        }
        for readable in discover_readable_dat_files(decrypted_root):
            text_relative = posix_path(readable.relative_to(decrypted_root))
            if text_relative not in metadata_paths:
                try:
                    build_record_for_mod_created_readable(Path(text_relative))
                    encode_editable_text(
                        readable.read_bytes().decode(WORKING_ENCODING),
                        dat_path_for_readable(Path(text_relative)).as_posix(),
                    )
                except (Lf2DatError, UnicodeDecodeError) as exc:
                    unbuildable.append({"path": text_relative, "reason": str(exc)})
            if text_relative not in referenced_readables:
                warnings.append({"path": text_relative, "reason": "not referenced by manifest"})

    result = {
        "references": len(references),
        "missing": missing,
        "missing_build": missing_build,
        "duplicate_ids": duplicate_ids,
        "unbuildable": unbuildable,
        "warnings": warnings,
        "manifest": str(manifest),
        "suspicious": [],
        "success": not missing
        and not missing_build
        and not duplicate_ids["object"]
        and not duplicate_ids["background"]
        and not unbuildable,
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


ASSET_REFERENCE_PATTERNS = (
    ("head", re.compile(r"^\s*head:\s*(\S+)", re.IGNORECASE)),
    ("small", re.compile(r"^\s*small:\s*(\S+)", re.IGNORECASE)),
    ("file", re.compile(r"^\s*file\([^)]*\):\s*(\S+)", re.IGNORECASE)),
    ("sound", re.compile(r"^\s*sound:\s*(\S+)", re.IGNORECASE)),
)


def parse_asset_references(readable: Path, decrypted_root: Path) -> list[dict]:
    references = []
    text_relative = posix_path(readable.relative_to(decrypted_root))
    for line_number, raw_line in enumerate(
        readable.read_text(encoding=WORKING_ENCODING).splitlines(),
        start=1,
    ):
        line = raw_line.split("#", 1)[0]
        for kind, pattern in ASSET_REFERENCE_PATTERNS:
            match = pattern.search(line)
            if not match:
                continue
            raw_path = match.group(1)
            try:
                relative = normalize_relative_path(raw_path)
            except Lf2DatError as exc:
                references.append(
                    {
                        "dat": text_relative,
                        "line": line_number,
                        "kind": kind,
                        "path": raw_path,
                        "status": "invalid",
                        "reason": str(exc),
                    }
                )
                break
            if relative.suffix.lower() not in SUPPORTED_ASSET_EXTENSIONS:
                break
            references.append(
                {
                    "dat": text_relative,
                    "line": line_number,
                    "kind": kind,
                    "path": posix_path(relative),
                    "status": "pending",
                }
            )
            break
    return references


def read_bmp_info(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 54 or data[:2] != b"BM":
        return {"format": "unknown", "error": "not a BMP file"}

    pixel_offset = struct.unpack_from("<I", data, 10)[0]
    width = struct.unpack_from("<i", data, 18)[0]
    height = struct.unpack_from("<i", data, 22)[0]
    bits_per_pixel = struct.unpack_from("<H", data, 28)[0]
    compression = struct.unpack_from("<I", data, 30)[0]
    abs_width = abs(width)
    abs_height = abs(height)
    info = {
        "format": "BMP",
        "width": abs_width,
        "height": abs_height,
        "bits_per_pixel": bits_per_pixel,
        "compression": compression,
    }

    black_stats = analyze_bmp_black_pixels(
        data,
        pixel_offset,
        abs_width,
        abs_height,
        height < 0,
        bits_per_pixel,
        compression,
    )
    info["black_color_key"] = black_stats
    return info


def analyze_bmp_black_pixels(
    data: bytes,
    pixel_offset: int,
    width: int,
    height: int,
    top_down: bool,
    bits_per_pixel: int,
    compression: int,
) -> dict:
    if width <= 0 or height <= 0:
        return {"supported": False, "reason": "empty BMP"}
    if compression not in (0, 1):
        return {"supported": False, "reason": f"unsupported BMP compression: {compression}"}

    total = width * height
    black = 0
    top_left_black = None

    if bits_per_pixel in (24, 32):
        bytes_per_pixel = bits_per_pixel // 8
        stride = ((width * bits_per_pixel + 31) // 32) * 4
        needed = pixel_offset + stride * height
        if needed > len(data):
            return {"supported": False, "reason": "pixel data is truncated"}
        top_left_row = 0 if top_down else height - 1
        for row in range(height):
            row_offset = pixel_offset + row * stride
            for col in range(width):
                offset = row_offset + col * bytes_per_pixel
                b, g, r = data[offset : offset + 3]
                is_black = r == 0 and g == 0 and b == 0
                if is_black:
                    black += 1
                if row == top_left_row and col == 0:
                    top_left_black = is_black
        return {
            "supported": True,
            "black_pixels": black,
            "total_pixels": total,
            "black_ratio": round(black / total, 6),
            "top_left_is_black": top_left_black,
        }

    if bits_per_pixel == 8:
        palette_bytes = data[54:pixel_offset]
        black_indexes = {
            index
            for index in range(len(palette_bytes) // 4)
            if palette_bytes[index * 4 : index * 4 + 3] == b"\x00\x00\x00"
        }
        if compression == 1:
            pixels = decode_bmp_rle8(data[pixel_offset:], width, height)
            if pixels is None:
                return {"supported": False, "reason": "RLE8 pixel data could not be decoded"}
            top_left_row = height - 1 if not top_down else 0
            for row in range(height):
                for col in range(width):
                    is_black = pixels[row][col] in black_indexes
                    if is_black:
                        black += 1
                    if row == top_left_row and col == 0:
                        top_left_black = is_black
            return {
                "supported": True,
                "black_pixels": black,
                "total_pixels": total,
                "black_ratio": round(black / total, 6),
                "top_left_is_black": top_left_black,
                "palette_black_indexes": sorted(black_indexes),
            }

        stride = ((width * bits_per_pixel + 31) // 32) * 4
        needed = pixel_offset + stride * height
        if needed > len(data):
            return {"supported": False, "reason": "pixel data is truncated"}
        top_left_row = 0 if top_down else height - 1
        for row in range(height):
            row_offset = pixel_offset + row * stride
            for col in range(width):
                is_black = data[row_offset + col] in black_indexes
                if is_black:
                    black += 1
                if row == top_left_row and col == 0:
                    top_left_black = is_black
        return {
            "supported": True,
            "black_pixels": black,
            "total_pixels": total,
            "black_ratio": round(black / total, 6),
            "top_left_is_black": top_left_black,
            "palette_black_indexes": sorted(black_indexes),
        }

    return {"supported": False, "reason": f"unsupported BMP bit depth: {bits_per_pixel}"}


def decode_bmp_rle8(data: bytes, width: int, height: int) -> list[list[int]] | None:
    pixels = [[0 for _ in range(width)] for _ in range(height)]
    x = 0
    y = 0
    index = 0
    try:
        while index < len(data) and y < height:
            count = data[index]
            value = data[index + 1]
            index += 2
            if count:
                for _ in range(count):
                    if x < width and y < height:
                        pixels[y][x] = value
                    x += 1
                continue

            if value == 0:
                x = 0
                y += 1
            elif value == 1:
                return pixels
            elif value == 2:
                dx = data[index]
                dy = data[index + 1]
                index += 2
                x += dx
                y += dy
            else:
                literal_count = value
                literal = data[index : index + literal_count]
                index += literal_count
                if literal_count % 2:
                    index += 1
                for pixel in literal:
                    if x < width and y < height:
                        pixels[y][x] = pixel
                    x += 1
        return pixels
    except IndexError:
        return None


def readable_dat_targets(decrypted_root: Path, values: Iterable[Path | str] | None) -> list[Path]:
    if not values:
        return discover_readable_dat_files(decrypted_root)

    targets = []
    for value in values:
        relative = normalize_relative_path(value)
        if relative.suffix.lower() == ".dat":
            relative = readable_path_for(relative)
        target = decrypted_root / relative
        if not target.exists():
            raise Lf2DatError(f"Readable dat target is missing: {target}")
        targets.append(target)
    return targets


def validate_assets(
    origin: Path,
    decrypted_root: Path,
    build_root: Path | None = None,
    dat_paths: Iterable[Path | str] | None = None,
) -> dict:
    targets = readable_dat_targets(decrypted_root, dat_paths)
    references = []
    missing = []
    invalid = []

    for readable in targets:
        references.extend(parse_asset_references(readable, decrypted_root))

    seen_images: set[str] = set()
    image_checks = []
    for reference in references:
        if reference["status"] == "invalid":
            invalid.append(reference)
            continue

        relative = Path(reference["path"])
        decrypted_source = decrypted_root / relative
        origin_source = origin / relative
        if decrypted_source.exists():
            source_layer = "decrypted"
            source_path = decrypted_source
        elif origin_source.exists():
            source_layer = "origin"
            source_path = origin_source
        else:
            source_layer = None
            source_path = None
            missing.append(reference["path"])

        build_exists = (build_root / relative).exists() if build_root else None
        reference["source_layer"] = source_layer
        reference["source_exists"] = source_path is not None
        reference["build_exists"] = build_exists
        reference["status"] = "resolved" if source_path else "missing"

        if source_path and relative.suffix.lower() == ".bmp":
            key = f"{source_layer}:{reference['path']}"
            if key not in seen_images:
                seen_images.add(key)
                image_checks.append(
                    {
                        "path": reference["path"],
                        "source_layer": source_layer,
                        "info": read_bmp_info(source_path),
                    }
                )

    missing_build = sorted(
        {
            reference["path"]
            for reference in references
            if reference.get("build_exists") is False
        }
    )

    return {
        "checked_dat_files": [posix_path(path.relative_to(decrypted_root)) for path in targets],
        "references": references,
        "missing": sorted(set(missing)),
        "missing_build": missing_build,
        "invalid": invalid,
        "image_checks": image_checks,
        "success": not missing and not invalid and not missing_build,
    }


def print_json(payload: dict) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LF2 .dat decrypt/encrypt workflow")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    subparsers = parser.add_subparsers(dest="command", required=True)

    decrypt_parser = subparsers.add_parser("decrypt-all")
    decrypt_parser.add_argument("--origin", type=Path)
    decrypt_parser.add_argument("--out", type=Path)

    prepare_parser = subparsers.add_parser("prepare-mod-source")
    prepare_parser.add_argument("--origin", type=Path)
    prepare_parser.add_argument("--decrypted", type=Path)
    prepare_parser.add_argument("--overwrite", action="store_true")
    prepare_parser.add_argument(
        "--asset",
        action="append",
        default=[],
        help="Relative LF2 asset path to copy from origin into decrypted; can be repeated.",
    )

    asset_parser = subparsers.add_parser("prepare-assets")
    asset_parser.add_argument("assets", nargs="+")
    asset_parser.add_argument("--origin", type=Path)
    asset_parser.add_argument("--decrypted", type=Path)
    asset_parser.add_argument("--overwrite", action="store_true")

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
    manifest_parser.add_argument("--build", type=Path)

    asset_check_parser = subparsers.add_parser("validate-assets")
    asset_check_parser.add_argument("--origin", type=Path)
    asset_check_parser.add_argument("--decrypted", type=Path)
    asset_check_parser.add_argument("--build", type=Path)
    asset_check_parser.add_argument(
        "--dat",
        action="append",
        default=[],
        help="Readable .dat.txt or .dat path under decrypted to inspect; can be repeated.",
    )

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

        if args.command == "prepare-mod-source":
            origin = resolve_under_root(root, args.origin, "origin")
            decrypted = resolve_under_root(root, args.decrypted, "decrypted")
            result = prepare_mod_source(origin, decrypted, args.overwrite)
            if args.asset:
                result["assets"] = prepare_assets(origin, decrypted, args.asset, args.overwrite)
                result["success"] = result["success"] and result["assets"]["success"]
            print_json(result)
            return 0

        if args.command == "prepare-assets":
            origin = resolve_under_root(root, args.origin, "origin")
            decrypted = resolve_under_root(root, args.decrypted, "decrypted")
            print_json(prepare_assets(origin, decrypted, args.assets, args.overwrite))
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
            build = resolve_under_root(root, args.build, "build") if args.build else None
            result = validate_manifest(origin, decrypted, build)
            print_json(result)
            return 0 if result["success"] else 1

        if args.command == "validate-assets":
            origin = resolve_under_root(root, args.origin, "origin")
            decrypted = resolve_under_root(root, args.decrypted, "decrypted")
            build = resolve_under_root(root, args.build, "build") if args.build else None
            result = validate_assets(origin, decrypted, build, args.dat)
            print_json(result)
            return 0 if result["success"] else 1

    except Lf2DatError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
