# Clock Wise · Skills Bank

A cinematic **PAST → PRESENT → FUTURE** board-game companion by Skills Bank.
A huge broken antique clock is the spinner: turn the clock, read the result, move your token,
and keep score for three teams. It runs fully offline with no libraries, frameworks or external services.

## Run it

- **Offline:** download or clone the repo and open `index.html` in any modern browser (Chrome, Edge, Safari, Firefox).
- **GitHub Pages:** push to GitHub, then go to *Settings → Pages → Deploy from branch → `main` / root*.
  The game will be live at `https://<user>.github.io/<repo>/`.

Tip: press **⛶ Full** for full-screen on a projector.

## How to play

1. Edit the three team names (tap the name to type).
2. The team marked **Your turn** spins. Click **Spin the clock**, the glowing **NOW** hub, or press **Space**.
3. The clock hand lands on one of 8 equal sectors:

| Result | What the popup shows | What happens |
| --- | --- | --- |
| **I – VI** | Big animated number + footstep pips | Move 1–6 spaces |
| **Resilience** (green) | The Resilience card flips in | Draw a green Resilience card |
| **Popup** (red) | The Popup card explodes in | Draw a red Popup card |

4. Press **Continue** (or Enter / Esc). The turn passes to the next team automatically.
   Use **Set turn** on any team card to change whose turn it is.

### Scoring

- Type a score directly into a team's score box (negative numbers are allowed).
- Or use the **−N / +N** buttons. Set the step value with the **Step** box or the 1 / 5 / 10 chips.
- **Reset** (tap twice to confirm) sets all scores back to 0.
- Names, scores, step and audio settings are saved in this browser (localStorage).

### Sound

- **Music** plays an original ambient loop (`assets/audio/clockwise-ambient.mp3`). Browsers block autoplay,
  so the music starts on your first interaction (for example, the first spin). Use the Music button to play or pause it,
  and the slider next to it to set the volume.
- **Spin effects change every spin.** Each spin picks one of five styles (Time Warp, Shatter Storm, Overcharge,
  Inferno, Vortex), never the same twice in a row. Each has its own colour, particle effects and engine sound
  that speeds up and slows down with the hand, plus an impact shockwave and screen flash when it lands.
- **SFX** (charge-up, spin engine, ticks, landing boom, popup reveal, number slam, card flip, power-up, explosion) are synthesised live with the Web Audio API
  and have their own on/off switch and volume slider.

## Project structure

```
index.html                      # the whole game (HTML + CSS + JS, no dependencies)
assets/img/skills-bank-logo-light.png
assets/img/skills-bank-logo-navy.png
assets/img/resilience-card.jpg  # supplied card artwork
assets/img/popup-card.jpg       # supplied card artwork
assets/audio/clockwise-ambient.mp3
tools/make_music.py             # regenerates the music loop (numpy + scipy + ffmpeg)
```

To regenerate the music:

```bash
python3 tools/make_music.py music.wav
ffmpeg -i music.wav -codec:a libmp3lame -b:a 112k assets/audio/clockwise-ambient.mp3
```

## Facilitator / testing hook

Open the browser console and run `ClockWise.spin('R')`, `ClockWise.spin('P')` or `ClockWise.spin(4)`
to force a specific result (useful for demos). `ClockWise.spin()` gives a fair random spin (crypto RNG).

## Credits

- Game design and brand: **Skills Bank** (logo and card artwork are Skills Bank assets).
- Scene, clock and UI are drawn in code (SVG, CSS and canvas). The music is an original procedural composition made for this project.
- Visual direction inspired by a "Past → Present → Future" poster reference. No reference imagery is included.
