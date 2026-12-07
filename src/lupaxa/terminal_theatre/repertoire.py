"""Scripts for each theatre style. Generators only return text."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

STYLES: dict[str, tuple[str, ...]] = {
    "compile": ("cmake", "gcc", "clang", "rust", "go"),
    "test": ("pytest", "jest", "unittest", "maven"),
    "deploy": ("docker", "kubernetes", "terraform", "ansible"),
    "install": ("pip", "npm", "homebrew", "apt"),
    "migrate": ("postgresql", "django", "alembic"),
}
MODES = ("meeting", "legacy", "enterprise", "friday", "hollywood", "panic")
_EXTRA_WARNINGS = (
    "warning: deprecated compatibility layer enabled",
    "warning: unused legacy shim will be removed",
    "warning: implicit conversion changes signedness",
    "warning: dependency version is older than the supported range",
)


@dataclass(frozen=True)
class Beat:
    """One printed line and its pause weight."""

    text: str
    weight: float = 1.0


def script_for(command: str, *, style: str | None, project: str, mode: str | None, warnings: bool, fail: bool, duration: float | None, rng: random.Random) -> tuple[list[Beat], int]:
    """Return the beats for one performance and the exit code it should use."""
    elapsed = f"{duration:.2f}s" if duration is not None else f"{rng.uniform(12.0, 64.0):.2f}s"
    if command == "random":
        beats = _mixture(project, elapsed, rng)
    else:
        chosen = style if style is not None else STYLES[command][0]
        beats = _scene(command, chosen, project, elapsed, rng)
    return _direct(beats, command=command, project=project, mode=mode, warnings=warnings, fail=fail, elapsed=elapsed, rng=rng)


def render(beats: list[Beat]) -> str:
    """Join beat text with newlines."""
    return "\n".join(beat.text for beat in beats)


def _scene(command: str, style: str, project: str, elapsed: str, rng: random.Random) -> list[Beat]:
    slug = _slug(project)
    builders = {
        ("compile", "cmake"): _cmake,
        ("compile", "gcc"): _gcc,
        ("compile", "clang"): _clang,
        ("compile", "rust"): _rust,
        ("compile", "go"): _go,
        ("test", "pytest"): _pytest,
        ("test", "jest"): _jest,
        ("test", "unittest"): _unittest,
        ("test", "maven"): _maven,
        ("deploy", "docker"): _docker,
        ("deploy", "kubernetes"): _kubernetes,
        ("deploy", "terraform"): _terraform,
        ("deploy", "ansible"): _ansible,
        ("install", "pip"): _pip,
        ("install", "npm"): _npm,
        ("install", "homebrew"): _homebrew,
        ("install", "apt"): _apt,
        ("migrate", "postgresql"): _postgresql,
        ("migrate", "django"): _django,
        ("migrate", "alembic"): _alembic,
    }
    return builders[(command, style)](slug, project, elapsed, rng)


def _mixture(project: str, elapsed: str, rng: random.Random) -> list[Beat]:
    beats: list[Beat] = []
    pairs = [(command, style) for command, styles in STYLES.items() for style in styles]
    for command, style in rng.sample(pairs, k=3):
        beats.append(Beat(f"--- {command} / {style} ---", weight=0.4))
        beats.extend(_scene(command, style, project, elapsed, rng))
    return beats


def _direct(beats: list[Beat], *, command: str, project: str, mode: str | None, warnings: bool, fail: bool, elapsed: str, rng: random.Random) -> tuple[list[Beat], int]:
    directed = list(beats)
    if mode == "legacy":
        directed = _legacy() + directed
    elif mode == "enterprise":
        directed = _enterprise(project) + directed
    elif mode == "hollywood":
        directed = _hollywood() + directed
    elif mode == "meeting":
        directed = _meeting(project, directed)
    elif mode == "panic" and not fail:
        directed = directed[:-1] + _panic() + directed[-1:]
    if warnings:
        extras = [Beat(text) for text in rng.sample(_EXTRA_WARNINGS, k=2)]
        directed = directed[:-1] + extras + directed[-1:]
    if mode == "friday" or fail:
        if mode == "friday":
            directed = [Beat(beat.text.replace("[100%]", "[ 99%]"), beat.weight) for beat in directed]
        directed = directed[:-1] + _failure(command, elapsed, friday=mode == "friday")
        return directed, 1
    return directed, 0


def _slug(project: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", project.lower()).strip("-")
    return slug or "project"


def _legacy() -> list[Beat]:
    return [Beat("warning: 'auto_ptr' compatibility shim is deprecated"), Beat("warning: building against the 2003 ABI"), Beat("note: -fno-strict-aliasing is enabled for a retired compiler")]


def _enterprise(project: str) -> list[Beat]:
    return [Beat(f"change request CAB-1042 approved for {project}"), Beat("gate: deployment window is open"), Beat("gate: four approvers have signed the pipeline")]


def _hollywood() -> list[Beat]:
    return [Beat("*** LIVE FROM THE BUILD CLUSTER ***"), Beat("*** THE TERMINAL IS IN THE BUILDING ***")]


def _meeting(project: str, beats: list[Beat]) -> list[Beat]:
    burst = [
        Beat("meeting: stakeholder joined the bridge", weight=2.2),
        Beat("meeting: action item recorded and immediately deferred", weight=0.15),
        Beat(f"meeting: syncing the {project} deck to the bridge", weight=0.15),
    ]
    return beats[:1] + burst + beats[1:]


def _panic() -> list[Beat]:
    return [Beat("error: upstream registry timed out"), Beat("error: supervisor reported a fault"), Beat("automatic recovery completed")]


def _failure(command: str, elapsed: str, *, friday: bool) -> list[Beat]:
    if friday:
        return [Beat("error: the performance stopped at 99%"), Beat(f"✗ {command} failed at 99% after {elapsed}")]
    reasons = {
        "compile": "error: undefined reference to `legacy_init'",
        "test": "FAILED tests/test_protocol.py::test_handshake",
        "deploy": "ERROR: rollout exceeded its deadline",
        "install": "ERROR: failed to fetch the package index",
        "migrate": "ERROR: migration a1b2c3d4e5f6 rolled back",
        "random": "ERROR: the performance collapsed",
    }
    return [Beat(reasons[command]), Beat(f"✗ {command} failed in {elapsed}")]


def _cmake(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("[  4%] Resolving build dependencies"),
        Beat("[ 12%] Generating configuration headers"),
        Beat(f"[ 18%] Compiling src/{slug}/allocator.c"),
        Beat(f"[ 26%] Compiling src/{slug}/runtime.c"),
        Beat(f"[ 34%] Compiling src/{slug}/network/socket.c"),
        Beat(f"[ 42%] Compiling src/{slug}/network/protocol.c"),
        Beat("warning: deprecated compatibility layer enabled"),
        Beat(f"[ 58%] Compiling src/{slug}/storage/cache.c"),
        Beat("[ 76%] Optimising intermediate objects"),
        Beat("[ 89%] Linking shared libraries"),
        Beat("[100%] Build completed successfully"),
        Beat(f"✓ Build finished in {elapsed}"),
    ]


def _gcc(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    units = (f"src/{slug}/allocator.c", f"src/{slug}/runtime.c", f"src/{slug}/network/socket.c")
    lines = [Beat(f"gcc -O2 -Wall -c {unit} -o build/{unit.rsplit('/', 1)[-1][:-2]}.o") for unit in units]
    lines.append(Beat(f"gcc -o build/{slug} build/*.o"))
    lines.append(Beat(f"✓ gcc finished {slug} in {elapsed}"))
    return lines


def _clang(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [Beat(f"clang -O2 -Wall -Wdeprecated -c src/{slug}/allocator.c"), Beat(f"clang -O2 -Wall -c src/{slug}/runtime.c"), Beat(f"✓ clang finished {slug} in {elapsed}")]


def _rust(slug: str, project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("   Compiling libc v0.2.169"),
        Beat(f"   Compiling {slug} v0.4.2 (/work/{slug})"),
        Beat(f"    Finished `release` profile [optimized] target(s) in {elapsed}"),
        Beat(f"✓ {project} is ready"),
    ]


def _go(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [Beat(f"go: downloading github.com/{slug}/runtime v1.4.0"), Beat(f"# github.com/{slug}/core"), Beat(f"✓ go build finished {slug} in {elapsed}")]


def _pytest(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("============================= test session starts =============================="),
        Beat("collected 42 items"),
        Beat(f"tests/test_{slug}.py::test_align PASSED"),
        Beat(f"tests/test_{slug}.py::test_handshake PASSED"),
        Beat(f"tests/test_{slug}.py::test_cache PASSED"),
        Beat(f"======================== 42 passed in {elapsed} ========================"),
    ]


def _jest(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat(f" PASS  src/{slug}/protocol.test.js"),
        Beat("  ✓ negotiates the handshake (12 ms)"),
        Beat("  ✓ keeps the cache warm (4 ms)"),
        Beat("Test Suites: 6 passed, 6 total"),
        Beat(f"Time: {elapsed}"),
    ]


def _unittest(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat(f"test_align (tests.test_{slug}.AllocatorTests) ... ok"),
        Beat(f"test_handshake (tests.test_{slug}.ProtocolTests) ... ok"),
        Beat("----------------------------------------------------------------------"),
        Beat(f"Ran 18 tests in {elapsed}"),
        Beat("OK"),
    ]


def _maven(slug: str, project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("[INFO] Scanning for projects..."),
        Beat(f"[INFO] Building {project} 1.4.2"),
        Beat(f"[INFO] --- maven-surefire-plugin:3.2.5:test (default-test) @ {slug} ---"),
        Beat("[INFO] Tests run: 24, Failures: 0, Errors: 0, Skipped: 0"),
        Beat(f"[INFO] BUILD SUCCESS ({elapsed})"),
    ]


def _docker(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat(f"[+] Building {elapsed} (8/8) FINISHED"),
        Beat(" => [internal] load build definition"),
        Beat(" => => transferring context"),
        Beat(" => CACHED [2/5] WORKDIR /app"),
        Beat(" => exporting to image"),
        Beat(f"Successfully tagged {slug}:latest"),
    ]


def _kubernetes(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat(f"deployment.apps/{slug} configured"),
        Beat(f'Waiting for deployment "{slug}" rollout to finish: 1 of 3 updated replicas are available...'),
        Beat(f'deployment "{slug}" successfully rolled out'),
        Beat(f"✓ rollout finished in {elapsed}"),
    ]


def _terraform(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("Terraform will perform the following actions:"),
        Beat(f"  # aws_instance.{slug} will be created"),
        Beat("Plan: 3 to add, 1 to change, 0 to destroy."),
        Beat(f"Apply complete! Resources: 3 added, 1 changed, 0 destroyed. ({elapsed})"),
    ]


def _ansible(slug: str, project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    recap = f"app-01 : ok=6 changed=2 unreachable=0 failed=0  {slug} {elapsed}"
    return [
        Beat(f"PLAY [deploy {project}] ***"),
        Beat("TASK [Gathering Facts] ***"),
        Beat("ok: [app-01]"),
        Beat("PLAY RECAP ***"),
        Beat(recap),
    ]


def _pip(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat(f"Collecting {slug}==1.4.2"),
        Beat(f"  Downloading {slug}-1.4.2-py3-none-any.whl"),
        Beat(f"Installing collected packages: {slug}"),
        Beat(f"Successfully installed {slug}-1.4.2 ({elapsed})"),
    ]


def _npm(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [Beat(f"added 184 packages, and audited 185 packages in {elapsed}"), Beat(f"found 0 vulnerabilities in {slug}")]


def _homebrew(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat(f"==> Fetching bottle for {slug}"),
        Beat(f"==> Pouring {slug}--1.4.2.bottle.tar.gz"),
        Beat(f"🍺  /opt/homebrew/Cellar/{slug}/1.4.2: 42 files, 1.2MB ({elapsed})"),
    ]


def _apt(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("Reading package lists..."),
        Beat("Building dependency tree..."),
        Beat("The following NEW packages will be installed:"),
        Beat(f"  {slug}"),
        Beat("0 upgraded, 1 newly installed, 0 to remove"),
        Beat(f"Setting up {slug} (1.4.2) ... ({elapsed})"),
    ]


def _postgresql(slug: str, project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [Beat(f"psql: migrating {project}"), Beat(f"== 20260314120000 create_{slug}: migrating"), Beat(f"== 20260314120000 create_{slug}: migrated ({elapsed})")]


def _django(slug: str, project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("Operations to perform:"),
        Beat(f"  Apply all migrations: admin, auth, contenttypes, {slug}"),
        Beat("Running migrations:"),
        Beat(f"  Applying {slug}.0004_cache_index... OK ({elapsed})"),
        Beat(f"✓ {project} schema is current"),
    ]


def _alembic(slug: str, _project: str, elapsed: str, _rng: random.Random) -> list[Beat]:
    return [
        Beat("INFO  [alembic.runtime.migration] Context impl PostgresqlImpl."),
        Beat("INFO  [alembic.runtime.migration] Will assume transactional DDL."),
        Beat(f"INFO  [alembic.runtime.migration] Running upgrade -> a1b2c3d4e5f6, create {slug} ({elapsed})"),
    ]
