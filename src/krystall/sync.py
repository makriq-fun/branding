"""Publish generated profiles into the four GitHub repositories.

The generator owns the source of truth; the profile repositories own a copy of
it. This module does the copy: create the repository when it does not exist,
write the README where GitHub looks for it, commit only when something changed,
push.

Layout follows GitHub's rules: a user's profile README is README.md at the root
of the profile repository, an organisation's is profile/README.md inside the
organisation's .github repository. Assets sit next to the README so relative
URLs resolve the same way in both cases.

It never touches another file in those repositories and never changes their
visibility or settings. Files this tool wrote earlier are recognised by their
colophon and removed if the layout changed.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from .config import Config, Profile, ROOT

DESCRIPTIONS = {
    "makriq/makriq": "Android network clients, Nix, and small tools for devices that were not meant to be opened",
    "makriq-fun/.github": "Organization profile for makriq-fun",
    "makriq-nix/.github": "Organization profile for makriq-nix",
    "makriq-org/.github": "Organization profile for makriq-org",
}

AUTHOR_NAME = "makriq"
AUTHOR_EMAIL = "141617622+makriq@users.noreply.github.com"
MARKER = "krystall — plate"


def _run(command: list[str], cwd: Path | None = None, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        cwd=str(cwd) if cwd else None,
        check=not capture,
        capture_output=True if capture else None,
        text=True,
    )


def _repo_exists(repo: str) -> bool:
    return _run(["gh", "repo", "view", repo], capture=True).returncode == 0


def _layout(repo: str) -> str:
    """Where GitHub looks for the profile README in this repository."""
    return "profile" if repo.endswith("/.github") else ""


def _guarded_remove(path: Path) -> bool:
    """Remove a file this tool wrote in a previous layout, and nothing else."""
    if not path.is_file():
        return False
    try:
        if MARKER not in path.read_text():
            return False
    except UnicodeDecodeError:
        return False
    path.unlink()
    return True


def sync_profile(profile: Profile, dist: Path, dry_run: bool = False) -> str:
    repo = profile.repo
    created = False
    if not _repo_exists(repo):
        if dry_run:
            return f"would create {repo}"
        _run(["gh", "repo", "create", repo, "--public", "--description", DESCRIPTIONS.get(repo, "")])
        created = True

    with tempfile.TemporaryDirectory() as tmp:
        checkout = Path(tmp) / "repo"
        clone = _run(["git", "clone", "--depth", "1", f"https://github.com/{repo}", str(checkout)], capture=True)
        if clone.returncode != 0:
            checkout.mkdir(parents=True, exist_ok=True)
            _run(["git", "init", "-b", "main"], cwd=checkout)
            _run(["git", "remote", "add", "origin", f"https://github.com/{repo}"], cwd=checkout)

        layout = _layout(repo)
        target_dir = checkout / layout if layout else checkout
        target_dir.mkdir(parents=True, exist_ok=True)
        assets = target_dir / "assets"
        assets.mkdir(exist_ok=True)

        source = dist / "profiles" / profile.slug
        shutil.copyfile(source / "README.md", target_dir / "README.md")
        for name in ("plate.svg", "plate-dark.svg"):
            shutil.copyfile(source / "assets" / name, assets / name)

        remove_root = layout and _guarded_remove(checkout / "README.md")
        if remove_root:
            stray = checkout / "assets"
            if stray.is_dir() and not any(p.suffix not in (".svg",) for p in stray.iterdir()):
                shutil.rmtree(stray)

        _run(["git", "add", "-A"], cwd=checkout)
        unchanged = _run(["git", "diff", "--cached", "--quiet"], cwd=checkout, capture=True)
        if unchanged.returncode == 0 and not created:
            return f"{repo}: unchanged"
        if dry_run:
            return f"would write {repo}"

        _run(
            [
                "git",
                "-c",
                f"user.name={AUTHOR_NAME}",
                "-c",
                f"user.email={AUTHOR_EMAIL}",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-m",
                "docs: krystall identity and profile readme",
            ],
            cwd=checkout,
        )
        branch = _run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=checkout, capture=True).stdout.strip()
        _run(["git", "push", "-u", "origin", branch], cwd=checkout)
        return f"{repo}: {'created and ' if created else ''}updated {branch}"


def sync(config: Config, dry_run: bool = False) -> int:
    dist = ROOT / "dist"
    for profile in config.profiles:
        try:
            print(sync_profile(profile, dist, dry_run))
        except subprocess.CalledProcessError as error:
            print(f"{profile.repo}: failed ({error})")
    return 0
