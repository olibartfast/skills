# Sources and Evidence Notes

Sources used by `modernize-cpp-project-layout`, what each contributes, and how strongly to rely
on it. No source here mandates the exact folder names of a specific repository; layout choices
remain project-specific trade-offs.

## Layout and physical design

- **Pitchfork Layout** — <https://github.com/vector-of-bool/pitchfork>
  Community layout specification for C++ projects with top-level `src/`, optional `include/`,
  `tests/`, `examples/`, `tools/`, and external/vendored content. Supports both *separated*
  header placement (`include/` public + `src/` private) and *merged* placement (public headers
  alongside sources under `src/`, private under `detail/`), chosen per library. Also requires
  embeddable projects to disable tests when built as a subproject and to provide a switch for
  consumers to disable tests/examples.
  Contribution: a reusable baseline for header boundaries, placement choices, and keeping
  test/tool code outside the library tree.
  Caveat: community convention, not a C++ standard or CMake requirement. `apps/` is this skill's
  convention, not part of Pitchfork's specification; optional directories and exact names remain
  project choices.

- **P1204R0, “Canonical Project Structure”** (Boris Kolpackov, WG21 proposal, 2018) —
  <https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2018/p1204r0.html>
  Proposal for a canonical C++ project structure with a project directory holding headers and
  sources together, plus separate tests, tools, and build files.
  Caveat: a proposal, not an adopted standard; treat it as design rationale rather than a
  compliance target. It deliberately keeps headers and sources together instead of using the
  `include/` + `src/` split that is this skill's default; verify current status before citing it
  as normative.

- **LLVM Project Layout** —
  <https://llvm.org/docs/GettingStarted.html#directory-layout> and
  <https://llvm.org/docs/Projects.html#source-tree-layout>
  Real-world example of a large C++ project with public headers under
  `<project>/include/<project>/`, implementation under a separate `lib/` tree, and tools/tests
  kept apart.
  Caveat: LLVM is a large monorepo with its own conventions (for example `lib/` instead of
  `src/`); copy the principle (public-header boundary and separation of concerns), not the
  literal directory names.

- **Google C++ Style Guide — Names and Order of Includes** —
  <https://google.github.io/styleguide/cppguide.html#Names_and_Order_of_Includes>
  Guidance on include ordering: the related header first, then C system headers, C++ standard
  library headers, other libraries' headers, and the project's own headers last.
  Caveat: a style guide for one organization, not a physical-layout specification; include order
  should follow the repository's own `.clang-format`/style configuration.

- **C++ Core Guidelines** — <https://isocpp.github.io/CppCoreGuidelines/cppcoreguidelines>
  General principles for interfaces, dependencies, resource ownership, and avoiding cyclic or
  excessive coupling.
  Caveat: philosophy and language-level guidance; it does not prescribe directory names or a
  CMake layout.

- **John Lakos, _Large-Scale C++ Software Design_ (1996)** and
  **_Large-Scale C++ Volume I: Process and Architecture_ (2019)**.
  Physical design, component boundaries, dependency management, and scaling concerns: group code
  by cohesion/change axis and keep dependency direction acyclic.
  Caveat: book-length methodology aimed at large systems; do not apply its full ceremony to a
  small library or prototype.

- **Robert C. Martin, _Clean Architecture_ (2017)**.
  The dependency rule: source-code dependencies should point toward stable, higher-level policy;
  boundaries should make independent reasons to change explicit.
  Caveat: architectural principles are language- and build-system-agnostic; translate them into
  concrete C++ include/CMake boundaries rather than mechanically copying layer names.

## CMake and tooling

- **CMake documentation**:
  - [`target_include_directories`](https://cmake.org/cmake/help/latest/command/target_include_directories.html)
    and
    [`target_link_libraries`](https://cmake.org/cmake/help/latest/command/target_link_libraries.html)
    — `PRIVATE`, `PUBLIC`, and `INTERFACE` usage requirements; the basis for not leaking `src/`
    and for exposing `include/` to consumers.
  - [`add_library`](https://cmake.org/cmake/help/latest/command/add_library.html) —
    `STATIC`/`SHARED`/`INTERFACE` libraries and namespaced `ALIAS` targets.
  - [`target_sources`](https://cmake.org/cmake/help/latest/command/target_sources.html) —
    `FILE_SET HEADERS` for declaring public headers; with CMake 3.24+,
    `CMAKE_VERIFY_INTERFACE_HEADER_SETS` checks that public headers compile standalone.
  - [`set_target_properties`](https://cmake.org/cmake/help/latest/command/set_target_properties.html)
    — `RUNTIME_OUTPUT_DIRECTORY`, `LIBRARY_OUTPUT_DIRECTORY`, and `ARCHIVE_OUTPUT_DIRECTORY` for
    preserving artifact locations when targets move between directories.
  - [Generator expressions](https://cmake.org/cmake/help/latest/manual/cmake-generator-expressions.7.html)
    — `BUILD_INTERFACE` and `INSTALL_INTERFACE` for build-tree versus installed include paths.
  - [`add_subdirectory`](https://cmake.org/cmake/help/latest/command/add_subdirectory.html) —
    splitting target definitions across component directories.
  - [`enable_testing`](https://cmake.org/cmake/help/latest/command/enable_testing.html) and
    [`add_test`](https://cmake.org/cmake/help/latest/command/add_test.html) — wiring CTest,
    test working directories, and test targets.
  - [CMake Presets](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html) — preserving
    reproducible configure/build entry points during layout changes.

  Caveat: these pages define CMake behavior, not a mandatory project directory layout. Use them
  to make the chosen layout's target boundaries correct and explicit.

- **Modern CMake** (Henry Schreiner) — <https://cliutils.gitlab.io/modern-cmake/>
  Practical target-based CMake guidance: avoid global state, attach requirements to targets,
  separate dependencies from target logic, and keep build configuration readable.
  Caveat: community guide; check compatibility with the repository's minimum CMake version and
  existing conventions.

- **Effective CMake** (Daniel Pfeifer, CppCon 2017) — talk on target-based CMake and usage
  requirements.
  Caveat: conference talk; pair with current official CMake documentation for command details.

## How to use these references

- Apply the **principles** (public API boundary, cohesive modules, acyclic dependency direction,
  target-based usage requirements), not a verbatim folder template from another project.
- Separate **tool constraints** (include resolution, CMake target semantics, install/export layout)
  from **project conventions** (domain folder names, public versus internal header policy, app
  versus tool naming).
- Verify any formatter, linter, CI, or packaging path assumptions against the actual repository
  before and after a migration.
- Treat all references as dated snapshots; check current versions of CMake documentation and
  style guides before acting in a repository with a different minimum CMake version or policy.
