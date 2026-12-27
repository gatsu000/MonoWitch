# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage and verify a complete set of changes before publishing any of it."""
import fcntl
import hashlib
import json
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def exclusive(home):
    """Share a nonblocking advisory lock with the session helpers, without a lock file."""
    fd = os.open(home, os.O_DIRECTORY)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another Mono Witch operation is running") from None
        yield
    finally:
        os.close(fd)


def fingerprint(root: Path) -> str:
    """Include package membership, file contents, permissions and icon aliases."""
    digest = hashlib.sha256()
    for path in [root, *sorted(root.rglob("*"))]:
        stat = path.lstat()
        digest.update(os.fsencode(path.relative_to(root)) + b"\0")
        digest.update(f"{stat.st_mode}:".encode())
        if path.is_symlink():
            digest.update(os.fsencode(path.readlink()) + b"\0")
        elif path.is_file():
            digest.update(f"{stat.st_size}:".encode())
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
        elif not path.is_dir():
            raise ValueError(f"Unexpected file type: {path}")
    return digest.hexdigest()


def copy_artifact(source: Path, destination: Path):
    if source.is_dir():
        shutil.copytree(source, destination, symlinks=True)
    else:
        shutil.copy2(source, destination)


def preserve_conflicts(paths, state):
    backup = Path(tempfile.mkdtemp(prefix="replaced-", dir=state))
    print(f"Previous copies: {backup}")
    for path in paths:
        destination = backup / path.relative_to("/")
        destination.parent.mkdir(parents=True, exist_ok=True)
        copy_artifact(path, destination)


def publish(changes: dict[Path, Path | None]):
    """Prepare on each target filesystem. Keep old copies until the last rename."""
    slots = {}
    moved = []
    committed = False
    try:
        for target, source in changes.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            slot = Path(tempfile.mkdtemp(prefix=".monowitch-", dir=target.parent))
            slots[target] = slot
            if source is not None:
                copy_artifact(source, slot / "new")
        for target, slot in slots.items():
            if target.exists():
                target.rename(slot / "old")
            moved.append(target)
            if changes[target] is not None:
                (slot / "new").rename(target)
        committed = True
    except BaseException:
        for target in reversed(moved):
            slot = slots[target]
            if target.exists():
                target.rename(slot / "new")
            if (slot / "old").exists():
                (slot / "old").rename(target)
        raise
    finally:
        for slot in slots.values():
            # Never clean up a displaced original if rollback itself failed.
            if (slot / "old").exists() and not committed:
                print(f"Recovery copy: {slot / 'old'}")
            else:
                shutil.rmtree(slot, ignore_errors=True)


def load_receipt(path: Path):
    if path.is_symlink():
        raise ValueError(f"Refusing symlink: {path}")
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
        raise ValueError(f"Invalid installation record: {path}")
    return {Path(key): value for key, value in data.items()}


def install(builders, receipt, old, validate, *, dry_run=False, replace=False):
    updated = old.copy()
    changes = {}
    conflicts = []
    with tempfile.TemporaryDirectory(prefix="monowitch-") as tmp:
        for i, (target, build) in enumerate(builders.items()):
            # Large unmodified media can be streamed directly into the publishing slot.
            if isinstance(build, Path):
                staged = build.resolve(strict=True)
            else:
                staged = Path(tmp) / str(i) / target.name
                staged.parent.mkdir()
                build(staged)
            validate(target, staged)
            if target.exists() and target.is_dir() != staged.is_dir():
                raise ValueError(f"Unexpected destination type: {target}")
            expected = fingerprint(staged)
            current = fingerprint(target) if target.exists() else None
            if current == expected:
                action = "unchanged" if target in old else "adopt identical"
            else:
                changes[target] = staged
                action = "update" if current else "install"
                if current and current != old.get(target):
                    conflicts.append(target)
                    action = "back up and replace" if replace else "conflict"
            print(f"{action}: {target}")
            updated[target] = expected
        if conflicts and not replace:
            raise ValueError("Local or untracked files differ. Review conflicts before using --replace.")
        if updated != old:
            record = Path(tmp) / "install.json"
            record.write_text(json.dumps({str(k): v for k, v in updated.items()}, indent=2, sort_keys=True) + "\n")
            record.chmod(0o600)
            changes[receipt] = record
        if not dry_run:
            if conflicts:
                receipt.parent.mkdir(parents=True, exist_ok=True)
                preserve_conflicts(conflicts, receipt.parent)
            publish(changes)


def uninstall(receipt, allowed, dry_run):
    record = load_receipt(receipt)
    if not record:
        raise ValueError("No installation record. Install first to register identical legacy packages.")
    changes = {}
    for target, expected in record.items():
        if not allowed(target):
            raise ValueError(f"Unexpected installation path: {target}")
        if target.exists():
            if fingerprint(target) != expected:
                raise ValueError(f"Modified since installation, refusing removal: {target}")
            print(f"remove: {target}")
            changes[target] = None
    changes[receipt] = None
    if not dry_run:
        publish(changes)
