# Troubleshooting

[Documentation](README.md) · [Guide](GUIDE.md)

| Symptom | Cause / fix |
|---|---|
| `unavailable` on grid sensors | The smart meter stream never delivered a frame. Check `binary_sensor.<device>_smart_meter_livestream`; if it is `off`, the device is not pushing (see below). |
| Everything `unavailable` | Host/port wrong or the device unreachable. Use **Reconfigure** on the entry to change host or port (the connection is verified before saving); poll interval and timeouts live under **Configure → Connection and diagnostics (advanced)**. |
| `timeout` while polling | The eMS Home is a small embedded server. Under **Configure → Connection and diagnostics (advanced)**, raise **Request timeout** to 20 s and the poll interval to 30 s. |
| Password rejected | Use the **Re-authenticate** flow. |
| **Configure** shows internal names such as `after_charge` after an update | The app or browser still holds the texts from before the update. Reload the page, or close the app completely and open it again. |
| Values freeze | Check the `…live_stream` binary sensors and their `last_error` attribute. |
| The wallbox stays locked after unplugging | Check the selected after-unplug mode, fresh plug readings and ownership; see [After-charging lock and unplugging](#after-charging-lock-and-unplugging). |
| `paused` and `locked` appear together | Wallbox status and derived charging state describe different things; see [Wallbox status values](#wallbox-status-values). |
| The database grows fast | See [Database size](#database-size). |
| Serial number and status of the wallbox keep changing | Several wallboxes on one eMS Home – see [More than one wallbox](#more-than-one-wallbox). |

## Wallbox status values

The names come from the ABL e-mobility app's status mapping, not generic OCPP
codes. The **Wallbox status** sensor has the numeric code in `status_raw`.

| Value | Raw code | Meaning |
|---|---|---|
| `unknown` | `0` | No known vehicle state |
| `available` | `1` | No vehicle connected |
| `finished` | `2` | Charge finished, vehicle still plugged in |
| `charging` | `10` | Vehicle charging |
| `probing` | `11` | Vehicle detected, the wallbox checks it |
| `paused` | `12` | Charging paused; can be normal after a charge or while charging is restricted, as well as during PV/hybrid regulation |
| `paused_external` | `13` | Paused from outside the wallbox |
| `paused_manual` | `14` | Paused by the user (app or wallbox) |
| `error_evse` / `error_com` | `20` / `21` | Wallbox error / communication error, not proof of unplugging |
| `status_<n>` | other | Unmapped status, not proof of unplugging; reported in the log once, please open an issue |

Raw 2 and 10-14 indicate a plugged vehicle. **Only raw 1 positively means no
vehicle**; unknown/error codes do not. In particular, do not infer unplugging
from a derived **EV charging state** of `idle` or `locked`, or from zero power.

The derived charging state gives `locked` priority whenever the confirmed mode
is `lock`. It can therefore coexist with raw `paused` (12), including after a
normal grid charge. This is not a fault by itself. `paused` alone does not
identify the cause or mean that solar surplus is missing. Compare confirmed
**Charge mode**, live **Charging power** and the fresh wallbox status. Session
energy and duration are accumulated results retained after charging, not evidence
that current is still flowing.

The automatic release currently treats all codes outside the plugged set as
not plugged (after a 60 s wait for a previously seen car). Its `No vehicle` state is not proof of an unplugged cable.
The after-charging unlock below requires raw 1 specifically.

## After-charging lock and unplugging

Use **Configure → After charging (optional)** for the end-of-charge action. This
is independent of **Automatic charge release for surplus solar (optional)**:
enabling that feature only adds entities, while arming its **Automatic** switch
locks the wallbox before a charge. An automatic hold is not an after-charge lock.
Neither feature operates the physical cable latch.

**Still connected?** If the car has stopped drawing power and the integration
locked the wallbox after charging, this is expected. The lock prevents a new
charge while the same car is connected. You do not need to unlock it by hand
if you selected a mode for after unplugging.

If the wallbox stays locked after unplugging, check in this order:

1. **The settings.** **Automatically lock the wallbox after charging** must be on.
   **Charge mode after unplugging** must be **Grid**, **Hybrid** or **PV** to
   release that lock; **Stay locked** deliberately keeps it.
2. **The session really ended.** With the car still connected, allow the configured
   end-of-charge delay after power falls to or below the noise floor: by default
   5 minutes plus up to one poll (20 s). Unplugging during charging needs three
   no-flow, unplugged polls, roughly a minute by default; with a charging mode
   selected it then goes straight to that mode without first locking.
3. **The plug reading.** Keep the wallbox live stream enabled under **Connection
   and diagnostics (advanced)** and check that frames are fresh. Raw 1 must hold
   for about 10 s to release an existing after-charge lock. Reconnecting sooner,
   a plugged status, an error or an unknown code resets that confirmation.
4. **Who owns the lock.** Download diagnostics. In the integration payload,
   `connection.locked_after_charge` is the integration's current ownership flag.
   `true` records a successful after-charge lock write; compare it with the
   confirmed mode as well. `false` means it does not claim that lock. The flag
   does not explain an earlier lock. A manual lock or a lock requested by another
   automation, including Automatic, is not released by this option.
5. **Device confirmation.** The charge-mode selector can show a pending request.
   Use the separate **Charge mode sensor** or diagnostics `data.charge_mode.mode`
   to confirm the device's mode. An unconfirmed mode change after unplugging is
   retried about every minute.

Do not test this by manually selecting Locked: that intentionally creates a lock
that this feature must leave alone. Use the [real-charge check](GUIDE.md#three-things-to-check-before-you-trust-the-card)
and the [option reference](configuration.md#after-charging) instead.

## Diagnostics

**Settings → Devices & Services → ABL eMS Home → Download diagnostics** returns the
decoded values *and* the stream statistics: frames received, bytes, undecodable
frames, reconnects, seconds since the last frame and the last error. Attach that
file to a bug report — it answers "is the socket open but silent?" immediately.

Unknown meter registers are not dropped: they are logged once
(`Unknown smart meter register 0x… (OBIS label)`) and reported under
`smart_meter_unknown_registers` in the diagnostics. That is how new firmware
registers get mapped.

## Database size

Home Assistant's recorder stores a row for every state or attribute change. The
**poll interval has no effect on this**: the two live streams push on their own, the
meter about five times per second and the wallbox about once per second, with or
without a car.

With the default settings (since 1.4.2):

| What | How often it is written |
|---|---|
| Grid power, grid energy import and the other live sensors | at most once per **live update interval** (default 5 s), only when the value changed |
| Wallbox status, plug state | when they change, at once |
| Smart meter / wallbox live stream (diagnostic) | when the connection state, the reconnect count or the last error changes |
| Charging energy, cost, saving | while a charge runs, once per poll (default 20 s) |

Turning **Verbose logging** on adds the stream counters (frames, bytes, seconds) to the
two live stream sensors and the wallbox's own session time to the charging energy
sensor. They change with every live update, so leave it on only while troubleshooting.

Versions before 1.4.2 wrote the stream counters on every update — about two rows per
second for each live stream sensor, more than half of a 1.85 GB database in one report —
and with two wallboxes every change of the serial number.

**Since 1.4.2 the integration offers to remove those rows.** A few minutes after
the start it checks the database; if the two live stream sensors and the wallbox serial
number together still have 10,000 or more rows, **Settings → System → Repairs** shows
*Old diagnostic data of … in the database*. The dialog names the entities and the number
of rows; **Delete** removes the recorded history of exactly these three entities. Their
current state, all measured values, the energy dashboard, the statistics and the
charging history stay as they are. The deletion runs in the background, a notification
says when it is done (3.7 million rows took about ten minutes on a mini PC).

Tick **Shrink the database file afterwards** to free the disk space at once: Home
Assistant then rewrites the database, which takes a few minutes and needs free disk
space of about the database's size. Without it, the space is reused for new data and
the file shrinks at Home Assistant's automatic monthly repack. Nothing is deleted
without the click; ignore the repair and the rows age out after `purge_keep_days`
(default 10 days). A current installation never reaches the threshold, and the check is
skipped while **Verbose logging** is on.

Without the repair (or for other entities), the same can be done by hand under
**Developer tools → Actions**. Take the entity ids from the device page (the two *live
stream* sensors under *Diagnostic*): they depend on the device name and on the language
at setup (`…_livestream` in German, `…_live_stream` in English), and an id that does not
exist is ignored without an error.

```yaml
action: recorder.purge_entities
data:
  entity_id:
    - binary_sensor.ems_home_smart_meter_live_stream   # German: …_smart_meter_livestream
    - binary_sensor.ems_home_wallbox_live_stream       # German: …_wallbox_livestream
```

The recorder deletes in batches. Wait until the history of both sensors is empty before
running the repack, otherwise it runs after the first batch and frees almost nothing:

```yaml
action: recorder.purge
data:
  repack: true
```

Do not exclude the grid energy import sensor from the recorder: the energy dashboard
builds its statistics from it.

## More than one wallbox

The eMS Home publishes every connected wallbox on the same live stream. The integration
keeps **one device** and the wallbox entities follow **one box**:

* With a single wallbox nothing changes and nothing has to be set.
* With several, the first box that reports a serial number is chosen automatically (if
  none does, the first box seen), and the choice is kept across restarts.
* **Configure → Connection and diagnostics (advanced) → Wallbox** lets you pick
  another box. The field appears when several boxes are known, or an explicit
  choice was already saved.
* Frames of the other boxes are ignored for the entities and for the charge detection,
  so status and serial number no longer alternate.
* If the chosen box does not publish within 5 minutes after a start while another one
  does (replaced or removed), the integration logs a warning and follows another box.
  A box that stops publishing while Home Assistant runs is not swapped for another:
  its wallbox entities become `unavailable` after 15 minutes, as with a single box.
* The charging power from the HTTP poll is what the eMS Home reports for the whole
  installation, not for one box.

Diagnostics list every box seen (`connection.wallboxes`) and how the choice was made
(`connection.wallbox_selection`).

## About the streams

Both streams authenticate with a first text frame (`Bearer <token>`) instead of
the usual header. The meter sends about five frames per second; the wallbox about one
per second, with or without a car (measured on firmware 1.1.0). The client therefore:

* sends keep-alive pings and answers the device's pings (otherwise the socket is
  dropped after ~60 s),
* reassembles fragmented frames,
* never loses bytes that arrive together with the handshake response,
* gives up on a socket that stayed silent for 45 s (the wallbox stream waits 1800 s
  to be safe) and reconnects with backoff.
