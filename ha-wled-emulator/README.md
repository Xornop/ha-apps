# HA WLED Emulator

A Home Assistant app that pretends to be one or more WLED controllers. Each Zigbee lamp gets its own IP address, so the Jellyfin Ambilight plugin can control them separately.

## How it works

- A network interface can have several IP addresses. The app adds one fixed address per lamp, next to the DHCP address of Home Assistant.
- On each address the app listens for colour data and forwards it to the matching lamp.
- When the app stops, it removes the addresses it added.

## 1. Choose IP addresses

1. Look up the DHCP range in your router, for example `192.168.1.100` to `192.168.1.199`.
2. Pick one free address per lamp **outside** that range but in the same subnet, for example `192.168.1.240` and `192.168.1.241`.

**Tip:** most routers let you set the DHCP range yourself (look for *DHCP server* or *LAN settings*). Shrink it, for example to `192.168.1.100`-`192.168.1.199`, and use addresses above it for your lamps. The router then never hands out a lamp address to another device. Devices that already had an address outside the new range get a new one when their lease is renewed, so check for fixed reservations first.

One lamp may leave `ip` empty. It then uses the normal IP of Home Assistant, so your existing Jellyfin mapping keeps working.

## 2. Install

1. Add this repository to Home Assistant (see the [repository README](../README.md#-installation)).
2. Install **HA WLED Emulator** from the app store.
3. Fill in the configuration (section 3) and start the app.

The app asks for `NET_ADMIN` and `NET_RAW`. It needs them to add IP addresses and to check that they are free.

**Coming from the `wled_emulator` app** (the local app, or the one in this repository before it was renamed): HA WLED Emulator is a new app to Home Assistant, so its settings don't carry over.

1. Copy your settings from the old app (**Configuration**, ⋮ menu, **Edit in YAML**).
2. Uninstall the old app. It removes the IP addresses it added when it stops; two apps on the same addresses and ports would get in each other's way.
3. Install HA WLED Emulator, paste the settings and start it.

## 3. Configuration

Each lamp has its own settings. Only a few settings are shared by the whole app.

```yaml
lamps:
  - name: Lamp left
    entity: light.lamp_left
    ip: ""
    http_port: 8080
    max_fps: 4
  - name: Lamp right
    entity: light.lamp_right
    ip: 192.168.1.240
    http_port: 8081
    brightness_from_color: false
    color_mode: dominant
max_total_fps: 8
log_level: info
```

### Per lamp

Settings you leave out get their default value.

| Option | Default | Description |
|---|---|---|
| `name` | required | Name of the emulated WLED device |
| `entity` | required | The lamp in Home Assistant, for example `light.lamp_left` |
| `ip` | empty | Own IP address. Empty = IP of Home Assistant (one lamp at most) |
| `http_port` | required | Port for the web page and JSON API. Use a different number per lamp |
| `max_fps` | 4 | Maximum updates per second for this lamp (1-4) |
| `led_count` | 30 | Number of LEDs the app reports and processes |
| `brightness_from_color` | true | Derive brightness from the colour |
| `turn_off_on_black` | false | Turn the lamp off on (nearly) black images |
| `off_threshold` | 10 | Threshold for "nearly black" (0-255) |
| `min_change` | 6 | Smaller changes are not sent |
| `min_brightness` | 0 | Lowest brightness in percent |
| `max_brightness` | 100 | Highest brightness in percent |
| `color_mode` | average | `average` or `dominant` colour |

### General

| Option | Default | Description |
|---|---|---|
| `max_total_fps` | 6 | Maximum updates per second for all lamps together (1-20) |
| `udp_port` | 21324 | WLED UDP realtime |
| `ddp_port` | 4048 | DDP |
| `mdns` | true | Announce the lamps on the network |
| `host_ip` | empty | Only needed if the IP of Home Assistant is detected wrongly |
| `log_level` | info | See below |

The app also always listens on UDP port 19446, which the Jellyfin plugin uses. That port takes raw RGB: 3 bytes per LED, no header.

The WLED UDP port (`udp_port`) takes the WLED realtime formats (WARLS, DRGB, DRGBW, DNRGB and DNRGBW) and raw RGB. A packet whose length fits a WLED format is read as that format; when it also fits raw RGB, it is read like the packets before it in the same stream. Other packets, such as the sync broadcasts of real WLED devices, are ignored.

**Why a total limit?** All lamps share one Zigbee network. `max_fps` limits one lamp, but the number of lamps adds up. With `max_total_fps: 6` and two lamps, each gets at most 3 updates per second. Raise it carefully and lower it if you see delays or missed commands.

**Lamp dropping out during colour changes:** set `brightness_from_color` to `false` for that lamp.

### Log levels

| `log_level` | Shows |
|---|---|
| `error` | Errors only |
| `warning` | Also warnings |
| `info` | Also app start and stop, stream start and stop |
| `debug` | Also every lamp update, command and WebSocket connection |
| `trace` | Also every packet and HTTP request (very verbose) |

## 4. Web page

Every lamp has a small control page with power, brightness, a colour picker and preset colours:

- `http://<lamp-ip>:<http_port>`
- `http://<lamp-ip>` when Nginx Proxy Manager is set up (section 5). The WLED app needs this.

The app also offers a WebSocket (`/ws`), which the WLED app uses to show a lamp as online. Through Nginx Proxy Manager this needs **Websockets Support** on.

This is not the full WLED interface: there are no effects, presets or segments. While Ambilight is streaming, it overrides the colour you pick.

## 5. Nginx Proxy Manager (HTTP only)

Colour data goes over UDP and does not need NPM. NPM is only needed to reach a lamp on port 80 (WLED app, or a WLED client that reads the device), because NPM occupies that port.

Create one **Proxy Host** per lamp:

| Field | Value |
|---|---|
| Domain Names | the IP of the lamp |
| Scheme | `http` |
| Forward Hostname/IP | the IP of the lamp |
| Forward Port | the `http_port` of that lamp |
| Websockets Support | on |
| SSL | off |

For the lamp with an empty `ip`, use the IP of Home Assistant.

## 6. Jellyfin Ambilight plugin

1. Open the plugin settings.
2. Choose **Add Device Mapping** for each lamp.
3. Pick the playback device (for example the TV) and enter the lamp's IP as WLED host, without a port.
4. Set the LED layout. The sum of top, bottom, left and right must not exceed `led_count`.

You can add several mappings to the same playback device. If a lamp should follow only part of the picture, try entering LEDs for that side only in its mapping.

## 7. Testing

From another computer on your network:

```bash
ping 192.168.1.240
curl http://192.168.1.240:8081/json/info
python3 -c "import socket; socket.socket(2,2).sendto(bytes([255,0,0]*30), ('192.168.1.240', 19446))"
```

The last command turns the lamp red.

## Troubleshooting

| Log message | Solution |
|---|---|
| `IP ... is already in use on your network` | The address is taken, pick another |
| `Adding IP ... failed` | Reinstall the app so the permissions are granted |
| `No network interface found` | Set `host_ip` to the IP of Home Assistant |
| `UDP ... not available` | Another app uses that port on all addresses |
| `HTTP ... not available` | Pick another `http_port` |
| `is used twice` | Every lamp needs its own `ip` |

**Lamp shows as offline in the WLED app, but the web page works:** turn on **Websockets Support** in the Proxy Host, then close and reopen the WLED app.