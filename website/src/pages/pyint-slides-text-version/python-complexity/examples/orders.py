def task_scan_per_order(users, orders):
    names = []
    for order in orders:
        owner = next(user for user in users if user["id"] == order["user_id"])
        names.append(owner["name"])
    return names


def task_index_once(users, orders):
    by_id = {user["id"]: user for user in users}
    return [by_id[order["user_id"]]["name"] for order in orders]
