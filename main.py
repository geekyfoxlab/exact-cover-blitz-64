# Exact Cover Blitz: Fastest 64-Board Solver Wins (v2: 64-Bit Row-Mask Algorithm X + Column-Set Memoization)
#
# 算法核心优化：
# 1. 同掩码行折并：相同列集合的多行仅保留最小行索引，直接将含十亿级重复解的退化棋盘坍缩为 <=30 行唯一实例。
# 2. 64-Bit 位并行兼容性与列候选计数：
#    - 唯一行数量 U <= R <= 64，因此“当前可用行集合” avail_rows 可编码为单个 64-bit 整数；
#    - 预计算每行的不冲突行掩码 compat_rows[u] 与每列的覆盖行掩码 col_row_bits[c]；
#    - 选取行 u 后的状态转移仅需一次按位与 (avail_rows & compat_rows[u])，MRV 选列仅需 (avail_rows & col_row_bits[c]).bit_count()，
#      彻底消除递归内层的列表推导与对象分配。
# 3. 剩余列集最优子结构记忆化 memo[rem_cols]：对任意不相交行 r，sort({r} U A) < sort({r} U B) 当且仅当 sort(A) < sort(B)，
#    因此每个未覆盖列子集只需计算一次字典序最小精确覆盖。
from __future__ import annotations

import os


def solve_board(num_cols: int, row_masks: list[int]) -> str:
    full_mask = (1 << num_cols) - 1

    # 相同列集合只保留最小原始行号
    mask_to_row: dict[int, int] = {}
    for r, m in enumerate(row_masks):
        if m not in mask_to_row:
            mask_to_row[m] = r

    # 按原始行号升序排列唯一行 u = 0..U-1
    unique_pairs = sorted((r, m) for m, r in mask_to_row.items())
    u_count = len(unique_pairs)

    union_all = 0
    orig_row: list[int] = []
    u_mask: list[int] = []
    for r, m in unique_pairs:
        union_all |= m
        orig_row.append(r)
        u_mask.append(m)

    if union_all != full_mask:
        return "-1"

    all_u_bits = (1 << u_count) - 1
    compat_rows = [0] * u_count
    for i in range(u_count):
        mi = u_mask[i]
        cm = 0
        for j in range(u_count):
            if (mi & u_mask[j]) == 0:
                cm |= 1 << j
        compat_rows[i] = cm

    col_row_bits = [0] * num_cols
    for i in range(u_count):
        mm = u_mask[i]
        ibit = 1 << i
        while mm:
            lb = mm & -mm
            col_row_bits[lb.bit_length() - 1] |= ibit
            mm ^= lb

    bit_to_u = {1 << i: i for i in range(u_count)}
    memo: dict[int, tuple[int, ...] | None] = {0: ()}

    def best_cover(rem: int, avail: int) -> tuple[int, ...] | None:
        if rem in memo:
            return memo[rem]

        best_cands = 0
        best_cnt = 999
        tmp = rem
        while tmp:
            lb = tmp & -tmp
            tmp ^= lb
            cb = avail & col_row_bits[lb.bit_length() - 1]
            if cb == 0:
                memo[rem] = None
                return None
            cnt = cb.bit_count()
            if cnt < best_cnt:
                best_cnt = cnt
                best_cands = cb
                if cnt == 1:
                    break

        best_ans: tuple[int, ...] | None = None
        cb = best_cands
        while cb:
            ub = cb & -cb
            cb ^= ub
            u = bit_to_u[ub]
            sub = best_cover(rem ^ u_mask[u], avail & compat_rows[u])
            if sub is not None:
                r = orig_row[u]
                # 有序元组单点插入，省去完整 timsort 开销
                pos = 0
                slen = len(sub)
                while pos < slen and sub[pos] < r:
                    pos += 1
                merged = sub[:pos] + (r,) + sub[pos:]
                if best_ans is None or merged < best_ans:
                    best_ans = merged

        memo[rem] = best_ans
        return best_ans

    res = best_cover(full_mask, all_u_bits)
    if res is None:
        return "-1"
    return " ".join(str(x) for x in res)


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_name = ""
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            in_name = f
            break

    with open(os.path.join(in_dir, in_name), "r", encoding="ascii") as fp:
        lines = fp.read().splitlines()

    idx = 0
    t = int(lines[idx])
    idx += 1
    out: list[str] = []
    for _ in range(t):
        r_str, c_str = lines[idx].split()
        idx += 1
        r_cnt = int(r_str)
        c_cnt = int(c_str)
        masks: list[int] = []
        for _ in range(r_cnt):
            m = 0
            for tok in lines[idx].split():
                m |= 1 << int(tok)
            masks.append(m)
            idx += 1
        out.append(solve_board(c_cnt, masks))

    with open(os.path.join(out_dir, in_name[:-3] + ".out"), "w", encoding="ascii") as fp:
        fp.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

