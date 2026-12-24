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
claim in a table at 5%. The simulation checks the first one. Both give nearly the same answer here:
very few neighbours can be separated.

### 3. What is shrinkage doing?

Each insurer's estimate is `(a + complaints) / (a/m + premium)`. The prior acts like `a/m` million
dollars of premium at the market rate. A large insurer's own record swamps it; a small one is pulled
towards the market. It trades a little bias for much less variance.

### 4. Your model beat the raw ratio by about 11%. Should the department switch?

Not on that alone. It passed the rule I set, but averaging three years of raw ratios, which needs no
model, had a lower error than shrinking one year, though that difference is not clear-cut. The gain also depends on how a zero ratio is turned
into a forecast. What I would change first is the presentation: a numbered order implies a precision
the data do not have.

### 5. How do you know the held-out result is not tuned?

The protocol, with the floor, window, size rule, metric and 5% bar, was committed before 2019 or
later was scored, and the git history shows the order. The prediction function receives only earlier
years, and a test perturbs the target and later years and requires identical predictions; a planted
leaky predictor fails that test. It is still one dataset, and I could see structural facts about all
years, which the protocol states.
