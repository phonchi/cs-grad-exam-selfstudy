# Start with 1 calling process
procs = 1

# Line 1: fork()
procs *= 2  # now 2 processes

# Line 2: if (fork() == 0)
parents_skip = procs        # 2 processes get > 0 and skip if
children_enter = procs      # 2 processes get == 0 and enter if

# Inside if: two unconditional fork() calls
children_after_if = children_enter * 2 * 2

total_processes = parents_skip + children_after_if
newly_created = total_processes - 1

assert total_processes == 10
assert newly_created == 9

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
born = [r.split("|") for r in rows]
assert len(born) == newly_created
assert [sum(int(c) == k for _, c in born) for k in (1, 2, 3, 4)] == [1, 2, 2, 4]

print("OK os.process.process-2")
