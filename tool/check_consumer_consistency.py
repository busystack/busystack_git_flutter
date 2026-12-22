#!/usr/bin/env python3
"""Verify shared source ownership and the native contract in resolved consumers."""
import argparse
from pathlib import Path
import re
import sys

# Consumers can run this tool directly from the read-only Pub checkout.
sys.dont_write_bytecode = True
from package_root import package_root

def check_screen_ownership(source, location):
    # Match calls regardless of an import prefix. Shared layout primitives in
    # host source would let another Commit/Log/history/review panel emerge.
    duplicate = re.search(
        r'\b(?:GitCommitView|GitLogView|GitDiffView|GitBranchesView|'
        r'GitChangeRow|GitReferenceRow|GitHistoryLayout|GitDiffDocumentSelection|'
        r'GitFeatureHeader|GitReviewTabStrip)\s*\(', source)
    assert duplicate is None, f'{location}: app-owned Git screen/layout composition'


def check_workspace_ownership(source):
    assert 'GitFeatureSidebar(' in source and 'GitReviewContent(' in source
    assert not re.search(r'\b(?:GitChoiceBar|GitSplitter)\s*\(|\b_compactReview\b', source), 'Retired GitWorkspace composition returned'


def check_review_ownership(source, location):
    # Only the canonical ordinary review and the specialized editable conflict
    # transaction may construct a diff. Named constructors count as well.
    calls = re.findall(r'\bGitDiffView(?:\.\w+)?\s*\(', source)
    expected = {'feature.dart': 1, 'conflict_view.dart': 1, 'diff_view.dart': 1}
    assert len(calls) == expected.get(Path(location).name, 0), f'{location}: competing diff construction'
    if Path(location).name == 'feature.dart':
        surface = source.index('class GitReviewSurface ')
        assert source.index('GitDiffView(', surface) > surface
    if Path(location).name == 'conflict_view.dart':
        assert re.search(r'Future<void> compareBase\(int stage\).*?GitDiffView\(.*?ContentKind\.conflictStage, stage: 1.*?ContentKind\.conflictStage, stage: stage', source, re.S), 'Only captured conflict-stage inspection is exempt'


def check_feature_contracts(feature, native, presentation, workspace, messages):
    assert not re.search(r'\b(?:GitFeatureHeader|GitSidebarSelector)\s*\(', feature), 'Git content must not replace application navigation'
    assert 'reserveStatus' not in native, 'Reserved status column returned'
    assert not re.search(r'final String\?\s+status\s*[,;]', presentation), 'Rows must receive semantic status'
    assert re.search(r'gitFilenameStyle\(\s*context,\s*status', native), 'Shared filename status resolver missing'
    assert re.search(r'commitAndPush\s*=\s*[\'"]Commit and Push[\'"]', messages), 'Commit and Push caption changed'
    for source, parameter in [(feature, 'mayClose'), (workspace, 'mayCloseReview')]:
        assert 'required this.' + parameter in source, 'Dismissal guard must be required'
        assert not re.search(r'Function\(\)\?\s*' + parameter + r'\b', source), 'Dismissal guard must be nonnullable'
    assert 'selected: visible' in native, 'History toggle must reflect actual reference sidebar visibility'
    assert 'foreground.withValues(alpha: alpha)' in native or ').foreground.withValues(alpha: alpha)' in native, 'Selected native action must retain neutral fill'


def main():
    shared = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--consumer', action='append', type=Path,
                        help='Consumer checkout with an existing Pub resolution')
    args = parser.parse_args()
    consumers = [p.resolve() for p in args.consumer or []]
    assert len(set(consumers)) == len(consumers), 'Consumer selection must be non-duplicated'
    check_feature_contracts(*[(shared / path).read_text() for path in ['lib/src/feature.dart', 'lib/src/linux_native.dart', 'lib/src/presentation.dart', 'lib/src/workspace.dart', 'lib/src/messages.dart']])
    check_workspace_ownership((shared / 'lib/src/workspace.dart').read_text())
    for path in (shared / 'lib/src').glob('*.dart'):
        check_review_ownership(path.read_text(), path.name)

    for root in consumers:
        name = root.name
        assert name in ['busymark', 'busyfiles'], 'Unknown consumer checkout'
        config = root / '.dart_tool/package_config.json'
        assert package_root(config, 'busystack_git_flutter') == shared, (
            f'{name}: run this check from the shared UI resolved by the consumer'
        )
        package_root(config, 'busystack_git')
        libraries = root / ('lib' if name == 'busymark' else 'apps/busyfiles_ui/lib')
        for path in libraries.rglob('*.dart'):
            assert not re.search(r'class\s+Git(?:CommitView|BranchesView|LogView|DiffView|HistoricalChangeTree|IndexEditor|SidebarTab|ChangesView|ProjectHistoryView|FileHistoryView|AuthorIdentityDialog)\b', path.read_text()), f'{name}: duplicated shared Git workflow in {path}'
        gate = root / ('tools/check_git_presentation.sh' if name == 'busymark' else 'scripts/verify.sh')
        assert 'check_native_presentation.dart' in gate.read_text(), f'{name}: missing native audit gate'
        host = 'BusyMarkGitPresentation' if name == 'busymark' else 'BusyFilesGitPresentation'
        design = libraries / ('src/git/application/shared_git_presentation.dart' if name == 'busymark' else 'src/app/busyfiles_design.dart')
        source = design.read_text()
        adapter = re.search(r'final class ' + host + r' extends git\.YaruGitPresentation\s*\{([^{}]*)\}', source)
        assert adapter, f'{name}: native Git renderer must be the canonical shared implementation'
        assert re.fullmatch(r'\s*const ' + host + r'\(\);\s*', adapter[1]), f'{name}: app-owned Git visual override'
        for path in libraries.rglob('*.dart'):
            source = path.read_text()
            check_screen_ownership(source, f'{name}: {path}')
        assert f'--host-root {host}' in gate.read_text(), f'{name}: missing resolved host rendering audit'
        assert 'check_consumer_consistency.py' in gate.read_text(), f'{name}: missing shared source consistency gate'
        contract = root / ('test/src/git/actions_native_contract_test.dart' if name == 'busymark' else 'apps/busyfiles_ui/test/git_actions_native_contract_test.dart')
        assert 'actionsPresentationContract(' in contract.read_text(), f'{name}: missing actual-host semantic regression'
    print(f'Shared source ownership passed for {len(consumers)} resolved consumer(s).')


if __name__ == '__main__':
    main()
