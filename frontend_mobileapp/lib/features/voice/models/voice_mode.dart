/// Modes presented in the swipe-only section of the billing voice screen.
enum VoiceMode {
  voiceAgent,
  tokenSaver,
  offlineBill,
}

extension VoiceModeDetails on VoiceMode {
  String get title => switch (this) {
        VoiceMode.voiceAgent => 'Voice Agent',
        VoiceMode.tokenSaver => 'Token Saver',
        VoiceMode.offlineBill => 'Offline Bill',
      };

  String get description => switch (this) {
        VoiceMode.voiceAgent => 'LiveKit realtime voice assistant',
        VoiceMode.tokenSaver => 'Offline STT + WebSocket TTS pipeline',
        VoiceMode.offlineBill =>
          'Record a complete bill using local speech and cached inventory',
      };

  bool get isAvailable => true;
}
