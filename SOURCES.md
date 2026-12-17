# Sources

Every file in `sounds/` comes from one source, copied byte for byte (no normalising, trimming or re-encoding).

| | |
| --- | --- |
| Source | SFX Kit, https://github.com/wyzowl/sfx-kit |
| Commit | `92780e7ab0cdfb557497a988089c47f46e8c7412` (2026-10-20, "Link to the kit on Hugging Face") |
| Retrieved | 2026-12-18 (`git clone --depth 1`) |
| Source version | 1.0.0 |
| Files taken | 320 of 320 WAV files, same category folders and file names |
| Licence | CC0 1.0 Universal |
| Source `LICENSE` SHA-256 | `437ca31a127c9f1b191ff9a42bb563e5f7e414ae819006dca4635d9fb34aeb94` (same text as the CC0 1.0 legal code; this repository's `LICENSE` is that file unchanged) |

## Licence wording in the source

From the source `README.md`, section "Licence":

> CC0 1.0 Universal: no rights reserved. Use the sounds and the data for anything, commercial or not, change
> them, and share them, with no need to ask or credit.

The source `sounds.json` also declares `"license": "CC0-1.0"`, and GitHub detects the source repository's licence as
CC0-1.0.

## How the sounds were made (as stated by the source)

From the source `README.md`, section "How they're made":

> Every sound is synthesised by code [...] No recordings, samples or other sound libraries went into any of them.

So the source states there are no third-party recordings or samples in the kit. Nothing in the source repository
marks any file with a different licence or origin.

## Data taken from the source

`catalog.json` reuses each sound's `id`, display name, description, tags and published 150 ms loudness
(`source_lufs_150ms`) from the source `sounds.json` (also CC0). Duration, channels, sample rate, bit depth,
integrated loudness, sample peak, true peak and SHA-256 were measured here with ffprobe and ffmpeg
(`loudnorm`, `volumedetect`). The SHA-256 of every file matches the hash published in the source `sounds.json`.

Credit is not required. If you want to give it: "SFX Kit by Wyzowl", as the source suggests.
