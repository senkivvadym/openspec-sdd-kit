#!/usr/bin/env python3
"""Cross-platform verification suite for openspec-sdd-kit.

Checks:
1. agentskills.io compliance for every skills/*/SKILL.md (frontmatter, naming,
   length limits, line budget, relative links).
2. Live OpenSpec CLI validation for every presets/*.yaml and config.standalone.yaml
   (init, preset add, validate --strict, validate --archived, lifecycle actions
   presence, new change, instructions apply, and sdd-core/standalone parity).
3. Pinned OpenSpec CLI version parity across docs, scripts, and CI templates.
4. Python syntax checking via ast.parse (zero __pycache__ pollution) and LF-only hygiene.
5. Dry-run and safety-guard smoke tests for sync_skills.py.
6. Guard, E2E (SWE, Non-SW, --local stealth, --with-templates), in-repo/submodule
   family preset path, no---force idempotency, and --force preset-switch tests
   for init_project.py.
"""

from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSION = "v2.4.1"
YAML_WARN_RE = re.compile(r"ignoring this artifact's rules|ignoring this operation's guidance")

EXPECTED_ACTIONS_BY_PRESET: dict[str, tuple[str, ...]] = {
    "sdd-core": ("spec-check", "run-tests", "code-review"),
    "sdd-strict": ("spec-check", "run-tests", "code-review", "final-check"),
    "sdd-non-sw": ("spec-check", "rubric-check", "non-sw-review", "final-check"),
}

PINNED_FILES = (
    "README.md",
    "AGENTS.md",
    "docs/OPENSPEC_PLAYBOOK.md",
    "docs/AGENT_SKILLS_GUIDE.md",
    "scripts/init_project.py",
    "templates/ci/github-actions-openspec.yml",
    "templates/ci/gitlab-ci-openspec.yml",
    ".github/workflows/validate-kit.yml",
)


def run_cmd(args: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["OPENSPEC_TELEMETRY"] = "0"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def validate_skills(failures: list[str]) -> None:
    print("=== 1. Validating agentskills.io skills ===")
    skills_root = REPO_ROOT / "skills"
    skill_dirs = sorted(d for d in skills_root.iterdir() if d.is_dir())
    if not skill_dirs:
        failures.append(f"No skill directories found under {skills_root}")
        return

    for skill_dir in skill_dirs:
        folder = skill_dir.name
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            failures.append(f"Skill directory '{folder}' is missing SKILL.md")
            continue

        lines = skill_file.read_text(encoding="utf-8").splitlines()
        if len(lines) < 3 or lines[0].strip() != "---":
            failures.append(f"{folder}/SKILL.md: missing opening YAML frontmatter '---'")
            continue
        try:
            end_idx = lines.index("---", 1)
        except ValueError:
            failures.append(f"{folder}/SKILL.md: missing closing YAML frontmatter '---'")
            continue

        fm = lines[1:end_idx]
        body = lines[end_idx + 1 :]
        name: str | None = None
        desc: str | None = None

        i = 0
        while i < len(fm):
            m_name = re.match(r"^name:\s*(.+)$", fm[i])
            if m_name:
                name = m_name.group(1).strip().strip('"').strip("'")
            m_desc = re.match(r"^description:\s*(.*)$", fm[i])
            if m_desc:
                val = m_desc.group(1).strip()
                if val in ("|", ">", "|-", ">-", "|+", ">+"):
                    parts: list[str] = []
                    j = i + 1
                    while j < len(fm) and re.match(r"^\s+", fm[j]):
                        parts.append(fm[j].strip())
                        j += 1
                    desc = " ".join(parts).strip()
                    i = j - 1
                else:
                    desc = val.strip('"').strip("'")
            i += 1

        err_before = len(failures)
        if not name:
            failures.append(f"{folder}/SKILL.md: missing required 'name' field")
        else:
            if name != folder:
                failures.append(f"{folder}/SKILL.md: name '{name}' != folder '{folder}'")
            if len(name) > 64 or not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name):
                failures.append(f"{folder}/SKILL.md: invalid agentskills.io name '{name}'")

        if not desc:
            failures.append(f"{folder}/SKILL.md: missing required 'description' field")
        elif len(desc) > 1024:
            failures.append(f"{folder}/SKILL.md: description exceeds 1024 chars ({len(desc)})")

        if len(body) > 500:
            failures.append(f"{folder}/SKILL.md: body exceeds 500 lines ({len(body)})")

        for raw_rel in re.findall(r"\]\(((?:references|scripts|assets)/[^)]+)\)", "\n".join(body)):
            rel = raw_rel.split("#", 1)[0]
            if not (skill_dir / rel).exists():
                failures.append(f"{folder}/SKILL.md: broken relative link '{raw_rel}'")

        if len(failures) == err_before:
            print(f"  OK skill: {folder} ({len(body)} body lines, desc {len(desc or '')} chars)")


def _normalize_core_yaml(path: Path) -> str:
    """Strip leading comment lines and the standalone `context:` block for parity comparison."""
    lines = path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    skip_context = False
    for line in lines:
        if line.lstrip().startswith("#"):
            continue
        if re.match(r"^context:\s*", line):
            skip_context = True
            continue
        if skip_context:
            if line == "" or line.startswith(" "):
                continue
            skip_context = False
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out).strip())


def _check_openspec_project(
    tmp_dir: Path,
    label: str,
    failures: list[str],
    *,
    expected_actions: tuple[str, ...] = (),
) -> bool:
    val = run_cmd(["openspec", "validate", "--all", "--strict", "--json"], cwd=tmp_dir)
    arc = run_cmd(["openspec", "validate", "--all", "--strict", "--archived", "--json"], cwd=tmp_dir)
    lc = run_cmd(["openspec", "lifecycle", "actions"], cwd=tmp_dir)
    new_chg = run_cmd(["openspec", "new", "change", "verify-smoke"], cwd=tmp_dir)
    inst = run_cmd(["openspec", "instructions", "apply", "--change", "verify-smoke", "--json"], cwd=tmp_dir)
    combined = "\n".join([lc.stdout, lc.stderr, new_chg.stdout, new_chg.stderr, inst.stdout, inst.stderr])

    if (
        val.returncode != 0
        or arc.returncode != 0
        or lc.returncode != 0
        or new_chg.returncode != 0
        or inst.returncode != 0
        or YAML_WARN_RE.search(combined)
    ):
        failures.append(f"{label}: OpenSpec check failed:\n{val.stdout}{val.stderr}\n{combined}")
        return False

    if expected_actions:
        missing_actions = [a for a in expected_actions if a not in lc.stdout]
        if missing_actions:
            failures.append(f"{label}: missing expected lifecycle actions in output: {', '.join(missing_actions)}")
            return False

    return True


def validate_openspec_configs(failures: list[str]) -> None:
    print("\n=== 2. Validating OpenSpec presets & standalone config ===")
    if not shutil.which("openspec"):
        failures.append("openspec CLI not found on PATH")
        return

    ver = run_cmd(["openspec", "--version"])
    print(f"  OpenSpec CLI: {ver.stdout.strip()}")

    preset_files = sorted((REPO_ROOT / "presets").glob("*.yaml"))
    if not preset_files:
        failures.append("No preset YAML files found under presets/")

    for pf in preset_files:
        preset_name = pf.stem
        with tempfile.TemporaryDirectory(prefix=f"openspec-verify-{preset_name}-") as tmp:
            tmp_dir = Path(tmp)
            init = run_cmd(
                ["openspec", "init", "--tools", "none", "--no-animation", "--no-copilot-cloud"],
                cwd=tmp_dir,
            )
            if init.returncode != 0:
                failures.append(f"preset '{preset_name}': openspec init failed:\n{init.stdout}{init.stderr}")
                continue
            add = run_cmd(["openspec", "preset", "add", preset_name, str(REPO_ROOT)], cwd=tmp_dir)
            if add.returncode != 0:
                failures.append(f"preset '{preset_name}': openspec preset add failed:\n{add.stdout}{add.stderr}")
                continue
            expected_actions = EXPECTED_ACTIONS_BY_PRESET.get(preset_name, ())
            if _check_openspec_project(tmp_dir, f"preset '{preset_name}'", failures, expected_actions=expected_actions):
                print(f"  OK preset: {preset_name}")

    standalone_path = REPO_ROOT / "templates" / "openspec" / "config.standalone.yaml"
    with tempfile.TemporaryDirectory(prefix="openspec-verify-standalone-") as tmp:
        tmp_dir = Path(tmp)
        init = run_cmd(
            ["openspec", "init", "--tools", "none", "--no-animation", "--no-copilot-cloud"],
            cwd=tmp_dir,
        )
        if init.returncode != 0:
            failures.append(f"config.standalone.yaml: openspec init failed:\n{init.stdout}{init.stderr}")
        else:
            shutil.copyfile(standalone_path, tmp_dir / "openspec" / "config.yaml")
            if _check_openspec_project(
                tmp_dir,
                "config.standalone.yaml",
                failures,
                expected_actions=EXPECTED_ACTIONS_BY_PRESET["sdd-core"],
            ):
                print("  OK template: config.standalone.yaml")

    core_path = REPO_ROOT / "presets" / "sdd-core.yaml"
    if core_path.is_file() and standalone_path.is_file():
        if _normalize_core_yaml(core_path) != _normalize_core_yaml(standalone_path):
            failures.append("presets/sdd-core.yaml and templates/openspec/config.standalone.yaml have drifted")
        else:
            print("  OK parity: sdd-core.yaml == config.standalone.yaml")


def validate_version_and_python_hygiene(failures: list[str]) -> None:
    print(f"\n=== 3. Checking version-pin parity ({EXPECTED_VERSION}) & Python hygiene ===")
    pin_ok = True
    for rel in PINNED_FILES:
        abs_path = REPO_ROOT / rel
        if not abs_path.is_file():
            failures.append(f"Pinned-version file missing: {rel}")
            pin_ok = False
            continue
        if EXPECTED_VERSION not in abs_path.read_text(encoding="utf-8"):
            failures.append(f"{rel} does not reference pinned OpenSpec version '{EXPECTED_VERSION}'")
            pin_ok = False
    if pin_ok:
        print(f"  OK version pin: {EXPECTED_VERSION} synchronized across {len(PINNED_FILES)} files")

    py_files = sorted(p for p in REPO_ROOT.rglob("*.py") if ".git" not in p.parts)
    py_ok = True
    for pyf in py_files:
        raw = pyf.read_bytes()
        if b"\r" in raw:
            failures.append(f"CRLF detected in Python script: {pyf.relative_to(REPO_ROOT)}")
            py_ok = False
        try:
            ast.parse(raw.decode("utf-8"), filename=str(pyf))
        except SyntaxError as exc:
            failures.append(f"Python syntax error in {pyf.relative_to(REPO_ROOT)}: {exc}")
            py_ok = False
    if py_ok:
        print(f"  OK Python scripts: {len(py_files)} script(s) parsed cleanly and are LF-only")


def smoke_test_scripts(failures: list[str]) -> None:
    print("\n=== 4. Smoke-testing sync_skills.py ===")
    sync_script = str(REPO_ROOT / "templates" / "scripts" / "sync_skills.py")
    with tempfile.TemporaryDirectory(prefix="unused-skills-") as tmp:
        sync = run_cmd(
            [
                sys.executable,
                sync_script,
                "--source",
                str(REPO_ROOT),
                "--target",
                str(Path(tmp) / ".agents" / "skills"),
                "--dry-run",
            ]
        )
        if sync.returncode != 0 or "[DRY-RUN]" not in sync.stdout or "sdd-change-review" not in sync.stdout:
            failures.append(f"sync_skills.py --dry-run failed:\n{sync.stdout}{sync.stderr}")
        else:
            print("  OK script: sync_skills.py (--dry-run --target)")

        bad = run_cmd(
            [
                sys.executable,
                sync_script,
                "--source",
                str(REPO_ROOT),
                "--global",
                "--target",
                str(Path(tmp) / "custom-dir"),
                "--dry-run",
            ]
        )
        if bad.returncode == 0:
            failures.append("sync_skills.py allowed --global together with --target")
        else:
            print("  OK guard: sync_skills.py rejects --global together with --target")


def test_init_project(failures: list[str]) -> None:
    print("\n=== 5. Testing scripts/init_project.py (guard + E2E + family/submodule + non-sw + --local + idempotency) ===")
    init_script = str(REPO_ROOT / "scripts" / "init_project.py")

    # 5a. Safety guard: local preset source without --allow-local-preset must fail
    with tempfile.TemporaryDirectory(prefix="openspec-init-guard-") as tmp:
        guard = run_cmd(
            [
                sys.executable,
                init_script,
                "--target",
                tmp,
                "--preset",
                "sdd-core",
                "--preset-source",
                str(REPO_ROOT),
                "--dry-run",
            ]
        )
        if guard.returncode == 0:
            failures.append("init_project.py allowed a local --preset-source without --allow-local-preset")
        else:
            print("  OK guard: init_project.py blocks accidental local --preset-source")

    # 5b. Full E2E + no-BOM + Core Guardrails + Workflow Overrides + skills + templates + tool neutrality
    with tempfile.TemporaryDirectory(prefix="openspec-init-e2e-") as tmp:
        tmp_proj = Path(tmp)
        e2e = run_cmd(
            [
                sys.executable,
                init_script,
                "--target",
                str(tmp_proj),
                "--preset",
                "sdd-strict",
                "--preset-source",
                str(REPO_ROOT),
                "--allow-local-preset",
                "--ci",
                "github",
                "--skills",
                "project",
                "--with-templates",
            ]
        )
        if e2e.returncode != 0:
            failures.append(f"init_project.py E2E failed:\n{e2e.stdout}{e2e.stderr}")
            return

        expected_files = (
            "openspec/config.yaml",
            "AGENTS.md",
            ".github/workflows/openspec-validate.yml",
            "openspec/templates/legacy-baseline-spec.template.md",
            "openspec/templates/eval-rubric.template.md",
            "openspec/templates/handoff-progress.template.md",
            "openspec/templates/adr.template.md",
            ".agents/skills/sdd-change-review/SKILL.md",
            ".agents/skills/sdd-change-review/.kit-version",
            ".agents/skills/spec-drift-check/SKILL.md",
            ".agents/skills/session-handoff/SKILL.md",
            ".agents/skills/bootstrap-agents/SKILL.md",
            ".agents/skills/non-sw-review/SKILL.md",
        )
        missing = [rel for rel in expected_files if not (tmp_proj / rel).is_file()]
        if missing:
            failures.append(f"init_project.py missing expected files: {', '.join(missing)}")
            return

        # Tool neutrality: onboarding must never generate agent-tool-specific files.
        tool_specific = sorted(
            str(p.relative_to(tmp_proj))
            for p in tmp_proj.iterdir()
            if p.name not in {".git", ".github", ".agents", "openspec", "AGENTS.md"}
        )
        if tool_specific:
            failures.append(f"init_project.py created unexpected top-level files: {', '.join(tool_specific)}")
            return

        agents_bytes = (tmp_proj / "AGENTS.md").read_bytes()
        agents_txt = agents_bytes.decode("utf-8")
        cfg_txt = (tmp_proj / "openspec" / "config.yaml").read_text(encoding="utf-8")

        if agents_bytes.startswith(b"\xef\xbb\xbf"):
            failures.append("init_project.py wrote UTF-8 BOM to AGENTS.md")
            return
        if (
            "Workflow Sizing" not in agents_txt
            or "Core Guardrails" not in agents_txt
            or "Workflow Overrides" not in agents_txt
            or agents_txt.count("## Verification Harness") != 1
        ):
            failures.append("init_project.py did not write the base AGENTS.md cleanly")
            return
        if "sdd-strict" not in cfg_txt or not re.search(r"(?m)^context:", cfg_txt):
            failures.append("init_project.py did not link sdd-strict + context pointer in openspec/config.yaml")
            return

        print("  OK E2E: init_project.py (sdd-strict + github CI + templates + 5 skills, tool-neutral)")

        # 5b2. Family preset from a folder inside the target repo (e.g. a submodule): stored repo-relative
        with tempfile.TemporaryDirectory(prefix="openspec-init-inrepo-") as tmp2:
            fam_proj = Path(tmp2)
            fam_presets = fam_proj / "sdd" / "fam" / "presets"
            fam_presets.mkdir(parents=True)
            shutil.copyfile(REPO_ROOT / "presets" / "sdd-strict.yaml", fam_presets / "fam.yaml")
            inrepo = run_cmd(
                [
                    sys.executable,
                    init_script,
                    "--target",
                    str(fam_proj),
                    "--preset",
                    "fam",
                    "--preset-source",
                    "sdd/fam",
                    "--skills",
                    "none",
                ]
            )
            fam_cfg = (fam_proj / "openspec" / "config.yaml").read_text(encoding="utf-8") if inrepo.returncode == 0 else ""
            if inrepo.returncode != 0 or "path: ../sdd/fam" not in fam_cfg or tmp2 in fam_cfg:
                failures.append(f"init_project.py in-repo preset path failed:\n{inrepo.stdout}{inrepo.stderr}\n{fam_cfg}")
                return
            print("  OK in-repo preset: init_project.py links a family preset folder as a repo-relative path")
            plain_ci = run_cmd(
                [sys.executable, init_script, "--target", str(fam_proj), "--preset", "fam",
                 "--preset-source", "sdd/fam", "--skills", "none", "--ci", "github", "--force"]
            )
            plain_wf = fam_proj / ".github" / "workflows" / "openspec-validate.yml"
            if plain_ci.returncode != 0 or "\n        with:\n          submodules: true" in plain_wf.read_text(encoding="utf-8"):
                failures.append(f"init_project.py enabled submodule checkout for a plain in-repo folder:\n{plain_ci.stdout}{plain_ci.stderr}")
                return

            # 5b3. Preset inside a submodule (.gitmodules entry): CI must check out submodules
            (fam_proj / ".gitmodules").write_text('[submodule "fam"]\n\tpath = sdd/fam\n\turl = ../fam.git\n', encoding="utf-8")
            for kind, wf_rel, needle in (
                ("github", ".github/workflows/openspec-validate.yml", "\n        with:\n          submodules: true"),
                ("gitlab", ".gitlab-ci-openspec.yml", "\n    GIT_SUBMODULE_STRATEGY: recursive"),
            ):
                sub_ci = run_cmd(
                    [sys.executable, init_script, "--target", str(fam_proj), "--preset", "fam",
                     "--preset-source", "sdd/fam", "--skills", "none", "--ci", kind, "--force"]
                )
                wf_text = (fam_proj / wf_rel).read_text(encoding="utf-8") if sub_ci.returncode == 0 else ""
                if sub_ci.returncode != 0 or needle not in wf_text or "submodule sdd/fam" not in wf_text:
                    failures.append(f"init_project.py did not enable {kind} submodule checkout:\n{sub_ci.stdout}{sub_ci.stderr}\n{wf_text}")
                    return
            print("  OK submodule preset: CI checks out submodules only when the preset lives in one (github + gitlab)")

        # 5c. Idempotency: re-running without --force must NOT mutate config.yaml or AGENTS.md
        sentinel = "# CUSTOM_USER_SENTINEL"
        with (tmp_proj / "openspec" / "config.yaml").open("a", encoding="utf-8") as fh:
            fh.write(f"\n{sentinel}\n")
        with (tmp_proj / "AGENTS.md").open("a", encoding="utf-8") as fh:
            fh.write(f"\n{sentinel}\n")

        rerun = run_cmd(
            [
                sys.executable,
                init_script,
                "--target",
                str(tmp_proj),
                "--preset",
                "standalone",
                "--skills",
                "none",
            ]
        )
        cfg_after = (tmp_proj / "openspec" / "config.yaml").read_text(encoding="utf-8")
        agents_after = (tmp_proj / "AGENTS.md").read_text(encoding="utf-8")
        if rerun.returncode != 0 or sentinel not in cfg_after or sentinel not in agents_after:
            failures.append("init_project.py mutated existing config.yaml or AGENTS.md without --force")
            return
        print("  OK idempotency: re-running init_project.py without --force preserves existing files")

        # 5d. --force preset switch: switching standalone -> sdd-core must cleanly replace config.yaml
        forced_standalone = run_cmd(
            [
                sys.executable,
                init_script,
                "--target",
                str(tmp_proj),
                "--preset",
                "standalone",
                "--skills",
                "none",
                "--force",
            ]
        )
        forced_core = run_cmd(
            [
                sys.executable,
                init_script,
                "--target",
                str(tmp_proj),
                "--preset",
                "sdd-core",
                "--preset-source",
                str(REPO_ROOT),
                "--allow-local-preset",
                "--skills",
                "none",
                "--force",
            ]
        )
        cfg_switched = (tmp_proj / "openspec" / "config.yaml").read_text(encoding="utf-8")
        if (
            forced_standalone.returncode != 0
            or forced_core.returncode != 0
            or "sdd-core" not in cfg_switched
            or "sdd-strict" in cfg_switched
            or "lifecycle:" in cfg_switched
        ):
            failures.append(f"init_project.py --force failed to cleanly reset openspec/config.yaml:\n{cfg_switched}")
        else:
            print("  OK --force: preset switch cleanly resets openspec/config.yaml")

    # 5e. Non-SW workspace onboarding (sdd-non-sw -> sources/deliverables/evals + AGENTS.non-sw.md)
    with tempfile.TemporaryDirectory(prefix="openspec-init-nonsw-") as tmp:
        tmp_nonsw = Path(tmp)
        nonsw = run_cmd(
            [
                sys.executable,
                init_script,
                "--target",
                str(tmp_nonsw),
                "--preset",
                "sdd-non-sw",
                "--preset-source",
                str(REPO_ROOT),
                "--allow-local-preset",
                "--skills",
                "none",
            ]
        )
        if nonsw.returncode != 0:
            failures.append(f"init_project.py sdd-non-sw E2E failed:\n{nonsw.stdout}{nonsw.stderr}")
        else:
            agents_txt = (tmp_nonsw / "AGENTS.md").read_text(encoding="utf-8")
            cfg_txt = (tmp_nonsw / "openspec" / "config.yaml").read_text(encoding="utf-8")
            if (
                not (tmp_nonsw / "sources").is_dir()
                or not (tmp_nonsw / "deliverables").is_dir()
                or not (tmp_nonsw / "evals" / "eval-rubric.template.md").is_file()
                or "[DATA GAP:" not in agents_txt
                or "sdd-non-sw" not in cfg_txt
            ):
                failures.append("init_project.py sdd-non-sw did not scaffold workspace cleanly")
            else:
                print("  OK E2E (Non-SW): sdd-non-sw + sources/deliverables/evals + AGENTS.non-sw.md")

    # 5f. --local stealth corporate mode (.git/info/exclude, zero git status noise)
    if shutil.which("git"):
        with tempfile.TemporaryDirectory(prefix="openspec-init-stealth-") as tmp:
            tmp_stealth = Path(tmp)
            run_cmd(["git", "init", "-q"], cwd=tmp_stealth)
            stealth = run_cmd(
                [
                    sys.executable,
                    init_script,
                    "--target",
                    str(tmp_stealth),
                    "--preset",
                    "standalone",
                    "--ci",
                    "github",
                    "--skills",
                    "project",
                    "--local",
                ]
            )
            exclude_txt = (tmp_stealth / ".git" / "info" / "exclude").read_text(encoding="utf-8")
            git_st = run_cmd(["git", "status", "--porcelain"], cwd=tmp_stealth)
            if (
                stealth.returncode != 0
                or "openspec/" not in exclude_txt
                or "AGENTS.md" not in exclude_txt
                or (tmp_stealth / ".github" / "workflows" / "openspec-validate.yml").exists()
                or git_st.stdout.strip() != ""
            ):
                failures.append(
                    f"init_project.py --local stealth mode failed:\n"
                    f"git status: {git_st.stdout!r}\nexclude:\n{exclude_txt}"
                )
            else:
                print("  OK stealth (--local): .git/info/exclude populated and `git status` stays clean")


def main() -> int:
    failures: list[str] = []
    validate_skills(failures)
    validate_openspec_configs(failures)
    validate_version_and_python_hygiene(failures)
    smoke_test_scripts(failures)
    test_init_project(failures)

    if failures:
        print(f"\nVerification FAILED with {len(failures)} issue(s):", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1

    print("\nAll kit checks passed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
