# Interview questions

### 1. Why not just check whether two confidence intervals overlap?

Overlap is not the test. Two 90% intervals can overlap while the difference is still clear, so the
method is conservative by an amount that depends on their widths. I compute the probability that one
posterior rate is below the other directly. For two gamma variables it is an incomplete beta
function, so no sampling is needed.

### 2. You tested thousands of pairs. What about multiplicity?

Two levels. Claiming only pairs with posterior probability of at least 0.95 means each claim has at
most a 5% chance of being wrong under the model, so the expected false share is at most 5%. The
strict level requires 1 - 0.05 / (number of pairs), a union bound that caps the chance of any false
claim in a table at 5%. The simulation checks the first one. That guarantee is only as good as the
prior: when simulated rates depended on size, the false share with 2015 premiums rose above 5%.
After seeing the results I also tried a different prior and a binomial test with no prior; the count
changes, but it stays about 1% of pairs or less.

### 3. What is shrinkage doing?

Each insurer's estimate is `(a + complaints) / (a/m + premium)`. The prior acts like `a/m` million
dollars of premium at the prior mean rate, which is not the market rate: the prior mean counts
insurers, the market rate counts dollars, and small insurers have higher rates. A large insurer's
own record swamps the prior; a small one is pulled towards the prior mean.

### 4. Your model beat the raw ratio by about 11%. Should the department switch?

Not on that alone. It passed the rule I set, among insurers with at least $5m of premium, with the
target year's premium treated as known. With no size rule it would not pass. Three years of pooled
raw ratios, which need no model, had a lower error than shrinking one year, though that difference
is not clear-cut. The gain also depends on how a zero ratio is turned into a forecast. What I would
change first is the presentation: a numbered order implies a precision the data do not have.

### 5. How do you know the held-out result is not tuned?

The git history shows the protocol, with the floor, window, size rule, metric and 5% bar, committed
before the scoring code and results. I had scored the development years before that, to make those
choices, and `complaint-rankings dev` reproduces it. History cannot prove what was run and not
committed. The prediction function receives only earlier years, and a test perturbs later counts and
premiums and requires identical predictions; planted leaks fail that test. I could also see
structural facts about all years, which the protocol states.
