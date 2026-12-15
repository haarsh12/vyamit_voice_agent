import 'dart:typed_data';

import 'package:image/image.dart' as img;

import 'printer_profile.dart';

typedef PrinterWrite = Future<void> Function(Uint8List bytes);

abstract class PrinterDriver {
  Future<void> printImage(
    img.Image image,
    PrinterProfile profile,
    PrinterWrite write,
  );

  /// A very small diagnostic print, used during one-time calibration.
  Future<void> printTest(PrinterProfile profile, PrinterWrite write);
}

/// Converts rendered receipts into rows of black pixels without modifying the
/// shared renderer. All drivers use this so a receipt looks the same on each
/// supported printer after its profile is calibrated.
class ThermalRaster {
  static List<int> row(
    img.Image image,
    int y,
    PrinterProfile profile, {
    required bool lsbFirst,
  }) {
    final widthBytes = (image.width + 7) ~/ 8;
    final data = List<int>.filled(widthBytes, 0);
    for (var byteIndex = 0; byteIndex < widthBytes; byteIndex++) {
      for (var bit = 0; bit < 8; bit++) {
        final x = (byteIndex * 8) + bit;
        if (x >= image.width) continue;
        final sourceX = profile.rotate180 ? image.width - 1 - x : x;
        final sourceY = profile.rotate180 ? image.height - 1 - y : y;
        final pixel = image.getPixel(sourceX, sourceY);
        var luminance = img.getLuminance(pixel).toDouble();
        if (luminance <= 1) luminance *= 255;
        var black = pixel.a > 0 && luminance < profile.threshold;
        if (profile.invert) black = !black;
        if (black) {
          data[byteIndex] |= lsbFirst ? (1 << bit) : (1 << (7 - bit));
        }
      }
    }
    return data;
  }
}
