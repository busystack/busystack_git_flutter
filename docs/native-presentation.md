# Native presentation

`GitPresentation` provides native control roles, row geometry and text
measurement. `YaruGitPresentation` and `GitNativeDialog` implement the
shared Linux composition. Hosts provide their semantic glyph map, theme,
localized messages, menus, dialog lifetimes and native services through
`GitHost`. A missing scope or glyph fails at the point of use. Native menu
failure reports an operational error and preserves cancellation semantics.

## Navigation and interaction

- Commit and Git Log use `NativeSidebarHeader`. Branch and log subject are
  informational. The compact branch or commit selection action precedes the
  semantic Actions menu. Refresh has one location in Actions.
- The Git Log inspector provides compact metadata and a native changed-file
  tree. Commit Actions owns Details and Copy Commit Hash. Historical file rows
  use contextual menus from secondary click or the keyboard, with ordinary
  activation opening an independent comparison.
- The history selector owns its graph, references, filters and selected commit.
  Arrow keys move within reference results and wrap. Tab and Shift+Tab move
  to surrounding controls. Text input keeps its IME composition.
- Two-way comparisons use one measured toolbar with a native checked mode
  menu. The three-way editor keeps separate pane choices. Shared change rows
  use semantic state and conditional file/folder slots.
- Use `NativeFocusIndicator` and `NativeFocusStyle` for restrained keyboard
  emphasis. Pointer activation preserves the applicable focus behavior.
  Keep accessible names, roles, enabled state, focus and activation on one
  semantic action node. Verify high contrast, both themes, RTL and text scale.
- Style inline, standard and suggested actions with their distinct roles.
  Keep native text selection services connected to the original Flutter
  controller, selection, composition and undo. Render Git notifications via
  `showGitNotification` with host-localized copy and lifetime guards.

## Accessibility and verification

Flutter owns visual rendering and keyboard interaction. The Linux plugin
publishes ATK identities, selection and actions through the host's native
overlay. Pages are bounded and callbacks bind to a view generation. A native
handoff failure retains Flutter semantics and exposes recovery.

Run the resolved native presentation audit and its self-tests. The analyzer
follows constructors, aliases, tear-offs, helpers, inherited renderers and host
callback paths. It rejects stock Material controls, generic fallback menus and
unresolved or empty audit inputs. Use the full scope for Git rendering and
notifications. Reserve geometry-only audits for non-Git host surfaces.

Host acceptance covers the real BusyMark and BusyFiles adapters, rendered
mouse and keyboard interactions and native AT-SPI. The shared GTK CTest suite
and release plugin fixture exercise the GTK build, accessibility and icon
channel on Linux X11.
