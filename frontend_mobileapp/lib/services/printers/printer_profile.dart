enum PrinterDriverKind { escPos, yhk, soc }

enum PrinterTransport { classic, ble }

/// Persisted per-printer calibration. A profile is deliberately local: Bluetooth
/// identifiers are device-specific and must never be shared between shops.
class PrinterProfile {
  const PrinterProfile({
    required this.id,
    required this.name,
    required this.transport,
    required this.driver,
    required this.paperWidthPixels,
    this.writeCharacteristicUuid,
    this.rotate180 = false,
    this.invert = false,
    this.threshold = 175,
    this.energy = 0xd4c0,
    this.speed = 0x28,
  });

  final String id;
  final String name;
  final PrinterTransport transport;
  final PrinterDriverKind driver;
  final int paperWidthPixels;
  final String? writeCharacteristicUuid;
  final bool rotate180;
  final bool invert;
  final int threshold;
  final int energy;
  final int speed;

  PrinterProfile copyWith({
    PrinterDriverKind? driver,
    bool? rotate180,
    bool? invert,
    int? threshold,
    int? energy,
    int? speed,
  }) {
    return PrinterProfile(
      id: id,
      name: name,
      transport: transport,
      driver: driver ?? this.driver,
      paperWidthPixels: paperWidthPixels,
      writeCharacteristicUuid: writeCharacteristicUuid,
      rotate180: rotate180 ?? this.rotate180,
      invert: invert ?? this.invert,
      threshold: threshold ?? this.threshold,
      energy: energy ?? this.energy,
      speed: speed ?? this.speed,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'name': name,
        'transport': transport.name,
        'driver': driver.name,
        'paperWidthPixels': paperWidthPixels,
        'writeCharacteristicUuid': writeCharacteristicUuid,
        'rotate180': rotate180,
        'invert': invert,
        'threshold': threshold,
        'energy': energy,
        'speed': speed,
      };

  factory PrinterProfile.fromJson(Map<String, dynamic> json) {
    return PrinterProfile(
      id: json['id'] as String,
      name: json['name'] as String? ?? 'Thermal printer',
      transport: PrinterTransport.values.byName(json['transport'] as String),
      driver: PrinterDriverKind.values.byName(json['driver'] as String),
      paperWidthPixels: json['paperWidthPixels'] as int? ?? 384,
      writeCharacteristicUuid: json['writeCharacteristicUuid'] as String?,
      rotate180: json['rotate180'] as bool? ?? false,
      invert: json['invert'] as bool? ?? false,
      threshold: json['threshold'] as int? ?? 175,
      energy: json['energy'] as int? ?? 0xd4c0,
      speed: json['speed'] as int? ?? 0x28,
    );
  }
}
