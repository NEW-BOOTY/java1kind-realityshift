# Architecture decision record — v1 bootstrap

## Decision
Use Python 3.12+ and the standard library for the core runtime, with a small static HTML/CSS/JS dashboard served by `ThreadingHTTPServer`. Keep scenario definitions declarative and restrict actual runs to bundled fixtures. Persist a compact run index in SQLite and export versioned JSON evidence.

## Components and trust boundaries

`cli` validates commands and arguments; `engine` evaluates explicit expected status/body fields against observations; `demo` contains the only executable target; `reporting` serializes escaped evidence; `storage` persists run summaries; `web` binds loopback and protects POST requests with an ephemeral token. The browser is a presentation client and is not trusted with execution authority. No plugin loading or untrusted code execution is enabled.

## Data and verdicts

Each run carries a stable scenario identifier, UUID execution identifier, UTC timestamps, fixture/version, expected and observed values, verdict, reproduction command, and SHA-256 of canonical evidence fields. A `VERIFIED_MATCH` is limited to evaluated assertions. The database is an index; JSON evidence is the portable report.

## Deployment

The package installs through standard Python packaging and has no runtime dependencies. The standalone bootstrap embeds a compressed, hash-checked file bundle and stages output before copying. It never deletes existing files; overwrite requires `--force`, and modified files still require `--overwrite-modified`.

## Deliberate non-goals for this build
No execution sandbox, arbitrary repository runner, plugin system, external HTTP target testing, Git worktree execution, or security certification. The Time Traveler comparison mode compares captured reports only.
