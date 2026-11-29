# Troubleshooting

[Documentation](README.md) · [Guide](GUIDE.md)

| Symptom | Cause / fix |
|---|---|
| `unavailable` on grid sensors | The smart meter stream never delivered a frame. Check `binary_sensor.<device>_smart_meter_livestream`; if it is `off`, the device is not pushing (see below). |
| Everything `unavailable` | Host/port wrong or the device unreachable. Use **Reconfigure** on the entry to change host or port (the connection is verified before saving); poll interval and timeouts live under **Configure**. |
| `timeout` while polling | The eMS Home is a small embedded server. Raise **Request timeout** to 20 s and the poll interval to 30 s. |
| Password rejected | Use the **Re-authenticate** flow. |
| Values freeze | Check the `…live_stream` binary sensors and their `last_error` attribute. |

## Wallbox status values

The names come from the state switch of the ABL e-mobility app, not from the
generic OCPP codes – they differ, and the app is the truth here.

| Value | Meaning |
|---|---|
| `available` | no vehicle connected |
| `probing` | vehicle detected, the wallbox checks it |
| `charging` | charging |
| `paused` | paused by the eMS Home's own regulation (PV/hybrid, missing surplus, grid limit) |
| `paused_manual` | paused by the user (app or wallbox) |
| `paused_external` | paused from outside the wallbox |
| `finished` | charge finished, vehicle still plugged in |
| `error_evse` / `error_com` | wallbox error / communication error |
| `status_<n>` | a state the integration does not know yet – reported in the log once, please open an issue |

## Diagnostics

**Settings → Devices & Services → ABL eMS Home → Download diagnostics** returns the
decoded values *and* the stream statistics: frames received, bytes, undecodable
frames, reconnects, seconds since the last frame and the last error. Attach that
file to a bug report — it answers "is the socket open but silent?" immediately.

Unknown meter registers are not dropped: they are logged once
(`Unknown smart meter register 0x… (OBIS label)`) and reported under
`smart_meter_unknown_registers` in the diagnostics. That is how new firmware
registers get mapped.

## About the streams

Both streams authenticate with a first text frame (`Bearer <token>`) instead of
the usual header, and the device pushes sparsely — the wallbox only sends when
something changes. The client therefore:

* sends keep-alive pings and answers the device's pings (otherwise the socket is
  dropped after ~60 s),
* reassembles fragmented frames,
* never loses bytes that arrive together with the handshake response,
* gives up on a socket that stayed silent for 45 s (the wallbox stream waits 1800 s,
  it only pushes when something changes) and reconnects with backoff.
