# Strategy — 64-Bit Row-Mask Algorithm X with Column-Set Memoization

## Approach

1. **Duplicate-Mask Collapse**:
   Rows covering identical column subsets can never coexist in an exact cover, and replacing a higher row index with an identical lower row index strictly improves lexicographic order. Keeping only the minimum row index per distinct 30-bit column mask collapses billion-cover degenerate boards (such as 64 single-column rows) into a single unique solution immediately.
2. **64-Bit Bit-Parallel Compatibility & MRV**:
   Because $U \le R \le 64$, the set of rows compatible with remaining uncovered columns `rem` is tracked as a single 64-bit integer `avail`. Precomputing `compat_rows[u]` (rows disjoint from row `u`) and `col_row_bits[c]` reduces state transitions to `avail & compat_rows[u]` and Minimum-Remaining-Values column selection to `(avail & col_row_bits[c]).bit_count()`, with zero inner-loop list allocations.
3. **Optimal-Substructure Memoization (`memo[rem]`)**:
   Since $\text{sort}(\{r\} \cup A) <_{\text{lex}} \text{sort}(\{r\} \cup B) \iff \text{sort}(A) <_{\text{lex}} \text{sort}(B)$ for any disjoint row $r \notin A \cup B$ (no cover is a prefix of another as all rows are non-empty), memoizing the lexicographically smallest sorted tuple per 30-bit column subset `rem` guarantees exact optimality without enumerating exponential cover combinations.
