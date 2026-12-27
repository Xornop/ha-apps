# Changelog

## 1.0.1

- **WLED UDP port reads WLED packets correctly.** Every packet whose length was a multiple of 3 was read as raw RGB, so some WARLS, DRGBW and DNRGBW packets (a 1-LED WARLS packet, for example) gave the wrong colour. A packet is now read as a WLED format when its length fits that format, and as raw RGB when only raw RGB fits. A packet that fits both is read like the packets before it in the same stream, so a dark raw frame (first red value 1 or 3) doesn't switch a raw stream over.
- Packets in no known format, such as the sync broadcasts of real WLED devices, are ignored on that port.

## 1.0.0

- First release as **HA WLED Emulator** (slug `ha-wled-emulator`), the `wled_emulator` app renamed. Settings don't carry over from the old app; see "Coming from the `wled_emulator` app" in the documentation.
- Everything is in English now: log messages, the app description and the option descriptions in the configuration screen.
- The configuration moved from `config.json` to `config.yaml`; the options are unchanged.
