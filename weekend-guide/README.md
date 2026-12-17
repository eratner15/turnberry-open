# Turnberry Open 2026

Open [the weekend guide](dist/index.html) in a web browser. Simulations run offline. Photographs load from JW Marriott Miami Turnberry’s [photo gallery](https://www.marriott.com/en-us/hotels/miajt-jw-marriott-miami-turnberry-resort-and-spa/photos/) and [resort pages](https://www.marriott.com/en-us/hotels/miajt-jw-marriott-miami-turnberry-resort-and-spa/experiences/). Select a strategy, compare the daily rankings and inspect the pool scenarios. The separate [payout calculator](board.html) accepts estimated returns per dollar.

## Reproduce the guide

Use Linux with Python 3.12, NumPy 2.3.5 and g++ with OpenMP. From this folder run

```sh
python3 -m pip install -r requirements.txt
sh reproduce.sh
```

To rebuild just the page from the saved results, run `python3 guide.py` with standard Python. The included forecasts, allocations and pool results are CSV files. Probabilities in forecasts are fractions. Pool results show percentages and dollars net of the $100 stake.

## Data and limitations

This snapshot uses Friday team IDs only. The source ratings apply assigned tee slopes and course ratings, ascending handicap weights of 55%, 30% and 15%, and a penalty for required drives. Projected field means blend the course model and the 2024 field equally. Individual records stay outside this project. The [published field](https://betwaggle.com/tbopen) has 63 club-linked entries, five uncertain matches and four estimates. No independent GHIN check.

`teams.json` holds the two course means per team, the sensitivity of team score to uncertain indexes and the scenario shifts used by model.py. Simulations start from those frozen team-level inputs. Seeded runs reproduce the weekend forecast and ticket search. Event text, index sensitivity ranges, team flags and tee comparison values are specific to this snapshot. Review those before changing inputs.

See [pool assumptions](pool-notes.md). These simulated pools are hypothetical. A ticket can lose the full stake.
Run `node check-guide.cjs` after building to check all 30 view, strategy and day combinations.

## Course comparison

The Holes tab uses cards and anonymous team tee sequences in courses.json. The model assumes ascending index order for A, B and C. Each round randomly assigns the required 7/6/5 drives. Par-specific probabilities from eagle through double bogey are tilted by yardage and stroke index, then shifted to match the primary team mean without counting tee effects twice. Each score step changes log odds by 1/150 per yard and −0.018 per stroke index point. These are illustrative assumptions. Stroke index only approximates difficulty. There are no player shot histories or measured water penalties.

The table uses exact marginal probabilities across drive assignments. A separate 50,000-round simulation per course estimates win rates using independent hole draws and random tiebreaks. It tests sensitivity to the score distribution while leaving the primary rankings and betting search intact. Differences of a few tenths of a percentage point can be simulation noise.

Run `node check-guide.cjs` for 60 view combinations and local scenario tests.

Compare teams uses the primary score model, summing the independent rounded normal score probabilities for each pair. The middle segment retains ties. These two-team odds differ from the full-field win probabilities. Pool analysis compares all five tickets across six precomputed pool scenarios. Shared URLs preserve both teams and the selected pool scenario. Local stroke edits remain private.

### Touch tests

From this directory with Playwright for Python installed, run `python -m playwright install --with-deps chromium webkit` and `python check-mobile.py`. Optionally pass the deployed URL as the first argument to check the live HTML against the build. The four touch profiles use WebKit and Chromium emulation, without physical hardware. Set CHROMIUM_PATH to use a system Chromium.

The standalone page embeds DM Sans and Fraunces from Fontsource in type.css, with their SIL Open Font License notices. Ranking badges follow the current sort. Hole bars use a 0–100% scale. Pool cards expand independently. The slider changes expected gross strokes in half-stroke steps, with changes in win, place and show measured against the published field.
