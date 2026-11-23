"""Independent checks of TV3 task ownership, event positions and lifelong metrics."""
import math


def validate_task_log(out, trajectory, num_agents, horizon, task_num, frequency, pickups):
    if len(trajectory) != horizon + 1 or any(len(cfg) != num_agents for cfg in trajectory):
        raise ValueError("incomplete horizon or wrong agent count")
    tasks = out["tasks"]
    expected = min(task_num, int(math.floor(horizon * frequency + 1e-9)))
    if len(tasks) != expected:
        raise ValueError("wrong number of released tasks")
    endpoints = set(map(tuple, pickups))
    intervals = [[] for _ in range(num_agents)]
    completed = []
    for index, task in enumerate(tasks):
        release, assigned, finished, agent = (task[k] for k in ("release", "assigned", "finished", "agent"))
        pickup, delivery = tuple(task["pickup"]), tuple(task["delivery"])
        if task["id"] != index or pickup == delivery or pickup not in endpoints or delivery not in endpoints:
            raise ValueError("invalid task ID or endpoint")
        expected_release = max(0, math.ceil((index + 1) / frequency - 1e-9) - 1) if frequency else -1
        if release != expected_release or not 0 <= release < horizon:
            raise ValueError("invalid release time")
        if agent == -1:
            if assigned != -1 or finished != -1:
                raise ValueError("unowned task has events")
            continue
        if not 0 <= agent < num_agents or not release <= assigned < horizon:
            raise ValueError("invalid assignment")
        if trajectory[assigned][agent] != pickup:
            raise ValueError("assignment away from pickup")
        if finished != -1:
            if not assigned < finished <= horizon or trajectory[finished][agent] != delivery:
                raise ValueError("invalid delivery")
            if any(trajectory[t][agent] == delivery for t in range(assigned + 1, finished)):
                raise ValueError("completion logged after first delivery visit")
            completed.append(finished - release)
        elif any(trajectory[t][agent] == delivery for t in range(assigned + 1, horizon + 1)):
            raise ValueError("unlogged delivery")
        intervals[agent].append((assigned, finished if finished >= 0 else horizon + 1))
    for events in intervals:
        events.sort()
        if any(a[1] > b[0] for a, b in zip(events, events[1:])):
            raise ValueError("overlapping ownership")
    count = len(completed)
    throughput = count / horizon
    service = sum(completed) / count if count else None
    if out.get("tasks_finished") != count or not math.isclose(float(out["throughput"]), throughput):
        raise ValueError("declared throughput or completion count mismatch")
    if service is None:
        if out.get("service_time") is not None:
            raise ValueError("service time must be null without completed tasks")
    elif not math.isclose(float(out["service_time"]), service):
        raise ValueError("declared service time mismatch")
    return count, throughput, service
