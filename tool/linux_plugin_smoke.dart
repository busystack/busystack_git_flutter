import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const SizedBox.shrink());
  try {
    const icons = MethodChannel('busystack_git_flutter/icons');
    for (final rtl in [false, true]) {
      final png = await icons.invokeMethod<Uint8List>('sidebar', {
        'scale': 2,
        'rtl': rtl,
      });
      if (png == null) throw StateError('Missing native sidebar icon');
      final codec = await ui.instantiateImageCodec(png);
      final frame = await codec.getNextFrame();
      final size = (frame.image.width, frame.image.height);
      frame.image.dispose();
      codec.dispose();
      if (size != (32, 32))
        throw StateError('Unexpected sidebar icon size $size');
    }
    stdout.writeln('The installed GTK plugin served both icon directions.');
    exit(0);
  } on Object catch (error) {
    stderr.writeln(error);
    exit(1);
  }
}
