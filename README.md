# ABL eMS Home for Home Assistant

<img src="icon.png" alt="ABL eMS Home" width="128">

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)
[![Version](https://img.shields.io/github/v/release/TorbenStriegel/eMS-Home-HomeAssistant?label=version&color=blue)](https://github.com/TorbenStriegel/eMS-Home-HomeAssistant/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Add Integration][add-integration-badge]][add-integration]

Custom Home Assistant integration for the **ABL eMS Home** energy management system:
real-time smart meter data over WebSocket, EV charging monitoring and charge-mode
control for ABL eMH1 wallboxes, plus a bundled animated Lovelace card.

The documentation lives in [docs/](docs/README.md). The [guide](docs/GUIDE.md) is the
long version, from the first setup to years of use. The other pages are the reference:
every option, entity and service.

## Features

- ⚡ **Live smart meter** – grid power (total + per phase), voltage, current, frequency, energy import/export, reactive power, power factor
- 🚗 **Wallbox live stream** – status, session duration, session energy, total energy, serial, hardware current limit, error code
- 🔌 **EV charging power** – total and per phase, plus a curtailment setpoint
- 🎛️ **Charge mode control** – Grid / PV / Hybrid / Lock as a select entity; optionally locked after a charge and unlocked when the car leaves
- ☀️ **PV quota slider** – minimum PV surplus in 10 % steps (as in the original web UI), shown in hybrid mode where it applies
- 🖥️ **Device health** – CPU load/temperature, RAM and flash usage as diagnostic entities
- 🩺 **Connection diagnostics** – live-stream connectivity binary sensors, frame counters and a full diagnostics download
- 🚙 **Vehicle name** – optional sensor, shown on the card and in every message
- 🎨 **Bundled card** – `custom:ems-home-card` with an animated energy flow (no manual resource setup)
- 🔄 **Automatic reconnection** – WebSocket reconnect with backoff, keep-alive pings, handshake and read timeouts
- 💸 **Costs per charge** – grid/PV split, cost and saving per cycle, with the counterfactual on the card
- 📊 **Charging history** – local session storage, four period sensors, an in-card history view, a card with cost, energy and sessions per car, private CSV/JSON export and monthly archiving
- 🔔 **Notifications & events** – `ems_home_charging_started` / `_finished` for automations, or a built-in push; plus services to test both without a charge
- 🔐 **OAuth2** – automatic token management and renewal

## Installation via HACS (custom repository)

1. HACS → **Integrations** → ⋮ → **Custom repositories**
2. Repository: `https://github.com/TorbenStriegel/eMS-Home-HomeAssistant`, category **Integration**
3. Install **ABL eMS Home**, then **restart Home Assistant**

## Manual installation

Copy `custom_components/ems_home` into `config/custom_components/` and restart.

## Configuration

[![Add Integration][add-integration-badge]][add-integration] or **Settings → Devices & Services → Add Integration → ABL eMS Home**.

| Option | Description | Default |
|---|---|---|
| **Host** | IP address or hostname (e.g. `ems-home-12345678`) | – |
| **Password** | Password from the rating plate (user is always `admin`) | – |
| **Port** | HTTP port | `80` |

After setup, **Configure** covers the sensors, tariffs, automatic release and history.
**Reconfigure** covers host, port and password. The full option list, including the
automatic release, is in [Configuration](docs/configuration.md).

## Documentation

- [Guide](docs/GUIDE.md): install, the card, the automatic release, history, backups
- [Configuration](docs/configuration.md): every option, and how the automatic release decides
- [The card](docs/card.md): states, YAML, cost and saving
- [Entities](docs/entities.md)
- [Charging history](docs/history.md): sensors, the history cards, services, retention
- [Notifications and automations](docs/notifications.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Development](docs/development.md)

## Requirements

- ABL eMS Home on the local network (firmware as of 2024+)
- Home Assistant **2024.12** or newer
- The password from the rating plate

## License

MIT — see [LICENSE](LICENSE).

## Credits

Based on reverse engineering of the ABL eMS Home local API. Not affiliated with or
endorsed by ABL.

[add-integration]: https://my.home-assistant.io/redirect/config_flow_start?domain=ems_home
[add-integration-badge]: https://my.home-assistant.io/badges/config_flow_start.svg
