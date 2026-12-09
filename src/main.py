
from src.services import TiffinTrailService

service = TiffinTrailService()


def show_menu():
    print("\n========== TIFFINTRAIL ==========")
    print("1. Add Customer")
    print("2. Add Restaurant")
    print("3. Add Delivery Partner")
    print("4. View Records")
    print("5. Place Order")
    print("6. Update Customer")
    print("7. Delete Customer")
    print("8. Exit")
    print("=================================")


def main():
    while True:
        show_menu()
        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                name = input("Customer name: ")
                phone = input("Phone: ")
                email = input("Email: ")
                cid = service.add_customer(name, phone, email)
                print("Customer added! ID:", cid)

            elif choice == "2":
                name = input("Restaurant name: ")
                location = input("Location: ")
                rid = service.add_restaurant(name, location)
                print("Restaurant added! ID:", rid)

            elif choice == "3":
                name = input("Partner name: ")
                phone = input("Phone: ")
                pid = service.add_partner(name, phone)
                print("Partner added! ID:", pid)

            elif choice == "4":
                print("\n1.Customer 2.Restaurant 3.Partner")
                print("4.Orders 5.Order Items")
                option = input("Select table: ")

                tables = {
                    "1": "Customer",
                    "2": "Restaurant",
                    "3": "DeliveryPartner",
                    "4": "Orders",
                    "5": "OrderItem"
                }

                if option not in tables:
                    print("Invalid table selection")
                    continue

                records = service.view_records(tables[option])

                for record in records:
                    print(record)

            elif choice == "5":
                cid = int(input("Customer ID: "))
                rid = int(input("Restaurant ID: "))

                items = []
                count = int(input("Number of food items: "))

                for i in range(count):
                    print(f"\nItem {i + 1}")
                    item_name = input("Food name: ")
                    quantity = int(input("Quantity: "))
                    price = float(input("Unit price: "))

                    items.append({
                        "item_name": item_name,
                        "quantity": quantity,
                        "unit_price": price
                    })

                date = input("Order date (YYYY-MM-DD): ")

                oid = service.place_order(
                    cid, rid, items, date
                )

                print("Order placed successfully!")
                print("Order ID:", oid)

            elif choice == "6":
                cid = int(input("Customer ID: "))
                name = input("New name: ")
                phone = input("New phone: ")

                result = service.update_customer(
                    cid, name, phone
                )

                print("Customer updated!" if result
                      else "Customer not found.")

            elif choice == "7":
                cid = int(input("Customer ID: "))
                result = service.delete_customer(cid)

                print("Customer deleted!" if result
                      else "Customer not found.")

            elif choice == "8":
                print("Thank you for using TiffinTrail!")
                break

            else:
                print("Invalid choice!")

        except (ValueError, TypeError) as error:
            print("Invalid input:", error)

        except Exception as error:
            print("Operation failed:", error)


if __name__ == "__main__":
    main()
