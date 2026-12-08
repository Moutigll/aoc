# Advent of Code 2026 — Day 8: Word Pass

## Problem Overview

Starting from an initial `seed`, each step S (\(S = 1, 2, 3, \dots\)) takes the S characters starting at the S-th position of the current string, reverses them, and appends them to the end.

- **Part 1:** Extract a substring of `length` starting at `Password start`.
- **Part 2:** Same task, after adding `100,000,000,000,000` (10¹⁴) to `Password start`.

### Why Brute Force Fails
Generating the string forward—even with a streaming `deque` in \(\mathcal{O}(N)\)—would take weeks of CPU time and terabytes of RAM for 10¹⁴ characters. Instead, we **backtrack** each target index P backward through the steps until it lands inside the original `seed`, solving the problem in \(\mathcal{O}(\log \log P)\) time.

---

## Geometric Intuition & Math

### 1. Finding the Step (S) via Triangular Numbers

After the initial `seed`, step 1 adds 1 character, step 2 adds 2 characters, step 3 adds 3 characters, and so on. Using the puzzle example (`seed = "abcde"`), the generated characters stack into a triangle:

```text
a
cb
edc
caed
ebcae
cdebca
accdebc
deaccdeb
bedeaccde
acbedeaccd
ceacbedeacc
```

We know how many generated characters precede our target index `pos`:

$$\text{generated\_offset} = \text{pos} - \text{len(seed)}$$

By placing **1 center dot** in the middle, we can arrange **8 identical triangles** of base $N$ into a perfect square of side $(2N + 1)$:

![Triangular numbers arranged in a square](https://upload.wikimedia.org/wikipedia/commons/9/95/Somme_de_huit_nombres_triangulaires.jpg "Triangular numbers arranged in a square")

- **Area of the square:** $8 \times \text{generated\_offset} + 1 = (2N + 1)^2$
- **Side length of the square:** $\sqrt{8 \times \text{generated\_offset} + 1} = 2N + 1$
- **Completed steps ($N$):**

$$N = \left\lfloor \frac{\sqrt{8 \times \text{generated\_offset} + 1} - 1}{2} \right\rfloor$$

> **Note:** Using Python's integer square root (`math.isqrt`) automatically floors down to the last **fully completed** step $N$, which means our character was generated during `current_step = N + 1`.

---

### 2. Finding the Offset Inside the Current Block

Now that we know $N$ (`completed_steps`), we need the exact index where the block for `current_step` begins. By duplicating a triangle of base $N$, we form a rectangle of width $N$ and height $(N + 1)$:

![Triangular numbers arranged in a rectangle](https://upload.wikimedia.org/wikipedia/commons/1/11/Computation_of_a_triangular_number.jpg "Triangular numbers arranged in a rectangle")

- **Area of one triangle:** $\frac{N \times (N + 1)}{2}$
- **Block start index:** $\text{block\_start} = \text{len(seed)} + \frac{N \times (N + 1)}{2}$
- **Offset inside the block:** $\text{offset\_in\_block} = \text{pos} - \text{block\_start}$

---

### 3. Reversing the Mirror (Backtracking Loop)

At step $S$ (`current_step`), the algorithm copies $S$ characters starting from 0-based index $(S - 1)$, reverses them, and appends them to the end:

Because the appended block is reversed, its first character (`offset = 0`) comes from the **last** character of the source slice (`source_end = 2S - 2`). Moving forward by `offset_in_block` in the appended block is equivalent to moving backward from `source_end`:

$$\text{new\_pos} = \text{source\_end} - \text{offset\_in\_block}$$

#### How the `while` loop converges
1. Each iteration finds which step $S$ created the character at `pos` and mirrors `pos` back to its earlier source index.
2. Since $\text{new\_pos} < 2S \approx 2\sqrt{2 \cdot \text{pos}}$, `pos` shrinks roughly by its **square root** on every step ($10^{14} \rightarrow 10^7 \rightarrow 10^4 \rightarrow 10^2 \rightarrow < \text{len(seed)}$).
3. In **5 to 6 iterations per character**, `pos` falls below `len(seed)` and directly returns `seed[pos]`.
