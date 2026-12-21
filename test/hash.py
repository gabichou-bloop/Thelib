from thelib.hasher import Hashs
from time import perf_counter
from random import randbytes

ITERATIONS = 1_000_000
UPDATE_INTERVAL = 5_000


def collision_test(name, generator, iterations):
    seen = {}

    collisions = 0
    duplicates = 0

    print(f"\n{'=' * 70}")
    print(f"COLLISION TEST - {name}")
    print(f"{'=' * 70}")

    start = perf_counter()

    for i in range(iterations):
        data = generator(i)
        digest = Hashs.b256(data)

        if digest in seen:
            previous = seen[digest]

            if previous != data:
                collisions += 1

                print("\n\nCOLLISION DETECTED!")
                print(f"Input A: {previous.hex()}")
                print(f"Input B: {data.hex()}")
                print(f"Digest:  {digest.hex()}")
                print()

            else:
                duplicates += 1

        else:
            seen[digest] = data

        if (i + 1) % UPDATE_INTERVAL == 0 or i + 1 == iterations:
            elapsed = perf_counter() - start
            speed = (i + 1) / max(elapsed, 1e-9)

            print(
                f"\rProgress: {(i + 1) / iterations:7.2%}"
                f" | Tests: {i + 1:,}/{iterations:,}"
                f" | Collisions: {collisions:,}"
                f" | Speed: {speed:,.0f} H/s",
                end="",
                flush=True
            )

    elapsed = perf_counter() - start

    print(f"\n{'-' * 70}")
    print(f"Iterations:       {iterations:,}")
    print(f"Unique digests:   {len(seen):,}")
    print(f"Collisions:       {collisions:,}")
    print(f"Duplicate inputs: {duplicates:,}")
    print(f"Collision rate:   {collisions / iterations:.10%}")
    print(f"Total time:       {elapsed:.6f}s")
    print(f"Average:          {elapsed / iterations * 1e6:.3f} µs")
    print(f"Hashes/s:         {iterations / elapsed:,.2f}")
    print(f"Result:           {'FAILED' if collisions else 'PASSED'}")

    return collisions


if __name__ == "__main__":

    total = 0

    total += collision_test(
        "Random 256-bit inputs",
        lambda i: randbytes(32),
        ITERATIONS
    )

    total += collision_test(
        "Sequential 256-bit integers",
        lambda i: i.to_bytes(32, "big"),
        ITERATIONS
    )

    total += collision_test(
        "Random 512-bit inputs",
        lambda i: randbytes(64),
        ITERATIONS
    )

    total += collision_test(
        "Random 1024-bit inputs",
        lambda i: randbytes(128),
        ITERATIONS
    )

    total += collision_test(
        "Variable input lengths",
        lambda i: i.to_bytes(8, "big") + randbytes(i % 256),
        ITERATIONS
    )

    total += collision_test(
        "Identical suffix",
        lambda i: i.to_bytes(8, "big") + b"X" * 64,
        ITERATIONS
    )

    total += collision_test(
        "Identical prefix",
        lambda i: b"X" * 64 + i.to_bytes(8, "big"),
        ITERATIONS
    )

    print(f"\n{'=' * 70}")
    print("THEHASHER - FINAL COLLISION REPORT")
    print(f"{'=' * 70}")

    print(f"Total tests:      {ITERATIONS * 7:,}")
    print(f"Total collisions: {total:,}")
    print(f"Final result:     {'FAILED' if total else 'PASSED'}")
