import random
import time
from dataclasses import dataclass
from math import log2
from typing import Callable, List, Tuple, Dict, Any


# =========================================================
# 1) ALGORITHMES DE RECHERCHE
# =========================================================

def Recherche_Lineaire(a: List[int], x: int) -> int:
    """Retourne l'indice de x si trouvé, sinon -1. O(n)."""
    for i, v in enumerate(a):
        if v == x:
            return i
    return -1

def Recherche_Binaire(sorted_a: List[int], x: int) -> int:
    """Recherche binaire sur liste triée. O(log n)."""
    lo, hi = 0, len(sorted_a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_a[mid] == x:
            return mid
        if sorted_a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


# =========================================================
# 2) ALGORITHMES DE TRI
# =========================================================

def insertion_sort(a: List[int]) -> List[int]:
    """Tri par insertion. O(n^2) pire/cas moyen."""
    b = a[:]  # ne pas modifier l'entrée
    for i in range(1, len(b)):
        key = b[i]
        j = i - 1
        while j >= 0 and b[j] > key:
            b[j + 1] = b[j]
            j -= 1
        b[j + 1] = key
    return b

def merge_sort(a: List[int]) -> List[int]:
    """Tri fusion. O(n log n)."""
    if len(a) <= 1:
        return a[:]
    mid = len(a) // 2
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return _merge(left, right)

def _merge(left: List[int], right: List[int]) -> List[int]:
    i = j = 0
    out: List[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out

def quick_sort(a: List[int]) -> List[int]:
    """Quick sort (pédagogique, récursif). Moyenne O(n log n), pire O(n^2)."""
    b = a[:]
    _quick_sort_inplace(b, 0, len(b) - 1)
    return b

def _quick_sort_inplace(b: List[int], lo: int, hi: int) -> None:
    if lo >= hi:
        return
    p = _partition(b, lo, hi)
    _quick_sort_inplace(b, lo, p - 1)
    _quick_sort_inplace(b, p + 1, hi)

def _partition(b: List[int], lo: int, hi: int) -> int:
    # pivot "median-of-three" (réduit le pire cas sur listes déjà triées)
    mid = (lo + hi) // 2
    pivot_candidates = [(b[lo], lo), (b[mid], mid), (b[hi], hi)]
    pivot_candidates.sort(key=lambda t: t[0])
    pivot_value, pivot_index = pivot_candidates[1]
    b[pivot_index], b[hi] = b[hi], b[pivot_index]  # pivot à la fin

    pivot = b[hi]
    i = lo
    for j in range(lo, hi):
        if b[j] <= pivot:
            b[i], b[j] = b[j], b[i]
            i += 1
    b[i], b[hi] = b[hi], b[i]
    return i


# =========================================================
# 3) OUTILS D'EVALUATION
# =========================================================

def is_sorted(a: List[int]) -> bool:
    return all(a[i] <= a[i+1] for i in range(len(a) - 1))

def timed_run(fn: Callable[..., Any], *args, repeat: int = 3) -> float:
    """Retourne le temps médian sur 'repeat' exécutions."""
    times: List[float] = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn(*args)
        t1 = time.perf_counter()
        times.append(t1 - t0)
    times.sort()
    return times[len(times)//2]

def make_data(n: int, kind: str) -> List[int]:
    """kind: random / sorted / reversed / nearly_sorted."""
    if kind == "random":
        return [random.randint(0, 10*n) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "reversed":
        return list(range(n, 0, -1))
    if kind == "nearly_sorted":
        a = list(range(n))
        # quelques permutations locales
        swaps = max(1, n // 100)
        for _ in range(swaps):
            i = random.randrange(n)
            j = min(n - 1, i + random.randrange(1, 5))
            a[i], a[j] = a[j], a[i]
        return a
    raise ValueError("kind invalide")

@dataclass
class Result:
    n: int
    dataset: str
    algo: str
    seconds: float


def benchmark_sorts(sizes: List[int], datasets: List[str], repeat: int = 3) -> List[Result]:
    sort_algos: Dict[str, Callable[[List[int]], List[int]]] = {
        "insertion_sort": insertion_sort,
        "merge_sort": merge_sort,
        "quick_sort": quick_sort,
        "python_sorted": sorted,  # baseline (Timsort)
    }

    results: List[Result] = []
    for dataset in datasets:
        for n in sizes:
            data = make_data(n, dataset)
            for name, algo in sort_algos.items():
                # Insertion sort devient très lent quand n est grand : on limite pour éviter de bloquer.
                if name == "insertion_sort" and n > 20000:
                    continue
                t = timed_run(algo, data, repeat=repeat)
                out = algo(data)
                if not is_sorted(out):
                    raise RuntimeError(f"{name} a échoué (liste non triée) !")
                results.append(Result(n=n, dataset=dataset, algo=name, seconds=t))
    return results


def demo_search() -> None:
    print("\n=== Démo recherche ===")
    a = sorted([random.randint(0, 200) for _ in range(50)])
    x = a[random.randrange(len(a))]
    print("Liste (triée):", a)
    print("Cherché:", x)
    i1 = Recherche_Lineaire(a, x)
    i2 = Recherche_Binaire(a, x)
    print("Recherche_Lineaire index:", i1)
    print("Recherche_Binaire  index:", i2)


def print_results_table(results: List[Result]) -> None:
    print("\n=== Résultats (temps en secondes) ===")
    # tri lisible
    results = sorted(results, key=lambda r: (r.dataset, r.n, r.algo))
    current = None
    for r in results:
        if current != (r.dataset, r.n):
            current = (r.dataset, r.n)
            print(f"\nDataset={r.dataset} | n={r.n}")
        print(f"  {r.algo:14s}  {r.seconds:.6f}")


def main() -> None:
    random.seed(42)

    # tailles: ajustables selon la machine
    sizes = [1_000, 2_000, 5_000, 10_000, 20_000]
    datasets = ["random", "sorted", "reversed", "nearly_sorted"]

    demo_search()

    print("\n=== Bench tri ===")
    results = benchmark_sorts(sizes=sizes, datasets=datasets, repeat=3)
    print_results_table(results)

    print("\nNote: insertion_sort est O(n^2) -> très lent quand n augmente, c'est normal.")
    print("python_sorted correspond à Timsort (très performant sur données partiellement triées).")

if __name__ == "__main__":
    main()

    #CODE DE DINGAMRABE ARISTIDE