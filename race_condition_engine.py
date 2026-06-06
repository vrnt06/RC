# race_condition_engine.py

def simulate_race_condition(initial_value, increments_t1, increments_t2, use_lock=False):
    """
    Simulates step-by-step thread interleaving to showcase race conditions.
    Each increment consists of a Read, Modify, and Write cycle.
    """
    shared_value = initial_value
    execution_log = []
    
    # Define step actions for Thread 1
    t1_steps = []
    for i in range(increments_t1):
        t1_steps.extend([
            {"thread": "Thread A (UI Component)", "action": "READ", "amount": 1},
            {"thread": "Thread A (UI Component)", "action": "MODIFY", "amount": 1},
            {"thread": "Thread A (UI Component)", "action": "WRITE", "amount": 1}
        ])
        
    # Define step actions for Thread 2
    t2_steps = []
    for i in range(increments_t2):
        t2_steps.extend([
            {"thread": "Thread B (Network Sync)", "action": "READ", "amount": 1},
            {"thread": "Thread B (Network Sync)", "action": "MODIFY", "amount": 1},
            {"thread": "Thread B (Network Sync)", "action": "WRITE", "amount": 1}
        ])
        
    # Interleave the steps to simulate multi-threaded scheduling execution
    # If a lock is used, one thread must fully finish its critical section before the other starts
    interleaved_steps = []
    if use_lock:
        interleaved_steps = t1_steps + t2_steps
    else:
        # Unsafe interleaving simulation matrix pattern (Read-Read-Write-Write anomaly)
        max_len = max(len(t1_steps), len(t2_steps))
        for idx in range(0, max_len, 3):
            if idx < len(t1_steps):
                interleaved_steps.extend(t1_steps[idx:idx+2]) # T1 Reads & Modifies
            if idx < len(t2_steps):
                interleaved_steps.extend(t2_steps[idx:idx+3]) # T2 Reads, Modifies & Writes (Preempts T1)
            if idx < len(t1_steps):
                interleaved_steps.extend(t1_steps[idx+2:idx+3]) # T1 overwrites stale data back

    # Execute step simulation logs tracking variable value mutations
    local_buffer = {"Thread A (UI Component)": 0, "Thread B (Network Sync)": 0}
    
    for step in interleaved_steps:
        thread = step["thread"]
        action = step["action"]
        
        if action == "READ":
            local_buffer[thread] = shared_value
            desc = f"{thread} read shared state variable value as: **{shared_value}**"
        elif action == "MODIFY":
            local_buffer[thread] += step["amount"]
            desc = f"{thread} modified its local memory buffer copy to: **{local_buffer[thread]}**"
        elif action == "WRITE":
            shared_value = local_buffer[thread]
            desc = f"⚠️ {thread} wrote back to shared memory state! Global value is now: **{shared_value}**"
            
        execution_log.append({
            "Active Thread": thread,
            "Operation": action,
            "Step Description": desc,
            "Global Variable State": shared_value
        })
        
    expected_value = initial_value + increments_t1 + increments_t2
    is_corrupted = shared_value != expected_value
    
    return execution_log, shared_value, expected_value, is_corrupted
