# STEEL FRONTIER
Side-view idle auto-combat modular tank game for Android.

## Prototype 0.3 — Freeform Modular Hangar
- Build release 0.3.0: distinct install package to avoid conflict with earlier prototype
- Turrets can be dragged along the hull in garage mode
- Hull-edge limits and minimum spacing prevent invalid turret overlap
- Each turret retains independent target tracking and firing cadence
- Reinforced track detailing and expanded modular superheavy-tank silhouette
- New Android package ID: `com.kafka.steelfrontier.idle`
- Launcher icon and promotional artwork prepared

## Prototype 0.2 — Modular Hangar
- Three configurable turret hardpoints: front, center, rear
- Light, heavy and missile turret modules with independent targeting and firing cadence
- Extended hull visibly changes tank proportions
- External armor plates alter appearance and armor rating
- Engine module increases output; total installed mass affects mobility
- Garage / battle tabs and live design statistics

## Prototype 0.1
- Landscape Android WebView build, auto combat, enemy waves, scrap and basic upgrades

## Build
GitHub Actions builds a debug APK on every push to main. Download the `steel-frontier-debug-apk` artifact from the Actions run.
Package: `com.kafka.steelfrontier.idle`


## v0.3.1 hotfix
- Fixed malformed JavaScript separators that blocked game initialization
- Enabled sensorLandscape so the game can rotate between both landscape orientations
- Added touch drag handling for turret placement in the hangar

Build trigger: v0.3.1 hotfix APK.
