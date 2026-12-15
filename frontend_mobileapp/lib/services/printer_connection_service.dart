import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:blue_thermal_printer/blue_thermal_printer.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_blue_plus/flutter_blue_plus.dart' as ble;
import 'package:image/image.dart' as img;
import 'package:permission_handler/permission_handler.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'printers/escpos_driver.dart';
import 'printers/printer_driver.dart';
import 'printers/printer_profile.dart';
import 'printers/soc_driver.dart';
import 'printers/yhk_driver.dart';

/// One connection owner for all receipt renderers. It fingerprints BLE by GATT
/// characteristics, persists the selected protocol/calibration, and keeps the
/// existing Classic Bluetooth ESC/POS connection working.
class PrinterConnectionService {
  PrinterConnectionService._();

  static final PrinterConnectionService instance = PrinterConnectionService._();
  static const _profileKey = 'thermal_printer_profiles_v1';
  static const _activeProfileKey = 'active_thermal_printer_profile_v1';
  static const _socWriteUuid = '0000ae01-0000-1000-8000-00805f9b34fb';
  static const _uartUuids = {
    '49535343-8841-43f4-a8d4-ecbe34729bb3',
    '0000ff02-0000-1000-8000-00805f9b34fb',
  };

  final BlueThermalPrinter _classic = BlueThermalPrinter.instance;
  final Map<PrinterDriverKind, PrinterDriver> _drivers = {
    PrinterDriverKind.escPos: EscPosDriver(),
    PrinterDriverKind.yhk: YhkDriver(),
    PrinterDriverKind.soc: SocDriver(),
  };

  ble.BluetoothDevice? _bleDevice;
  ble.BluetoothCharacteristic? _bleWriteCharacteristic;
  PrinterProfile? _activeProfile;

  PrinterProfile? get activeProfile => _activeProfile;

  Future<bool> isConnected() async {
    if (_activeProfile?.transport == PrinterTransport.ble) {
      return _bleDevice?.isConnected ?? false;
    }
    return (await _classic.isConnected) ?? false;
  }

  Future<List<ble.ScanResult>> scanBlePrinters() async {
    await _ensureBluetoothPermissions();
    if (!await ble.FlutterBluePlus.isSupported) return const [];
    if (ble.FlutterBluePlus.adapterStateNow != ble.BluetoothAdapterState.on) {
      throw StateError('Turn on Bluetooth before searching for printers.');
    }
    await ble.FlutterBluePlus.startScan(timeout: const Duration(seconds: 6));
    await Future<void>.delayed(const Duration(seconds: 6));
    return ble.FlutterBluePlus.lastScanResults;
  }

  /// Connects and fingerprints a BLE printer. SOC is selected by its AE01 GATT
  /// write characteristic; known UART characteristics use generic ESC/POS.
  Future<PrinterProfile> connectBle(ble.ScanResult result) async {
    await _ensureBluetoothPermissions();
    final device = result.device;
    for (var attempt = 0; attempt < 3; attempt++) {
      try {
        if (!device.isConnected) {
          await device.connect(timeout: const Duration(seconds: 8));
        }
        final services = await device.discoverServices();
        final fingerprint = _fingerprintBle(services);
        if (fingerprint == null) {
          await device.disconnect();
          throw UnsupportedError(
            'This BLE device has no writable thermal-printer characteristic.',
          );
        }
        _bleDevice = device;
        _bleWriteCharacteristic = fingerprint.characteristic;
        final profile = PrinterProfile(
          id: device.remoteId.str,
          name: result.advertisementData.advName.isNotEmpty
              ? result.advertisementData.advName
              : device.platformName,
          transport: PrinterTransport.ble,
          driver: fingerprint.driver,
          paperWidthPixels: 384,
          writeCharacteristicUuid: fingerprint.characteristic.uuid.str,
          // The supplied YHK program establishes these only for YHK. SOC
          // already renders correctly with its LSB row protocol.
          rotate180: false,
          invert: false,
        );
        await _activate(profile);
        return profile;
      } catch (_) {
        if (attempt == 2) rethrow;
        await Future<void>.delayed(const Duration(seconds: 1));
      }
    }
    throw StateError('Could not connect to the BLE printer.');
  }

  /// Classic Bluetooth printers are connected through the app's existing SPP
  /// plugin. The name is only a fallback heuristic; the calibration test lets
  /// the user select YHK when a manufacturer does not advertise its model.
  Future<PrinterProfile> connectClassic(BluetoothDevice device) async {
    await _ensureBluetoothPermissions();
    await _classic.connect(device);
    final name = device.name ?? 'Thermal printer';
    final isYhk = name.toLowerCase().contains('yhk');
    final profile = PrinterProfile(
      id: device.address ?? name,
      name: name,
      transport: PrinterTransport.classic,
      driver: isYhk ? PrinterDriverKind.yhk : PrinterDriverKind.escPos,
      paperWidthPixels: 384,
      rotate180: isYhk,
      invert: isYhk,
    );
    await _activate(profile);
    return profile;
  }

  Future<void> disconnect() async {
    if (_activeProfile?.transport == PrinterTransport.ble) {
      await _bleDevice?.disconnect();
      _bleDevice = null;
      _bleWriteCharacteristic = null;
    } else {
      await _classic.disconnect();
    }
    _activeProfile = null;
  }

  Future<void> printImage(img.Image image) async {
    final profile = _activeProfile;
    if (profile == null || !await isConnected()) {
      throw StateError('Printer not connected');
    }
    await _drivers[profile.driver]!.printImage(image, profile, _write);
  }

  Future<void> printCalibrationTest() async {
    final profile = _activeProfile;
    if (profile == null || !await isConnected()) {
      throw StateError('Printer not connected');
    }
    await _drivers[profile.driver]!.printTest(profile, _write);
  }

  Future<void> updateCalibration({
    PrinterDriverKind? driver,
    bool? rotate180,
    bool? invert,
    int? threshold,
    int? energy,
    int? speed,
  }) async {
    final profile = _activeProfile;
    if (profile == null) throw StateError('No active printer profile');
    _activeProfile = profile.copyWith(
      driver: driver,
      rotate180: rotate180,
      invert: invert,
      threshold: threshold,
      energy: energy,
      speed: speed,
    );
    await _saveProfile(_activeProfile!);
  }

  Future<void> _write(Uint8List bytes) async {
    if (_activeProfile?.transport == PrinterTransport.classic) {
      await _classic.writeBytes(bytes);
      return;
    }
    final characteristic = _bleWriteCharacteristic;
    final device = _bleDevice;
    if (characteristic == null || device == null || !device.isConnected) {
      throw StateError('BLE printer is no longer connected');
    }
    final chunkSize = (device.mtuNow - 3).clamp(20, 180);
    for (var offset = 0; offset < bytes.length; offset += chunkSize) {
      final end = (offset + chunkSize).clamp(0, bytes.length);
      await characteristic.write(
        bytes.sublist(offset, end),
        withoutResponse: characteristic.properties.writeWithoutResponse,
      );
      if (_activeProfile?.driver == PrinterDriverKind.soc) {
        await Future<void>.delayed(const Duration(milliseconds: 15));
      }
    }
  }

  _BleFingerprint? _fingerprintBle(List<ble.BluetoothService> services) {
    for (final service in services) {
      for (final characteristic in service.characteristics) {
        final uuid = characteristic.uuid.str.toLowerCase();
        if (uuid == _socWriteUuid &&
            (characteristic.properties.write ||
                characteristic.properties.writeWithoutResponse)) {
          return _BleFingerprint(PrinterDriverKind.soc, characteristic);
        }
      }
    }
    for (final service in services) {
      for (final characteristic in service.characteristics) {
        final uuid = characteristic.uuid.str.toLowerCase();
        if (_uartUuids.contains(uuid) &&
            (characteristic.properties.write ||
                characteristic.properties.writeWithoutResponse)) {
          return _BleFingerprint(PrinterDriverKind.escPos, characteristic);
        }
      }
    }
    return null;
  }

  Future<void> _activate(PrinterProfile profile) async {
    _activeProfile = profile;
    await _saveProfile(profile);
    final preferences = await SharedPreferences.getInstance();
    await preferences.setString(_activeProfileKey, profile.id);
  }

  Future<void> _saveProfile(PrinterProfile profile) async {
    final preferences = await SharedPreferences.getInstance();
    final profiles = await savedProfiles();
    profiles.removeWhere((saved) => saved.id == profile.id);
    profiles.add(profile);
    await preferences.setString(
      _profileKey,
      jsonEncode(profiles.map((saved) => saved.toJson()).toList()),
    );
  }

  Future<List<PrinterProfile>> savedProfiles() async {
    final preferences = await SharedPreferences.getInstance();
    final raw = preferences.getString(_profileKey);
    if (raw == null) return [];
    try {
      return (jsonDecode(raw) as List<dynamic>)
          .map(
              (value) => PrinterProfile.fromJson(value as Map<String, dynamic>))
          .toList();
    } on FormatException {
      return [];
    }
  }

  Future<void> _ensureBluetoothPermissions() async {
    if (kIsWeb || !Platform.isAndroid) return;
    final statuses = await [
      Permission.bluetoothScan,
      Permission.bluetoothConnect,
    ].request();
    if (statuses.values.any((status) => !status.isGranted)) {
      throw StateError('Bluetooth permission is required to find printers.');
    }
  }
}

class _BleFingerprint {
  const _BleFingerprint(this.driver, this.characteristic);

  final PrinterDriverKind driver;
  final ble.BluetoothCharacteristic characteristic;
}
