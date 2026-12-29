# Simulate processes as list of dicts: {'pid_var': int, 'extra_threads': int}
procs = [{'pid_var': None, 'extra_threads': 0}]

# 1st: pid = fork()
new_procs = []
for p in procs:
    p['pid_var'] = 1  # parent gets child pid > 0
    new_procs.append({'pid_var': 0, 'extra_threads': 0})  # child gets 0
procs.extend(new_procs)

# if (pid == 0) { fork(); thread_create(); }
in_if = [p for p in procs if p['pid_var'] == 0]
not_in_if = [p for p in procs if p['pid_var'] != 0]

# fork() inside if
forked_in_if = []
for p in in_if:
    forked_in_if.append({'pid_var': 0, 'extra_threads': 0})
in_if.extend(forked_in_if)

# thread_create() inside if
created_threads = 0
for p in in_if:
    p['extra_threads'] += 1
    created_threads += 1

procs = not_in_if + in_if

# Final fork(): POSIX duplicates only calling thread (extra_threads = 0 in child)
final_children = []
for p in procs:
    final_children.append({'pid_var': p['pid_var'], 'extra_threads': 0})
procs.extend(final_children)

total_processes = len(procs)
newly_created_processes = total_processes - 1
total_threads = sum(1 + p['extra_threads'] for p in procs)

assert total_processes == 6
assert newly_created_processes == 5
assert created_threads == 2
assert total_threads == 8

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
born = [r for r in rows if ">" in r]
notes = [r for r in rows if "=" in r]
assert len(born) == newly_created_processes and len(notes) == total_processes
assert sum("＋T" in r for r in notes) == created_threads

print("OK os.process.process-1")
