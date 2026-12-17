# CC0 Game SFX

320 public domain (CC0) sound effects for games: UI clicks and toggles, notifications, pops, whooshes, impacts,
booms, coins, keyboard, foley and more. WAV, 48 kHz, 24-bit, mono or centred stereo, short and trimmed.

- Listen in the browser: `https://<user>.github.io/cc0-game-sfx/docs/` once GitHub Pages is on (source:
  [docs/index.html](docs/index.html); see "Use on the web" for the Pages setting)
- Every file is listed in [catalog.json](catalog.json) with duration, loudness, peak and SHA-256
- Where the sounds come from: [SOURCES.md](SOURCES.md)

## Categories

| Category | Sounds | | Category | Sounds |
| --- | --: | --- | --- | --: |
| appear-and-vanish | 6 | | mechanical | 12 |
| booms-and-bass | 15 | | money | 7 |
| bounce-spin-zoom | 5 | | notifications | 28 |
| celebration | 5 | | phone | 5 |
| cinematic-hits | 8 | | pops | 9 |
| data | 12 | | reverse-whooshes | 6 |
| digital | 20 | | risers-and-fallers | 12 |
| everyday-props | 10 | | shape-changes | 8 |
| foley | 12 | | shimmers | 9 |
| impacts | 12 | | swipes | 6 |
| interface | 36 | | swishes-and-zips | 9 |
| keyboard | 15 | | time | 6 |
| logo-stings | 14 | | tones | 8 |
| | | | whooshes | 9 |
| | | | writing-and-drawing | 16 |

Files live at `sounds/<category>/<id>.wav`. About 66 MB in total.

## Loudness

The files are kept exactly as published by the source, not normalised. The source matched them on its own scale
(loudest 150 ms, K-weighted), so they already sit well together. `catalog.json` adds measured values:

- `lufs_integrated`: EBU R128 integrated loudness (ffmpeg `loudnorm`). Ranges from -39.0 to -21.2 LUFS, median -30.1.
  It is `null` for the 116 sounds shorter than 0.4 s, where integrated loudness is undefined.
- `source_lufs_150ms`: the source's own level, present for every sound.
- `sample_peak_dbfs` and `true_peak_dbtp`: sample peaks stay at or under -3.3 dBFS, true peaks under -3.2 dBTP.

## Use in Unity

The repository root is laid out as a Unity package (`com.mascari4615.cc0-game-sfx`, Unity 2022.3 or newer), but
this version does not ship Unity `.meta` files yet. Unity treats a package installed from a git URL as read-only and
skips every file without a `.meta`, so **installing from the git URL currently gives an empty package**. Until
`.meta` files are committed, use one of these:

- Copy the `sounds/` folders you need into your project's `Assets/`. Unity creates the `.meta` files itself.
- Or clone the repository, run `python tools/gen_meta.py` (writes `.meta` files with deterministic GUIDs), and add it
  in Package Manager with "Add package from disk" (pick `package.json`). The clips are then at
  `Packages/com.mascari4615.cc0-game-sfx/sounds/` (shown as "CC0 Game SFX" in the Project window).

Then drag a clip onto an `AudioSource`, or reference it from a script:

```csharp
[SerializeField] AudioClip click;          // assign sounds/interface/click-button-medium.wav
[SerializeField] AudioSource source;

public void OnPressed() => source.PlayOneShot(click);
```

Short UI sounds work best with Load Type "Decompress On Load"; for 2D games set the AudioSource's Spatial Blend to 0.

## Use on the web

```js
const click = new Audio('sounds/interface/click-button-medium.wav');
click.play();
```

The listening page (`docs/index.html`) loads `../catalog.json` and `../sounds/...`, so GitHub Pages must serve the
repository root: Settings, Pages, "Deploy from a branch", branch `main`, folder `/ (root)`. Serving only `/docs`
breaks those paths. Locally: run `python -m http.server` in the repository root and open
`http://localhost:8000/docs/`.

## Checks

```
python tools/check.py
```

Compares `catalog.json` with the files: missing or extra files, SHA-256, WAV header, duration, peak, silence and
duplicates. Standard library only; exits 1 on any problem.

## Licence

CC0 1.0 Universal ([LICENSE](LICENSE)). Use, change and share for anything, commercial or not, with no credit
required. Details in [SOURCES.md](SOURCES.md).
