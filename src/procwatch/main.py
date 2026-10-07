from procwatch.system import get_memory_usage


def main():
    used, total, percentage = get_memory_usage()

    print(f"Used memory: {used / 1024:.1f} MB")
    print(f"Total memory: {total / 1024:.1f} MB")
    print(f"Memory usage: {percentage:.2f}%")


if __name__ == "__main__":
    main()