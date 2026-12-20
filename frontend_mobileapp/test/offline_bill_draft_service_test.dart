import 'package:flutter_test/flutter_test.dart';
import 'package:frontend_mobileapp/features/voice/services/offline_bill_draft_service.dart';
import 'package:frontend_mobileapp/models/item.dart';

void main() {
  const service = OfflineBillDraftService();
  final inventory = [
    Item(
      id: 'milk',
      names: const ['Milk', 'Doodh', 'दूध'],
      price: 60,
      unit: 'litre',
      category: 'Dairy',
    ),
    Item(
      id: 'sugar',
      names: const ['Sugar', 'Chini', 'चीनी'],
      price: 45,
      unit: 'kg',
      category: 'Daily Essentials',
    ),
    Item(
      id: 'moong-dal',
      names: const ['Moong Dal', 'Mung Dal', 'मूंग दाल'],
      price: 120,
      unit: 'kg',
      category: 'Pulses',
    ),
  ];

  test('matches cached aliases and converts quantities to the inventory unit',
      () {
    final result = service.createDraft(
      transcript: '2 litre doodh aur 500 gram chini aur aadha kilo moong dal',
      inventory: inventory,
    );

    expect(result.unresolved, isEmpty);
    expect(result.items, hasLength(3));
    expect(result.items[0]['name'], 'Milk');
    expect(result.items[0]['quantity'], 2);
    expect(result.items[1]['name'], 'Sugar');
    expect(result.items[1]['quantity'], .5);
    expect(result.items[2]['name'], 'Moong Dal');
    expect(result.items[2]['quantity'], .5);
  });

  test('never adds an item which is absent from cached inventory', () {
    final result = service.createDraft(
      transcript: '2 kilo atta',
      inventory: inventory,
    );

    expect(result.items, isEmpty);
    expect(result.message, contains('No saved inventory item matched'));
  });
}
