from functions import add_appointment, get_all_appointments, search_appointment, delete_appointment, create_table

def menu():
    create_table()
    while True:
        print("\n=== Appointment Management System ===")
        print("1. Add New Appointment")
        print("2. View All Appointments")
        print("3. Search for Appointment by Client Name")
        print("4. Delete Appointment")
        print("5. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            name = input("Client Name: ")
            date = input("Date (YYYY-MM-DD): ")
            time = input("Time (HH:MM): ")
            service = input("Service Type: ")
            result = add_appointment(name, date, time, service)
            print(result)

        elif choice == "2":
            apps = get_all_appointments()
            print("\n--- List of Registered Appointments ---")
            if not apps:
                print("No appointments found.")
            for i, app in enumerate(apps, 1):
                print(f"{i}. {app['name']} - {app['date']} at {app['time']} ({app['service']})")

        elif choice == "3":
            name_to_find = input("Enter the client's name to search for: ")
            results = search_appointment(name_to_find)
            if results:
                for res in results:
                    print(f"🔍 We found: {res['name']} - {res['date']} at {res['time']}")
            else:
                print("❌ No dates were found with this name.")

        elif choice == "4":
            apps = get_all_appointments()
            if not apps:
                print("No appointments to delete.")
            else:
                for i, app in enumerate(apps, 1):
                    print(f"{i}. {app['name']}")
                
                idx = int(input("Enter the appointment number to delete: ")) - 1
                print(delete_appointment(idx))

        elif choice == "5":
            print("See you later!")
            break
        else:
            print("Invalid choice, please try again.")

if __name__ == "__main__":
    menu()