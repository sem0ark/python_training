def task(n):
    users = [{"id": index, "name": f"user-{index}"} for index in range(n)]
    orders = [{"user_id": (index * 7919) % n} for index in range(n)]
    return [users, orders]
