# Changelog

All notable changes to the Dreame Scheduler integration and its companion
add-on are documented here. This project follows [Semantic Versioning](https://semver.org/).

## [0.6.8] (2026-12-14)

### Integration (`custom_components/dreame_scheduler`)
- **Fix: the catch-up no longer cleans rooms ahead of their day.** The catch-up
  (on the catch-up day, or any free day with "Catch up on any free day" on)
  cleaned every room not yet done that week, including rooms whose day hadn't
  come. Those rooms were then cleaned again on their own day. It now only
  takes rooms whose day has already come (and rooms with no days ticked).

## [0.6.7] (2026-12-06)

### Integration (`custom_components/dreame_scheduler`)
- **Rooms are cleaned in the robot's own order** (#8). The rooms sent to the
  robot were in room-number order, not the order set in the Dreame app. They
  now follow each room's Order setting (or the robot's cleaning sequence), with
  rooms that have no order after them. Thanks to poksh for the report.
- **Fix: an interrupted run now finishes all its rooms** (#9). When a run was
  interrupted (someone came home), the resume dropped any room already cleaned
  earlier in the week, so a room ticked on several days (a kitchen every day)
  was never finished that day. Now a queued room is only dropped if it was
  cleaned after the interruption, or is no longer scheduled, and the dropped
  rooms are logged. Thanks to ibrikin for the report.
- **Fix: no false "Vacuum overreached" right after a resume.** When a water
  fault stopped a run and the remaining rooms went out again seconds later, the
  robot was still reporting the task it had just been stopped from, so the
  scheduler wrongly sent it home and lost track of the clean. The check now waits
  until the robot has taken the new task (or 90 seconds) before judging it.

### Add-on
- The room list follows the robot's cleaning order (#8).

## [0.6.6] (2026-11-27)

### Integration (`custom_components/dreame_scheduler`)
- **New (opt-in): count cleans started outside the scheduler** (#4). With
  "Count cleans started outside the scheduler" on, a clean started from the
  Dreame app, a voice assistant or the robot's own schedule is followed, and once
  the robot's own record says it completed, its rooms are credited for the week:
  a room clean credits rooms it was both asked to do and seen in (the robot can
  be asked for a room it never reaches), a whole-house clean the rooms visited.
  Interrupted cleans earn nothing, and blocked or skipped rooms are never
  credited. Credited outside cleans show in the run history and the weekly
  report, but don't count toward the "better day" suggestions. Off by default.
  Thanks to UrbanErosion for the ideas in #5.
- **New: catches up on cleans HA missed.** With that same setting on, a clean
  that happened while Home Assistant was restarting or offline is found in the
  robot's history when HA is back. Its saved cleaning map is fetched and used as
  evidence: the map's own cleaned-room list where the model provides one,
  otherwise rooms the clean was asked to do that the robot's recorded path
  actually spent time in (the path includes the trip to and from the dock, so
  a room it only drove through doesn't count). A whole-home clean, which saves
  no room list on some models, credits the rooms its path spent time in, the
  same as the live follower does while HA is up. Scheduled rooms only, blocked
  or skipped rooms left out, nothing for unfinished cleans. Up to 5 per catch-up,
  single-floor homes for now. A clean from before this week updates the room's
  last-cleaned date but doesn't count toward this week. Approach and evidence
  rules credit: UrbanErosion (#5, #6).
- **Fix: an interrupted run only credits rooms it really cleaned.** When a run
  ends early (someone came home, End current run, the 24 hour limit, an error),
  rooms used to be credited if the robot's current-room sensor ever showed them,
  which also happens when it just drives past. On 19 Nov that credited Lounge
  Room2, which neither of the run's two sessions went into. It now reads the
  saved map of every session in the run and credits rooms the recorded path
  actually spent time in. If any session's map can't be read, it falls back to
  the old sightings. Runs that finish normally are unchanged.
- **New: a water fault no longer stops cleaning.** If the clean water tank runs
  dry (or the dirty tank fills) mid-clean, the scheduler stops the halted task,
  credits what was cleaned, and carries on with the remaining rooms vacuum only,
  with one alert telling you what to fix. The rest of that day stays vacuum only
  (including "Clean now"), and mopping is tried again on the next scheduled
  clean; if the tank's still dry you get the alert again then. The robot has no
  reliable "refilled" signal, so retrying is how it finds out. Tested on an L20:
  it vacuums fine with a dry tank in vacuum-only mode.
- **New: base faults alert even when no scheduler run is going.** A full dust
  bag, a water tank problem and similar now send one alert with what to do,
  whoever started the clean. The same fault only alerts again after it has been
  gone for 10 minutes.
- **Fix: the report shows your real schedule settings.** Settings left at their
  defaults (require away, cleaning window, catch-up day and time) showed as off
  or blank in the report and add-on, even though the scheduler was using the
  defaults. The report now reads them exactly the way the scheduler does.
- **Fix: single-floor homes no longer show an "unavailable" floor** in the
  config the add-on reads.
- **Fix: urgent alerts no longer get dropped.** "Needs help" and "blocked"
  alerts were sent as deliver-now-or-discard, so a phone that was asleep or
  briefly offline at that moment never got them (a blocked alert was lost this
  way on 26 Nov). They're still high priority, but are now retried for up to 4
  hours until the phone is reachable.
- **Fix: alerts no longer overwrite each other in HA's notifications.** Every
  alert used the same notification, so a new one wiped out the last. Each kind
  of alert now has its own.
- **Fix: a run with no saved map no longer credits rooms it only drove
  through.** If a run ends early and the robot never saved a map for it, the
  scheduler falls back to the rooms the robot was seen in. It now also needs the
  robot to have spent at least a minute cleaning in that room. On 26 Nov a run
  credited Kitchen and Kitchen Dining after passing through them in seconds on
  the way to the Lounge Room, where it got stuck.
- **New diagnostic: `dreame_scheduler.check_saved_maps`.** Read-only. For the
  last few cleans it shows the rooms each saved map records and where the
  robot's path went, the evidence the catch-up relies on.
- **New: mop days per room** (#4). Tick the weekdays a room gets mopped and it
  vacuums only on its other scheduled days, for "vacuum most days, mop on
  Friday". On a mop day a room that normally defers to the robot's own setting
  (or only sweeps) vacuums and mops together. Overrides "Mop every N cleans";
  "Never mop" still wins. In the room options and the add-on's room editor.
- **New: "End current run" button** (and `dreame_scheduler.end_run` service).
  Ends the scheduler's current run straight away, for example one paused because
  someone's home. Rooms the robot reached are credited and the rest stay
  pending, same as when a paused run times out. Sends the robot home if it's out
  cleaning for that run.

## [0.6.5] (2026-11-19)

### Integration (`custom_components/dreame_scheduler`)
- **Fix: resuming after a pause no longer cleans the whole house when the robot
  had errored.** If the robot hit an error (like "blocked") during the run, the
  resume now re-sends just that run's rooms instead of a plain start.
- **Fix: an error while paused for someone being home now alerts you**, even if
  an earlier error in the same run already did.
- **Fix: a finished run no longer stays open for hours** when the robot's task
  status gets stuck on "room cleaning" while it sleeps on the dock. If the robot
  is parked and its own record says the clean completed, the run closes.
- **New: an alert when a fault halts a clean at the dock.** Some faults, like an
  empty clean water tank, pause the robot on the dock instead of showing an error,
  so nothing used to alert you and the run stayed open, blocking the next day's
  clean. Now you get one alert that names the fault and the fix (for example
  "Refill the clean water tank"). If it's still halted after 3 hours, the run is
  closed and its rooms stay pending. A mid-clean recharge (low battery) is not
  treated as a fault.
- **Catch-ups wait for the battery after another run.** A catch-up used to go
  out the minute the previous clean docked, on whatever battery was left, then
  stop twice to recharge and drag on into the evening. If a run finished in the
  last hour, the catch-up now waits until the battery is back to 80%.
- **Fix: rooms you tick off "Clean by hand" no longer come straight back** (#3).
  The list counted misses from before the room was last cleaned, so a room you
  had just done by hand reappeared on the next refresh. Each room now remembers
  its latest confirmed clean (by the robot or by hand) across weeks, and only
  misses after that count.
- **Hold cleaning on any sensor or toggle, not just people** (#2). The presence
  list now also takes toggle helpers (input_boolean), alongside people, trackers,
  groups and binary sensors. Cleaning waits while any of them is home or on, so
  you can, for example, only clean while an "asleep" flag says it's fine. When
  one of those switches is what's holding cleaning, the status and the
  step-aside alert name it ("waiting: No Vacuum is on") instead of saying
  someone's home. Pairs with add-on 0.6.3, whose picker now lists binary
  sensors and toggle helpers.

## [0.6.4] (2026-11-05)

### Integration (`custom_components/dreame_scheduler`)
- **New: an alert when a mop pad comes off.** If the robot drops a pad out on the
  floor (it reports `mop_removed`), the scheduler now sends it back to the dock,
  tells you which room the pad came off in, and ends the current run. Unfinished
  rooms stay pending for the catch-up. Before, the robot just sat in error with no
  alert. Pad detaches at the dock (carpet mode) don't count.
- **New: scheduled cleans wait for the robot if it's offline.** Cloud-only robots go
  unavailable when the internet or the Dreame cloud drops. A clean due during an
  outage used to be "sent" anyway and the day marked done, so those rooms waited
  for the catch-up. It now holds the clean and sends it as soon as the robot
  reconnects, then tells you how long it was held (or that it was missed, if the
  day ran out). Short gaps, like an HA restart, stay silent.
- The status now says "robot offline or still loading" instead of "waiting for the
  robot's entities to load".

## [0.6.3] (2026-10-13)

### Integration (`custom_components/dreame_scheduler`)
- **Fixed: a false "Vacuum stranded away from its dock" alert after switching
  floors.** The "am I at the dock?" check measured the robot's position against the
  charger; on a multi-floor map switch those two sit in different map coordinate
  frames, so a docked robot measured as far from its dock and the stranded watchdog
  fired after 15 minutes (the alert even said "state: docked"). It now trusts the
  robot's own docked flag, so a docked robot is never flagged as stranded. A
  genuinely stranded (off-dock) robot still alerts. Thanks to RickDangerous for the
  report.

## [0.6.2] (2026-10-07)

### Integration (`custom_components/dreame_scheduler`)
- **Fixed: the Cleaning mode and Suction dropdowns came up empty on a docked
  robot** (showing only "default"). The Cleaning Defaults, Quiet Mode and per-room
  Mode/Suction pickers read their options from the robot's mode/suction controls,
  which the Dreame integration reports as "unavailable" whenever the robot is
  docked — exactly when you set the add-on up. They now fall back to the vacuum
  entity's own option lists, which stay populated while docked, so the real options
  (Quiet/Standard/Strong/Turbo, Sweeping/Mopping/…) show up. Thanks to cinadr for
  the report (add-on issue #1).
- Behind the scenes: a read-only map-geometry reader and a `dump_map_geometry`
  diagnostic service, groundwork for a possible future edge-clean rework. Edge
  clean itself stays disabled; nothing user-facing changes.

## [0.6.1] (2026-10-05)

### Integration (`custom_components/dreame_scheduler`)
- **Multi-robot homes.** `get_config` (used by the add-on GUI) now returns the
  full list of scheduled vacuums, so the add-on can offer a robot picker for a
  one-scheduler-per-robot home. No behaviour change for a single robot.

### Add-on (`addon/`)
- See add-on 0.6.2: a **robot picker** in the header when more than one vacuum is
  set up; switching it loads that robot's settings, rooms and report. Hidden with
  a single robot.

## [0.6.0] (2026-10-05)

Multi-floor / multi-map support (beta), plus the companion add-on brought up to
date with the 0.4 and 0.5 feature set that had never reached the add-on store.

### Integration (`custom_components/dreame_scheduler`)
- **Multi-floor / multi-map support (beta).** For a single robot with more than
  one saved map, the scheduler now tracks each map separately and follows the
  robot's selected map, so two floors no longer share cleaned and pending state
  (Dreame reuses room ids across maps, which is what made it mix the floors up).
  Per-room schedules are per map as well. Single-map homes are unaffected: they
  keep one unnamespaced slice and behave exactly as before, and existing state
  migrates across with no loss. Marked beta because the two-map switching is
  covered by tests and verified on a single-map box, but real two-map setups are
  still being trialled. Feedback very welcome.
- Edge clean stays **disabled**, unchanged from 0.5.3, pending a proper
  wall-geometry rework (the earlier bounding-box strips cleaned neighbouring rooms).

### Add-on (`addon/`)
- **Brought up to date.** The add-on store copy had been stuck at 0.3.4, so the
  per-room controls added since never appeared in the panel. This ships them: the
  **Mop cadence** dropdown (including "Never", sweep only, for all-rug rooms), the
  **Extra times** editor (clean a room more than once a day, with a "vacuum only"
  tick per time), and the holiday-pause, opportunistic catch-up and stale-tracker
  options. These are per-room settings, so open a room's gear (settings) button on
  the Rooms tab to see them.

## [0.5.3] — 2026-09-24

### Integration (`custom_components/dreame_scheduler`)
- **Edge clean temporarily disabled, pending a proper rework.** The current
  implementation cleans (and mops) each whole room instead of doing a true
  wall-edge pass — it relies on time-cutting a normal segment clean, which doesn't
  isolate the perimeter on a robot that fills back-and-forth. Rather than ship a
  misleading feature, edge clean (scheduled and manual) is now a no-op. A rework
  that zone-cleans the wall strips (with a sweep-only option) will re-enable it.
- The add-on's Edge clean card is marked disabled.

## [0.5.2] — 2026-09-24

### Integration (`custom_components/dreame_scheduler`)
- **Edge clean: fix run stopping after one small room.** The edge pass stops each
  room by a perimeter time estimate, but a room small enough to finish before that
  estimate had the robot dock with its task "completed" — which was mis-read as the
  user stopping the run, cancelling it after that one room. It now recognises a
  completed task as a finished lap and advances to the next room, so the run walks
  the whole house. Big rooms are still cut by time as before.

## [0.5.1] — 2026-09-23

### Add-on (`addon/`)
- **Never-mop parity.** The add-on's room editor gained the "Mop cadence" dropdown
  ("Never — sweep only" … "Every 7th clean"), so an all-rug room can be set to never
  mop from the add-on too, matching the integration's config screen. Also added the
  holiday-pause and stale-tracker fields that landed in 0.5.0.

## [0.5.0] — 2026-09-23

Presence-smart scheduling: clean more than once a day, catch up on any free day,
pause on holidays, never mop your rugs — plus fixes for the two things that bit us.

### Integration (`custom_components/dreame_scheduler`)
- **Stale presence-tracker watchdog (fix).** A presence entity that hasn't
  reported for longer than a configurable time is now treated as stale and
  ignored, so a phone tracker wedged at "home" can't silently block cleaning
  forever. Opt-in ("Ignore a tracker that hasn't reported for…", 0 = off) on the
  Presence step. This is the gap behind a real missed clean.
- **Auditable run history (fix).** The run history now records the cleaning mode
  actually used per room (sweep vs mop / native), not just the configured base
  mode — so you can verify after the fact that, e.g., a carpet room swept.
- **Holiday / extended-away pause.** New opt-in: when everyone has been away for a
  set number of days AND the whole house is already clean, cleaning pauses instead of
  re-cleaning an empty house every day (status: "holiday — house already clean"). The
  first clean after you leave still runs, the weekly whole-house guarantee still gives
  a once-a-week freshen, and normal cleaning resumes as soon as someone's home. Off by
  default; "Days away before pausing" is configurable. Requested by botts.
- **Opportunistic catch-up.** New opt-in "Catch up on any free (empty) day"
  option. When a day's clean keeps getting blocked (someone home), the pending
  rooms are cleaned the next time the house is empty on any day, instead of
  waiting for the single weekly catch-up day. Runs at most once a day, from the
  catch-up time, and only when the house is actually empty (same presence gate);
  today's normal schedule still takes priority, and the fixed catch-up day stays
  as the weekly backstop. Off by default. Requested on the HA community thread.
- **Clean a room more than once a day.** A room can now have its own list of
  extra clean times, so (for example) the kitchen gets a quick midday pass on
  top of its normal clean. Each time can be a full clean or a vacuum-only pass
  ("13:00 vac"). A room with times set runs on those instead of the global daily
  time; leave it blank and nothing changes. Every extra pass still goes through
  the same presence, cleaning-window and station guards as a normal run, and the
  weekly "rooms cleaned this week" count isn't inflated by the extra passes.
  Requested on the HA community thread (tomofdarkness).
- Per-room "never mop" (`mop_every = 0`): an all-rug room always sweeps, even if
  its native mode is mop. Selectable as "Never — sweep only" in the room's mop
  cadence dropdown. (Same thread.)

### Add-on (`addon/`)
- Per-room settings gained an **Extra times** editor (add a time, tick "vacuum
  only" per time) and the General/Presence tabs gained the opportunistic catch-up,
  holiday-pause, and stale-tracker options — mirroring the integration.

## [0.4.1] — 2026-08-29

HACS review fixes (PR [hacs/default#9098]).

### Integration (`custom_components/dreame_scheduler`)
- **Fewer false-alarm alerts.** "Needs help" notifications are now held for a
  90-second recovery grace before sending. If the robot is cleaning again by
  then (a resume/re-plan sorted it out), the alert is dropped silently; a
  genuine stuck that never resumes still alerts, just ~90s later. A later, more
  accurate trip in the same window (e.g. recovery failed → beached) updates the
  held message without resetting the timer.
- **`manifest.json`** now declares `integration_type: service` (it owns no
  hardware — it schedules on top of `dreame_vacuum`), instead of defaulting to
  `hub`.
- **`async_unload_entry`** now removes the domain-wide `dreame_scheduler.*`
  services when the last config entry is unloaded, so they no longer linger in
  the service picker after uninstall.

### Card (`www/dreame-scheduler-card.js`)
- Escape all freeform device/app text (room names, error strings, chip states,
  next-run fields) before it goes into `innerHTML`, so a value containing markup
  renders as text, not HTML.

### Docs
- README **Status** block updated to reflect the shipped state (was still
  reading v0.1.0 "verification in progress").

## [0.4.0] — 2026-08-15

Edge cleaning — a dedicated pass along your walls.

### Integration (`custom_components/dreame_scheduler`)
- **Edge clean.** A new run type that sweeps thin strips along each room's walls,
  room by room in one automatic pass (zone-cleaning sequenced across the schedule
  tick). Run it **manually** with the `dreame_scheduler.edge_clean` service
  (optional `segments`, else every room), or on a **dedicated schedule** — every
  N days at a set time, presence-gated like a normal run. The run turns
  auto-reclean off for its duration (best-effort) so it does the edges, not a full
  fill, and restores it after. Options: enable / every-N-days / time / strip width.
- **Note:** Phase 1 uses each room's map box, so it also touches the "invisible"
  room-boundary edges (open doorways / where the map splits rooms), not only
  physical walls. Best results with the robot in Vacuum mode and, on robots whose
  cloud rejects the auto-reclean change, Auto-reclean set off once in the Dreame app.

### Add-on
- New **🧭 Edge clean** card — schedule settings (enable / every N days / time /
  strip width) and an **"Edge clean now"** button.

## [0.3.4] — 2026-08-15

Stops false "can't get home" alerts during normal long cleans.

### Integration (`custom_components/dreame_scheduler`)
- **"Can't get home" watchdog now only watches the return trip.** It was firing
  mid-clean during long runs — an auto-reclean pass re-covers already-counted
  floor, so cleaned-m² and task-% sit flat even though the robot is cleaning fine,
  and the watchdog mistook that for "stuck, can't get home" (live 2026-08-14: 3
  false alerts during one mop clean). It now arms only once the robot is heading
  for the dock (sticky through a mid-return reposition, cleared when it docks), so
  a normal clean never trips it — while the real case (sent home, can't get back)
  still fires. Genuine mid-clean stalls are still caught by the silent-stuck
  (no-movement) watchdog and real error handling.

## [0.3.3] — 2026-08-13

Maintenance panel in the add-on with one-tap counter resets.

### Add-on
- New **Maintenance** card on the Report tab: shows the remaining life of every
  wear part (filter, brushes, mop pad, sensors, detergent, silver-ion) as a bar,
  with a **Reset** button on each — tap it after you've replaced a part and it
  presses the robot's own reset so the counter starts fresh. No more hunting for
  the notification button or the native entity.

### Integration (`custom_components/dreame_scheduler`)
- The report/robot data now includes each consumable's remaining-life % and its
  reset-button entity, so the add-on (and dashboards) can render the panel above.

## [0.3.2] — 2026-08-13

Stops a station fault from re-blocking cleaning the next day.

### Integration (`custom_components/dreame_scheduler`)
- **A station fault no longer comes back to haunt you.** When a dock fault ends a
  run ("mop install failed"), the scheduler now **stops the robot's task** so its
  firmware can't auto-resume the doomed mop job (Dreame firmware re-runs a paused
  task on its own — which then fails again and "blocks" cleaning the next day),
  and it **no longer queues an auto-retry**. The un-done rooms simply stay pending
  for the weekly catch-up, which picks them up once the station's fixed — instead
  of hammering a broken mop every time the house empties. Fixes a case where a
  jammed mop-pad mount left the same three rooms failing across days.

## [0.3.1] — 2026-08-12

Handles a dock/station fault (can't mount the mop pads) cleanly.

### Integration (`custom_components/dreame_scheduler`)
- **Station / mop-install alert.** A dock setup fault — most commonly
  **"mop install failed"** (the robot can't mount its mop pads) — now gets its
  own clear alert ("🧩 can't set up at the dock — check the mop pads are seated
  and the tray's clear"), with the real error code, instead of a generic "stuck".
  The robot can't fix this itself, so the run is **ended** (un-done rooms defer to
  the catch-up) rather than left retrying.
- **No more wedged runs.** A run that errored but whose robot has since returned
  to the dock (no active error, parked, not mid-recovery) is now finalised as
  interrupted instead of sitting open — previously an errored *suspended* run
  could block the next day's dispatch for up to 24 h. Healthy suspended runs
  (paused for presence, waiting to resume when empty) are unaffected. Fixes a live
  case where pebbles knocked off a plant were vacuumed up, jammed the mop-pad
  mount, and left the daily run stuck for hours.

## [0.3.0] — 2026-08-10

Maintenance / consumable alerts.

### Integration (`custom_components/dreame_scheduler`)
- **Wear-part low alerts.** The scheduler now watches the robot's own remaining-
  life counters for the filter, main & side brushes, mop pad, dirt sensors,
  detergent and silver-ion module, and sends a notification the first time any of
  them drops to/below a threshold (default 10%). The alert carries two buttons:
  **Reset counter** (once you've replaced the part — presses the robot's own reset
  so it starts a fresh count) and **Dismiss**. It alerts once per part and won't
  nag again until the part is replaced (its life climbs back above the threshold).
  New options: *Alert when a wear-part runs low* (on by default) and the
  *threshold %*. Current wear-part life is also surfaced on the robot-status
  attributes for dashboards.
- **Real error codes in alerts.** Fault alerts (needs-a-hand, recovering,
  overreach) now include the robot's actual reported error (e.g.
  `right_wheel_speed`), not just a friendly summary — so a recurring hardware
  fault is visible instead of hidden behind "a firmware hiccup". The overreach
  alert also names the room(s) the robot strayed into.
- **Wheel-speed faults treated as hardware.** A `wheel_speed` / `wheell_speed`
  error (drive wheel not turning at the commanded speed — slipping/jammed/wound)
  now asks you to check the wheel instead of a futile reverse-out, matching how
  `wheel_motor` is already handled.

### Add-on
- New **"Alert when a wear-part runs low"** toggle and **threshold %** field
  (Notifications).

## [0.2.3] — 2026-08-09

Smarter handling when the robot gets tangled in a cable or cord.

### Integration (`custom_components/dreame_scheduler`)
- **Tangle-aware recovery.** A cable / cord / cloth tangle (the robot reports it
  as a `suffocate`) used to run the full reverse-out recovery — up to three
  reverses. But you can't reverse out of a wrap: backing up just **drags the
  tangle around**, and because dragging registers as "movement" the
  reverse-moved-nothing check never caught it. Now a tangle gets **one** gentle
  reverse (in case it's a loose cord it can back off), a short grace period, and
  then a clear **"🪢 Vacuum is tangled — please free it by hand"** alert instead
  of grinding. Fixes a run where the robot wrapped itself in bedroom cables and
  had to be carried back to the dock.
- Fixed a stale recovery notification that said it had "walled off the spot" —
  the scheduler no longer walls off during recovery, so it now says it's backing
  out and letting the robot re-plan.

## [0.2.2] — 2026-08-08

Fixes a return-to-dock loop during mop-pad washing.

### Integration (`custom_components/dreame_scheduler`)
- **No more return_to_base loop while the dock washes the mop pads.** When a run
  was paused because someone was home, the "keep it docked" enforcement treated
  *any* `cleaning` state as the robot having escaped — but a mop-pad wash/dry
  cycle also reports `cleaning` while the robot sits on the dock. The scheduler
  would then fire `return_to_base` on every wash-cycle blip, looping for the
  whole wash. It now distinguishes a genuine escape from station servicing
  (docked / washing / drying), so a wash cycle is left alone. The return-on-
  arrival step is likewise skipped when the robot is already home/servicing.

## [0.2.1] — 2026-08-04

Honors the robot's own per-room settings, and clearer, self-resolving stuck alerts.

### Integration (`custom_components/dreame_scheduler`)
- **Honor native per-room settings (new default).** The scheduler now respects
  the mode / mop / suction you set per room in the Dreame app — a room you set to
  sweep-only stays sweep-only. **"Vacuum before mop"** (which force-mopped the
  whole house and discarded per-room modes) is skipped while this is on. Fixes wet
  mop pads being dragged onto a carpet the robot was natively set to *sweep*,
  which stalled the wheel motor. Turn honor-native off to restore vacuum-before-mop.
- **Wheel-motor / hardware faults** are no longer treated as a reversible wedge —
  a `*_wheel_motor` error now asks you to check the wheels (something tangled / a
  jam) instead of a futile reverse-out that then mis-reads as "beached".
- **Honest stuck wording.** "Beached — lift it onto flat floor" is only used when
  the drop sensor actually fired; otherwise it's "stuck — needs a check" (no more
  false "wheels off the floor").
- **"All clear" follow-up.** After a "needs help" alert, once the robot sorts
  itself out and gets back to the dock you get a "✅ all clear — no action needed",
  so a self-recovered rescue doesn't leave you worrying.
- **"Can't get home" watchdog (detect & adapt).** Catches a robot that's moving
  but getting nowhere — circling, repositioning in place, or Blocked while trying
  to return. Instead of only asking "did it move?" (which tiny nudges keep
  re-arming), it tracks real progress — the robot's own task-progress %, cleaned
  m², or netting closer to the dock — and if none improve for 8 minutes it flags
  "🛟 can't get home, needs a hand". Using progress % (not just whole m²) means a
  slow-but-real clean is never mistaken for a stall. Works for manual/native runs
  too, and clears itself with the "✅ all clear" once it docks.

### Add-on
- New **"Honor native per-room settings"** toggle (General), on by default.

## [0.2.0] — 2026-07-27

A big feature + reliability release: the scheduler now heals itself when the
robot gets stuck, keeps an honest list of rooms it can't reach, and gives you
finer control over how and when each room is cleaned.

### Integration (`custom_components/dreame_scheduler`)

**Self-healing recovery.** When the robot gets into trouble mid-clean the
scheduler tries to fix it and carry on instead of leaving it stranded:
- Reverses out of a wedge and resumes, re-routing around the spot; route/path
  errors are now treated as recoverable.
- Detects a beaching / high-centre (drive wheels off the floor) — where no
  command can help — and asks for a hand instead of grinding through futile
  retries.
- Treats an obstruction as a moment, not a wall: it resumes and lets the robot
  re-plan rather than fencing off good floor.
- Puts the robot's own photo of the obstacle in the alert so you can see what
  stopped it.
- Silent-stuck and stranded watchdogs catch a robot that stopped moving with no
  error, or was left away from the dock after a run, and notify you.
- Wakes a deep-'sleeping' robot that would otherwise ignore a dispatch.

**Recurring-trap learner.** Learns where the robot repeatedly gets stuck across
separate runs, tells fixed hazards (worth walling off) apart from path blocks
(not), and suggests a permanent no-go zone for one-tap approval — it never walls
off floor on its own.

**Clean-by-hand list.** Rooms the robot genuinely can't reach for weeks become a
Home Assistant to-do list, and clear themselves when the room is next cleaned.

**Scheduling.**
- Rooms scheduled on several weekdays now clean on **each** of those days — fixes
  multi-day rooms that were silently collapsing to a single weekly clean.
- **Mop every N sweeps** (per room): sweep every scheduled day and mop-after-
  sweep every 2nd/3rd/… day, so damp-mopping needn't happen every time.
- **Door-retry** (opt-in): a room skipped for a shut door is retried the same day
  once its door has been open long enough to be sure the room is free — away-only,
  or while-home if you trust the open-timer.

**Reliability.** Recovery resumes only the run's own rooms (never a stray whole-
house clean); the robot is reined in if it wanders into rooms it wasn't sent to;
a run that swept implausibly little area isn't credited as done; a manual "clean
now" that merely parks isn't hijacked; the stale-house nudge is gated to daytime;
and mojibake in notification text is fixed.

**Labs (opt-in).** "Show me where I'm stuck" — the robot drives to an unreachable
room and signals there so you can find the blockage.

### Add-on (Dreame Scheduler panel)
- Clean-by-hand list and one-tap trap-learner **Apply** in the GUI.
- **Send test notification** button, and a warning for rooms scheduled on no days.
- Branding: wordmark banner as the store logo; Roboto bundled locally so the UI
  font loads correctly through ingress.

### Project
- CI: `actions/checkout` v4 → v7 (clears the Node 20 deprecation).
- Added GitHub issue templates (bug report + feature request).

### Thanks
- **[dreacon34](https://www.reddit.com/user/dreacon34)** (Reddit) — for the idea of
  driving the schedule off HA sensors to detect room availability, and
  re-attempting a room later instead of skipping it (shaped the door-sensor skip,
  the opt-in door-retry, and the adaptive-scheduling direction).
- **DatRandomBoi ("Anton")** (HA Community) — for the per-room "mop every N
  sweeps" cadence.

## [0.1.1] — 2026-07-10

Branding and packaging release — no behaviour changes.

- Bundled brand icon and logo in `custom_components/dreame_scheduler/brand/`
  so Home Assistant and HACS display the Dreame Scheduler artwork directly
  (HA Brands Proxy API, 2026.3.0+; local images take priority over the CDN).
- README: wordmark banner, a Highlights row (presence / reporting /
  self-healing), privacy-blurred screenshots, and dynamic version + license
  badges that track releases.
- CI: HACS validation now runs with no ignored checks (brands satisfied by the
  bundled `brand/` folder) — required for HACS default-store inclusion.

## [0.1.0] — 2026-07-10

First public release.

### Integration (`custom_components/dreame_scheduler`)
- Presence-aware, per-room cleaning scheduler for any Dreame robot exposed by
  the [Tasshack `dreame_vacuum`](https://github.com/Tasshack/dreame-vacuum)
  integration. One config entry per robot.
- Clean only when nobody's home (with a grace delay), within an allowed time
  window, gated by battery and station-condition guards.
- Per-room weekday schedules with per-room cleaning mode / suction / mop wetness
  and an optional door sensor that skips a room when its door is shut.
- Weekly whole-house guarantee: tracks what's been cleaned since the start of
  the week and finishes the rest on your catch-up day.
- Return-and-resume when someone comes home mid-clean; stale-house nudge with a
  one-tap quiet option.
- Completion detected from the robot's own metrics (not the unreliable "task
  completed" text); blocked rooms come from the map's door/obstacle data and
  are retried.
- Services: `run_scheduled_now`, `run_catchup_now`, `reset_week`, `clean_rooms`,
  plus `get_config` / `set_config` / `get_report` for the add-on GUI. All accept
  an optional `vacuum` target for multi-robot homes.

### Add-on (Dreame Scheduler panel)
- Ingress panel to configure everything above without editing YAML, plus a
  Report tab (weekly per-room status, coverage thumbnails, obstacles, run
  history) and ready-to-paste Lovelace cards.
- **Floor Plan Studio** (Labs, off by default): draw walls / no-go / no-mop
  zones and write them to the robot; rename / split / merge / move-boundary /
  carve rooms on the robot's own map as one staged bulk change; auto-fit and
  weld room shapes; a live 3D view with per-wall height control; place and
  control HA devices on the plan; export to a standalone SVG + Lovelace YAML;
  upload your own floor plan as a tracing baseline.
