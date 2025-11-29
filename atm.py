import datetime
from db import init_db, get_customer_by_name, update_balance, update_pin, get_customer_balance

def valid_deposit_amount(amount):
    """Checks if the amount is a multiple of 20, 50, or 100."""
    multiples = [20, 50, 100]
    return any(amount % m == 0 for m in multiples)

def atm_menu():
    print("\nATM MENU:")
    print("Press button d to Deposit Money")
    print("Press button w to Withdraw Money")
    print("Press button c to Check your Balance")
    print("Press button p to Change PIN")
    print("Press button R to Print Receipt")
    print("Press button q to Quit")

def change_pin(customer):
    new_pin = input("Enter new 4-digit PIN: ")
    if len(new_pin) == 4 and new_pin.isdigit():
        update_pin(customer["id"], new_pin)
        customer["pin"] = new_pin
        print("PIN changed successfully.")
    else:
        print("Invalid PIN format. Must be 4 digits.")

def print_receipt(customer):
    now = datetime.datetime.now().strftime("%d/%m/%y %H:%M:%S")
    print(f"\nHello {customer['name']},")
    print(f"At this moment DATE: {now} you have {customer['balance']} NIS in your account")
    print("Thank you for using your ATM\n")

def main():
    init_db()  # Initialize the database

    print("Welcome to the ATM")
    name = input("Enter your full name: ")

    customer = get_customer_by_name(name)
    if not customer:
        print("User not found.")
        return

    print(f"Welcome to {customer['name']}")

    # PIN validation - max 3 attempts
    for _ in range(3):
        pin = input("Enter your PIN code: ")
        if pin == customer["pin"]:
            break
        else:
            print("Incorrect PIN.")
            # Reload PIN from DB in case it was changed
            fresh_customer = get_customer_by_name(customer["name"])
            if fresh_customer:
                customer["pin"] = fresh_customer["pin"]
    else:
        print("Too many incorrect attempts. Exiting.")
        return

    while True:
        atm_menu()
        choice = input("Choose an option: ").lower()

        if choice == "d":  # Deposit
            try:
                amount = int(input("How much would you like to Deposit? "))
                if amount <= 0:
                    print("Invalid amount.")
                    continue
                if not valid_deposit_amount(amount):
                    print("Amount must be a multiple of 20, 50, or 100.")
                    continue
                customer["balance"] += amount
                update_balance(customer["id"], customer["balance"])
                print("OK. Deposit successful.")
            except ValueError:
                print("Invalid input.")

        elif choice == "w":  # Withdraw
            print("Withdrawal options:")
            print("1 - 50, 2 - 100, 3 - 150, 4 - 300, 5 - other")
            option = input("Choose option: ")
            amounts_map = {"1": 50, "2": 100, "3": 150, "4": 300}

            if option in amounts_map:
                withdraw_amount = amounts_map[option]
            elif option == "5":
                try:
                    withdraw_amount = int(input("Enter withdrawal amount: "))
                except ValueError:
                    print("Invalid amount.")
                    continue
            else:
                print("Invalid option.")
                continue

            if withdraw_amount > customer["balance"]:
                print("Sorry, operation could not happen, you don't have enough balance.")
            else:
                customer["balance"] -= withdraw_amount
                update_balance(customer["id"], customer["balance"])
                print("OK. Withdrawal successful.")

        elif choice == "c":  # Check balance
            # Always get the current balance from the DB
            balance = get_customer_balance(customer["id"])
            if balance is not None:
                customer["balance"] = balance
            print(f"Your current balance is {customer['balance']} NIS")

        elif choice == "p":  # Change PIN
            change_pin(customer)

        elif choice == "r":  # Print receipt
            print_receipt(customer)

        elif choice == "q":  # Quit
            print(f"GOODBYE {customer['name'].split()[0].upper()}, HAVE A NICE DAY")
            break

        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main()
