from builder import build_structures


def print_jobs(jobs, limit=10):
    # Small helper to keep the output readable.
    # If there are too many matches, we only show the first few.
    if not jobs:
        print("\nNo jobs found.")
        return

    print(f"\nFound {len(jobs)} job(s):\n")
    for job in jobs[:limit]:
        print(job)

    if len(jobs) > limit:
        print(f"\n... and {len(jobs) - limit} more")


def main():
    # Build all structures once at the start so the user can query them interactively.
    jobs, bst, avl, indexes = build_structures()

    while True:
        print("\n=== Job Search Application ===")
        print("1. Search by title")
        print("2. Filter by company")
        print("3. Filter by location")
        print("4. Salary range query using BST")
        print("5. Salary range query using AVL")
        print("6. Show tree heights")
        print("7. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            # Title search uses the prebuilt index for quick lookup.
            title = input("Enter title: ")
            results = indexes.search_by_title(title)
            print_jobs(results)

        elif choice == "2":
            # Company filter is useful when the user wants openings from one company only.
            company = input("Enter company: ")
            results = indexes.filter_by_company(company)
            print_jobs(results)

        elif choice == "3":
            # Location-based filtering helps narrow results geographically.
            location = input("Enter location: ")
            results = indexes.filter_by_location(location)
            print_jobs(results)

        elif choice == "4":
            # Salary range query using the regular BST.
            # This is useful for comparing behavior against the AVL tree.
            low = float(input("Min salary: "))
            high = float(input("Max salary: "))
            results = bst.range_query(low, high)
            print_jobs(results)

        elif choice == "5":
            # Same salary range query, but this time using the balanced AVL tree.
            low = float(input("Min salary: "))
            high = float(input("Max salary: "))
            results = avl.range_query(low, high)
            print_jobs(results)

        elif choice == "6":
            # Showing the tree heights gives a quick visual idea of balance.
            print("\nBST Height:", bst.height())
            print("AVL Height:", avl.height())

        elif choice == "7":
            print("Exiting application.")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()