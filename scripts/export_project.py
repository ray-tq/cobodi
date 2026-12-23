"""Rebuild the reviewed full snapshot. Only reviewed, sanitized bytes qualify."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import re

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "scripts/phase0.sha256"
OUTPUT = "COBODI_CB-001-004D_V2_Source.zip"


def sanitize(name, data):
    content = data.decode("utf-8-sig").replace("\r\n", "\n")
    if name in ("docs/BRIEF.md", "docs/HISTORICAL_BACKTESTING.md"):
        content = re.sub(r"(?m)^(- (?:Training cycle|Goal|Coach-prescribed training plan|Critical checkpoint|Peak Long Run|Actual race result):) .+$",
                         r"\1 [đã ẩn]", content)
        content = re.sub(r"\b\d{2}/\d{2}\b(?!/)", "[mốc ẩn]", content)
    return content.encode("utf-8")


def read_safe(root, name):
    path = root
    for part in PurePosixPath(name).parts:
        path = path / part
        if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & 1024:
            raise ValueError("Linked path: " + name)
    if not path.resolve().is_relative_to(root):
        raise ValueError(name)
    return sanitize(name, path.read_bytes())


def export(root=ROOT):
    root = root.resolve()
    manifest = read_safe(root, MANIFEST)
    files = {MANIFEST: manifest}
    for line in manifest.decode().splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ((?:(?:docs|tests|scripts|knowledge|src|foundation|backend|migrations)/)*[A-Za-z0-9_-]+\.(?:md|py|sql)|docs/coros-tools\.txt|requirements\.txt|web/(?:app/(?:\[page\]/)?|public/)?[a-zA-Z0-9_.-]+\.(?:ts|tsx|mjs|js|css|json|svg))", line)
        if not match:
            raise ValueError("Invalid manifest entry")
        digest, name = match.groups()
        data = read_safe(root, name)
        if name in files or sha256(data).hexdigest() != digest:
            raise ValueError("Review required: " + name)
        files[name] = data
    if not {"docs/BRIEF.md", "docs/PHASE_0_EVIDENCE.md", "docs/REQUIREMENT_TRACEABILITY.md",
            "docs/PROJECT_STATUS.md", "scripts/export_project.py", "verify.py", "docs/schema.sql"} <= files.keys():
        raise ValueError("Incomplete manifest")
    folder = root / "exports"
    folder.mkdir(exist_ok=True)
    if folder.is_symlink() or folder.resolve() != folder:
        raise ValueError("Unsafe output directory")
    target = folder / OUTPUT
    with NamedTemporaryFile(dir=folder, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        with ZipFile(path, "w") as archive:
            for name, data in sorted(files.items()):
                archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
        with ZipFile(path) as archive:
            if archive.testzip() or archive.namelist() != sorted(files) or any(
                    archive.read(key) != value for key, value in files.items()):
                raise ValueError("Archive verification failed")
        path.replace(target)
    finally:
        path.unlink(missing_ok=True)
    print(len(files), "files", sha256(target.read_bytes()).hexdigest(), target)
    return target


if __name__ == "__main__":
    export()



