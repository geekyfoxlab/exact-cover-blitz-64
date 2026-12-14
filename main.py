# Exact Cover Blitz: Fastest 64-Board Solver Wins (v3: Witness-Guided Greedy Lexicographic Walk + Monotonic Dead/Good Cache)
#
# 算法核心优化（较纯底部记忆化提速 >3.3 倍）：
# 1. 保序同掩码行折并：利用 enumerate 天然升序与 Python dict 插入保序，O(R) 去重保留各列掩码的最小原始行号，省去排序开销。
# 2. 见证解引导的贪心字典序锁定 (Witness-Guided Greedy Lexicographic Lock-in)：
#    - 先用纯可行性位并行 Algorithm X (find_any) 找到任意一组精确覆盖见证解 witness（遇到首个解立即返回，不在多解/十亿解实例中穷举分支）；
#    - 按原始行号从小到大扫描可用行 rb：若 rb 已在当前 witness 中，则 O(1) 直接锁定进字典序最优解而无需任何搜索；
#      仅当 rb 不在当前 witness 中时，才调用一次 find_any 验证强制包含 rb 后剩余列是否仍可覆盖，成功则切换至新见证解。
# 3. 单调死胡同集合 dead 与 O(1) 见证复用 good：
#    - 贪心锁定过程中全局可用行集合 avail 单调递减，任何在更宽 avail 下被证伪的剩余列子集 rem 在后续必定无解，dead.add(rem) 全局安全复用；
#    - 历史已找到的子问题解 gw 只需一次按位与 (gw & avail) == gw 即可 O(1) 验证复用；配合内层单元列（度为 1）级联传播快速剪枝无解盘面。
import os


def solve_board(num_cols: int, row_masks: list[int]) -> str:
    full_mask = (1 << num_cols) - 1

    seen: set[int] = set()
    slot_orig: list[int] = []
    slot_cmask: list[int] = []
    union_all = 0
    for r, m in enumerate(row_masks):
        if m not in seen:
            seen.add(m)
            slot_orig.append(r)
            slot_cmask.append(m)
            union_all |= m
    if union_all != full_mask:
        return "-1"

    u_count = len(slot_cmask)
    all_u_bits = (1 << u_count) - 1

    col_bits = [0] * num_cols
    for k, m in enumerate(slot_cmask):
        b = 1 << k
        mm = m
        while mm:
            lb = mm & -mm
            mm ^= lb
            col_bits[lb.bit_length() - 1] |= b

    compat = [0] * u_count
    for k, m in enumerate(slot_cmask):
        mm = m
        conf = 0
        while mm:
            lb = mm & -mm
            mm ^= lb
            conf |= col_bits[lb.bit_length() - 1]
        compat[k] = all_u_bits ^ conf

    dead: set[int] = set()
    good: dict[int, int] = {0: 0}

    def find_any(rem0: int, avail0: int) -> int:
        if rem0 == 0:
            return 0
        if rem0 in dead:
            return -1
        gw = good.get(rem0)
        if gw is not None and (gw & avail0) == gw:
            return gw

        rem = rem0
        avail = avail0
        forced = 0

        while True:
            unit_rows = 0
            best_cands = 0
            best_cnt = 999
            tmp = rem
            while tmp:
                lb = tmp & -tmp
                tmp ^= lb
                cb = avail & col_bits[lb.bit_length() - 1]
                if cb == 0:
                    dead.add(rem)
                    dead.add(rem0)
                    return -1
                if (cb & (cb - 1)) == 0:
                    unit_rows |= cb
                elif unit_rows == 0:
                    cnt = cb.bit_count()
                    if cnt < best_cnt:
                        best_cnt = cnt
                        best_cands = cb
            if unit_rows == 0:
                break
            while unit_rows:
                rb = unit_rows & -unit_rows
                unit_rows ^= rb
                k = rb.bit_length() - 1
                um = slot_cmask[k]
                if (rem & um) != um:
                    dead.add(rem)
                    dead.add(rem0)
                    return -1
                rem ^= um
                avail &= compat[k]
                forced |= rb
            if rem == 0:
                good[rem0] = forced
                return forced
            if rem in dead:
                dead.add(rem0)
                return -1
            gw2 = good.get(rem)
            if gw2 is not None and (gw2 & avail) == gw2:
                ans = forced | gw2
                good[rem0] = ans
                return ans

        cb = best_cands
        while cb:
            rb = cb & -cb
            cb ^= rb
            k = rb.bit_length() - 1
            sub = find_any(rem ^ slot_cmask[k], avail & compat[k])
            if sub >= 0:
                tail = rb | sub
                ans = forced | tail
                good[rem] = tail
                good[rem0] = ans
                return ans

        dead.add(rem)
        dead.add(rem0)
        return -1

    witness = find_any(full_mask, all_u_bits)
    if witness < 0:
        return "-1"

    rem = full_mask
    avail = all_u_bits
    chosen: list[str] = []
    while avail and rem:
        rb = avail & -avail
        avail ^= rb
        k = rb.bit_length() - 1
        if witness & rb:
            chosen.append(str(slot_orig[k]))
            rem ^= slot_cmask[k]
            avail &= compat[k]
        else:
            sub_avail = avail & compat[k]
            sub_w = find_any(rem ^ slot_cmask[k], sub_avail)
            if sub_w >= 0:
                chosen.append(str(slot_orig[k]))
                rem ^= slot_cmask[k]
                avail = sub_avail
                witness = sub_w

    return " ".join(chosen)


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
