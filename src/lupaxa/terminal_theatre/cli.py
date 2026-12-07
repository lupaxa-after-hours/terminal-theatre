"""Command-line interface. Every command is a performance and changes nothing."""

from __future__ import annotations

import argparse
import os
import random
import re
import sys

from .performance import perform
from .repertoire import MODES, STYLES, script_for
from .version import get_version

_DURATION = re.compile(r"(\d+(?:\.\d+)?)([smh])?$")
_EPILOG = "Nothing is compiled, tested, installed, migrated, or deployed. There are no subprocesses, network calls, or filesystem changes."


def build_parser() -> argparse.ArgumentParser:
    """Return the terminal-theatre argument parser."""
    parser = argparse.ArgumentParser(prog="terminal-theatre", description="All the output. None of the work. Print a convincing developer performance and do nothing else.", epilog=_EPILOG)
    parser.add_argument("--version", action="store_true", help="Show version information and exit.")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--duration", type=_duration, help="Keep performing for this long, for example 30s, 5m, or 1h.")
    common.add_argument("--forever", action="store_true", help="Continue until interrupted.")
    common.add_argument("--fail", action="store_true", help="End with a convincing failure.")
    common.add_argument("--warnings", action="store_true", help="Include extra warnings.")
    common.add_argument("--speed", choices=tuple(sorted({"slow", "normal", "fast"})), default="normal", help="Control how quickly lines appear.")
    common.add_argument("--project", default="lumen", help="Fictional project name. Default: lumen.")
    common.add_argument("--no-colour", action="store_true", help="Disable coloured output.")
    common.add_argument("--seed", type=int, default=None, help="Generate a reproducible performance.")
    common.add_argument("--mode", choices=MODES, default=None, help="meeting, legacy, enterprise, friday, hollywood, or panic.")
    commands = parser.add_subparsers(dest="command")
    for name, styles in STYLES.items():
        command = commands.add_parser(name, parents=[common], help=_command_help(name))
        command.add_argument("--style", choices=styles, default=styles[0], help=f"Toolchain to mimic. Default: {styles[0]}.")
    commands.add_parser("random", parents=[common], help="Perform a mixture of the other commands.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run one performance and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(f"terminal-theatre {get_version()}")
        return 0
    if args.command is None:
        parser.print_help(sys.stderr)
        return 2
    if args.forever and args.duration is not None:
        print("error: use either --forever or --duration, not both", file=sys.stderr)
        return 2
    if not args.project.strip():
        print("error: --project must not be empty", file=sys.stderr)
        return 2

    rng = random.Random(args.seed)
    beats, exit_code = script_for(args.command, style=getattr(args, "style", None), project=args.project, mode=args.mode, warnings=args.warnings, fail=args.fail, duration=args.duration, rng=rng)
    colour = _use_colour(args.no_colour)
    try:
        perform(beats, speed=args.speed, duration=args.duration, forever=args.forever, colour=colour, stream=sys.stdout)
    except KeyboardInterrupt:
        print(file=sys.stderr)
        return 130
    return exit_code


def _duration(value: str) -> float:
    match = _DURATION.fullmatch(value.strip().lower())
    if match is None:
        message = "duration must look like 30s, 5m, or 1h"
        raise argparse.ArgumentTypeError(message)
    amount = float(match.group(1))
    unit = match.group(2) or "s"
    if amount < 0:
        message = "duration must not be negative"
        raise argparse.ArgumentTypeError(message)
    return amount * {"s": 1.0, "m": 60.0, "h": 3600.0}[unit]


def _use_colour(disabled: bool) -> bool:
    if disabled or os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def _command_help(name: str) -> str:
    text = {
        "compile": "Pretend to compile a project.",
        "test": "Pretend to run a test suite.",
        "deploy": "Pretend to deploy a release.",
        "install": "Pretend to install a package.",
        "migrate": "Pretend to apply a migration.",
    }
    return text[name]
