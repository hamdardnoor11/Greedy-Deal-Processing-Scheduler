from deal import Deal, parse_date
from scheduler import DealScheduler


FUNDING_TYPES = ["Cash", "Finance", "Cashier Check", "Personal Check"]


def print_menu():
    print("\nGreedy Deal Processing Scheduler")
    print("1. Add Deal")
    print("2. View Funding Queue")
    print("3. View Registration Queue")
    print("4. Update Funding Status")
    print("5. Register Next Deal")
    print("6. Register Deal By VIN")
    print("7. Exit")


def choose_funding_type():
    print("\nFunding Types:")
    for number, funding_type in enumerate(FUNDING_TYPES, start=1):
        print(f"{number}. {funding_type}")

    while True:
        choice = input("Choose funding type 1-4: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(FUNDING_TYPES):
            return FUNDING_TYPES[int(choice) - 1]

        for funding_type in FUNDING_TYPES:
            if choice.lower() == funding_type.lower():
                return funding_type

        print("Invalid choice. Please enter 1, 2, 3, or 4.")


def ask_date(prompt):
    while True:
        date_text = input(prompt).strip()
        try:
            return parse_date(date_text)
        except ValueError:
            print("Invalid date. Use MM/DD/YYYY or MMDDYYYY.")


def ask_yes_or_no(prompt):
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False

        print("Please enter Y or N.")


def add_deal(scheduler):
    print("\nAdd Deal")
    last_six_vin = input("Last 6 digits of VIN: ").strip()
    agreement_signed_date = ask_date("Agreement Signed Date MM/DD/YYYY or MMDDYYYY: ")
    estimated_funding_date = ask_date("Estimated Funding Date MM/DD/YYYY or MMDDYYYY: ")
    funding_type = choose_funding_type()
    funds_transferred = ask_yes_or_no("Have funds transferred successfully? Y/N: ")

    deal = Deal(
        last_six_vin=last_six_vin,
        agreement_signed_date=agreement_signed_date,
        estimated_funding_date=estimated_funding_date,
        funding_type=funding_type,
        funds_transferred=funds_transferred,
    )
    scheduler.add_deal(deal)
    print("Deal added.")


def view_deals(title, deals):
    print(f"\n{title}")
    if not deals:
        print("No deals to show.")
        return

    for deal in deals:
        print(deal)


def update_funding_status(scheduler):
    print("\nUpdate Funding Status")
    last_six_vin = input("Last 6 digits of VIN: ").strip()

    print("1. Funds transferred successfully")
    print("2. Delayed funding")
    print("3. Bounced / failed funding")
    choice = input("Choose an option: ").strip()

    if choice == "1":
        if scheduler.mark_funded(last_six_vin):
            print("Deal moved to Registration Queue.")
        else:
            print("Deal not found or cannot be updated.")
    elif choice == "2":
        new_date = ask_date("New estimated funding date MM/DD/YYYY or MMDDYYYY: ")
        if scheduler.delay_funding(last_six_vin, new_date):
            print("Funding date updated.")
        else:
            print("Deal not found or cannot be delayed.")
    elif choice == "3":
        if scheduler.mark_failed(last_six_vin):
            print("Deal marked as Failed Funding.")
        else:
            print("Deal not found.")
    else:
        print("Invalid option.")


def register_next_deal(scheduler):
    deal = scheduler.register_next_deal()

    if deal is None:
        print("\nNo funded deals are ready for registration.")
    else:
        print("\nRegistered next deal:")
        print(deal)


def register_deal_by_vin(scheduler):
    print("\nRegister Deal By VIN")
    last_six_vin = input("Last 6 digits of VIN: ").strip()
    deal = scheduler.register_deal_by_vin(last_six_vin)

    if deal is None:
        print("Deal not found in Registration Queue.")
    else:
        print("Registered deal:")
        print(deal)


def main():
    scheduler = DealScheduler()

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_deal(scheduler)
        elif choice == "2":
            view_deals("Funding Queue", scheduler.view_funding_queue())
        elif choice == "3":
            view_deals("Registration Queue", scheduler.view_registration_queue())
        elif choice == "4":
            update_funding_status(scheduler)
        elif choice == "5":
            register_next_deal(scheduler)
        elif choice == "6":
            register_deal_by_vin(scheduler)
        elif choice == "7":
            print("Goodbye.")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
