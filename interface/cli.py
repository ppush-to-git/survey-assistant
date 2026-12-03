import asyncio
from interface.review import run_browser_survey
from profile_manager import manager
from interface.survey import process_question


def display_profile(profile):

    if not profile:
        print("\nYour profile is empty.")
        return

    print("\n========== YOUR PROFILE ==========")

    current_category = None

    for entry in profile:

        category = entry[1]

        if category != current_category:
            current_category = category
            print(f"\n[{category.upper()}]")

        print(
            f"  {entry[2]}: {entry[3]} "
            f"({entry[5]})"
        )

    print("\n==================================")


def view_profile():

    profile = manager.get_complete_profile()
    display_profile(profile)


def view_category():

    category = input("\nEnter category: ").strip().lower()

    results = manager.get_profile_category(category)

    if not results:
        print("\nNo information found in this category.")
        return

    print(f"\n========== {category.upper()} ==========")

    for field, value, data_type, information_type in results:
        print(f"{field}: {value} ({information_type})")


def add_information():

    print("\n========== ADD INFORMATION ==========")

    category = input("Category: ").strip()
    field = input("Field: ").strip()
    value = input("Value: ").strip()

    data_type = input("Data type [text]: ").strip() or "text"

    information_type = input(
        "Information type [fact/preference]: "
    ).strip().lower() or "fact"

    try:
        manager.add_information(
            category,
            field,
            value,
            data_type,
            information_type
        )

        print("\nInformation saved successfully.")

    except ValueError as error:
        print(f"\nError: {error}")


def update_information():

    print("\n========== UPDATE INFORMATION ==========")

    category = input("Category: ").strip().lower()
    field = input("Field: ").strip().lower()
    value = input("New value: ").strip()

    if not manager.update_information(category, field, value):
        print("\nNo matching entry found.")
    else:
        print("\nInformation updated successfully.")


def delete_information():

    print("\n========== DELETE INFORMATION ==========")

    category = input("Category: ").strip().lower()
    field = input("Field: ").strip().lower()

    existing = manager.get_information(category, field)

    if existing is None:
        print("\nNo matching entry found.")
        return

    print(f"\nCurrent value: {existing}")

    confirmation = input("Are you sure? (y/n): ").strip().lower()

    if confirmation == "y":

        if manager.delete_information(category, field):
            print("\nInformation deleted successfully.")
        else:
            print("\nDeletion failed.")

    else:
        print("\nDeletion cancelled.")


def search_profile():

    keyword = input("\nSearch keyword: ").strip()

    results = manager.search_profile(keyword)

    if not results:
        print("\nNo matching information found.")
        return

    display_profile(results)


def process_survey():

    print("\n========== PROCESS SURVEY QUESTION ==========")

    question = input("\nEnter survey question: ")

    process_question(question)


def main():

    while True:

        print("\n================================")
        print("       SURVEY ASSISTANT")
        print("================================")
        print("1. View complete profile")
        print("2. View category")
        print("3. Add information")
        print("4. Update information")
        print("5. Delete information")
        print("6. Search profile")
        print("7. Process survey question")
        print("8. Process browser survey")
        print("9. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            view_profile()

        elif choice == "2":
            view_category()

        elif choice == "3":
            add_information()

        elif choice == "4":
            update_information()

        elif choice == "5":
            delete_information()

        elif choice == "6":
            search_profile()

        elif choice == "7":
            process_survey()

        elif choice == "8":
            asyncio.run(run_browser_survey())

        elif choice == "9":
            print("\nGoodbye!")
            break

        else:
            print("\nInvalid option. Try again.")


if __name__ == "__main__":
    main()
