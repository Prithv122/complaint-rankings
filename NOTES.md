# Notes

## Data surprises

- 2016 is a verbatim copy of 2015. Found because two development years gave identical totals.
- Every 2024 row is published twice. A row count alone would have doubled that year's insurers.
- A few insurers have almost no premium but still receive complaints, giving ratios in the hundreds
  or thousands. This is why the Pearson dispersion is enormous in some years and why Q2 has a size
  rule. Q1 keeps them, because they are in the published table.

## What broke or nearly did

- A raw ratio of zero makes the Poisson deviance infinite as soon as one complaint arrives. Any
  floor is a choice that changes the headline: the smaller the floor, the worse the raw ratio looks.
  The floor was tuned on development years in the raw method's favour, fixed, and the other values
  reported.
- On development years shrinkage beat the floored raw ratio by only about 3%, so the protocol said
  the 5% bar might not be met. On 2019-2024 it was higher. The development figure is a reason not to
  read the held-out one as a stable property.

## After review (post-hoc)

- One claimed pair was two insurers with no complaints: the claim came from the prior and the
  premiums. Counts with and without such pairs are now both reported.
- The claim count moves with the prior. An earlier statement that the method was generous to the
  ranking was not supported and has been removed.
- One prior across sizes under-covers small insurers badly when rates depend on size.
- The optimiser can stop with ABNORMAL on a flat likelihood; a gradient-free retry covers it.

## Choices

- Gamma-Poisson over a normal approximation on ratios: most counts are tiny, where the
  approximation is worst.
- One prior per cross-section, not a time-series model: the question was whether the simplest
  correction helps.
- The secondary comparison with three pooled years matters more than the headline. Pooling raw
  ratios had a lower point estimate of error than one-year shrinkage.

## Not done

- No allowance for uncertainty in the fitted prior.
- No check of premium against any other exposure measure.
- The data terms page restricts automated access in its section on public participation features.
  `fetch` makes one request to the dataset's published API, and the analysis uses the committed copy.
