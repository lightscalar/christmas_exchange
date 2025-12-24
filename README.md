# Christmas Gift Exchange: A Graph Theory Analysis

## Problem Statement

Consider a family of **N** people participating in a Christmas gift exchange. The rules are simple:

1. Each person's name is placed in a hat
2. Each person draws a name from the hat (without replacement)
3. If someone draws their own name, they replace it and draw again
4. Each person gives a gift to the person whose name they drew

This process produces a **derangement**—a permutation where no element appears in its original position (no one gives a gift to themselves).

### The Graph Perspective

The gift exchange naturally forms a directed graph:
- **Nodes**: Each person
- **Edges**: A directed edge from person A to person B if A gives a gift to B

Since each person gives exactly one gift and receives exactly one gift, this graph has a special structure: **every node has in-degree 1 and out-degree 1**. Such graphs decompose into disjoint directed cycles.

### Questions of Interest

1. What is the expected number of cycles (disjoint gift-giving loops)?
2. How is the number of cycles distributed?
3. How are the cycle sizes distributed?
4. How do these properties change with family size N?

---

## Mathematical Framework

### Permutations and Cycle Structure

A permutation σ of {1, 2, ..., n} can be decomposed into disjoint cycles. For example, the permutation:
```
σ = (2, 3, 1, 5, 4)
```
means 1→2, 2→3, 3→1, 4→5, 5→4, which decomposes into:
- Cycle 1: (1 → 2 → 3 → 1) — a 3-cycle
- Cycle 2: (4 → 5 → 4) — a 2-cycle

### Derangements

A **derangement** is a permutation with no fixed points—no element i where σ(i) = i. In our gift exchange, this means no one draws their own name.

The number of derangements of n elements is the **subfactorial**, denoted D_n or !n:

$$D_n = n! \sum_{k=0}^{n} \frac{(-1)^k}{k!} \approx \frac{n!}{e}$$

This can be computed efficiently using the recurrence:
$$D_n = (n-1)(D_{n-1} + D_{n-2})$$

with D_0 = 1 and D_1 = 0.

---

## Theoretical Analysis

### Expected Cycles in Random Permutations

For a uniformly random permutation (not necessarily a derangement), there's an elegant result:

**Theorem**: The expected number of cycles in a random permutation of n elements is the harmonic number:
$$E[\text{cycles}] = H_n = \sum_{k=1}^{n} \frac{1}{k} = 1 + \frac{1}{2} + \frac{1}{3} + \cdots + \frac{1}{n}$$

**Proof using indicator random variables**:

Define indicator random variables:
$$X_k = \begin{cases} 1 & \text{if } k \text{ is the minimum element in its cycle} \\ 0 & \text{otherwise} \end{cases}$$

Since every cycle has exactly one minimum element:
$$C_n = \sum_{k=1}^{n} X_k$$

For any element k, consider the set {1, 2, ..., k}. By symmetry in a random permutation, each of these k elements is equally likely to be the minimum of the cycle containing k. Therefore:
$$P(X_k = 1) = \frac{1}{k}$$

By linearity of expectation:
$$E[C_n] = \sum_{k=1}^{n} E[X_k] = \sum_{k=1}^{n} \frac{1}{k} = H_n$$

### Expected Cycles in Derangements

For derangements, we cannot have 1-cycles (fixed points), so the analysis requires adjustment.

**Theorem**: The expected number of k-cycles (k ≥ 2) in a random derangement of n elements is:

$$E[\text{k-cycles}] = \binom{n}{k} (k-1)! \cdot \frac{D_{n-k}}{D_n}$$

**Derivation**:

To count derangements containing a specific k-cycle:
1. Choose which k elements form the cycle: $\binom{n}{k}$ ways
2. Arrange these k elements in a cycle: $(k-1)!$ ways (fix one element, permute the rest)
3. The remaining n-k elements must form a derangement among themselves: $D_{n-k}$ ways

The probability that a random derangement contains this specific k-cycle is:
$$\frac{\binom{n}{k} (k-1)! \cdot D_{n-k}}{D_n}$$

**Total expected cycles in a derangement**:
$$E[\text{cycles in } D_n] = \sum_{k=2}^{n} \binom{n}{k} (k-1)! \cdot \frac{D_{n-k}}{D_n}$$

### Asymptotic Behavior

For large n:
- $D_m \approx m!/e$ for all m
- $\frac{D_{n-k}}{D_n} \approx \frac{(n-k)!}{n!} = \frac{1}{n(n-1)\cdots(n-k+1)}$

This gives:
$$E[\text{k-cycles}] \approx \frac{1}{k}$$

Therefore:
$$E[\text{cycles in } D_n] \approx \sum_{k=2}^{n} \frac{1}{k} = H_n - 1$$

**Interpretation**: Derangements have approximately one fewer cycle than random permutations because they exclude 1-cycles, and random permutations have E[1-cycles] = 1.

---

## Special Cases

### N = 2
Only one derangement exists: (2, 1). This is a single 2-cycle where the two people exchange gifts with each other.
- E[cycles] = 1 (exactly)
- P(single cycle) = 1

### N = 3
Two derangements exist: (2, 3, 1) and (3, 1, 2). Both are single 3-cycles.
- E[cycles] = 1 (exactly)
- P(single cycle) = 1

### N = 4
Nine derangements exist:
- 3 consist of two 2-cycles (e.g., (2,1,4,3): 1↔2 and 3↔4)
- 6 consist of a single 4-cycle

Therefore:
- E[cycles] = (3×2 + 6×1)/9 = 12/9 = 4/3 ≈ 1.333
- P(single cycle) = 6/9 = 2/3 ≈ 0.667

---

## Impossible Cycle Sizes

A crucial constraint in derangements: **(N-1)-cycles are impossible**.

**Why?** If N-1 people form a cycle, the remaining person must map to someone. But:
- Every position in the (N-1)-cycle is already "taken" (each person maps to the next)
- The only remaining option is for the last person to map to themselves
- This creates a fixed point, violating the derangement property

Therefore, valid cycle sizes in a derangement of N elements are: **{2, 3, ..., N-2, N}**

This leads to a **non-monotonic cycle size distribution**. For N=10:

```
Size  Probability
  2   0.247  ████████████████████████
  3   0.165  ████████████████
  4   0.124  ████████████
  5   0.099  █████████
  6   0.084  ████████
  7   0.064  ██████        ← local minimum
  8   0.084  ████████      ← uptick!
  9   0.000                ← impossible
 10   0.134  █████████████ ← spike!
```

The uptick at size 8 and spike at size 10 occur because:
- $D_2 = 1$: An 8-cycle leaves 2 people who can swap (valid)
- $D_0 = 1$: A 10-cycle uses everyone (valid)
- $D_1 = 0$: A 9-cycle leaves 1 person who must self-loop (invalid)

---

## Probability of a Single Cycle

A particularly interesting quantity is the probability that everyone ends up in one gift-giving loop.

For random permutations, this probability is exactly **1/n** (the number of n-cycles is (n-1)!, and the total permutations is n!).

For derangements, this is:
$$P(\text{single cycle}) = \frac{(n-1)!}{D_n} \approx \frac{(n-1)!}{n!/e} = \frac{e}{n}$$

So derangements are slightly more likely to be single cycles than random permutations (by a factor of e ≈ 2.718).

---

## Implementation

### Simulation Approach

The simulation uses Monte Carlo methods:

1. **Generate random derangements** using rejection sampling:
   - Generate a random permutation
   - If it has any fixed points, reject and try again
   - The probability of rejection is approximately 1 - 1/e ≈ 0.632

2. **Analyze cycle structure** using depth-first traversal:
   - Start at an unvisited node
   - Follow edges until returning to the start
   - Record cycle size, mark all nodes as visited
   - Repeat until all nodes visited

3. **Aggregate statistics** over many trials:
   - Mean and standard deviation of cycle counts
   - Distribution of cycle counts
   - Distribution of cycle sizes

### Visualizations

The simulation produces:
1. **Mean cycles vs N**: Compares simulated means with exact theory and harmonic numbers
2. **Cycle count distribution**: Histogram of how many cycles appear
3. **Cycle size distribution**: Histogram of individual cycle sizes
4. **Heatmap**: P(k cycles | N people) as a 2D visualization
5. **Network graphs**: Example visualizations of single and multi-cycle exchanges

---

## Usage

```bash
# Install dependencies
uv sync

# Run with defaults (N=2 to 30, 10000 trials)
uv run python main.py

# Custom parameters
uv run python main.py -m 60 -t 50000 --no-show

# Options:
#   -m, --max-n       Maximum family size (default: 30)
#   -t, --trials      Monte Carlo trials per N (default: 10000)
#   --example-size    Size for network visualizations (default: 8)
#   --no-show         Save HTML files instead of opening browser
```

---

## Results Summary

| N | E[cycles] (exact) | H_n | H_n - 1 | P(single cycle) |
|---|-------------------|-----|---------|-----------------|
| 2 | 1.000 | 1.500 | 0.500 | 1.000 |
| 3 | 1.000 | 1.833 | 0.833 | 1.000 |
| 4 | 1.333 | 2.083 | 1.083 | 0.667 |
| 5 | 1.455 | 2.283 | 1.283 | 0.545 |
| 10 | 2.024 | 2.929 | 1.929 | 0.271 |
| 20 | 2.647 | 3.598 | 2.598 | 0.135 |
| 50 | 3.502 | 4.499 | 3.499 | 0.054 |

Key observations:
- For small N (2-3), exactly one cycle is guaranteed
- E[cycles] grows logarithmically as H_n - 1 ≈ ln(n) + γ - 1
- P(single cycle) ≈ e/n for large n

---

## References

1. Flajolet, P., & Sedgewick, R. (2009). *Analytic Combinatorics*. Cambridge University Press.
2. Stanley, R. P. (2011). *Enumerative Combinatorics, Volume 1* (2nd ed.). Cambridge University Press.
3. Wilf, H. S. (2006). *generatingfunctionology* (3rd ed.). A K Peters.

---

## Mathematical Appendix

### Subfactorial Values

| n | D_n | D_n/n! |
|---|-----|--------|
| 0 | 1 | 1.000 |
| 1 | 0 | 0.000 |
| 2 | 1 | 0.500 |
| 3 | 2 | 0.333 |
| 4 | 9 | 0.375 |
| 5 | 44 | 0.367 |
| 6 | 265 | 0.368 |
| 10 | 1,334,961 | 0.368 |

The ratio D_n/n! converges to 1/e ≈ 0.36788.

### Harmonic Number Approximation

$$H_n = \ln(n) + \gamma + \frac{1}{2n} - \frac{1}{12n^2} + O(n^{-4})$$

where γ ≈ 0.5772156649 is the Euler-Mascheroni constant.
