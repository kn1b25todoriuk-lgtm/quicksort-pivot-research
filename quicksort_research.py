"""Дослідження впливу стратегії вибору опорного елемента на ефективність QuickSort.

Запуск:   python quicksort_research.py            (повний експеримент, пише results.json)
          python quicksort_research.py --quick    (скорочений запуск для перевірки)
"""
import json
import math
import random
import statistics
import sys
import time


class Stats:
    """Лічильники метрик одного запуску сортування."""
    def __init__(self):
        self.comparisons = 0
        self.swaps = 0
        self.max_depth = 0
        self.part_sizes = None      # (за потреби) розміри частин після кожного розбиття


# ---------- Стратегії вибору pivot (повертають ІНДЕКС) ----------
def pivot_first(a, lo, hi, st):
    return lo

def pivot_last(a, lo, hi, st):
    return hi

def pivot_middle(a, lo, hi, st):
    return (lo + hi) // 2

def pivot_random(a, lo, hi, st):
    return random.randint(lo, hi)

def pivot_median3(a, lo, hi, st):
    mid = (lo + hi) // 2
    x, y, z = a[lo], a[mid], a[hi]
    st.comparisons += 3
    if (x <= y <= z) or (z <= y <= x):
        return mid
    if (y <= x <= z) or (z <= x <= y):
        return lo
    return hi

STRATEGIES = {
    "First": pivot_first,
    "Last": pivot_last,
    "Middle": pivot_middle,
    "Random": pivot_random,
    "Median-of-3": pivot_median3,
}


# ---------- Схеми розбиття ----------
# Кожна схема повертає (l_end, r_start): далі сортуються [lo, l_end] та [r_start, hi].
def partition_lomuto(a, lo, hi, choose, st):
    p = choose(a, lo, hi, st)
    if p != hi:
        a[p], a[hi] = a[hi], a[p]
        st.swaps += 1
    pivot = a[hi]
    i = lo - 1
    for j in range(lo, hi):
        st.comparisons += 1
        if a[j] <= pivot:
            i += 1
            if i != j:
                a[i], a[j] = a[j], a[i]
                st.swaps += 1
    if i + 1 != hi:
        a[i + 1], a[hi] = a[hi], a[i + 1]
        st.swaps += 1
    return i, i + 2


def partition_hoare(a, lo, hi, choose, st):
    p = choose(a, lo, hi, st)
    if p != lo:
        a[p], a[lo] = a[lo], a[p]
        st.swaps += 1
    pivot = a[lo]
    i, j = lo - 1, hi + 1
    while True:
        i += 1
        st.comparisons += 1
        while a[i] < pivot:
            i += 1
            st.comparisons += 1
        j -= 1
        st.comparisons += 1
        while a[j] > pivot:
            j -= 1
            st.comparisons += 1
        if i >= j:
            return j, j + 1
        a[i], a[j] = a[j], a[i]
        st.swaps += 1


def partition_three_way(a, lo, hi, choose, st):
    p = choose(a, lo, hi, st)
    if p != lo:
        a[p], a[lo] = a[lo], a[p]
        st.swaps += 1
    pivot = a[lo]
    lt, i, gt = lo, lo + 1, hi
    while i <= gt:
        st.comparisons += 1
        if a[i] < pivot:
            a[lt], a[i] = a[i], a[lt]
            st.swaps += 1
            lt += 1
            i += 1
        else:
            st.comparisons += 1
            if a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                st.swaps += 1
                gt -= 1
            else:
                i += 1
    return lt - 1, gt + 1


SCHEMES = {"lomuto": partition_lomuto, "hoare": partition_hoare, "three-way": partition_three_way}


def quicksort(arr, strategy, scheme="lomuto", optimized=False, log_parts=False):
    """Сортує копію масиву. Рекурсію змодельовано явним стеком (щоб не отримати
    RecursionError і виміряти глибину). optimized=True: меншу частину обробляємо
    «рекурсивно» (глибина росте), більшу - циклом (глибина та сама)."""
    a = list(arr)
    st = Stats()
    if log_parts:
        st.part_sizes = []
    choose = STRATEGIES[strategy]
    partition = SCHEMES[scheme]
    stack = [(0, len(a) - 1, 1)]
    while stack:
        lo, hi, d = stack.pop()
        if lo >= hi:
            continue
        if d > st.max_depth:
            st.max_depth = d
        l_end, r_start = partition(a, lo, hi, choose, st)
        left = (lo, l_end)
        right = (r_start, hi)
        if log_parts:
            st.part_sizes.append((hi - lo + 1, l_end - lo + 1, hi - r_start + 1))
        if optimized:
            small, big = (left, right) if (left[1] - left[0]) <= (right[1] - right[0]) else (right, left)
            stack.append((big[0], big[1], d))        # та сама «рамка»
            stack.append((small[0], small[1], d + 1))
        else:
            stack.append((right[0], right[1], d + 1))
            stack.append((left[0], left[1], d + 1))
    return a, st


# ---------- Генератори тестових даних ----------
def gen_random(n, rng):
    return [rng.randint(0, 10 * n) for _ in range(n)]

def gen_sorted(n, rng):
    return list(range(n))

def gen_reversed(n, rng):
    return list(range(n, 0, -1))

def gen_equal(n, rng):
    return [7] * n

def gen_nearly_sorted(n, rng):
    a = list(range(n))
    for _ in range(max(1, n // 20)):
        i, j = rng.randrange(n), rng.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a

DATASETS = {
    "Random": gen_random,
    "Sorted": gen_sorted,
    "Reversed": gen_reversed,
    "Equal": gen_equal,
    "NearlySorted": gen_nearly_sorted,
}
RANDOMISED = ("Random", "NearlySorted")      # для цих наборів генеруємо багато різних масивів

SIZES = [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]
N_ARRAYS = 20            # кількість різних масивів для кожного n (Random, NearlySorted)
DEGENERATE_MAX_N = 8000  # для вироджених комбінацій (квадратичний час) обмежуємо n


def max_n(data, strategy, scheme):
    """Верхня межа n: вироджені випадки мають час Theta(n^2), тому їх не масштабуємо."""
    if scheme == "lomuto":
        if data == "Equal":
            return DEGENERATE_MAX_N
        if data in ("Sorted", "Reversed") and strategy in ("First", "Last"):
            return DEGENERATE_MAX_N
        if data == "NearlySorted" and strategy in ("First", "Last"):
            return 32000
    return SIZES[-1]


def time_run(data_arr, strategy, scheme, reps, seed):
    """Час (мс): мінімум із reps запусків (мінімум найменше залежить від фонового навантаження)."""
    best = float("inf")
    for _ in range(reps):
        random.seed(seed)
        t0 = time.perf_counter()
        quicksort(data_arr, strategy, scheme)
        best = min(best, time.perf_counter() - t0)
    return best * 1000.0


def mean_std(xs):
    return statistics.mean(xs), (statistics.stdev(xs) if len(xs) > 1 else 0.0)


def run_case(data, strategy, scheme, n, n_arrays, reps):
    gen = DATASETS[data]
    k_arrays = n_arrays if data in RANDOMISED else 1
    comps, swaps, depths, times = [], [], [], []
    for k in range(k_arrays):
        rng = random.Random("%s-%d-%d" % (data, n, k))     # відтворювані, але різні масиви
        arr = gen(n, rng)
        random.seed(1000 + k)
        res, st = quicksort(arr, strategy, scheme)
        assert res == sorted(arr), (data, strategy, scheme, n)
        comps.append(st.comparisons)
        swaps.append(st.swaps)
        depths.append(st.max_depth)
        times.append(time_run(arr, strategy, scheme, reps, 1000 + k))
    cm, cs = mean_std(comps)
    sm, ss = mean_std(swaps)
    dm, ds = mean_std(depths)
    tm, ts = mean_std(times)
    return {"data": data, "strategy": strategy, "scheme": scheme, "n": n, "arrays": k_arrays,
            "comparisons_mean": cm, "comparisons_std": cs, "swaps_mean": sm, "swaps_std": ss,
            "depth_mean": dm, "depth_std": ds, "depth_max": max(depths),
            "time_ms_mean": tm, "time_ms_std": ts, "time_ms_median": statistics.median(times)}


def reps_for(n):
    return 3 if n <= 16000 else 2


def run_optimized_depth(n=8000, n_arrays=N_ARRAYS):
    """Табл. 3.7: глибина без оптимізації та з optimized=True на ТИХ САМИХ масивах."""
    rows = []
    for data, strategy in (("Sorted", "First"), ("Equal", "First"), ("Equal", "Median-of-3"),
                           ("Random", "First"), ("Random", "Median-of-3")):
        k_arrays = n_arrays if data in RANDOMISED else 1
        plain, opt = [], []
        for k in range(k_arrays):
            rng = random.Random("%s-%d-%d" % (data, n, k))
            arr = DATASETS[data](n, rng)
            random.seed(1000 + k)
            _, s1 = quicksort(arr, strategy)
            random.seed(1000 + k)
            _, s2 = quicksort(arr, strategy, optimized=True)
            plain.append(s1.max_depth)
            opt.append(s2.max_depth)
            assert s1.comparisons == s2.comparisons
        rows.append({"data": data, "strategy": strategy, "n": n, "arrays": k_arrays,
                     "depth_plain_mean": statistics.mean(plain), "depth_opt_mean": statistics.mean(opt),
                     "depth_opt_max": max(opt)})
    return rows


def run_median3_reversed(n=8000):
    """Розміри частин після кожного розбиття для Median-of-3 на зворотних даних (схема Ломуто)."""
    arr = gen_reversed(n, None)
    out = {}
    for strategy in ("Middle", "Median-of-3"):
        random.seed(1000)
        _, st = quicksort(arr, strategy, log_parts=True)
        sizes = st.part_sizes                      # (розмір підмасиву, ліва частина, права частина)
        ratios = [min(l, r) / (m - 1) for m, l, r in sizes if m > 40]   # частка меншої частини
        first = [(m, l, r) for m, l, r in sizes[:8]]
        out[strategy] = {
            "comparisons": st.comparisons, "partitions": len(sizes), "max_depth": st.max_depth,
            "first_partitions": first,
            "ratio_min_part_mean": statistics.mean(ratios),
            "ratio_min_part_median": statistics.median(ratios),
            "share_unbalanced_lt10": sum(1 for x in ratios if x < 0.10) / len(ratios),
            "ratio_hist": [sum(1 for x in ratios if lo <= x < lo + 0.1 + (1e-9 if lo > 0.85 else 0)) for lo in
                           [i / 10 for i in range(10)]],
        }
    return out


def median3_first_partition_ranks(n=8000):
    """Відносні ранги елементів a[lo], a[mid], a[hi] у лівій частині після першого розбиття
    зворотного масиву стратегією Median-of-3 (0 - мінімум підмасиву, 1 - максимум)."""
    a = gen_reversed(n, None)
    st = Stats()
    l_end, r_start = partition_lomuto(a, 0, n - 1, pivot_median3, st)

    def rel_ranks(lo, hi):
        sub = sorted(a[lo:hi + 1])
        mid = (lo + hi) // 2
        return [round(sub.index(a[i]) / (len(sub) - 1), 3) for i in (lo, mid, hi)]
    return {"left_size": l_end + 1, "right_size": n - r_start,
            "left_ranks": rel_ranks(0, l_end), "right_ranks": rel_ranks(r_start, n - 1)}


def main():
    quick = "--quick" in sys.argv
    sizes = SIZES[:3] if quick else SIZES
    n_arrays = 3 if quick else N_ARRAYS
    results = []
    t_start = time.time()
    for scheme in ("lomuto",):
        for data in DATASETS:
            for strategy in STRATEGIES:
                for n in sizes:
                    if n > max_n(data, strategy, scheme):
                        continue
                    results.append(run_case(data, strategy, scheme, n, n_arrays, reps_for(n)))
                print("done", data, strategy, "%.0f s" % (time.time() - t_start), flush=True)
    # Дослідження проблеми однакових елементів: схеми розбиття Хоара та тристороння
    for scheme in ("hoare", "three-way"):
        for strategy in STRATEGIES:
            for n in sizes:
                results.append(run_case("Equal", strategy, scheme, n, 1, reps_for(n)))
        print("done Equal", scheme, "%.0f s" % (time.time() - t_start), flush=True)
    out = {
        "settings": {"sizes": sizes, "arrays_per_n": n_arrays, "degenerate_max_n": DEGENERATE_MAX_N,
                     "python": sys.version.split()[0]},
        "results": results,
        "optimized_depth": run_optimized_depth(sizes[-1] if quick else 8000, n_arrays),
        "median3_reversed": run_median3_reversed(sizes[-1] if quick else 8000),
        "median3_first_partition": median3_first_partition_ranks(sizes[-1] if quick else 8000),
    }
    with open("results_quick.json" if quick else "results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("finished, records:", len(results), "%.0f s" % (time.time() - t_start))


if __name__ == "__main__":
    main()
