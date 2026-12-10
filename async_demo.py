import asyncio
import time


async def a():
    print("Task A started")
    await asyncio.sleep(1)
    print("Task A finished")


async def b():
    print("Task B started")
    await asyncio.sleep(1)
    print("Task B finished")


async def c():
    print("Task C started")
    await asyncio.sleep(1)
    print("Task C finished")


async def main():
    print("\n========== SEQUENTIAL ==========")

    start = time.perf_counter()

    await a()
    await b()
    await c()

    sequential_time = time.perf_counter() - start

    print(f"Sequential time: {sequential_time:.2f} seconds")

    print("\n========== CONCURRENT ==========")

    start = time.perf_counter()

    await asyncio.gather(a(), b(), c())

    concurrent_time = time.perf_counter() - start

    print(f"Concurrent time: {concurrent_time:.2f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
