def task(n):
    # Many repeats so tiny inputs take measurable time.
    return [[(index * 7919) % 1009 for index in range(n)], 200]
