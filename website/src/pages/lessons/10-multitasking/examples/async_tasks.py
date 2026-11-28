import asyncio


async def fetch(name, delay):
    await asyncio.sleep(delay)
    return name


async def main():
    results = await asyncio.gather(fetch("A", 0), fetch("B", 0))
    print("\n".join(results))


asyncio.run(main())
