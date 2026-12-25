---
name: modernize-cpp-project-layout
description: Restructure C++/CMake repositories into a maintainable modern layout with a public include tree, responsibility-based source directories, thin application entry points, separated tests, and explicit build configuration. Use when headers and sources are crowded into src/, public headers lack a project include path, executables or tests are mixed with library code, or when asked to reorganize, flatten, or clean up C++ directory structure, separate public and private headers, adopt a split or merged Pitchfork-style header layout, or plan and execute a behavior-preserving project-layout migration.
---

# Modernize C++ Project Layout

Organize files around the public contract, reasons to change, and dependency direction while
preserving behavior, target names, build presets, and Git history. Treat a layout as an
engineering decision with trade-offs, not as a universal standard to impose.

## Boundary

- **This skill owns:** directory structure, the public/internal header boundary, include
  namespace style, placement of applications, tests, and build configuration, and the mechanics
  of a safe layout migration.
- **`engineer-modern-cmake` owns:** detailed target usage requirements, option matrices,
  exports/install rules, and dependency resolution strategy.
- **`modernize-cpp-boundaries` owns:** isolating foreign SDK types behind adapters or PImpl.
- **`compose-cpp-components` owns:** runtime wiring, composition roots, backend factories, and
  plugin registries.
- **`test-cpp-software` owns:** test strategy, risk-based coverage, and test-suite design.

When these sibling skills are installed and layout work exposes their concerns, hand off with
explicit decisions instead of silently expanding the scope. If a sibling skill is unavailable, keep
changes minimal and strictly behavior-preserving.

## Inspect Before Moving

Read repository instructions, contribution guidance, build presets, CI entry points, packaging
or install manifests, and documentation references to source paths. Inventory the current state
with read-only commands:

```bash
git status --short --branch
find . -maxdepth 3 -not -path './.git/*' -not -path './build*/*' | sort
git grep -nE '^[[:space:]]*#[[:space:]]*include' || true
git grep -nE 'add_library|add_executable|add_test|target_|FetchContent|find_package|install\(' \
  -- 'CMakeLists.txt' ':(glob)**/CMakeLists.txt' '*.cmake' || true
git grep -nE '(^|[^[:alnum:]_])(src|include|apps|tests|test|lib)/|HeaderFilterRegex|WORKING_DIRECTORY' \
  -- . ':!*.c' ':!*.cc' ':!*.cpp' ':!*.cxx' ':!*.h' ':!*.hpp' ':!*.hxx' \
        ':!*.cu' ':!*.cuh' ':!*.inl' ':!*.tpp' ':!*.ipp' ':!*.cppm' ':!*.ixx' || true
```

`git grep` covers all tracked non-source files without assuming existing directory names or
tooling filenames (including Dockerfiles, CI configs, Makefiles, and Conan/package manifests);
fall back to `grep -R` for untracked work.

Record:

- library targets, executable targets, test targets, and their names;
- configure presets, options, compile definitions, and backend variants;
- which headers are consumed outside the library, by applications, or by tests;
- current include paths and include directives;
- external dependencies, generated files, fixtures, and build-time downloads;
- stale path references in tooling, CI, docs, and specs;
- unrelated work already present in the working tree.

Preserve unrelated changes and existing staging. Use an isolated worktree or ask when in-progress
work conflicts with the migration.

## Classify Components First

Assign every file a role before choosing a folder:

| Component | Role |
| --- | --- |
| Public API header | Part of the library contract or installed interface |
| Internal header | Needed only by the library implementation |
| Implementation unit | `.cpp`, `.cu`, or module implementation owned by one responsibility |
| Executable entry point | Argument parsing and wiring for a user- or developer-facing program |
| Test or benchmark | Verification code consuming the production target |
| Build configuration | Root orchestration, dependency setup, per-component targets |
| Non-code support | Deployment scripts, data generators, specs, tooling configuration |

Do not decide visibility from the file extension. Decide it from the consumer contract. A header
used only by internal code or by tests is not automatically public API. Headers transitively
included by a public header (`.inl`, `.tpp`, `-inl.h`, `detail/`) are physically part of the
installed public tree, typically under `include/<project>/detail/`, even though they are not
user-facing API.

## Choose the Smallest Layout That Fits

| Concern | Default choice | When to deviate |
| --- | --- | --- |
| Header placement | Split: public headers in `include/<project>/`, private in `src/` (Pitchfork's separated placement) | Keep Pitchfork's merged placement in `src/<project>/` when the repo already uses it or its public boundary is unambiguous; choose one placement per library |
| Public headers | `include/<project>/` (with subdirectories such as `backends/`) and `<project/...>` includes | Header-only or interface libraries still use `include/<project>/`; generated public headers belong in the build tree with a `BUILD_INTERFACE` path |
| Internal headers | Alongside implementation in `src/<domain>/`, optionally exposed privately via a `src/` include root | Promote to `include/<project>/` only when external consumers or a documented testing contract need it |
| Implementation | `src/<domain>/` grouped by responsibility or change axis | Keep a small project flat; create a domain folder only when it groups real code |
| Library targets | One main library with a namespaced alias such as `<project>::<lib>` | Split when components have independent consumers, ownership, ABI/versioning, or dependency cycles to break |
| Executables | `apps/` for applications (this skill's convention), `tools/` for developer utilities; entry points stay thin | Use `examples/` for example programs that should not be confused with products |
| Tests | `tests/unit/`, `tests/integration/`, `tests/benchmark/` matching existing categories; provide an option to disable tests/examples and disable them by default when embedded as a subproject | Do not create unused categories; preserve existing test target names |
| Modules and CUDA | `.cu` units live with `.cpp` in `src/<domain>/` (private `.cuh` beside them, public `.cuh` in `include/<project>/`); `.cppm`/`.ixx` module interfaces follow the same public/internal boundary | Preserve existing module/CUDA toolchain conventions; keep compiler-and-language-specific build rules with `engineer-modern-cmake` |
| Build setup | Root `CMakeLists.txt` orchestrates; `cmake/` holds dependency/helper modules; per-area `CMakeLists.txt` defines targets | Follow existing repository conventions or a single top-level file for very small projects |

Layout names are local decisions. Use the project's domain vocabulary (`geometry`, `render`,
`models`, `backends`, `core`) rather than importing generic layers that do not correspond to real
code. Avoid catch-all directories such as `misc/` and `utils/` unless they are genuinely cohesive.

## Design Rules

- **Make the public boundary explicit.** Public includes use `<project/...>`, with the public
  include root pointing at `include/`, not `include/<project>/`. Never expose `src/` through a
  `PUBLIC` or `INTERFACE` include directory.
- **Preserve downstream include contracts.** If outside consumers or installed headers use old
  include spellings, keep thin forwarding headers at the old paths for a deprecation period, or
  obtain explicit approval before breaking them. Updating only the repository's own includes is
  not enough.
- **Keep headers self-contained.** Each header compiles on its own; implementation files include
  their own header first, then required project, third-party, and standard headers as the project
  style requires.
- **Align folders with dependency direction.** Prefer an acyclic graph such as
  `apps/tests -> orchestration/core -> models/domain -> backend interfaces (ports)`, with
  concrete backend adapters depending on those interfaces and on third-party SDKs (not the
  reverse). Shared geometry/rendering utilities are usable by upper layers; a composition root
  wires interfaces to adapters.
- **Separate executables from reusable logic.** Applications parse arguments, construct services,
  and call library APIs. Reusable library code does not live in app entry points.
- **Keep tests as consumers.** Tests link the production library target and include its public
  headers instead of recompiling source lists. Configure `WORKING_DIRECTORY` explicitly for tests
  that resolve fixture paths relative to the repository root, and skip model/data-dependent tests
  when optional assets are absent. Gate tests and examples behind an option and disable them by
  default when built as an embedded subproject.
- **Do not promote internals for tests.** White-box tests that include internal headers should
  link an internal object/static target with a private `src/` include path, not force internal
  headers into `include/<project>/`. On hidden-visibility shared builds or DLL exports, pause under
  Stop and Reconsider rather than exporting internals solely to satisfy tests.
- **Keep build configuration target-based.** Preserve existing target names, preset names, cache
  options, build output paths, and default behavior unless a breaking change is explicitly
  authorized. Add namespaced aliases when useful. Keep warning flags, sanitizers, and backend
  conditions on the narrowest owning target. Public include directories use build/install
  generator expressions when the library is installed or exported.
- **Isolate third-party and generated content.** Do not restructure vendored dependencies or
  rewrite upstream layouts as part of an internal layout migration. Keep generated files out of
  source paths and build directories out of version control.
- **Avoid premature scaffolding.** Do not create one folder per file or split into multiple
  libraries just to mirror directory names. A clean directory tree with one library is usually
  the right first step.

For detailed decision tables, include-path examples, migration mapping templates, and failure
modes, read [references/project-layout-guide.md](references/project-layout-guide.md).

## Execute the Migration

1. Confirm the authorized scope: which directories, targets, and documentation may change. Keep
   behavior, public API names, target names, preset names, and build outputs stable unless the
   change explicitly allows otherwise.
2. Baseline the untouched tree: configure, build, and test with the existing presets. Record
   target names, `ctest -N` output, artifact paths, the installed file list when install rules
   exist, and pre-existing failures. Treat new failures or moved artifacts as regressions after
   migration.
3. Write an old-to-new mapping table before moving files. For each entry, record the component
   role, destination, visibility, and reason.
4. Move files with `git mv`. Git infers renames from content similarity, not from `git mv`
   itself. Keep moves together with the include and CMake edits needed to build in one buildable
   commit by default so bisect stays valid; split out a pure-move commit only if Git fails to
   detect a rename and history attribution matters.
5. Update include directives and include paths. Convert public includes to `<project/...>`; use a
   private include root or relative include for internal headers. When downstream consumers use
   old include spellings, provide forwarding headers and a deprecation period or get explicit
   approval to break the contract. Keep internal include paths unambiguous against public names,
   and do not rewrite traditional header guards unless a guard collision requires it. Remove stale
   include roots and verify that a disabled optional component no longer contributes sources or
   include paths.
6. Split or update CMake in coordination with `engineer-modern-cmake` (when available; otherwise
   keep changes minimal and behavior-preserving):
   - root file handles project setup, options, `enable_testing()`, and subdirectories;
   - `cmake/` holds dependency or helper configuration;
   - `src/CMakeLists.txt` defines the library and backend-conditional sources;
   - `apps/CMakeLists.txt` defines executables;
   - `tests/CMakeLists.txt` defines test targets, CTest tests, and aggregate targets, guarded by
     an option that disables them for embedded subproject builds;
   - adding per-directory CMake files changes default artifact locations (for example
     `build/app` becomes `build/apps/app`). Compare against baseline paths and, where CI,
     scripts, or packaging depend on them, set `RUNTIME_OUTPUT_DIRECTORY`,
     `LIBRARY_OUTPUT_DIRECTORY`, and `ARCHIVE_OUTPUT_DIRECTORY` on affected targets.
7. Update tooling and documentation in the same change: formatter globs, linter header filters,
   pre-commit include paths, CI commands, README/AGENTS architecture trees, install/package
   manifests, and any active specs that name moved paths. Do not copy local absolute paths,
   usernames, or private host details into tracked files.
8. Avoid unrelated mass reformatting. If the available formatter version differs from the
   project's pinned version, inspect the diff and keep only formatting changes relevant to the
   touched code.

## Validate Before Declaring Done

Run the checks supported by the repository and report exactly what ran:

- compare against the untouched baseline: target names, `ctest -N`, artifact paths, installed file
  list, and pre-existing failures must match unless the change was approved;
- configure from a clean build tree for each supported preset or option matrix where practical;
- build all targets, with strict warnings and sanitizers when the project supports them;
- verify public headers compile standalone; with CMake 3.24+ and `FILE_SET HEADERS`, run with
  `-DCMAKE_VERIFY_INTERFACE_HEADER_SETS=ON`, or compile a minimal include smoke test per header;
- run unit tests, integration tests, benchmarks touched by the move, and `ctest --output-on-failure`;
- verify each backend or optional component that can be configured in the environment;
- when install/export rules exist, run `cmake --install <build-dir> --prefix <tmp-dir>` and check
  headers land at `include/<project>/...` without a duplicated project directory and match the
  baseline installed file list;
- grep for stale old paths and quoted includes that no longer resolve;
- run `git diff --check`; stage the migration and inspect `git diff --staged -M --summary --stat`
  to confirm renames were detected, review the diff for unrelated churn, and confirm ignored build
  artifacts or external assets were not added;
- state clearly when a platform, GPU, SDK, or external asset prevented a check.

## Stop and Reconsider

- **Single-file or throwaway project:** do not force `include/`, `apps/`, `tests/`, and split CMake
  files onto a small script; use the simplest structure that still separates public API if any.
- **Unclear header visibility:** ask or record a temporary decision; do not blindly move every
  header into `include/` merely because it currently lives in `src/`.
- **No independent consumer or lifecycle:** do not split one library into many targets as part of
  a layout-only change.
- **Vendored or monorepo layout:** respect upstream boundaries and repository policy; isolate new
  structure rather than rearranging third-party trees.
- **Breaking target, preset, install, or public include contracts:** require explicit approval and
  provide a migration path, such as forwarding headers at old include paths during a deprecation
  period.

## Deliverable

Report:

- the old-to-new path mapping and the responsibility of each destination;
- the public versus internal header decision, include convention, and any forwarding headers kept;
- target names, presets, options, artifact paths, and aliases preserved or changed;
- placement of apps, tests, benchmarks, and CTest working directories;
- tooling, documentation, and path references updated;
- baseline comparison, validation commands and results, and anything unvalidated;
- deferred structural splits and their trigger conditions.

## References

- [references/project-layout-guide.md](references/project-layout-guide.md) — layout patterns,
  decision matrices, CMake/include examples, migration checklist, and common failure modes.
- [references/sources.md](references/sources.md) — primary references, what each contributes,
  and evidence caveats. Load it only when the user asks for literature justification or standards
  rationale.
- [Pitchfork Layout](https://github.com/vector-of-bool/pitchfork) (supports separated and merged
  header placement per library; separated is this skill's default),
  [P1204R0 Canonical Project Structure](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2018/p1204r0.html)
  (keeps headers and sources together rather than splitting them), and
  [LLVM directory layout](https://llvm.org/docs/GettingStarted.html#directory-layout) for
  conventional physical layouts.
- [CMake target usage requirements](https://cmake.org/cmake/help/latest/command/target_include_directories.html)
  and [Modern CMake](https://cliutils.gitlab.io/modern-cmake/) for target-based build boundaries.
