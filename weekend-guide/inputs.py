import json
import numpy as np
with open('teams.json') as f:
    teams = json.load(f)
ids = teams['ids']
mu, diff, adjustments = (np.array(teams[k]) for k in ('mu','diff','adjustments'))
assert len(set(ids)) == 24 and mu.shape == diff.shape == (2,24)
