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

### 1 · New game scene
When the page opens (or when you press **New game**), a setup scene appears:

1. **Players:** one name per box. **Enter** opens the next box, **Backspace** on an empty box removes it, and pasting a list splits it into boxes by itself. Duplicates are marked in red and skipped.
2. **Teams (the shuffle show):** the names spin in a vortex around the clock, then fly one by one into 3 teams of equal size (when the number isn't divisible by 3, teams differ by one player at most). **Reshuffle** plays it again. You can rename the teams here.
3. **Leaders:** each team crowns its leader: tap a name, or press **Let fate decide** for a roulette. The leader gets a golden throne.
4. **Start the game:** every team starts with the starting points (default 10). You can also **Skip names**.

The leader of each team is always shown on its card with a golden crown plaque, and in every result popup.

### 2 · Spinning
- Choose the team under **Spin for** (Past / Present / Future), or press **Set turn** on a team card. The turn does **not** move on by itself, so the facilitator can spin for the same team several times. (You can switch automatic turns back on in ⚙ Rules.)
- Click **Spin the clock**, the glowing **NOW** hub, or press **Space**.

### 3 · Facilitator rules (⚙ Rules)
What the wheel lands on follows these rules, in this order:

1. **First spin of each team:** always a move (I, II, IV, V or VI). Never 3 and never a card.
2. **Rescue:** a team with **2 points or fewer** always lands on **Resilience**.
3. **Catch-up:** a team that leads the next best team by **more than 8 points** always lands on **Popup**.
4. Otherwise the spin is fair and random over all 9 sectors.

The rescue limit, the catch-up gap, the starting points, balancing on/off and automatic turns can be changed in **⚙ Rules**.

### 4 · Results
Every result has its own popup, animation and sound:

| Result | Popup identity | What happens |
| --- | --- | --- |
| **I** | *One Tick*: silver clock, the second hand ticks once, soft bell | Move 1 space |
| **II** | *Tick · Tock*: swinging pendulum, tick-tock with two bells | Move 2 spaces |
| **III** | *Hourglass*: the hourglass flips and sand pours, three chimes | Move 3 spaces |
| **IV** | *Quarter Chime*: turning gears, four-note clock-tower chime | Move 4 spaces |
| **V** | *Time Rush*: speed lines, the number races in, rising arpeggio | Move 5 spaces |
| **VI** | *Time Leap*: cyan portal, number bursts out, full fanfare | Move 6 spaces |
| **Resilience** (green) | *Opportunity*: rising light, charging battery, uplifting chord; the card floats in | Draw a green card (a chance to gain time points) |
| **Role Play** (purple) | *Lights, camera, action*: curtains open, spotlight sweeps over comedy/tragedy masks, ACTION! stamp, drum roll, ta-da and applause | The team acts out a role play |
| **Popup** (red) | *Time Lost*: red alarm, siren and warning stripes, clock rewinding, glitching title, explosion and a "losing" horn | Draw a red card (it can cost time points) |

On the Resilience, Role Play and Popup popups, an optional **+N / −N time points** button applies the current step to the team that spun.

Press **Continue** (or Enter / Esc) to close the result. The facilitator then chooses the next team.

### Scoring

- Type a score directly into a team's score box (negative numbers are allowed).
- Or use the **−N / +N** buttons. Set the step value with the **Step** box or the 1 / 5 / 10 chips.
- **New game** opens the setup scene. Scores reset to the starting points only when you press **Start the game**.
- Names, teams, leaders, scores, rules and audio settings are saved in this browser (localStorage).

### Sound

- **Music** (an original ambient loop, `assets/audio/clockwise-ambient.mp3`) is **off by default**. Press the Music button to play or pause it,
  and use the slider next to it to set the volume.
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

## Live session (several devices on one game)

Press **Solo** in the header → **Create a live session**. You get a 5-character code and a link. Anyone who opens the link (or types the code in **Join**) sees and controls the same game: the setup scene (names, shuffle, leaders), the team picker, scores, rules and every spin and result popup.

- Sync uses the free public relay **ntfy.sh** (no account, no server to install). It needs internet. Without it, the game keeps working on each device on its own (Solo).
- The code is not a password and the relay is public: don't type confidential information.
- A device that joins late gets the current state (teams, leaders, scores). Spins that already happened are not replayed.
- Several people can click at the same time; the last change wins.
- `?relay=https://your-ntfy-server` uses your own ntfy server instead.

## Facilitator / testing hook

Open the browser console and run `ClockWise.spin('R')`, `ClockWise.spin('P')`, `ClockWise.spin('RP')` or `ClockWise.spin(4)`
to force a specific result (useful for demos). `ClockWise.spin()` gives a fair random spin (crypto RNG).

## Credits

- Game design and brand: **Skills Bank** (logo and card artwork are Skills Bank assets).
- Scene, clock and UI are drawn in code (SVG, CSS and canvas). The music is an original procedural composition made for this project.
- Visual direction inspired by a "Past → Present → Future" poster reference. No reference imagery is included.
