import 'dart:typed_data';

import 'package:image/image.dart' as img;

import 'printer_driver.dart';
import 'printer_profile.dart';

/// YHK printers speak ESC/POS raster data over Classic Bluetooth, but require
/// their vendor start sequence and use an upside-down/inverted raster.
class YhkDriver implements PrinterDriver {
  @override
  Future<void> printImage(
    img.Image image,
    PrinterProfile profile,
    PrinterWrite write,
  ) async {
    await write(Uint8List.fromList(const [0x1b, 0x40]));
    await write(Uint8List.fromList(const [0x1d, 0x49, 0xf0, 0x19]));
    await write(Uint8List.fromList(_raster(image, profile)));
    await write(Uint8List.fromList(const [0x0a, 0x0a, 0x0a, 0x0a]));
  }

  @override
  Future<void> printTest(PrinterProfile profile, PrinterWrite write) {
    final image = img.Image(width: profile.paperWidthPixels, height: 48);
    img.fill(image, color: img.ColorRgb8(255, 255, 255));
    img.fillRect(image,
        x1: 0,
        y1: 12,
        x2: image.width - 1,
        y2: 35,
        color: img.ColorRgb8(0, 0, 0));
    return printImage(image, profile, write);
  }

  List<int> _raster(img.Image image, PrinterProfile profile) {
    final widthBytes = (image.width + 7) ~/ 8;
    final data = <int>[
      0x1d,
      0x76,
      0x30,
      0x00,
      widthBytes & 0xff,
      (widthBytes >> 8) & 0xff,
      image.height & 0xff,
      (image.height >> 8) & 0xff
    ];
    for (var y = 0; y < image.height; y++) {
      data.addAll(ThermalRaster.row(image, y, profile, lsbFirst: false));
    }
    return data;
  }
}
