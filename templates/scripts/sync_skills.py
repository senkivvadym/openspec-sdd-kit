#!/usr/bin/env python3
"""Sync agentskills.io-compliant skills from a local openspec-sdd-kit checkout or
a remote Git repository (--repo / --ref) into global (~/.agents/skills) or
project-local (.agents/skills) directories.
Optionally mirrors into .claude/skills (--also-claude) for Claude Code teams.
Never modifies OpenSpec's own openspec-* skills or unrelated user skills.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def default_source_dir() -> Path:
    resolved = Path(__file__).resolve()
    if len(resolved.parents) >= 3 and (resolved.parents[2] / "skills").is_dir():
        return resolved.parents[2]
    return Path.cwd()


def detect_kit_rev(source_dir: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(source_dir), "describe", "--tags", "--always", "--dirty"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except OSError:
        pass
    return "unknown"


def fetch_remote_source(repo_url: str, ref: str, tmp_dir: Path) -> Path:
    """Shallow-clone a kit Git repo (at an optional tag, branch, or SHA) into tmp_dir."""
    if not shutil.which("git"):
        raise RuntimeError("git is required when using --repo.")

    clone_dir = tmp_dir / "kit"
    if not ref:
        res = subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, str(clone_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"git clone failed:\n{res.stdout}{res.stderr}")
        return clone_dir

    # Initialize + shallow fetch works for tags, branches, and full commit SHAs
    clone_dir.mkdir(parents=True, exist_ok=True)
    for cmd in (
        ["git", "-C", str(clone_dir), "init", "-q"],
        ["git", "-C", str(clone_dir), "remote", "add", "origin", repo_url],
        ["git", "-C", str(clone_dir), "fetch", "--depth", "1", "origin", ref],
        ["git", "-C", str(clone_dir), "checkout", "-q", "FETCH_HEAD"],
    ):
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"Failed to fetch ref '{ref}' from '{repo_url}':\n{res.stdout}{res.stderr}")
    return clone_dir


def resolve_dest_roots(
    *,
    use_global: bool,
    target_dir: Path | None,
    also_claude: bool,
) -> list[Path]:
    if use_global and target_dir is not None:
        raise ValueError("Specify either --global or --target, not both.")

    if use_global:
        roots = [Path.home() / ".agents" / "skills"]
        if also_claude:
            roots.append(Path.home() / ".claude" / "skills")
        return roots

    if target_dir is not None:
        roots = [target_dir]
        if also_claude:
            if target_dir.name != "skills" or target_dir.parent.name != ".agents":
                raise ValueError(
                    "--also-claude with --target requires --target to end with '.agents/skills' "
                    f"(got: {target_dir}) so sibling '.claude/skills' stays inside the same repo."
                )
            roots.append(target_dir.parent.parent / ".claude" / "skills")
        return roots

    cwd = Path.cwd()
    roots = [cwd / ".agents" / "skills"]
    if also_claude:
        roots.append(cwd / ".claude" / "skills")
    return roots


def sync_skills(
    source_dir: Path,
    *,
    use_global: bool = False,
    target_dir: Path | None = None,
    also_claude: bool = False,
    dry_run: bool = False,
    rev_override: str = "",
) -> int:
    skills_root = source_dir / "skills"
    if not skills_root.is_dir():
        raise FileNotFoundError(f"Skills directory not found at: {skills_root}")

    skill_dirs = sorted(
        d for d in skills_root.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()
    )
    if not skill_dirs:
        raise RuntimeError(f"No valid skills (folders containing SKILL.md) found under {skills_root}")

    dest_roots = resolve_dest_roots(
        use_global=use_global,
        target_dir=target_dir,
        also_claude=also_claude,
    )

    source_rev = rev_override or detect_kit_rev(source_dir)
    print(f"Source: {skills_root} (rev: {source_rev})")

    synced = 0
    for dest_root in dest_roots:
        print(f"Target: {dest_root}")
        if not dry_run:
            dest_root.mkdir(parents=True, exist_ok=True)

        for skill_dir in skill_dirs:
            name = skill_dir.name
            if name.startswith("openspec"):
                print(f"WARN: skipping reserved OpenSpec skill name: {name}", file=sys.stderr)
                continue
            dest = dest_root / name
            if dry_run:
                print(f"[DRY-RUN] Would sync skill '{name}' -> {dest}")
            else:
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(skill_dir, dest)
                (dest / ".kit-version").write_text(f"{source_rev}\n", encoding="utf-8", newline="\n")
                print(f"Synced skill '{name}' -> {dest}")
            synced += 1

    return synced


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sync agentskills.io-compliant kit skills to global or project skill dirs."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=None,
        help="Local openspec-sdd-kit repository root (default: auto-detected from script location)",
    )
    parser.add_argument(
        "--repo",
        default="",
        help="Remote Git URL of the kit repo (clones shallowly into a temp dir; no local clone needed)",
    )
    parser.add_argument(
        "--ref",
        default="",
        help="Git tag, branch, or commit SHA to fetch when using --repo (default: remote HEAD)",
    )
    parser.add_argument(
        "--global",
        dest="use_global",
        action="store_true",
        help="Sync into ~/.agents/skills (instead of current/target repo)",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Explicit destination directory (e.g., <repo>/.agents/skills)",
    )
    parser.add_argument(
        "--also-claude",
        action="store_true",
        help="Also mirror skills into .claude/skills alongside .agents/skills",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned copies without writing files",
    )
    args = parser.parse_args(argv)

    try:
        if args.repo and args.source is not None:
            raise ValueError("Specify either --source or --repo, not both.")
        if args.ref and not args.repo:
            raise ValueError("--ref requires --repo.")

        target_dir = args.target.expanduser().resolve() if args.target else None

        if args.repo:
            with tempfile.TemporaryDirectory(prefix="openspec-skills-sync-") as tmp:
                fetched = fetch_remote_source(args.repo, args.ref, Path(tmp))
                rev = args.ref or detect_kit_rev(fetched)
                sync_skills(
                    fetched,
                    use_global=args.use_global,
                    target_dir=target_dir,
                    also_claude=args.also_claude,
                    dry_run=args.dry_run,
                    rev_override=rev,
                )
        else:
            src = args.source.expanduser().resolve() if args.source else default_source_dir()
            sync_skills(
                src,
                use_global=args.use_global,
                target_dir=target_dir,
                also_claude=args.also_claude,
                dry_run=args.dry_run,
            )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
