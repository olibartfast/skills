# C++ Project Layout Guide

This guide expands the decision process behind `modernize-cpp-project-layout`. It describes
defaults and trade-offs, not a single mandatory repository template.

## Goals and Non-Goals

Goals:

- make the public API boundary obvious from the filesystem and include directives;
- group implementation by responsibility and expected change;
- keep applications thin and tests independent consumers;
- make the build graph explicit and preserve existing target/preset compatibility;
- allow future extraction into more libraries without changing public includes.

Non-goals:

- forcing every project into the same folder names;
- splitting one small library into multiple targets;
- redesigning APIs, runtime dependencies, external SDK boundaries, or test strategy;
- reorganizing third-party/vendored repositories;
- hiding behavior changes inside a mechanical move.

## Reference Layout Template

Placeholders such as `<project>`, `<domain>`, and `<lib>` must be replaced with the project's
actual vocabulary. Omit sections the project does not need.

```text
<repo>/
├── CMakeLists.txt                # project setup, options, subdirectories
├── CMakePresets.json              # optional, existing presets preserved
├── cmake/
│   └── Dependencies.cmake        # third-party discovery/fetch configuration
├── include/
│   └── <project>/
│       ├── <public_header>.hpp
│       ├── detail/                 # optional transitively included headers
│       │   └── <detail_header>.hpp
│       └── <subdomain>/
│           └── <public_header>.hpp
├── src/
│   ├── CMakeLists.txt            # library target(s)
│   ├── <domain>/
│   │   ├── <impl>.cpp
│   │   └── <internal_header>.hpp  # only if internal headers stay private
│   └── backends/ or adapters/    # optional concrete implementations
├── apps/
│   ├── CMakeLists.txt
│   └── <app>.cpp
├── tests/
│   ├── CMakeLists.txt
│   ├── unit/
│   ├── integration/
│   └── benchmark/                # optional/opt-in
├── deploy/ or scripts/ or tools/ # operational/support code, if present
├── README.md
└── .gitignore
```

Notes on the template:

- `include/<project>/` is the public tree. The public include root is `include/`, so consumers
  write `#include <<project>/<header>.hpp>`.
- Headers transitively included by public headers (`.inl`, `.tpp`, `-inl.h`, `detail/`) belong in
  `include/<project>/detail/` so installed consumers can resolve them, even though they are not
  part of the user-facing API contract.
- Internal headers may remain next to `.cpp` files in `src/<domain>/`. Only the public tree should
  normally be exported to consumers.
- `src/<domain>/` groups files by responsibility or reason to change. Domain names should come
  from the codebase (`geometry`, `render`, `models`, `backends`, `core`, `transport`, `storage`),
  not from generic layer labels with no ownership.
- `apps/` vs `tools/`: use `apps/` for user-facing programs and `tools/` for developer utilities
  when the distinction matters. Do not create both if the distinction is artificial.
- `tests/` matches the verification levels actually present. Do not add benchmark or integration
  directories merely to mirror another repository.

## Header Visibility Decision Matrix

| Header use | Default location | Include style | Notes |
| --- | --- | --- | --- |
| Installed/public API or consumed by downstream code | `include/<project>/...` | `<project>/...` | The target exports `include/` as `PUBLIC`/`INTERFACE` using `BUILD_INTERFACE` (and `INSTALL_INTERFACE` when installed) |
| Used only by the library's own implementation | `src/<domain>/` | relative quote include or private `src/` include root | Do not export `src/` as `PUBLIC` |
| Needed by tests but not external consumers | Prefer testing through the public API; otherwise add an explicit test seam | Public header if it is a stable contract; private test include root if internal | For white-box tests, link a private internal object/static target with `PRIVATE` `src/` include path; do not promote internals into `include/` to satisfy tests. With `-fvisibility=hidden`/DLL exports, exporting internals requires approval |
| Header-only library or interface target | `include/<project>/...` | `<project>/...` | Use an `INTERFACE` target and exported include root; no dummy `.cpp` |
| Transitively included implementation header (`.inl`, `.tpp`, `-inl.h`) | `include/<project>/detail/...` | `<project>/detail/...` | Installed with the public header even though not user-facing API |
| Generated public header | build directory, exposed with `$<BUILD_INTERFACE:...>` | `<project>/...` | Do not commit generated headers to `include/` |
| Vendored/third-party header | isolated third-party directory or external package | as required by that library | Never edit upstream layout as part of an internal refactor |

Include rules:

- A public header should compile when included alone. Include what it uses; avoid relying on a
  previous header to provide types.
- In a `.cpp`, include its own header first where the project style does (this exposes missing
  includes in the header).
- Use angle-bracket project includes for public headers: `#include <project/config.hpp>`.
- Use quoted includes for co-located private headers when that is the project's established style;
  alternatively add `src/` as `PRIVATE` include directory and use unambiguous paths that do not
  collide with public `include/<project>/` names.
- Do not add `include/<project>` to the include path if the convention is
  `#include <project/header.hpp>`; add `include/` instead. Otherwise include directives become
  inconsistent and collision detection is weaker.
- Do not rewrite traditional `#ifndef` header guards unless a guard collision requires it; guard
  churn obscures the mechanical layout change.

## Partitioning by Responsibility

Use these heuristics in order:

1. **Consumer contract:** Is it part of the API consumers see? Put public headers in the public
   tree and keep implementation exceptions private.
2. **Reason to change:** Do files change for the same reason or depend on the same SDK/domain
   concept? Keep them together. Separate modules that change independently.
3. **Dependency direction:** Draw the allowed dependency arrows. Typical shape:

   ```text
   apps/tests
       │
       ▼
   orchestration/core ──► domain/models ──► backends (interface + adapters)
       │                       │
       ├──────────────► geometry / render / shared utilities
       ▼
   third-party libraries
   ```

   The exact nodes are project-specific; the important properties are acyclicity and explicit
   direction. A backend implementation should depend on its interface and SDK, not on unrelated
   backends.
4. **Granularity:** A folder should contain related code, not a single file with a wrapper folder
   unless the folder is an intentional component boundary. Avoid turning `utils/` into a dumping
   ground; shared code needs an owning domain or stays small in `core/`.
5. **Future extraction:** The directory tree should make a later library split possible, but do
   not create multiple targets until a real consumer, lifecycle, ABI, or dependency boundary
   exists.

## Build Configuration Boundaries

Keep the build graph explicit and target-based:

- Root `CMakeLists.txt`: minimum version, project declaration, language standard, options,
  dependency include, `enable_testing()`, and `add_subdirectory()` calls.
- `cmake/Dependencies.cmake`: package discovery, `FetchContent`, or dependency helper modules.
  This keeps root orchestration readable.
- `src/CMakeLists.txt`: library sources, target definitions, backend-conditional sources, public
  include paths, private warning options, and dependency usage requirements.
- `apps/CMakeLists.txt`: executable targets linking the library target; do not duplicate library
  source lists.
- `tests/CMakeLists.txt`: test/benchmark targets linking production targets, `add_test()` entries,
  and aggregate targets such as `run_tests`.

Useful generic shape (adapt names to the project):

```cmake
add_library(<lib> STATIC ${sources})
add_library(<project>::<lib> ALIAS <lib>)

target_compile_options(<lib> PRIVATE ${PROJECT_WARNING_FLAGS})
target_include_directories(<lib> PUBLIC
    "$<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>"
)
# Add INSTALL_INTERFACE:include if the project installs/exports headers.
target_include_directories(<lib> SYSTEM PUBLIC ${THIRD_PARTY_INCLUDE_DIRS})
target_link_libraries(<lib> PUBLIC OpenCV::OpenCV Threads::Threads ...)

if(USE_BACKEND_A)
    target_sources(<lib> PRIVATE backends/backend_a.cpp)
    target_compile_definitions(<lib> PUBLIC USE_BACKEND_A)
    target_link_libraries(<lib> PUBLIC BackendA::BackendA)
endif()
```

Rules of thumb:

- `PUBLIC` means both the target and its consumers need it because it is in the public contract.
  `PRIVATE` means only this target needs it. Do not fix missing requirements by making everything
  public.
- Keep `src/` include paths `PRIVATE`. If tests need internal headers, explicitly document that
  test seam rather than leaking the whole `src/` tree publicly.
- Keep warnings, sanitizer flags, and implementation-only definitions private unless they are
  intentionally part of the exported contract.
- Preserve existing target names, preset names, cache option names, and output names. Add aliases
  (`<project>::<lib>`) when they improve consumption without breaking existing callers.
- Conditional backend sources must be listed only when enabled; disabled dependencies must not be
  fetched/required or linked unnecessarily.
- Give tests explicit `WORKING_DIRECTORY` when they read paths relative to the repository root
  (for example, test fixtures under `data/`).
- Coordinate larger target/usage-requirement redesign with `engineer-modern-cmake`.

## Migration Mapping Template

Record the plan before editing:

| Old path | New path | Role | Visibility | Reason |
| --- | --- | --- | --- | --- |
| `src/thing.hpp` | `include/<project>/thing.hpp` | Public API | Public | Header is included by apps/consumers |
| `src/thing.cpp` | `src/<domain>/thing.cpp` | Implementation | Private | Owned by `<domain>` responsibility |
| `src/internal_helper.hpp` | `src/<domain>/internal_helper.hpp` | Internal header | Private | Only used by library implementation |
| `src/main.cpp` | `apps/<app>.cpp` | Executable entry point | App | Separates CLI wiring from library |
| `src/app.cpp` | `apps/<app>.cpp` | Executable entry point | App | Preserve target name `<app>` |
| `tests/test_x.cpp` | `tests/unit/test_x.cpp` | Unit test | Test | Mirrors existing verification category |
| `CMakeLists.txt` dependency block | `cmake/Dependencies.cmake` | Build config | Build | Isolates dependency setup from target graph |

For each move, note whether the target name, preset, option, or public include contract changes.
If any of those would change, stop and obtain explicit approval or provide a compatibility alias.

## Tooling and Documentation Checklist

Search for path assumptions before and after moving:

- formatter scripts/globs (`.clang-format`, CI format jobs);
- linter filters (`.clang-tidy` `HeaderFilterRegex`) and pre-commit hooks (`cppcheck -I include`);
- test discovery and CI commands that assume a cwd or binary path;
- README architecture sections, AGENTS/contributor instructions, developer scripts;
- specs, changelogs, or design docs that reference active source paths (historical records may
  intentionally stay unchanged unless the repository says to update them);
- packaging/install manifests, CMake exports, and source distributions;
- `.gitignore` entries for build directories, generated models, fixtures, or binaries.

Verification search examples:

```bash
git grep -nE 'src/[A-Za-z0-9_./-]+\.(hpp|h|cpp|cc)|#include "' || true
git grep -nE 'HeaderFilterRegex|pre-commit|clang-format|clang-tidy' || true
git diff --check
```

Also verify no private absolute paths, usernames, hostnames, or credentials were introduced into
tracked files.

## Validation Playbook

Run the smallest complete matrix the environment supports:

1. Reconfigure from a clean build directory for the primary preset (this catches stale generated
   source lists and cached include paths).
2. Build all targets. Run with `-DWERROR=ON` or the repository's strict mode when available.
3. Run unit tests, integration tests, and `ctest --output-on-failure`; include benchmarks only when
   the layout move affects them or the project expects them.
4. Test each selectable backend/optional component that can be built locally. If a GPU, vendor
   SDK, network download, or external asset is unavailable, report it as unvalidated rather than
   claiming full coverage.
5. If install/export rules exist, run `cmake --install <build-dir> --prefix <tmp-dir>` and verify
   headers install under `include/<project>/...` without duplicating the project directory and
   without omitting transitively included `detail/` or `.inl`/`.tpp` headers.
6. Stage the changes and inspect `git diff --staged -M --summary --stat` to confirm renames were
   detected, then review the diff for unrelated formatting or logic changes. For small files whose
   includes were rewritten, commit pure `git mv` moves separately from include edits if Git reports
   a delete/add instead of a rename.
7. If a formatter/pre-commit hook is configured, run it and verify its output is limited to
   intentional changes. Avoid reformatting untouched files solely because a different formatter
   version is installed.

## Common Failure Modes

| Failure | Symptom | Prevention |
| --- | --- | --- |
| Blind header move | Internal details become public API and install/export surface grows | Classify headers by consumer contract first |
| Public include-root mistake | `#include <project/header.hpp>` fails or requires `include/project` in the path | Export `include/`, not `include/<project>/` |
| Leaking private tree | Consumers compile because `src/` is in `PUBLIC` include dirs | Keep `src/` `PRIVATE`; test private seam explicitly |
| Promoting internals for tests | White-box tests only compile by expanding the public API | Link a private internal object/static target; pause if symbol visibility blocks linking |
| Broken install tree | Installed headers land in `include/<project>/<project>/` or `detail/`/`.inl`/`.tpp` files are missing | Use `INSTALL_INTERFACE:include`; install transitively included headers; verify with `cmake --install` |
| Undetected rename | `git mv` plus rewritten small file appears as delete/add in history | Commit pure moves before include edits; verify with `git diff --staged -M --summary` |
| CMake rewrite drift | Target names, presets, or option behavior change silently | Record compatibility contract before editing; diff generated target names |
| Stale build confusion | Old `.o` files or cached paths hide missing include updates | Reconfigure cleanly and build from scratch |
| Test cwd regression | Integration tests fail to find `data/` or model files | Set `WORKING_DIRECTORY` in CTest or resolve fixtures from a defined base |
| Formatter noise | Huge diff hides the real layout change | Move/layout change separate from formatting; inspect diff by file |
| Premature fragmentation | Many tiny libraries and folders with no consumers | Keep one library and minimal folders until boundaries are proven |
| Tooling mismatch | clang-tidy/pre-commit/CI still scan old paths | Update filters/include flags and run grep checks |
