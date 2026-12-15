import 'dart:typed_data';

import 'package:image/image.dart' as img;

import 'printer_driver.dart';
import 'printer_profile.dart';

/// Driver for SC03h/iPrint-compatible BLE system-on-chip printers. These use
/// the proprietary 0x51 0x78 protocol, not ESC/POS.
class SocDriver implements PrinterDriver {
  @override
  Future<void> printImage(
    img.Image image,
    PrinterProfile profile,
    PrinterWrite write,
  ) async {
    await write(Uint8List.fromList(_packet(0xaf, [
      profile.energy & 0xff,
      (profile.energy >> 8) & 0xff,
    ])));
    await write(Uint8List.fromList(_packet(0xbe, const [0x00])));
    await write(Uint8List.fromList(_packet(0xbd, [profile.speed & 0xff])));
    for (var y = 0; y < image.height; y++) {
      await write(Uint8List.fromList(
        _packet(0xa2, ThermalRaster.row(image, y, profile, lsbFirst: true)),
      ));
    }
    await write(Uint8List.fromList(_packet(0xa1, const [0x50, 0x00])));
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

  List<int> _packet(int command, List<int> payload) => [
        0x51,
        0x78,
        command,
        0x00,
        payload.length & 0xff,
        (payload.length >> 8) & 0xff,
        ...payload,
        _crc8(payload),
        0xff,
      ];

  int _crc8(List<int> data) {
    var crc = 0;
    for (final value in data) {
      crc ^= value;
      for (var bit = 0; bit < 8; bit++) {
        crc = (crc & 0x80) == 0 ? (crc << 1) : ((crc << 1) ^ 0x07);
        crc &= 0xff;
      }
    }
    return crc;
  }
}
