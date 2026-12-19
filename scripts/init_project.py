#!/usr/bin/env python3
"""One-command OpenSpec SDD onboarding for any greenfield or brownfield project.

Dynamically discovers presets under `presets/*.yaml` and stack overlays under
`templates/agents/overlays/*.md` so private org repos can add custom presets and
overlays additively without editing this script.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT_ROOT / "templates" / "scripts"))
import sync_skills as skill_syncer  # noqa: E402

REMOTE_URL_RE = re.compile(r"^(https?://|ssh://|git://|[A-Za-z0-9._-]+@[^:/\s]+:)")


def is_remote_url(value: str) -> bool:
    return bool(REMOTE_URL_RE.match(value))


def discover_presets() -> list[str]:
    presets_dir = KIT_ROOT / "presets"
    names = sorted(p.stem for p in presets_dir.glob("*.yaml")) if presets_dir.is_dir() else []
    return names + ["standalone"]


def discover_stacks() -> list[str]:
    overlays_dir = KIT_ROOT / "templates" / "agents" / "overlays"
    names = sorted(p.stem for p in overlays_dir.glob("*.md")) if overlays_dir.is_dir() else []
    return ["none"] + names


def run_cmd(args: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["OPENSPEC_TELEMETRY"] = "0"
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def resolve_preset_source(explicit: str, allow_local: bool) -> str:
    source = explicit.strip()
    if not source and shutil.which("git"):
        res = run_cmd(["git", "-C", str(KIT_ROOT), "remote", "get-url", "origin"])
        if res.returncode == 0 and res.stdout.strip():
            source = res.stdout.strip()

    if not source:
        if allow_local:
            return str(KIT_ROOT)
        raise RuntimeError(
            f"No remote Git 'origin' found on {KIT_ROOT}, and refusing to write a "
            "machine-local preset path into openspec/config.yaml (it would break CI and teammates).\n"
            "Choose one:\n"
            "  1. Pass --preset-source <git-repo-url> for a shared team preset\n"
            "  2. Pass --preset standalone for a self-contained/solo repository\n"
            "  3. Pass --allow-local-preset only for local testing/offline evaluation"
        )

    if not is_remote_url(source) and not allow_local:
        raise RuntimeError(
            f"--preset-source '{source}' is a local path. Pass --allow-local-preset if intentional "
            "(do not commit local paths to shared repos), or use a remote Git URL / --preset standalone."
        )
    return source


def build_agents_md(stack: str) -> str:
    base_path = KIT_ROOT / "templates" / "agents" / "AGENTS.base.md"
    base_text = base_path.read_text(encoding="utf-8")
    if stack == "none":
        return base_text.rstrip() + "\n"

    overlay_path = KIT_ROOT / "templates" / "agents" / "overlays" / f"{stack}.md"
    if not overlay_path.is_file():
        raise FileNotFoundError(f"Stack overlay not found: {overlay_path}")

    kept_lines: list[str] = []
    for line in base_text.splitlines():
        if line.startswith("## Verification Harness"):
            break
        kept_lines.append(line)

    overlay_text = overlay_path.read_text(encoding="utf-8").lstrip()
    return "\n".join(kept_lines).rstrip() + "\n\n" + overlay_text.rstrip() + "\n"


def has_global_openspec_skills() -> bool:
    for root in (Path.home() / ".agents" / "skills", Path.home() / ".claude" / "skills"):
        if root.is_dir() and any(d.is_dir() and d.name.startswith("openspec") for d in root.iterdir()):
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    preset_choices = discover_presets()
    stack_choices = discover_stacks()
    default_preset = "sdd-core" if "sdd-core" in preset_choices else preset_choices[0]

    parser = argparse.ArgumentParser(
        description="One-command OpenSpec SDD onboarding for greenfield or brownfield projects."
    )
    parser.add_argument("--target", required=True, type=Path, help="Target project repository directory")
    parser.add_argument(
        "--preset",
        choices=preset_choices,
        default=default_preset,
        help=f"Workflow preset to link, or 'standalone' (available: {', '.join(preset_choices)})",
    )
    parser.add_argument(
        "--stack",
        choices=stack_choices,
        default="none",
        help=f"Optional stack overlay merged into AGENTS.md (available: {', '.join(stack_choices)})",
    )
    parser.add_argument(
        "--ci",
        choices=("none", "github", "gitlab"),
        default="none",
        help="Optional path-filtered CI validation workflow (default: none)",
    )
    parser.add_argument(
        "--skills",
        choices=("global", "project", "none"),
        default="global",
        help="Where to sync shared agentskills.io skills (default: global; use 'project' for multi-dev teams)",
    )
    parser.add_argument(
        "--tools",
        default="none",
        help="Value passed to `openspec init --tools` (default: none)",
    )
    parser.add_argument(
        "--preset-source",
        default="",
        help="Git URL for preset repo (auto-detects kit 'origin' if omitted)",
    )
    parser.add_argument(
        "--allow-local-preset",
        action="store_true",
        help="Allow linking a local filesystem preset path (for local evaluation only)",
    )
    parser.add_argument(
        "--claude-shim",
        action="store_true",
        help="Create a 1-line CLAUDE.md containing '@AGENTS.md' for Claude Code users",
    )
    parser.add_argument(
        "--also-claude",
        action="store_true",
        help="Mirror synced skills into .claude/skills alongside .agents/skills",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing openspec/config.yaml, AGENTS.md, CLAUDE.md, or CI files",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned actions without modifying files",
    )
    args = parser.parse_args(argv)

    if not shutil.which("openspec"):
        print(
            "Error: openspec CLI not found on PATH. Install it first with:\n"
            f"  python3 {KIT_ROOT / 'templates' / 'scripts' / 'install_openspec.py'}",
            file=sys.stderr,
        )
        return 1

    preset_source = ""
    if args.preset != "standalone":
        try:
            preset_source = resolve_preset_source(args.preset_source, args.allow_local_preset)
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

    target_dir: Path = args.target.expanduser()
    if target_dir.exists() and not target_dir.is_dir():
        print(f"Error: --target '{target_dir}' exists and is not a directory.", file=sys.stderr)
        return 1
    if not target_dir.exists():
        if args.dry_run:
            print(f"[DRY-RUN] Would create target directory: {target_dir}")
        else:
            target_dir.mkdir(parents=True, exist_ok=True)
    if target_dir.exists():
        target_dir = target_dir.resolve()

    print("=== OpenSpec SDD Project Setup ===")
    print(f"Target:       {target_dir}")
    print(f"Preset:       {args.preset}" + (f" (source: {preset_source})" if preset_source else ""))
    print(f"Stack:        {args.stack}")
    print(f"CI:           {args.ci}")
    print(f"SkillsScope:  {args.skills}")
    print(f"Tools:        {args.tools}")

    # 1. Initialize OpenSpec and configure preset / standalone config (idempotent without --force)
    config_path = target_dir / "openspec" / "config.yaml"
    if config_path.is_file() and not args.force:
        print("Skipping openspec/config.yaml (already exists; use --force to reset or overwrite).")
    elif args.dry_run:
        print(
            f"[DRY-RUN] Would initialize openspec/ (--tools {args.tools} --no-copilot-cloud) "
            f"and configure '{args.preset}'"
        )
    else:
        if args.force and config_path.is_file():
            config_path.unlink()
        init_cmd = ["openspec", "init", "--tools", args.tools, "--no-animation", "--no-copilot-cloud"]
        if args.force:
            init_cmd.append("--force")
        res = run_cmd(init_cmd, cwd=target_dir)
        if res.returncode != 0:
            print(f"Error: openspec init failed:\n{res.stdout}{res.stderr}", file=sys.stderr)
            return 1
        print("Initialized openspec/.")

        if args.preset == "standalone":
            shutil.copyfile(
                KIT_ROOT / "templates" / "openspec" / "config.standalone.yaml",
                config_path,
            )
            print("Installed standalone openspec/config.yaml.")
        else:
            add_res = run_cmd(["openspec", "preset", "add", args.preset, preset_source], cwd=target_dir)
            if add_res.returncode != 0:
                print(
                    f"Error: openspec preset add '{args.preset}' failed:\n{add_res.stdout}{add_res.stderr}",
                    file=sys.stderr,
                )
                return 1
            print(f"Linked OpenSpec preset '{args.preset}' from {preset_source}.")
            if not is_remote_url(preset_source):
                print(
                    f"WARN: Linked a LOCAL preset path ({preset_source}). Do not commit this path to a shared repo.",
                    file=sys.stderr,
                )
            cfg_text = config_path.read_text(encoding="utf-8")
            if not re.search(r"(?m)^context:", cfg_text):
                updated = (
                    cfg_text.rstrip()
                    + "\n\ncontext: |\n  Follow AGENTS.md for all domain guardrails and build/test commands.\n"
                )
                config_path.write_text(updated, encoding="utf-8", newline="\n")
                print("Added AGENTS.md context pointer to openspec/config.yaml.")

    # 2. Generate AGENTS.md (preserving Core Guardrails + merging optional stack overlay)
    agents_dest = target_dir / "AGENTS.md"
    if agents_dest.is_file() and not args.force:
        print("Skipping AGENTS.md (already exists; use --force to overwrite).")
        print(
            "  Tip: Ensure your existing AGENTS.md includes the Tier S/M/L rule and Spec gate:\n"
            "    - Tier S: skip OpenSpec, obey guardrails, run tests.\n"
            "    - Tier M/L: use OpenSpec (explore -> propose -> spec-check -> apply -> code-review -> archive).\n"
            "    - Spec gate: openspec validate --all --strict --json"
        )
    elif args.dry_run:
        print(f"[DRY-RUN] Would write {agents_dest} (stack: {args.stack})")
    else:
        agents_dest.write_text(build_agents_md(args.stack), encoding="utf-8", newline="\n")
        print(f"Created AGENTS.md (stack: {args.stack}).")

    # 2b. Optional CLAUDE.md shim (@AGENTS.md)
    if args.claude_shim:
        claude_dest = target_dir / "CLAUDE.md"
        if claude_dest.is_file() and not args.force:
            print("Skipping CLAUDE.md (already exists; use --force to overwrite).")
        elif args.dry_run:
            print(f"[DRY-RUN] Would write {claude_dest} (@AGENTS.md)")
        else:
            claude_dest.write_text("@AGENTS.md\n", encoding="utf-8", newline="\n")
            print("Created CLAUDE.md shim pointing to @AGENTS.md.")

    # 3. Optional CI workflow
    if args.ci == "github":
        ci_dest = target_dir / ".github" / "workflows" / "openspec-validate.yml"
        ci_src = KIT_ROOT / "templates" / "ci" / "github-actions-openspec.yml"
        if ci_dest.is_file() and not args.force:
            print(f"Skipping {ci_dest} (already exists; use --force to overwrite).")
        elif args.dry_run:
            print(f"[DRY-RUN] Would install GitHub Actions workflow -> {ci_dest}")
        else:
            ci_dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ci_src, ci_dest)
            print(f"Installed GitHub Actions workflow -> {ci_dest}")
    elif args.ci == "gitlab":
        ci_dest = target_dir / ".gitlab-ci-openspec.yml"
        ci_src = KIT_ROOT / "templates" / "ci" / "gitlab-ci-openspec.yml"
        if ci_dest.is_file() and not args.force:
            print(f"Skipping {ci_dest} (already exists; use --force to overwrite).")
        elif args.dry_run:
            print(f"[DRY-RUN] Would install GitLab CI include -> {ci_dest}")
        else:
            shutil.copyfile(ci_src, ci_dest)
            print(
                f"Installed GitLab CI template -> {ci_dest} "
                "(add 'include: [{ local: .gitlab-ci-openspec.yml }]' to .gitlab-ci.yml)"
            )

    # 4. Optional shared skills sync
    if args.skills != "none":
        skill_syncer.sync_skills(
            KIT_ROOT,
            use_global=(args.skills == "global"),
            target_dir=(target_dir / ".agents" / "skills") if args.skills == "project" else None,
            also_claude=args.also_claude,
            dry_run=args.dry_run,
        )

    # 5. Live verification + global OpenSpec runner skill sanity check
    if not args.dry_run:
        val_res = run_cmd(["openspec", "validate", "--all", "--strict", "--json"], cwd=target_dir)
        if val_res.returncode != 0:
            print(f"Error: OpenSpec strict validation failed:\n{val_res.stdout}{val_res.stderr}", file=sys.stderr)
            return 1
        lc_res = run_cmd(["openspec", "lifecycle", "actions"], cwd=target_dir)
        if lc_res.returncode != 0:
            print(f"Error: openspec lifecycle actions failed:\n{lc_res.stdout}{lc_res.stderr}", file=sys.stderr)
            return 1
        print("\n=== Verification Passed ===")
        print(lc_res.stdout.strip())

        if args.tools == "none" and not has_global_openspec_skills():
            print(
                "\nNote: No global openspec-* skills detected under ~/.agents/skills or ~/.claude/skills. "
                "If you haven't set up your AI tool yet, run once:\n"
                "  openspec init --tools <your-tool-id> --scope global"
            )

    print("\nNext steps:")
    print(f"  1. Fill in exact Build/Test commands in {target_dir / 'AGENTS.md'}")
    print("  2. Review openspec/config.yaml (add 'references:' if linking shared platform specs)")
    print("  3. Commit the Day-0 SDD scaffolding and start your first Tier M change!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
