#!/usr/bin/env bash
set -euo pipefail

source_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
flutter="${FLUTTER:-flutter}"
temp="$(mktemp -d)"
trap 'rm -rf -- "$temp"' EXIT
app="$temp/app"

"$flutter" create --empty --no-pub --platforms=linux --project-name git_plugin_smoke "$app"
python3 - "$source_root" "$app" <<'PY'
import json
from pathlib import Path
import sys

source, app = map(Path, sys.argv[1:])
(app / 'pubspec.yaml').write_text(f'''name: git_plugin_smoke
publish_to: none
environment:
  sdk: ^3.12.1
dependencies:
  flutter:
    sdk: flutter
  busystack_git_flutter:
    path: {json.dumps(str(source))}
''')
(app / 'lib/main.dart').write_bytes((source / 'tool/linux_plugin_smoke.dart').read_bytes())
(app / 'pubspec.lock').write_bytes((source / 'pubspec.lock').read_bytes())
PY

cd "$app"
"$flutter" pub get --offline
"$flutter" build linux --release --no-pub
bundle="$(find build/linux -type f -path '*/release/bundle/git_plugin_smoke' -print -quit)"
test -n "$bundle"
GDK_BACKEND=x11 dbus-run-session -- xvfb-run -a timeout 30s "$bundle"
