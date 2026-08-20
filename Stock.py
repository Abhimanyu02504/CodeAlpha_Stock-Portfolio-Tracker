import csv


# ---------------------------------------------------------
# HARDCODED STOCK DATA
# Symbol -> Price per share (manually defined, no live API)
# ---------------------------------------------------------
STOCK_PRICES = {
    "AAPL": 180,
    "TSLA": 250,
    "GOOGL": 175,
    "MSFT": 420,
    "AMZN": 185,
    "NVDA": 125,
}

# The user's portfolio: Symbol -> Quantity owned
# (Price is looked up from STOCK_PRICES whenever needed)
portfolio = {}


# ---------------------------------------------------------
# BANNER
# ---------------------------------------------------------
def print_banner():
    print(r"""
   _____ _______ ____   _____ _  ____      __     __   _ _   _______
  / ____|__   __/ __ \ / ____| |/ /\ \    / /\   / /  | | | |__   __|
 | (___    | | | |  | | |    | ' /  \ \  / /  \ / /_ _| | |    | |
  \___ \   | | | |  | | |    |  <    \ \/ / /\ V / _` | | |    | |
  ____) |  | | | |__| | |____| . \    \  / ____ | (_| | | |    | |
 |_____/   |_|  \____/ \_____|_|\_\    \/_/    \_\__,_|_|_|    |_|

          Smart Stock Portfolio Tracker (Rule-Based, Offline)
    """)


# ---------------------------------------------------------
# INPUT HELPERS (prevent invalid input from crashing the program)
# ---------------------------------------------------------
def get_positive_int(prompt):
    """Keep asking until the user enters a whole number greater than 0."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value <= 0:
                print("  -> Please enter a positive whole number (greater than 0).")
                continue
            return value
        except ValueError:
            print("  -> That's not a valid whole number. Try again.")


def get_valid_symbol(prompt):
    """Keep asking until the user enters a symbol that exists in STOCK_PRICES."""
    while True:
        raw = input(prompt).strip().upper()
        if raw in STOCK_PRICES:
            return raw
        print(f"  -> '{raw}' is not a recognized stock symbol. "
              f"Choose from: {', '.join(STOCK_PRICES.keys())}")


# ---------------------------------------------------------
# FEATURE: View available stocks and their prices
# ---------------------------------------------------------
def view_available_stocks():
    print("\n--- Available Stocks ---")
    print(f"{'Symbol':<10}{'Price ($)':>12}")
    print("-" * 22)
    for symbol, price in STOCK_PRICES.items():
        print(f"{symbol:<10}{price:>12}")
    print()


# ---------------------------------------------------------
# FEATURE: Add one or more stocks to the portfolio
# ---------------------------------------------------------
def add_stocks():
    count = get_positive_int("How many different stocks do you want to add? ")

    for i in range(1, count + 1):
        print(f"\nStock #{i}:")
        symbol = get_valid_symbol("  Enter stock symbol: ")
        quantity = get_positive_int("  Enter quantity: ")

        # If the stock is already in the portfolio, add to existing quantity
        if symbol in portfolio:
            portfolio[symbol] += quantity
            print(f"  -> Updated {symbol}: now {portfolio[symbol]} shares total.")
        else:
            portfolio[symbol] = quantity
            print(f"  -> Added {quantity} shares of {symbol}.")

    print("\nDone adding stocks!\n")


# ---------------------------------------------------------
# FEATURE: Update quantity of a stock already in the portfolio
# ---------------------------------------------------------
def update_quantity():
    if not portfolio:
        print("\nYour portfolio is empty. Nothing to update.\n")
        return

    print("\nStocks currently in your portfolio:", ", ".join(portfolio.keys()))
    symbol = input("Enter the symbol you want to update: ").strip().upper()

    if symbol not in portfolio:
        print(f"  -> '{symbol}' is not in your portfolio.\n")
        return

    new_quantity = get_positive_int(f"Enter new quantity for {symbol}: ")
    portfolio[symbol] = new_quantity
    print(f"  -> {symbol} quantity updated to {new_quantity}.\n")


# ---------------------------------------------------------
# FEATURE: Remove a stock from the portfolio
# ---------------------------------------------------------
def remove_stock():
    if not portfolio:
        print("\nYour portfolio is empty. Nothing to remove.\n")
        return

    print("\nStocks currently in your portfolio:", ", ".join(portfolio.keys()))
    symbol = input("Enter the symbol you want to remove: ").strip().upper()

    if symbol in portfolio:
        del portfolio[symbol]
        print(f"  -> {symbol} removed from your portfolio.\n")
    else:
        print(f"  -> '{symbol}' is not in your portfolio.\n")


# ---------------------------------------------------------
# HELPER: Build a summary list of (symbol, quantity, price, investment)
# and the grand total investment. Used by both the on-screen summary
# and the file-saving functions so the numbers always match.
# ---------------------------------------------------------
def build_summary_rows():
    rows = []
    total_investment = 0
    for symbol, quantity in portfolio.items():
        price = STOCK_PRICES[symbol]
        investment = price * quantity
        total_investment += investment
        rows.append((symbol, quantity, price, investment))
    return rows, total_investment


# ---------------------------------------------------------
# FEATURE: Display portfolio summary as a formatted table,
# plus totals and a diversification breakdown.
# ---------------------------------------------------------
def view_portfolio_summary():
    if not portfolio:
        print("\nYour portfolio is empty. Add some stocks first!\n")
        return

    rows, total_investment = build_summary_rows()
    total_shares = sum(quantity for _, quantity, _, _ in rows)

    print("\n===================== PORTFOLIO SUMMARY =====================")
    print(f"{'Symbol':<10}{'Quantity':>10}{'Price ($)':>12}{'Investment ($)':>18}")
    print("-" * 62)
    for symbol, quantity, price, investment in rows:
        print(f"{symbol:<10}{quantity:>10}{price:>12}{investment:>18}")
    print("-" * 62)
    print(f"{'TOTAL':<10}{total_shares:>10}{'':>12}{total_investment:>18}")
    print("=" * 62)

    print(f"\nTotal number of shares owned: {total_shares}")
    print(f"Total portfolio investment:   ${total_investment}")

    # --- Diversification summary ---
    print("\n--- Portfolio Diversification ---")
    for symbol, quantity, price, investment in rows:
        percentage = (investment / total_investment) * 100
        bar = "#" * int(percentage // 5)  # simple ASCII bar, 1 block per 5%
        print(f"{symbol:<8}{percentage:>6.2f}%  {bar}")
    print()


# ---------------------------------------------------------
# FEATURE: Save portfolio as a .txt file
# ---------------------------------------------------------
def save_as_txt():
    if not portfolio:
        print("\nYour portfolio is empty. Nothing to save.\n")
        return

    rows, total_investment = build_summary_rows()
    filename = "portfolio_summary.txt"

    try:
        with open(filename, "w") as file:
            file.write("STOCKVAULT - PORTFOLIO SUMMARY\n")
            file.write("=" * 40 + "\n")
            for symbol, quantity, price, investment in rows:
                file.write(f"Stock: {symbol}\n")
                file.write(f"  Quantity:   {quantity}\n")
                file.write(f"  Price:      ${price}\n")
                file.write(f"  Investment: ${investment}\n")
                file.write("-" * 40 + "\n")
            file.write(f"TOTAL INVESTMENT: ${total_investment}\n")
        print(f"\nPortfolio saved successfully to '{filename}'.\n")
    except OSError as error:
        print(f"\nSomething went wrong while saving the file: {error}\n")


# ---------------------------------------------------------
# FEATURE: Save portfolio as a .csv file
# ---------------------------------------------------------
def save_as_csv():
    if not portfolio:
        print("\nYour portfolio is empty. Nothing to save.\n")
        return

    rows, total_investment = build_summary_rows()
    filename = "portfolio_summary.csv"

    try:
        with open(filename, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Stock", "Quantity", "Price", "Investment"])
            for symbol, quantity, price, investment in rows:
                writer.writerow([symbol, quantity, price, investment])
            writer.writerow([])
            writer.writerow(["", "", "Total Investment", total_investment])
        print(f"\nPortfolio saved successfully to '{filename}'.\n")
    except OSError as error:
        print(f"\nSomething went wrong while saving the file: {error}\n")


# ---------------------------------------------------------
# FEATURE: File-saving submenu
# ---------------------------------------------------------
def file_menu():
    print("\n--- Save Portfolio ---")
    print("1. Save as .txt")
    print("2. Save as .csv")
    print("3. Back to main menu")

    choice = input("Choose an option (1-3): ").strip()
    if choice == "1":
        save_as_txt()
    elif choice == "2":
        save_as_csv()
    elif choice == "3":
        return
    else:
        print("  -> Invalid choice. Returning to main menu.\n")


# ---------------------------------------------------------
# MAIN MENU
# ---------------------------------------------------------
def print_main_menu():
    print("================ MAIN MENU ================")
    print("1. View available stocks")
    print("2. Add stock(s) to portfolio")
    print("3. View portfolio summary")
    print("4. Update quantity of a stock")
    print("5. Remove a stock")
    print("6. Save portfolio to file (.txt / .csv)")
    print("7. Exit")
    print("=============================================")


# ---------------------------------------------------------
# MAIN PROGRAM LOOP
# ---------------------------------------------------------
def main():
    print_banner()
    print("Welcome to StockVault! Track your simulated stock portfolio below.\n")

    while True:
        print_main_menu()
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            view_available_stocks()
        elif choice == "2":
            add_stocks()
        elif choice == "3":
            view_portfolio_summary()
        elif choice == "4":
            update_quantity()
        elif choice == "5":
            remove_stock()
        elif choice == "6":
            file_menu()
        elif choice == "7":
            print("\nThanks for using StockVault. Happy investing! 📈\n")
            break
        else:
            print("\nInvalid option. Please choose a number between 1 and 7.\n")


# ---------------------------------------------------------
# Entry point
# ---------------------------------------------------------
if __name__ == "__main__":
    main()