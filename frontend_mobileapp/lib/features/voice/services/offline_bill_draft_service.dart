import '../../../models/item.dart';

/// A deterministic, on-device transcript-to-bill converter.
///
/// It deliberately accepts only products from the locally cached inventory.
/// This means prices, units, and GST data always come from the shop's last
/// synced catalogue; a guessed product is never inserted at a made-up price.
class OfflineBillDraftService {
  const OfflineBillDraftService();

  OfflineBillDraftResult createDraft({
    required String transcript,
    required List<Item> inventory,
  }) {
    final normalizedTranscript = _normalize(transcript);
    if (normalizedTranscript.isEmpty) {
      return const OfflineBillDraftResult(
        items: [],
        unresolved: [],
        message: 'No speech was recognized. Please record the bill again.',
      );
    }
    if (inventory.isEmpty) {
      return const OfflineBillDraftResult(
        items: [],
        unresolved: [],
        message:
            'Offline inventory is not available yet. Connect once to sync your items and prices.',
      );
    }

    final mentions = _findMentions(normalizedTranscript, inventory);
    final items = <Map<String, dynamic>>[];
    final unresolved = <String>[];
    for (var index = 0; index < mentions.length; index++) {
      final mention = mentions[index];
      final nextStart = index + 1 < mentions.length
          ? mentions[index + 1].start
          : normalizedTranscript.length;
      final quantity = _quantityForMention(
        normalizedTranscript,
        mention.start,
        mention.end,
        nextStart,
        mention.item.unit,
      );
      if (quantity == null) {
        unresolved.add(mention.item.names.first);
        continue;
      }
      final price = mention.item.price;
      if (price <= 0) {
        unresolved.add('${mention.item.names.first} (price not saved)');
        continue;
      }
      items.add({
        'name': mention.item.names.first,
        'quantity': quantity,
        'unit': mention.item.unit,
        'price': price,
        'gst_rate': mention.item.gstRate,
      });
    }

    if (items.isEmpty) {
      return OfflineBillDraftResult(
        items: const [],
        unresolved: _unique(unresolved),
        message:
            'No saved inventory item matched. Add the item or its spoken alias, then try again.',
      );
    }
    final uniqueUnresolved = _unique(unresolved);
    return OfflineBillDraftResult(
      items: items,
      unresolved: uniqueUnresolved,
      message: uniqueUnresolved.isEmpty
          ? 'Offline bill draft is ready.'
          : '${items.length} item(s) added. Please review ${uniqueUnresolved.join(', ')}.',
    );
  }

  List<_Mention> _findMentions(String transcript, List<Item> inventory) {
    final candidates = <_Mention>[];
    for (final item in inventory) {
      for (final rawAlias in item.names) {
        final alias = _normalize(rawAlias);
        if (alias.length < 2) continue;
        var searchFrom = 0;
        while (searchFrom < transcript.length) {
          final start = transcript.indexOf(alias, searchFrom);
          if (start < 0) break;
          final end = start + alias.length;
          if (_isWordBoundary(transcript, start, end)) {
            candidates.add(_Mention(item, start, end));
          }
          searchFrom = end;
        }
      }
    }
    candidates.sort((a, b) {
      final position = a.start.compareTo(b.start);
      return position != 0
          ? position
          : (b.end - b.start).compareTo(a.end - a.start);
    });
    final selected = <_Mention>[];
    var occupiedUntil = -1;
    for (final candidate in candidates) {
      if (candidate.start < occupiedUntil) continue;
      selected.add(candidate);
      occupiedUntil = candidate.end;
    }
    return selected.take(30).toList();
  }

  double? _quantityForMention(
    String transcript,
    int start,
    int end,
    int nextStart,
    String inventoryUnit,
  ) {
    final before = transcript.substring(
      (start - 48).clamp(0, transcript.length).toInt(),
      start,
    );
    final afterEnd = (end + 48).clamp(end, nextStart).toInt();
    final after = transcript.substring(end, afterEnd);
    final candidates = <_QuantityCandidate>[];
    for (final candidate in _findQuantities(before, inventoryUnit, true)) {
      candidates.add(_QuantityCandidate(candidate.value, candidate.distance));
    }
    for (final candidate in _findQuantities(after, inventoryUnit, false)) {
      candidates.add(_QuantityCandidate(candidate.value, candidate.distance));
    }
    if (candidates.isEmpty) return 1;
    candidates.sort((a, b) => a.distance.compareTo(b.distance));
    return candidates.first.value;
  }

  List<_ParsedQuantity> _findQuantities(
    String value,
    String inventoryUnit,
    bool before,
  ) {
    final matches = <_ParsedQuantity>[];
    final pattern = RegExp(
      r'(\d+(?:\.\d+)?|aadha|adha|half|paav|pav|quarter|dedh|derh|ek|do|teen|char|paanch|एक|दो|तीन|चार|पांच|पाँच|आधा|पाव|डेढ़|डेढ़)\s*(kg|kilo(?:gram)?|किलो(?:ग्राम)?|g|gm|gram|ग्राम|l|lit(?:er|re)?|लीटर|ml|piece|pcs?|पीस|packet|pack|पैकेट)?',
      caseSensitive: false,
    );
    for (final match in pattern.allMatches(value)) {
      final amount = _number(match.group(1)!);
      if (amount == null || amount <= 0 || amount > 100000) continue;
      final converted = _convert(amount, match.group(2), inventoryUnit);
      if (converted == null) continue;
      final distance = before ? value.length - match.end : match.start;
      matches.add(_ParsedQuantity(converted, distance));
    }
    return matches;
  }

  double? _number(String raw) {
    const Map<String, double> words = {
      'aadha': .5,
      'adha': .5,
      'half': .5,
      'paav': .25,
      'pav': .25,
      'quarter': .25,
      'dedh': 1.5,
      'derh': 1.5,
      'ek': 1,
      'do': 2,
      'teen': 3,
      'char': 4,
      'paanch': 5,
      'एक': 1,
      'दो': 2,
      'तीन': 3,
      'चार': 4,
      'पांच': 5,
      'पाँच': 5,
      'आधा': .5,
      'पाव': .25,
      'डेढ़': 1.5,
      'डेढ़': 1.5,
    };
    return words[raw.toLowerCase()] ?? double.tryParse(raw);
  }

  double? _convert(double quantity, String? spokenUnit, String inventoryUnit) {
    final source = _unit(spokenUnit);
    final target = _unit(inventoryUnit);
    if (spokenUnit == null || source == target) return quantity;
    if (source == 'g' && target == 'kg') return quantity / 1000;
    if (source == 'kg' && target == 'g') return quantity * 1000;
    if (source == 'ml' && target == 'litre') return quantity / 1000;
    if (source == 'litre' && target == 'ml') return quantity * 1000;
    return null;
  }

  String _unit(String? value) {
    switch ((value ?? '').toLowerCase()) {
      case 'kg':
      case 'kilo':
      case 'kilogram':
      case 'किलो':
      case 'किलोग्राम':
        return 'kg';
      case 'g':
      case 'gm':
      case 'gram':
      case 'ग्राम':
        return 'g';
      case 'l':
      case 'liter':
      case 'litre':
      case 'लीटर':
        return 'litre';
      case 'ml':
        return 'ml';
      case 'pc':
      case 'pcs':
      case 'piece':
      case 'पीस':
        return 'piece';
      case 'packet':
      case 'pack':
      case 'पैकेट':
        return 'packet';
      default:
        return (value ?? '').toLowerCase();
    }
  }

  bool _isWordBoundary(String value, int start, int end) {
    final word = RegExp(r'[\p{L}\p{N}]', unicode: true);
    return (start == 0 || !word.hasMatch(value[start - 1])) &&
        (end == value.length || !word.hasMatch(value[end]));
  }

  String _normalize(String value) =>
      value.toLowerCase().replaceAll(RegExp(r'\s+'), ' ').trim();

  List<String> _unique(List<String> values) => values.toSet().toList();
}

class OfflineBillDraftResult {
  final List<Map<String, dynamic>> items;
  final List<String> unresolved;
  final String message;

  const OfflineBillDraftResult(
      {required this.items, required this.unresolved, required this.message});
}

class _Mention {
  final Item item;
  final int start;
  final int end;
  const _Mention(this.item, this.start, this.end);
}

class _ParsedQuantity {
  final double value;
  final int distance;
  const _ParsedQuantity(this.value, this.distance);
}

class _QuantityCandidate {
  final double value;
  final int distance;
  const _QuantityCandidate(this.value, this.distance);
}
