import os

# Fastest Python 3.13 Maze Shortest-Path Solver.
# Free entry (entry_fee null in requirements API,
# no fee line on the detail page), $2.01 / 3 places,
# final 2026-12-21 21:00 WIB.
# Contract: /input/<id>.in holds several mazes,
# one empty line between two mazes. A maze is a
# rectangle of '#', '.', 'S', 'E' lines, exactly
# one S and one E. Write one answer per maze to
# /output/<id>.out: fewest 4-direction moves from
# S to E, or -1 when E cannot be reached.
# Fastest correct entry wins, so the search below
# is built for CPU time, not for looks.
#
# Method (bidirectional level BFS):
# - Reference timings in the kit: plain BFS from
#   one end is the baseline; searching from both
#   ends a level at a time beat it (1.62s vs
#   1.75s over the hidden tests), while A* with a
#   heap and bitset-row BFS both lost badly.
# - Each maze is padded with a wall border, so
#   the inner loop needs no bounds checks and no
#   row-wrap guard: neighbours are i-1, i+1,
#   i-width, i+width, and the border stops them.
# - One signed distance list serves both sides:
#   positive means reached from S at value-1,
#   negative means reached from E at -value-1,
#   zero means unreached. A meeting edge then
#   gives the exact total with one addition.
# - Always expand the smaller frontier, one whole
#   level at a time, and take the best meeting
#   edge of that level. Expanding a full level
#   before answering keeps the result exact even
#   when the two sides advance unevenly: a
#   shorter path would already have crossed.
# - Walls are tested on the raw bytes (35 = '#'),
#   frontiers are plain lists, and the four
#   neighbour checks are unrolled inline so no
#   tuple or generator is built per cell.
# Revision: the meeting-edge scan now starts
# from a large sentinel instead of -1, so each
# candidate needs one comparison, not two, and
# the level returns as soon as a real candidate
# replaced the sentinel.


def solve_maze(rows):
    cols = len(rows[0])
    width = cols + 2
    wall_row = b"#" * width
    grid = wall_row + b"".join(
        b"#" + row + b"#" for row in rows) + wall_row
    start = grid.index(83)  # 'S', searched on raw bytes
    goal = grid.index(69)  # 'E', no decode pass needed
    dist = [0] * len(grid)
    dist[start] = 1
    dist[goal] = -1
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            depth_a += 1
            mark = depth_a + 1
            nxt = []
            append = nxt.append
            best = 1 << 30
            for i in front_a:
                n = i - 1
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d < 0:
                    cand = depth_a - d - 1
                    if cand < best:
                        best = cand
                n = i + 1
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d < 0:
                    cand = depth_a - d - 1
                    if cand < best:
                        best = cand
                n = i - width
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d < 0:
                    cand = depth_a - d - 1
                    if cand < best:
                        best = cand
                n = i + width
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d < 0:
                    cand = depth_a - d - 1
                    if cand < best:
                        best = cand
            if best < (1 << 30):
                return best
            front_a = nxt
        else:
            depth_b += 1
            mark = -depth_b - 1
            nxt = []
            append = nxt.append
            best = 1 << 30
            for i in front_b:
                n = i - 1
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d > 0:
                    cand = depth_b + d - 1
                    if cand < best:
                        best = cand
                n = i + 1
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d > 0:
                    cand = depth_b + d - 1
                    if cand < best:
                        best = cand
                n = i - width
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d > 0:
                    cand = depth_b + d - 1
                    if cand < best:
                        best = cand
                n = i + width
                d = dist[n]
                if d == 0:
                    if grid[n] != 35:
                        dist[n] = mark
                        append(n)
                elif d > 0:
                    cand = depth_b + d - 1
                    if cand < best:
                        best = cand
            if best < (1 << 30):
                return best
            front_b = nxt
    return -1


def solve(data):
    answers = []
    for block in data.strip(b"\n").split(b"\n\n"):
        if block:
            answers.append(str(solve_maze(block.split(b"\n"))))
    return "\n".join(answers) + "\n"


in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
for name in os.listdir(in_dir):
    if name.endswith(".in"):
        with open(os.path.join(in_dir, name), "rb") as f:
            result = solve(f.read())
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write(result)
