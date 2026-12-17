# Turnberry Open pool simulation

Run sh reproduce.sh as described in README.md. Pool sizes, pricing, fees and settlement are assumptions.

Original is the earlier five-team ticket. Split markets is the highest validation result. Flexible split refined spends $95 on Miller. Two days refined fixes each day at $50. wps refined also requires at least one ticket in each market each day. The other rows are intermediate searches. All dollar returns in the results are net of the $100. For the exact probability scenario run smooth.py only once after testcards.py.

Daily outside pools average $1,500 win, $900 place and $600 show, scaled together by a daily uniform multiplier from 0.6 to 1.4. Each weekend gets one of three equally likely crowd patterns. We raise each market's model hit probability to 0.45, 1 or 1.45. We multiply by lognormal popularity effects (log SD 0.35 shared across days, 0.20 daily and 0.18 by market). Saturday also responds to Friday at 0.12 log units per stroke better than field average, capped at ±0.8. Normalize, mix 10% uniform and sample $5 units by multinomial. Exact probability shares removes popularity, sampling noise, uniform mixing and Friday reaction. These scenarios have no measured frequency.

Each weekend shares latent team strength across rounds. Random tiebreaks. In each separate pool include our own stakes, deduct 15%, return winning stakes and divide remaining profit equally between backed winning teams, then proportionally among their tickets. If insufficient, refund winning stakes. No dividend rounding until the final weekend total is rounded to cents. Profit means more than $100 gross.

Heuristic search uses repeated mutations, rank-based grids and single-unit moves. Training sets of 8,000 to 24,000 and separate 50,000 validation weekends. Final comparisons use identical draws across strategies on 300,000 held-out weekends. Sensitivities reuse subsets to isolate changes. Results do not guarantee a global optimum or real-world edge.

## Handicap sensitivity

Nine indexes are flagged by the field source. For each alternative, all nine move three points together. The team-level adjustments in teams.json apply the full rating formula again with the changed player order and tee effects. This replaces the previous linear approximation for the +3 scenario. Random index error still uses a local slope. The same baseline crowd probabilities and ticket allocations are retained, with the Saturday crowd still reacting to simulated Friday scores. Each alternative uses 90,000 paired weekends. These are stress tests, not bounds on true outcomes.
