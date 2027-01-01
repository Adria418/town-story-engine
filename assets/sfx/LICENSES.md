# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.
- thunder_0.wav, thunder_1.wav, amb_rain.wav: generated in this repo with ffmpeg noise sources (no third-party material).

siren_0.wav, doorbell_0.wav, paper_0.wav, paper_1.wav, hum_0.wav: made for this project with ffmpeg tone and noise generators (2026-12-27, SUSPECT video). Free to use.
- wind_0, rumble_0, heartbeat_0: made from scratch for this project (computer-made sound); wood_break_0: built from the wood_knock files above

- `cheer_0.wav` (crowd cheering), `applause_0.wav` (crowd clapping): recordings from OpenGameArt, CC0 1.0, taken from the npm package `game-sound-effects` (crowd-1, applause-1).
