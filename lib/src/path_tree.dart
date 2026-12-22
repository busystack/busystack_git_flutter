import 'package:busystack_git/busystack_git.dart';

bool gitPathWithin(RepoPath path, RepoPath parent) {
  final bytes = path.bytes;
  final prefix = parent.bytes;
  if (bytes.length <= prefix.length || bytes[prefix.length] != 47) return false;
  for (var i = 0; i < prefix.length; i++) {
    if (bytes[i] != prefix[i]) return false;
  }
  return true;
}

Iterable<RepoPath> gitTreeParents(RepoPath path) sync* {
  final bytes = path.bytes;
  for (var i = 0; i < bytes.length; i++) {
    if (bytes[i] == 47) yield RepoPath(bytes.sublist(0, i));
  }
}

// Group descendants by their raw prefixes even when a final component has
// invalid UTF-8 and gives the complete display path a different spelling.
int compareGitTreePaths(RepoPath left, RepoPath right) {
  final a = left.bytes, b = right.bytes;
  for (var i = 0; i < a.length && i < b.length; i++) {
    final order = a[i].compareTo(b[i]);
    if (order != 0) return order;
  }
  return a.length.compareTo(b.length);
}
