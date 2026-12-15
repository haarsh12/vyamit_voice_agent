# Vyamit mobile app

## Thermal printers

The app renders each receipt once and sends that same raster to a selected driver. The first connection saves a local profile (Bluetooth identifier, protocol, raster orientation, polarity and SOC darkness/speed settings), so no MAC address is committed in the app.

- **SOC / iPrint pocket printers:** scanned over BLE and fingerprinted from their `AE01` write characteristic. They use the `0x51 0x78` CRC-8 protocol.
- **YHK printers:** connected as paired Classic Bluetooth printers. Choose the `yhk` protocol in the calibration dialog when the test slip needs YHK's start sequence, rotation or inversion.
- **Standard ESC/POS printers:** connected as paired Classic Bluetooth printers, or over BLE UART when a known UART characteristic is found.

Pair Classic Bluetooth printers in Android settings first. For a new printer, tap the printer icon in the app, select it from nearby BLE or paired Classic devices, then use **Print test slip** and save the calibration that matches the paper output. A physical test slip remains necessary because no Bluetooth protocol can reliably report paper orientation or print darkness.
