# Host and session contracts

| Owner | Responsibilities |
| --- | --- |
| `busystack_git` | Git execution, repository identity, typed operations, reviewed preconditions and outcome reconciliation |
| `busystack_git_flutter` | Commit and Log content, review identity, workflow views, editors, drafts, native control composition and accessibility |
| Host application | Workspaces, windows, document lifecycle, navigation, trust, daemon transport, ARB localization and system services |

BusyMark mounts shared reviews in its existing document strip. BusyFiles mounts
them in its content slot and retains the browser subtree for Return to Files.
Both hosts keep their workspace header and navigation. Commit and Git Log
remain separate destinations. `GitFeatureSidebar`, `GitReviewContent` and
`GitReviewSurface` supply the shared content. `GitWorkspace` composes these
for hosts that consume the controller's review tabs directly.

## Review and operation ownership

- The Commit sidebar reads the real index and working state. Open a comparison
  for inspection. Stage files, hunks or selected lines through explicit actions
  bound to a current review. Use byte-preserving path identities for commands.
- Git Log puts selected commit information before changed files. Open selection
  in the native history modal with explicit confirmation and cancellation.
  Keep commit and parent endpoints immutable, including both paths of renames.
- A review captures its repository/worktree and content endpoints. Navigation,
  locale, text scale and display settings retain that identity. A fresh snapshot
  can invalidate staging preconditions without replacing the open comparison.
- Hold drafts and pending preferences under the worktree presentation key.
  Amend drafts also bind the reviewed HEAD. Conditional persistence preserves
  edits from another window. Host close guards stay mounted while Commit is
  hidden. A completed commit consumes only the submitted draft version.
- Protect dirty editor buffers before mutations. A completion may update only
  its owning review or dialog. Route selection dismisses only its selection
  surfaces. Close a management dialog before asking the host to open a worktree.
- Keep index edits separate from working bytes. Save the conflict result and
  stage its resolution as distinct actions. Preserve BOM, line-ending and
  final-newline provenance when reviewing edits, including clipboard input.
- Use the engine's restricted reads until the host explicitly authorizes an
  inspection. Keep prompts and trust in the originating host session.
  Cancellation and closing a surface leave sequencer abort as an explicit
  workflow. Keep uncertain network and commit outcomes visible until reviewed.

## Consumer verification

Run the shared ownership check from the Pub-resolved UI package with
`--consumer /path/to/busymark` or `--consumer /path/to/busyfiles`. Run
`tool/check_native_presentation.dart` against the actual host adapter roots
and their reachable rendering code. Each host runs its native contract tests
and its installed application acceptance workflow using one resolved engine
and UI package.
