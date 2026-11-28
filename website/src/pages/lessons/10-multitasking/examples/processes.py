from multiprocessing import Process, Queue


def worker(queue):
    queue.put(42)


if __name__ == "__main__":
    results = Queue()
    process = Process(target=worker, args=(results,))
    process.start()
    print(results.get())
    process.join()
