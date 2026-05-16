from __future__ import annotations

import argparse
import json
import re
import struct
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath

from lf2_dat import decrypt_bytes, file_sha256, find_marker

WORKING_ENCODING = "utf-8"
TEXT_ENCODING = "big5"

DATA_FILES = ("louis.dat", "louisEX.dat", "weapon10.dat", "weapon11.dat")
REVIEW_ROOT = Path("review") / "louis-hd"

FILE_RE = re.compile(
    r"file\((?P<start>\d+)-(?P<end>\d+)\):\s+"
    r"(?P<path>.+?)\s+"
    r"w:\s+(?P<width>\d+)\s+"
    r"h:\s+(?P<height>\d+)\s+"
    r"row:\s+(?P<rows>\d+)\s+"
    r"col:\s+(?P<cols>\d+)"
)


@dataclass
class FrameMetadata:
    data_file: str
    frame_start: int
    frame_end: int
    frame_width: int
    frame_height: int
    rows: int
    columns: int


@dataclass
class AssetRecord:
    source_path: str
    source_sha256: str
    source_width: int
    source_height: int
    data_files: list[str]
    usage: list[str]
    frame_metadata: list[FrameMetadata]
    source_preview_path: str
    source_preview_sha256: str | None
    source_preview_width: int | None
    source_preview_height: int | None
    ai_preview_path: str | None
    ai_preview_sha256: str | None
    ai_preview_width: int | None
    ai_preview_height: int | None
    review_status: str
    mirror_output_path: str | None
    mirror_source_path: str | None
    mirror_source_sha256: str | None
    mirror_derivation: str | None


def posix_path(path: Path | PurePosixPath | str) -> str:
    return PurePosixPath(str(path).replace("\\", "/")).as_posix()


def read_image_dimensions(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:26]
    if header[:2] == b"BM":
        width = struct.unpack_from("<i", header, 18)[0]
        height = struct.unpack_from("<i", header, 22)[0]
        return width, abs(height)
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        width, height = struct.unpack(">II", header[16:24])
        return width, height
    raise ValueError(f"Unsupported image file: {path}")


def decode_dat_text(path: Path) -> str:
    plain = decrypt_bytes(path.read_bytes())
    offset, _marker, _suspicious = find_marker(plain)
    return plain[offset:].decode(TEXT_ENCODING, errors="replace")


def collect_references(root: Path) -> dict[str, dict]:
    references: dict[str, dict] = {}
    origin = root / "origin"

    for data_name in DATA_FILES:
        text = decode_dat_text(origin / "data" / data_name)
        in_bmp = False
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if line == "<bmp_begin>":
                in_bmp = True
                continue
            if line == "<bmp_end>":
                break
            if not in_bmp:
                continue

            if line.startswith("head:") or line.startswith("small:"):
                usage, value = line.split(":", 1)
                source_path = posix_path(value.strip())
                entry = references.setdefault(
                    source_path,
                    {"data_files": set(), "usage": set(), "frame_metadata": []},
                )
                entry["data_files"].add(data_name)
                entry["usage"].add(usage)
                continue

            match = FILE_RE.match(line)
            if not match:
                continue

            source_path = posix_path(match.group("path"))
            entry = references.setdefault(
                source_path,
                {"data_files": set(), "usage": set(), "frame_metadata": []},
            )
            entry["data_files"].add(data_name)
            entry["usage"].add("sheet")
            entry["frame_metadata"].append(
                FrameMetadata(
                    data_file=data_name,
                    frame_start=int(match.group("start")),
                    frame_end=int(match.group("end")),
                    frame_width=int(match.group("width")),
                    frame_height=int(match.group("height")),
                    rows=int(match.group("rows")),
                    columns=int(match.group("cols")),
                )
            )

    return references


def mirror_for(source: Path) -> Path | None:
    if source.stem.endswith("_mirror"):
        return None
    candidate = source.with_name(f"{source.stem}_mirror{source.suffix}")
    return candidate if candidate.exists() else None


def build_manifest(root: Path) -> dict:
    references = collect_references(root)
    origin = root / "origin"
    review_root = root / REVIEW_ROOT
    assets: list[AssetRecord] = []

    for source_posix, details in sorted(references.items()):
        source = origin / Path(source_posix)
        width, height = read_image_dimensions(source)
        preview_name = source.name.replace(".bmp", "_source_x2.png")
        preview = review_root / "source-preview" / preview_name
        ai_name = source.name.replace(".bmp", "_hd_sheet_ai.png")
        ai_preview = review_root / "ai-preview" / ai_name
        preview_exists = preview.exists()
        ai_preview_exists = ai_preview.exists()
        preview_width = None
        preview_height = None
        if preview_exists:
            preview_width, preview_height = read_image_dimensions(preview)
        ai_preview_width = None
        ai_preview_height = None
        if ai_preview_exists:
            ai_preview_width, ai_preview_height = read_image_dimensions(ai_preview)
        mirror = mirror_for(source)
        mirror_output = None
        if mirror is not None:
            mirror_output = review_root / "mirror-preview" / source.name.replace(
                ".bmp", "_mirror_hd_ai.png"
            )

        assets.append(
            AssetRecord(
                source_path=posix_path(source.relative_to(root)),
                source_sha256=file_sha256(source),
                source_width=width,
                source_height=height,
                data_files=sorted(details["data_files"]),
                usage=sorted(details["usage"]),
                frame_metadata=list(details["frame_metadata"]),
                source_preview_path=posix_path(preview.relative_to(root)),
                source_preview_sha256=file_sha256(preview) if preview_exists else None,
                source_preview_width=preview_width,
                source_preview_height=preview_height,
                ai_preview_path=posix_path(ai_preview.relative_to(root))
                if ai_preview_exists
                else None,
                ai_preview_sha256=file_sha256(ai_preview) if ai_preview_exists else None,
                ai_preview_width=ai_preview_width,
                ai_preview_height=ai_preview_height,
                review_status="ai-preview-generated"
                if ai_preview_exists
                else (
                    "source-preview-generated"
                    if preview_exists
                    else "source-preview-pending"
                ),
                mirror_output_path=posix_path(mirror_output.relative_to(root))
                if mirror_output is not None
                else None,
                mirror_source_path=posix_path(mirror.relative_to(root))
                if mirror is not None
                else None,
                mirror_source_sha256=file_sha256(mirror) if mirror is not None else None,
                mirror_derivation="horizontal-flip-after-ai-approval"
                if mirror is not None
                else None,
            )
        )

    all_source_previews_exist = all(
        asset.source_preview_sha256 is not None for asset in assets
    )
    ai_preview_count = sum(asset.ai_preview_sha256 is not None for asset in assets)

    return {
        "format": "lf2-louis-hd-review",
        "version": 1,
        "review_root": posix_path(REVIEW_ROOT),
        "status": "source-previews-generated"
        if all_source_previews_exist
        else "source-previews-pending",
        "ai_preview_count": ai_preview_count,
        "ai_outputs_are_game_ready": False,
        "data_files": list(DATA_FILES),
        "assets": [asdict(asset) for asset in assets],
    }


def prepare(root: Path) -> Path:
    review_root = root / REVIEW_ROOT
    for folder in ("source-preview", "ai-preview", "mirror-preview"):
        (review_root / folder).mkdir(parents=True, exist_ok=True)

    manifest = build_manifest(root)
    output = review_root / "manifest.json"
    output.write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding=WORKING_ENCODING
    )
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare Louis HD review staging.")
    parser.add_argument(
        "command",
        choices=("prepare",),
        help="Prepare review folders and write manifest metadata.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Workspace root. Defaults to the current working directory.",
    )
    args = parser.parse_args()

    if args.command == "prepare":
        output = prepare(args.root.resolve())
        print(f"Wrote {output}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
