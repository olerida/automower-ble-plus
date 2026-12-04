# Automower BLE Plus changelog

## v0.105.1

- Streamline the Marketplace description and disclose AI-assisted development.

## v0.105.0

- Automower Maps can switch a work area's pattern to striping and back to a supported pattern. The selector checks live Bluetooth capabilities and verifies the saved pattern.

## v0.104.0

- Automower Maps can edit or reset the stripe reference point on compatible work areas. The editor uses local X and Y coordinates, checks the selected area and verifies coordinates after a write.

## v0.103.0

- Automower Maps can edit the width and direction of existing striping work areas, along with track shifting and other settings reported by supported firmware. The panel also shows the mower's lines per stripe when available.

## v0.102.0

- Automower Maps shows the times the mower reports for the last completed cut, interrupted cut and scheduled start of a work area. Each row appears only when the firmware supplies a valid timestamp.

## v0.101.0

- Automower Maps exposes additional settings for compatible systematic work areas. Set a fixed boundary, mowing overlap, cutting-height adjustment on turns and when to mow around stay-out zones. The integration checks the selected area and verifies the stored value over Bluetooth.

## v0.100.0

- Compatible mowers expose switches for **Fairway cutting**, **Leaf mulching** and **Dew removal**. Home Assistant checks each mode's availability, verifies the saved setting and refreshes the switch when the mower sends a Bluetooth notification.

## v0.99.0

- The optional **Bluetooth signal strength** sensor shows the mower's advertisement signal in dBm from a connectable Home Assistant scanner. It reads the shared Bluetooth cache and works independently of the mower's control connection.

## v0.98.0

- The **Mower power mode** diagnostic sensor reports power startup, active, standby, shutdown and transitions when the mower supplies a valid Bluetooth reading. It is independent of the mowing activity sensor.

## v0.97.2

- Charging station search uses the guide wire count reported by the mower. Extra guide toggles and delays are omitted even if the firmware reports those search slots as available.

## v0.97.1

- Match the full BLE node version observed on a physical Automower 420 to its G3 model profile.
- Omit zero battery-voltage readings. Genuine readings remain available whenever the mower provides them.

## v0.97.0

- Downloaded diagnostics include the mower's BLE node version and whether it matched a firmware profile. This helps identify which model-specific controls the integration can offer.

## v0.96.0

- Detect Bluetooth link loss even when the adapter sends no final notification, so an in-flight command can fail promptly and the integration can reconnect.
- Cancelling a command that is still queued leaves the active Bluetooth exchange intact.

## v0.95.0

- Firmware that reports a writable Frost Guard temperature threshold exposes a 0–10 °C control. Home Assistant checks availability and reads the saved value back over Bluetooth.
- Compatible mowers refresh Frost Guard settings when they send a Bluetooth notification.

## v0.94.0

- Motion, GeoFence and STOP alarm sensors show the mower's reported status. Compatible firmware sends Bluetooth events that refresh the alarm sensors and supported anti-theft settings.

## v0.93.0

- Compatible mowers expose an inside or outside GeoFence sensor while GeoFence is enabled. Bluetooth notifications refresh the sensor and supported fence settings.

## v0.92.0

- Compatible mowers refresh wired installation settings after Bluetooth notifications. This includes starting points, corridors, charging station search, drive-past-wire distance and departure settings. Firmware without the subscriptions keeps its scheduled refreshes.

## v0.91.0

- Compatible mowers refresh headlights, ultrasonic sensors, GPS-assisted navigation and FlexiFence as they report changes over Bluetooth.
- FlexiFence notifications use the protocol variant detected on the mower. The Automower 420 G3 profile declares notifications for FlexiFence and ultrasonic sensors where those accessories are available.

## v0.90.0

- ECO mode and the mower house setting refresh over Bluetooth when supported firmware reports a change. The known Automower 420 G3 profile uses the legacy charging station subscription.

## v0.89.0

- Cutting height and automatic height reduction settings and status refresh when a compatible mower sends a Bluetooth notification. This includes the known Automower 420 G3 profile.

## v0.88.0

- Compatible mower and charging station firmware entities show whether their update connection is disconnected, connecting, or connected.

## v0.87.0

- Firmware update entities expose the device's update phase and last-check timestamp when reported. Requesting a check triggers a fresh Bluetooth read.

## v0.86.0

- Compatible mowers and charging stations expose an automatic firmware installation switch. Installation and update checks are separate device settings.
- Home Assistant checks firmware update availability before saving either setting and verifies the stored value over Bluetooth.

## v0.85.0

- Mower and charging station firmware entities refresh when compatible devices send Bluetooth status notifications. The mower's transfer percentage updates where the firmware provides it.

## v0.84.0

- The **Weather Timer** switch and cutting-time sensitivity refresh when a compatible mower reports a settings change over Bluetooth. Home Assistant checks that the timer is available before writing and verifies the stored setting.

## v0.83.0

- **Estimated charging end** uses the time remaining reported by the mower. On supported firmware, Bluetooth charging notifications trigger a fresh reading.

## v0.82.0

- **Initial mower setup required** reports when the mower's first-time installation wizard is still pending.

## v0.81.0

- **Automower Maps → Mowing settings** can reset saved progress for a compatible systematic work area. Home Assistant checks that the area and displayed percentage still match before resetting and reads back the result.

## v0.80.0

- Rename a compatible work area from **Automower Maps → Mowing settings**. The map shows the name stored on the mower after saving and when reopened.

## v0.79.0

- **Automower Maps → Mowing settings** can enable or disable mowing for a compatible work area. The area's geometry and schedule remain stored on the mower.

## v0.78.0

- **Mower operating mode** shows the selected mode by name, including Automatic, Secondary area, Park and Maintenance point where supported.
- Bluetooth notifications trigger a new mode reading. Automations can continue using the numeric **Operation mode** sensor.

## v0.77.0

- On compatible mowers, the **Cellular modem enabled** sensor reports the modem's own state. The **Enable cellular modem** button turns it on over Bluetooth and verifies the result.

## v0.76.0

- **Configure → Mowing and parking** shows the upcoming start reported by the mower over Bluetooth, in the mower's time zone.

## v0.75.0

- Automations can target the mower directly with **Park until next scheduled start**, **Park indefinitely** and **Resume schedule**.
- Before parking until the next start, Home Assistant reads the current schedule from the mower over Bluetooth.

## v0.74.0

- **Firmware update required** shows when the mower reports that an update is mandatory. The warning can appear before an update package is ready to install.

## v0.73.0

- The **Reason for inactivity** sensor shows when a compatible mower is planning its route or searching for satellites.
- Home Assistant reads the reason over Bluetooth and refreshes it when the mower sends an update.

## v0.72.0

- The **Mower activity** sensor distinguishes charging, parking, leaving the station, cutting, returning and stopping in the garden. It includes the controller state so automations can check whether a reported activity is paused or restricted.
- The new sensor works with the Automower 420 firmware profile and uses the existing Bluetooth status updates.

## v0.71.0

- The **Active work area** sensor shows the name and ID of the area being cut. It supports both random and systematic mowing on compatible firmware.
- Home Assistant checks that the active area stayed the same during the Bluetooth read and clears the sensor when the mower stops cutting.

## v0.70.0

- Add an **Active work area progress** sensor for dashboards and automations. It reports the percentage and area ID while the mower is cutting a systematic area.
- Bluetooth notifications trigger a fresh reading on compatible firmware. Home Assistant clears the reading when the mower changes to a random area or stops cutting.

## v0.69.0

- See the mower's reported progress for a systematic work area in **Automower Maps → Mowing settings**. The percentage refreshes while the dialog is open.

## v0.68.0

- Select a connected work area with random mowing in **Automower Maps → Mowing settings** and start it for 3, 6 or 12 hours.
- Home Assistant verifies the map, linked work area and current mowing pattern before sending the request over Bluetooth. Compatible wired AIM areas also support this control.

## v0.67.0

- Open **Configure → Mowing and parking** to mow or park for the durations offered in Automower Connect, park until the next scheduled start, or resume the weekly schedule.
- On wired installations including the Automower 420, the menu also offers a secondary area cut for 30 or 90 minutes or until the battery runs low.
- If the mower rejects a secondary area override, Home Assistant restores the previous operating mode when the Bluetooth connection is still available.

## v0.66.0

- Open **Configure → Mower messages** to browse the mower's Bluetooth history, including messages that did not trigger a notification.
- The viewer shows the mower's local time, message severity and code. It is available on the Automower 420 and other models that report a readable message history.

## v0.65.0

- Open **Configure → Charging station search** to edit the station signal range, boundary wire and guide wire delays together on compatible wired mowers, including the Automower 420.
- Home Assistant shows the available search methods, checks the active installation and reads back the saved settings.

## v0.64.0

- Start an EPOS work area without a transport path from **Automower Maps → Mowing settings**. Home Assistant asks you to place the mower in the area before you confirm.
- A systematic area runs until complete. A random area runs in secondary mode until the battery runs low.

## v0.63.0

- Start a systematic work area and let the mower finish it at its own pace. In **Automower Maps**, select the area and open **Mowing settings → Mow area until complete**.
- The map editor checks the selected area, its mowing mode and the active installation before starting it over Bluetooth.

## v0.62.0

- Open **Configure → Exit angles** to edit both charging station departure sectors and their share of departures together on compatible boundary-wire installations, including the Automower 420.
- Home Assistant verifies both sectors after saving and checks that the active installation remains the same.

## v0.61.0

- Parking and **Resume schedule** now use the complete Bluetooth command sequence from Automower Connect, including when the mower is paused.
- Timed mowing and parking switch to scheduled mode when required. If the mower rejects the override, Home Assistant attempts to restore the previous mode.

## v0.60.0

- Start, monitor and stop supported charging station manoeuvres within **Automower Maps → Drive to a waypoint**.
- Undo or redo waypoint changes while drawing or editing a map feature, including points captured from the mower.

## v0.59.0

- Open **Drive to a waypoint** while drawing or editing an installation map to steer a compatible mower with appDrive in the map editor.
- Release the joystick before adding the mower's current position as a waypoint. Home Assistant checks the active installation before recording it.

## v0.58.0

- Choose **Resume later** while drawing a new area, zone or path in **Automower Maps**. Return within three days to continue from the saved points.
- Home Assistant keeps the draft with your user account and installation. It checks the current map revision before resuming.

## v0.57.0

- Create rewilding zones in **Automower Maps → AIM zones** on compatible mowers. The editor suggests an outline covering approximately 10% of the generated lawn.
- Move, reshape, rename, disable or delete rewilding zones on a writable AIM map. Home Assistant verifies saves over Bluetooth.

## v0.56.0

- After the first EPOS docking-point setup, open **Automower Maps → Review docking point** to preview and save the charging station as the first feature in the installation.
- Older EPOS firmware can expose its installation map through the Bluetooth map checksum when its dedicated availability command is missing. Saving a docking point checks that the geometry still matches the preview.

## v0.55.0

- Home Assistant reads the live docking-point setup result when a compatible EPOS mower reports success, failure, or a supported cancellation over Bluetooth.
- Physical docking status also updates from Bluetooth notifications on these models. The integration renews the subscription after reconnecting.

## v0.54.0

- Compatible mowers show their charging station connection and paired serial number in the device diagnostics.
- The station connection updates over Bluetooth while the mower is away from the dock. Confirmed serial-number pairing updates the serial number immediately.

## v0.53.0

- On compatible mowers, open **Configure → Pair charging station → Find nearby stations** to discover charging stations through Home Assistant Bluetooth and choose one by its serial number.
- You can search again or enter the serial number manually. A detected charging station is handled by the mower's pairing flow.

## v0.52.0

- On compatible mowers, open **Configure → Pair charging station by serial number** and enter the number printed on the station.
- Home Assistant checks that the mower is docked and verifies the paired serial number after the Bluetooth confirmation.

## v0.51.0

- After reinstalling an EPOS charging station, open **Automower Maps → Review docking point** to preview the new station and reconnect its transport and point-of-interest paths.
- Saving checks that the active installation, map revision, and docking coordinates still match the preview. The mower confirms the new map over Bluetooth.

## v0.50.0

- The individual starting point controls now follow the lawn coverage editor's passage mowing rule. A point following the boundary wire cannot enable systematic passage mowing.
- Changing a point to the boundary wire turns off passage mowing first. If the mower rejects the wire change, Home Assistant restores the previous passage setting when it can verify that the original guide and installation are still active.

## v0.49.0

- Lawn coverage offers the boundary wire only when the mower reports boundary search support. The guide list matches the number of guides reported over Bluetooth.
- Mowers that report zero guides retain their supported starting point settings without wire or systematic passage mowing controls.

## v0.48.0

- In **Configure → Lawn coverage**, choose the wire and follow distance for each supported starting point alongside its departure percentage.
- Systematic passage mowing is available with a guide wire on compatible mowers. Selecting a boundary wire turns it off for that point.

## v0.47.0

- Open **Configure → Lawn coverage** to edit the enabled starting points and their departure percentages together on supported mowers.
- Home Assistant checks the active installation and the starting point settings before saving. It applies decreases first and verifies the final allocation over Bluetooth.

## v0.46.0

- Lawn coverage now checks the mower's current starting point percentages before changing a percentage or enabling a point. Active points can use up to 100% of departures in total.
- Set percentages for inactive points in advance. When a change would exceed the active total, Home Assistant reports how much is available for that point.

## v0.45.0

- The Home Assistant setup dialog shows the release highlights for the installed version. The Marketplace release and the setup dialog use the same changelog entry.
- On compatible models, Bluetooth clock notifications refresh the mower's clock, automatic synchronization switch, and next scheduled start. An offset change also refreshes the calendar's time zone.

## v0.44.0

- Turning on automatic clock synchronization sets the mower's local time immediately and uses Home Assistant's time zone when the mower has none configured.
- An enabled mower with an empty time zone can recover on its next Bluetooth refresh. The integration checks the saved clock and applies seasonal offset changes using the configured zone.

## v0.43.0

- Request a six-digit Automower Connect pairing code over Bluetooth on supported mowers with an enabled Connect module. Open the integration's maintenance menu and enter the current PIN.
- The code appears in the maintenance dialog. Use it in the official Automower Connect app to finish linking the mower to your account.

## v0.42.0

- Remove all paired Automower Connect accounts over Bluetooth from the integration's maintenance menu. This is available when the mower reports an installed Connect module and accepts an operator session.
- Home Assistant asks for the current PIN and explicit confirmation, then reports whether the mower acknowledged the request.

## v0.41.0

- Set the mower's local date and time separately from its device page in Home Assistant. Each control reads the latest clock before applying the edit.
- The controls are available in manual clock mode. Home Assistant reads the clock back after each change and refreshes the next scheduled start.

## v0.40.0

- See estimated distance travelled in Home Assistant. The integration uses the mower's reported running time and the same model-specific speed as Automower Connect.
- Update operating times, charging cycles, collisions and blade usage when supported firmware sends a Bluetooth notification. Periodic readings also keep the counters current.

## v0.39.0

- Choose a headlight theme over Bluetooth on supported mowers. Home Assistant shows the options defined for the firmware, including solid or flashing amber and, where available, white or white and red.
- The selector appears only when the mower confirms that headlights are available and returns a recognised setting.

## v0.38.0

- View the global cutting height in millimetres when the mower reports it. Compatible firmware also offers a control bounded by the mower's current minimum and maximum.
- Home Assistant shows the height the mower actually saved, including when it differs from the requested value.

## v0.37.0

- Choose **Random**, **Parallel**, **Checkerboard** or **Triangle** in the work area mowing editor on supported firmware.
- The integration checks the saved pattern and attempts to restore the previous mowing type if the mower rejects part of a switch from random mowing.

## v0.36.0

- Open **Mowing settings** on a work area in **Automower Maps** to change the settings the mower reports for that area, including cutting height, pattern and direction where supported.
- Each change checks the map, linked mission and previous value before writing, then reads back the confirmed settings.

## v0.35.0

- **Mowing restriction** explains why the mower is waiting, including a parking override, Frost Guard, the weekly schedule or the daily operating limit.
- When the mower sends Planner notifications, Home Assistant refreshes the restriction, next start time and active override.

## v0.34.0

- View whether TargetHeight is actively lowering the cutting height on a supported mower. The diagnostic includes timing when the firmware reports it.
- Read the current cutting height and GPS-assisted navigation status on models that provide those readings.

## v0.33.1

- The Marketplace listing, project documentation and GitHub release notes are now in English.

## v0.33.0

- Select a work area in **Automower Maps** and open **Schedule** to add, edit or remove weekly intervals. Intervals can run all day or cross midnight.
- The editor preserves other areas' schedules and warns you if the selected area's schedule changes while you are editing it.

## v0.32.0

- When creating a work area in **Automower Maps**, you can allow mowing all day, every day. This opt-in is available on models that support work area schedules.
- Existing intervals are preserved. If the mower confirms the area but the schedule is unconfirmed, the panel shows the new area and asks you to check Calendar.

## v0.31.0

- View generated lawn and AIM zone maps on six older firmware builds, including versions for the Automower 405X and 415X. Both the image entities and **Automower Maps** provide read-only access.
- Home Assistant detects over Bluetooth when one of these maps changes or becomes unavailable.

## v0.30.0

- Marketplace shows release highlights on the integration's page and when you open an update.
- The initial Home Assistant setup shows localized highlights and a link to the changelog.

[Read about earlier releases](https://github.com/olerida/automower-ble-plus/blob/main/CHANGELOG.md)

## v0.29.0

- **Automower Maps** displays supported BLE maps and lets you draw or edit zones and routes where supported.
- Select points on the map, drag their vertices or capture the mower's local position when available.

## v0.28.0

- Create and delete AIM work areas on compatible mowers. Each new work area is linked to a mowing mission you can schedule.

## v0.27.0

- Create, edit and delete AIM stay-out zones over Bluetooth when the firmware supports writing the zone map.

## v0.26.0

- Switch between a boundary wire and a virtual EPOS perimeter on compatible mowers. The form warns that the change may erase zones and schedules, and asks for confirmation.

## v0.25.0

- Set up the Husqvarna Cloud EPOS origin from an empty installation profile on compatible mowers.

## v0.24.0

- View AIM map status and progress. Start a new mapping session when supported by the firmware.

## v0.23.0

- Change the PIN from Home Assistant with confirmation of the current PIN. Available on compatible firmware, including the known Automower 420 profile.

## v0.22.0

- View EPOS positioning diagnostics and choose the docking method on compatible models.

## v0.21.0

- Drive compatible mowers from the **Automower appDrive** panel. Releasing the control sends the stop command.

## v0.19.0

- View the Automower Connect module status, signal strength and SIM alerts when the mower reports them. On the 420, you can enable or disable the module with the configured PIN.

[View all releases](https://github.com/olerida/automower-ble-plus/releases)
