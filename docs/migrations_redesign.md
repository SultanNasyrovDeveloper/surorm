# Migrations System Redesign (v1)

Design spec resulting from a grill-me session on 2026-07-03. Scope: a mature-enough migration
system that covers common cases, not all of them. Autogeneration (diffing models to produce
migrations automatically) is explicitly deferred to a later version.

## What's kept from the current implementation

The existing building blocks in `surorm/migrations/` are sound and are **not** being redesigned:

- `Migration` model (`models.py`) — history table (`app`, `migration`, `applied_at`).
- `MigrationOperation` (`operations.py`) — pairs a forward `query` (an `Expression`, typically
  built from the existing `DefineTable`/`DefineField`/`DefineIndex`/`Remove` statement builders)
  with an optional `reverse` query.
- Migration files are hand-written Python modules exposing a module-level
  `operations: list[MigrationOperation]`. No `up()`/`down()` functions, no declarative operation
  classes beyond what already exists — this is intentionally left alone.
- Per-migration transactional apply: each migration file's operations are wrapped in a single
  `Transaction().perform(...)` and executed atomically.
- Forward apply skips already-applied migrations; downgrade only reverses operations that define
  a `reverse` query (operations without one are silently left in place on downgrade — existing
  behavior, unchanged).
- Idempotent DDL via `IF NOT EXISTS` on the history table's own `DEFINE TABLE`/`DEFINE FIELD`.

What's being redesigned is everything in `command.py`: discovery, configuration, and — new in this
pass — an actual CLI.

## Discovery

Migrations are found by a deep, content-based walk, not a fixed directory convention:

1. Start at `migrations_root` (configured, see below) and walk **fully recursively**.
2. Skip well-known non-source directories by default (not configurable in v1): any hidden
   directory (`.venv`, `.git`, ...) plus `__pycache__`, `node_modules`, `dist`, `build`,
   `*.egg-info`.
3. Any directory named `migrations_folder_name` (configured, default `migrations`) is a
   **candidate** app directory.
4. For each `.py` file in a candidate directory, import it and inspect it for a module-level
   `operations` attribute:
   - **Missing entirely** → not one of ours, skip silently. This is the whole point of
     content-based recognition: a `migrations/` folder belonging to some other tool (e.g. a
     Django app sharing the same monorepo) won't have this attribute and is ignored.
   - **Present but not a `list[MigrationOperation]`** (wrong type, or contains other objects) →
     hard error, abort the command. This looks like a real surorm migration with a bug (e.g. a
     raw string appended instead of a `MigrationOperation`) — silently skipping it risks applying
     migrations out of order or missing an intended schema change.
   - **Import itself raises** (`ImportError`, `SyntaxError`, missing third-party dependency, etc.)
     → skip with a warning on stderr, don't abort. We can't tell "ours but broken" from "not ours"
     until it imports, and given the deep walk, hard-failing the whole run because some unrelated
     folder's file doesn't import would make the tool too fragile for real repos.
5. App names are **dotted paths** from `migrations_root` to the candidate directory's parent
   (e.g. `<root>/billing/invoices/migrations/` → app name `billing.invoices`). The walk is fully
   recursive — not limited to one level — by design.
6. Within an app, migration files are ordered by their numeric filename prefix
   (`NNNN_<name>.py`), same as today.

## Configuration

`pyproject.toml`, `[tool.surorm]` table. Found by searching upward from `cwd` until a
`pyproject.toml` containing `[tool.surorm]` is found (same convention as `ruff`/`black`/`mypy`),
erroring clearly if none exists.

```toml
[tool.surorm]
migrations_root = "src"                 # deep-walked for migrations_folder_name dirs
migrations_folder_name = "migrations"   # folder name that marks a candidate app dir
env_prefix = "SURORM_"                  # prefix for connection env vars
```

No connection details in `pyproject.toml` — it's typically committed to VCS, and credentials
don't belong there. Connection info comes **exclusively** from environment variables:

- `{env_prefix}URL`
- `{env_prefix}NAMESPACE`
- `{env_prefix}DATABASE`
- `{env_prefix}USERNAME`
- `{env_prefix}PASSWORD`

(defaults: `SURORM_URL`, `SURORM_NAMESPACE`, `SURORM_DATABASE`, `SURORM_USERNAME`,
`SURORM_PASSWORD`). If a required var is missing when a subcommand runs, fail fast with a clear
error naming the missing var — no raw connection exception.

## CLI

Implemented with stdlib `argparse` — no new runtime dependency. Wired into the existing
`surorm.cli:main` entry point (currently a stub).

### `surorm migrate [app] [migration_number] [--fake] [--downgrade]`

Applies (or with `--downgrade`, reverts) migrations. `app` and `migration_number` are optional
for scoping, matching today's `upgrade`/`downgrade` semantics.

`--fake` records migration(s) as applied/unapplied without running any SQL. **`--fake` requires
both `app` and `migration_number` to be given explicitly** — no bare
`surorm migrate --fake` that fake-applies everything pending across every app. Unlike a normal
apply (idempotent, safe to re-run), a fake-apply just writes history rows with nothing to verify
against, so a broad accidental invocation is a bigger footgun than the equivalent real apply.
Matches Django's `--fake`, which has the same restriction for the same reason.

### `surorm showmigrations [app]`

Lists every discovered app and its migrations, marking each applied or pending. Ensures the
history table exists (creates it if missing, same as `migrate` does) so this works on a fresh
database too.

### `surorm startmigration <app> <name>`

Scaffolds a new, correctly-numbered migration file — this is convenience scaffolding, **not**
autogeneration (no diffing happens).

- Numbering: 4-digit zero-padded, per-app, computed as
  `max(existing numeric prefixes in that app's migrations folder) + 1`, starting at `0001` if the
  app has no migrations yet.
- `app` uses the same dotted notation as discovery. Dots map to nested directories:
  `surorm startmigration billing.invoices add_field` creates
  `<migrations_root>/billing/invoices/migrations/` (plus any missing `__init__.py` files along the
  path) if it doesn't already exist, then writes `0001_add_field.py` inside it with an empty
  `operations: list[MigrationOperation] = []` for the developer to fill in by hand.

### Explicitly out of scope for v1

- `sqlmigrate` (SQL preview without executing) — less essential than in an autogenerated system,
  since the developer already wrote the exact operations by hand.
- Autogeneration / model diffing.
- Locking / concurrency guards against two simultaneous `migrate` runs (two developers or two CI
  jobs racing). Known gap, deliberately deferred — most single-developer/simple-CI setups won't
  hit it.
- Cross-app migration dependencies (a DAG of migrations spanning apps). Ordering is per-app by
  filename number only; apps are otherwise independent.
- Configurable ignore-list for the discovery walk (the default exclusion set is hardcoded, not a
  config knob).