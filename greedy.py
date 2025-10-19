import heapq
import time
import os
import tracemalloc
from copy import deepcopy


#UTILITAS DASAR
def flatten(state):
    return tuple(sum(state, []))

def find_blank_positions(state):
    return [(i, j) for i in range(len(state)) for j in range(len(state[0])) if state[i][j] == 0]

def manhattan_distance(state, goal):
    """Heuristik Manhattan distance"""
    distance = 0
    n = len(state)
    for i in range(n):
        for j in range(n):
            val = state[i][j]
            if val != 0:
                gi, gj = divmod(goal.index(val), n)
                distance += abs(gi - i) + abs(gj - j)
    return distance



# HANDLER UNTUK BARRIER (KHUSUS HARD)


# Dinding virtual antara (0,0) ↔ (0,1)
BARRIERS = {
    ((0,0), (0,1)),
    ((0,1), (0,0))
}

def get_neighbors_with_barrier(state):
    n = len(state)
    blanks = find_blank_positions(state)
    moves = []
    directions = [(0,1),(0,-1),(1,0),(-1,0)]
    
    for bi, bj in blanks:
        for di, dj in directions:
            ni, nj = bi + di, bj + dj
            if 0 <= ni < n and 0 <= nj < n:
                if ((bi, bj), (ni, nj)) in BARRIERS:
                    continue
                new_state = deepcopy(state)
                new_state[bi][bj], new_state[ni][nj] = new_state[ni][nj], new_state[bi][bj]
                moves.append(new_state)
    return moves

def get_neighbors(state):
    """Tanpa barrier (untuk Easy & Normal)"""
    n = len(state)
    blanks = find_blank_positions(state)
    moves = []
    directions = [(0,1),(0,-1),(1,0),(-1,0)]
    
    for bi, bj in blanks:
        for di, dj in directions:
            ni, nj = bi + di, bj + dj
            if 0 <= ni < n and 0 <= nj < n:
                new_state = deepcopy(state)
                new_state[bi][bj], new_state[ni][nj] = new_state[ni][nj], new_state[bi][bj]
                moves.append(new_state)
    return moves



# GREEDY BEST-FIRST SEARCH


def greedy_bfs(start, goal, with_barrier=False):
    tracemalloc.start()
    start_time = time.time()
    goal_flat = flatten(goal)
    
    frontier = []
    heapq.heappush(frontier, (manhattan_distance(start, goal_flat), start))
    
    explored = set()
    came_from = {}
    iterations = 0

    while frontier:
        _, current = heapq.heappop(frontier)
        iterations += 1
        
        current_flat = flatten(current)
        if current_flat == goal_flat:
            elapsed = time.time() - start_time
            current_mem, peak_mem = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return reconstruct_path(came_from, current), iterations, elapsed, peak_mem / 1024  # → dalam KB
        
        explored.add(current_flat)
        
        next_states = get_neighbors_with_barrier(current) if with_barrier else get_neighbors(current)
        for neighbor in next_states:
            neighbor_flat = flatten(neighbor)
            if neighbor_flat not in explored:
                h = manhattan_distance(neighbor, goal_flat)
                heapq.heappush(frontier, (h, neighbor))
                came_from[neighbor_flat] = current

    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return None, iterations, time.time() - start_time, peak_mem / 1024

def reconstruct_path(came_from, current):
    path = [current]
    while flatten(current) in came_from:
        current = came_from[flatten(current)]
        path.append(current)
    path.reverse()
    return path


# VISUALISASI (PAKAI CLS)

def print_grid(grid):
    for row in grid:
        print(" ".join(f"{x:2}" if x != 0 else " ▢" for x in row))
    print("-" * (len(grid)*3))

def animate_solution(path, level_name):
    for step, grid in enumerate(path):
        os.system('cls')
        print(f"Level: {level_name}")
        print(f"Langkah: {step}/{len(path)-1}\n")
        print_grid(grid)
        time.sleep(0.2)
    print("✅ Puzzle selesai!\n")
    time.sleep(0.8)

# LEVEL PUZZLE

easy_start = [
    [8, 0, 6],
    [5, 4, 7],
    [2, 3, 1]
]
easy_goal = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8]
]

normal_start = [
    [12, 6, 2, 7],
    [5, 0, 3, 4],
    [9, 10, 11, 15],
    [1, 13, 14, 8]
]
normal_goal = [
    [1, 2, 3, 4],
    [5, 6, 7, 8],
    [9, 10, 11, 12],
    [13, 14, 15, 0]
]

hard_start = [
    [1,  11,  8,  4],
    [0,  6,  5,  9],
    [3, 14, 0, 10],
    [12, 2,  13,  7]
]
hard_goal = [
    [1,  2,  3,  4],
    [5,  6,  7,  8],
    [9,  0,  0, 10],
    [11, 12, 13, 14]
]

#  EKSEKUSI + REKAP HASIL

levels = {
    "Easy (3x3)": (easy_start, easy_goal, False),
    "Normal (4x4)": (normal_start, normal_goal, False),
    "Hard (4x4, Barrier)": (hard_start, hard_goal, True)
}

results = []  # simpan hasil akhir untuk rekap

for name, (start, goal, barrier) in levels.items():
    print(f"▶ Menjalankan {name} ...")
    path, nodes, elapsed, mem_used = greedy_bfs(start, goal, with_barrier=barrier)
    if path:
        results.append((name, len(path)-1 if path else None, nodes, elapsed, mem_used))
        animate_solution(path, name)
    else:
        results.append((name, None, nodes, elapsed))
        print(f"❌ Solusi tidak ditemukan ({nodes} node, {elapsed:.4f} detik)")
        time.sleep(1)

# REKAP AKHIR

os.system('cls')
print("===== REKAP HASIL SOLVING GREEDY BEST-FIRST SEARCH =====\n")
print(f"{'Level':30} | {'Langkah':8} | {'Node':10} | {'Waktu (detik)':>15} | {'Memory (KB)':>12}")
print("-"*85)
for name, steps, nodes, elapsed, mem_used in results:
    langkah = str(steps) if steps is not None else "-"
    print(f"{name:30} | {langkah:8} | {nodes:10} | {elapsed:15.4f} | {mem_used:12.2f}")
print("\n✅ Semua level telah selesai.")
