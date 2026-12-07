<p align="center">
  <a href="https://github.com/lupaxa-after-hours">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/after-hours/readme-logo.png" alt="After Hours" />
  </a>
</p>

<h1 align="center">Terminal Theatre</h1>

All the output. None of the work.

A small command-line performance of developer activity. Compile, test,
deploy, install, and migrate, with progress, timing, and the occasional
warning. Nothing is sent, built, or changed.

It runs entirely offline. No compiler, no package manager, no cluster, and
no network. Requires Python 3.11 to 3.15. The standard library is enough.

> **Note:** This tool only prints a performance. It does not compile, test,
> install, migrate, or deploy. It does not start a subprocess, contact the
> network, or modify any files.

The PyPI name is `lupaxa-terminal-theatre`. The import path is
`lupaxa.terminal_theatre`. The console script is `terminal-theatre`.
`lupaxa` is a namespace package — there is no `lupaxa/__init__.py`.

## What it Does

Each command plays a short, seeded script in the voice of a real toolchain.
`--duration` keeps the performance going. `--forever` continues until you
interrupt it. `--fail` and Friday mode end badly on purpose.

## Install

```bash
pip install lupaxa-terminal-theatre
```

## Commands

```bash
terminal-theatre compile
terminal-theatre test
terminal-theatre deploy
terminal-theatre install
terminal-theatre migrate
terminal-theatre random
```

`compile` defaults to a CMake-shaped build:

```text
[  4%] Resolving build dependencies
[ 12%] Generating configuration headers
[ 18%] Compiling src/lumen/allocator.c
warning: deprecated compatibility layer enabled
[100%] Build completed successfully
✓ Build finished in 48.32s
```

The elapsed time and some lines vary. Pass `--seed` when you want the same
performance again.

## Options

| Option           | Purpose                                                              |
| ---------------- | -------------------------------------------------------------------- |
| `--duration 5m`  | Keep performing for 30s, 5m, 1h, or a number of seconds              |
| `--forever`      | Continue until interrupted                                           |
| `--fail`         | End with a convincing failure                                        |
| `--warnings`     | Add extra warnings                                                   |
| `--speed fast`   | `slow`, `normal`, or `fast`                                          |
| `--project NAME` | Fictional project name (default `lumen`)                             |
| `--no-colour`    | Disable coloured output                                              |
| `--seed N`       | Repeat the same performance                                          |
| `--style STYLE`  | Mimic one toolchain for that command                                 |
| `--mode MODE`    | `meeting`, `legacy`, `enterprise`, `friday`, `hollywood`, or `panic` |

`NO_COLOR` also disables colour. Colour is used only when stdout is a terminal.

## Theatre Styles

| Command | Styles                                                   |
| ------- | -------------------------------------------------------- |
| Compile | `cmake` (default), `gcc`, `clang`, `rust`, `go`          |
| Test    | `pytest` (default), `jest`, `unittest`, `maven`          |
| Deploy  | `docker` (default), `kubernetes`, `terraform`, `ansible` |
| Install | `pip` (default), `npm`, `homebrew`, `apt`                |
| Migrate | `postgresql` (default), `django`, `alembic`              |
| Random  | Three acts drawn from the styles above                   |

## Modes

| Mode       | What you see                                              |
| ---------- | --------------------------------------------------------- |
| Meeting    | A stakeholder joins and the log has a short burst         |
| Legacy     | Ancient ABIs, retired flags, and deprecation warnings     |
| Enterprise | A change request, a window, and several approvers         |
| Friday     | The performance stops at 99%                              |
| Hollywood  | An over-the-top opening                                   |
| Panic      | Errors, then an automatic recovery                        |

## Examples

```bash
terminal-theatre compile --project "Acme Ops" --warnings --speed fast
terminal-theatre test --style jest --seed 7
terminal-theatre deploy --style kubernetes --mode enterprise --duration 5m
terminal-theatre install --style homebrew --fail
terminal-theatre migrate --style alembic --mode legacy
terminal-theatre random --mode hollywood --forever
```

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
