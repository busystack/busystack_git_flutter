# BusyStack Git for Flutter

Shared Linux desktop views for Git review and repository workflows. BusyMark
and BusyFiles use the same Commit, Git Log, comparison and workflow surfaces.
The package delegates repository operations to `busystack_git` and uses
`material_ui` 1.1.0 and Yaru 12.0.0 for its native presentation contracts.

## Installation

Use Dart 3.12.1 or later and Flutter 3.47.5 or later. Release CI uses official
Flutter 3.50.1. Add the following dependency and commit the resolved application
lockfile.

```yaml
dependencies:
  busystack_git_flutter:
    git:
      url: https://github.com/busystack/busystack_git_flutter.git
      tag_pattern: v{{version}}
    version: ^0.3.0
```

The library requires `busystack_git` `^0.1.1`. If the host imports engine APIs
directly, declare the engine using the same
`https://github.com/busystack/busystack_git.git` URL, tag pattern
`v{{version}}` and compatible version constraint. Pub selects one engine for
the entire application. The library's own lockfile pins its test and build
inputs. Each consuming application resolves and locks its graph independently.

## Host integration

Implement `GitHost` using the application's document and folder opening,
workspace navigation, native menus and dialogs, repository trust, dirty-buffer
preflight, localization and draft storage. Linux hosts use
`YaruGitPresentation` and the shared semantic glyph catalog. Create a
`GitSession` for each attached worktree and dispose it when its surface closes.
Obtain its `GitClient` from a background engine client or the host's
authenticated daemon adapter.

```dart
import 'package:busystack_git_flutter/busystack_git_flutter.dart';
import 'package:flutter/widgets.dart';

Future<GitSession> attachGit(
  GitClient client,
  RepositoryId repository,
  GitHost host,
) async {
  final session = GitSession(client: client, repository: repository, host: host);
  await session.start();
  return session;
}

Widget gitWorkspace(
  GitSession session,
  Widget header,
  Future<bool> Function() mayCloseReview,
) => GitWorkspace(
  session: session,
  sidebarHeader: header,
  mayCloseReview: mayCloseReview,
);
```

Hosts with existing sidebar and document slots can mount `GitFeatureSidebar`
and use `GitHost.mountReview` with `GitReviewSurface`. Review targets capture
their repository and content versions, so switching documents cannot retarget
a comparison. Use `GitHostScope` when embedding focused controls directly.
See [host and session contracts](docs/one-git-ui.md) and
[native presentation](docs/native-presentation.md).

## Linux runtime

The engine requires Linux 5.3 or newer with pidfds, the first-party native
supervisor and the controlled Git runtime. Resolve the engine through Pub
before building it. Build and install it to separate output directories.

```sh
flutter pub get --enforce-lockfile
engine="$(python3 tool/package_root.py busystack_git)"
python3 "$engine/tool/build_runtime.py" --build-dir "$PWD/build/git-native"
cmake --install build/git-native --prefix "$PWD/build/git-installed" --component Runtime
export BUSYSTACK_GIT_EXECUTABLE="$PWD/build/git-installed/libexec/git-runtime/bin/git"
export BUSYSTACK_TEST_GIT="$BUSYSTACK_GIT_EXECUTABLE"
export BUSYSTACK_GIT_HELPER_PATH="$PWD/build/git-installed/libexec/busystack/busystack-git-helper"
```

The GTK plugin requires CMake 3.24+, GTK 3.24+ and ATK 2.30+. It exposes
native AT-SPI table, row and action semantics. The host supplies its content
`GtkOverlay` through
`busystack_git_flutter_plugin_set_accessibility_host` before plugin
registration. Flutter owns rendering and keyboard interaction. The plugin
keeps weak references to the view and overlay.

## Development

For simultaneous engine development, add an uncommitted
`pubspec_overrides.yaml` containing the following configuration and run
`flutter pub get`.

```yaml
dependency_overrides:
  busystack_git:
    path: ../busystack_git
```

Use `flutter pub get --offline --enforce-lockfile` with the committed
lockfile and a cache prepared by online resolution. The native engine can
build offline from its bundled, checksum-verified Git sources. Package the
installed runtime and retain its corresponding source and license terms.
See the [engine release](https://github.com/busystack/busystack_git/releases/tag/v0.1.1).

On Ubuntu 24.04, install the native prerequisites listed in
[CI](.github/workflows/check.yml). The typography tests require
`fonts-noto-core` for regular and bold Noto Sans Arabic. They load the Latin
Ubuntu faces from Yaru. Native icon verification uses Adwaita and the
`librsvg2-common` SVG loader. The full workflow also runs real repository
fixtures, native AT-SPI tests, Clang ThinLTO and a GTK plugin loading test.

```sh
dart format --output=none --set-exit-if-changed .
flutter analyze --no-pub
flutter test --no-pub --concurrency=1
python3 tool/test_consumer_consistency.py
python3 tool/check_consumer_consistency.py
dart run tool/test_native_presentation_audit.dart
dart run tool/check_native_presentation.dart
```

## Releases

Create `release/vX.Y.Z`, update the pubspec version and changelog, and open a
pull request to `main`. Squash merge after required CI passes. Wait for CI on
the merged revision, then publish its immutable `vX.Y.Z` tag and GitHub Release.
Verify the tag through Dart Pub Git resolution. The engine is versioned
independently. Use its qualified release for Flutter release verification.

## License

[Apache-2.0](LICENSE).
