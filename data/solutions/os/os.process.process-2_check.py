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
print("OK os.process.process-2")
