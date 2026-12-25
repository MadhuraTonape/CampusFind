
from db_connection import create_connection

def register_student():
    connection = create_connection()

    if connection is None:
        return

    name = input("Enter student name: ")
    usn = input("Enter USN: ")
    email = input("Enter email: ")
    phone = input("Enter phone number: ")

    cursor = connection.cursor()

    query = """
    INSERT INTO students (name, usn, email, phone)
    VALUES (%s, %s, %s, %s)
    """

    values = (name, usn, email, phone)

    try:
        cursor.execute(query, values)
        connection.commit()
        print("Student registered successfully!")

    except Exception as error:
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()

def view_all_items():
    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    query = """
    SELECT
        items.item_id,
        items.item_name,
        items.report_type,
        items.location,
        categories.category_name,
        students.name,
        items.status
    FROM items
    JOIN categories
        ON items.category_id = categories.category_id
    JOIN students
        ON items.student_id = students.student_id
    """

    cursor.execute(query)
    records = cursor.fetchall()

    print("\n========== ALL REPORTED ITEMS ==========")

    for item in records:
        print("-----------------------------------")
        print("Item ID:", item[0])
        print("Item Name:", item[1])
        print("Type:", item[2])
        print("Location:", item[3])
        print("Category:", item[4])
        print("Reported By:", item[5])
        print("Status:", item[6])

    if not records:
        print("No items found.")

    cursor.close()
    connection.close()

def report_lost_item():
    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n===== REPORT LOST ITEM =====")

    student_id = int(input("Enter your Student ID: "))
    category_id = int(input("Enter Category ID: "))
    item_name = input("Enter item name: ")
    description = input("Describe the item: ")
    location = input("Where did you lose it? ")

    query = """
    INSERT INTO items
    (student_id, category_id, item_name, description, report_type, location)
    VALUES (%s, %s, %s, %s, 'LOST', %s)
    """

    values = (student_id, category_id, item_name, description, location)

    try:
        cursor.execute(query, values)
        connection.commit()
        print("Lost item reported successfully!")

    except Exception as error:
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()


def report_found_item():
    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n===== REPORT FOUND ITEM =====")

    student_id = int(input("Enter your Student ID: "))
    category_id = int(input("Enter Category ID: "))
    item_name = input("Enter item name: ")
    description = input("Describe the item: ")
    location = input("Where did you find it? ")

    query = """
    INSERT INTO items
    (student_id, category_id, item_name, description, report_type, location)
    VALUES (%s, %s, %s, %s, 'FOUND', %s)
    """

    values = (student_id, category_id, item_name, description, location)

    try:
        cursor.execute(query, values)
        connection.commit()
        print("Found item reported successfully!")

    except Exception as error:
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()

def search_items():
    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    search_name = input("\nEnter item name to search: ")

    query = """
    SELECT
        items.item_id,
        items.item_name,
        items.report_type,
        items.location,
        categories.category_name,
        students.name,
        items.status
    FROM items
    JOIN categories
        ON items.category_id = categories.category_id
    JOIN students
        ON items.student_id = students.student_id
    WHERE items.item_name LIKE %s
    """

    cursor.execute(query, ("%" + search_name + "%",))
    records = cursor.fetchall()

    if records:
        print("\n===== SEARCH RESULTS =====")

        for item in records:
            print("---------------------------")
            print("Item ID:", item[0])
            print("Item Name:", item[1])
            print("Type:", item[2])
            print("Location:", item[3])
            print("Category:", item[4])
            print("Reported By:", item[5])
            print("Status:", item[6])
    else:
        print("No matching items found.")

    cursor.close()
    connection.close()

def claim_item():
    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n===== CLAIM FOUND ITEM =====")

    item_id = int(input("Enter Item ID: "))
    student_id = int(input("Enter your Student ID: "))
    proof = input("Describe proof of ownership: ")

    query = """
    INSERT INTO claims (item_id, student_id, proof_description)
    SELECT item_id, %s, %s
    FROM items
    WHERE item_id = %s
    AND report_type = 'FOUND'
    AND status = 'ACTIVE'
    """

    try:
        cursor.execute(query, (student_id, proof, item_id))
        connection.commit()

        if cursor.rowcount > 0:
            print("Claim submitted successfully! Waiting for admin approval.")
        else:
            print("Item not found or not available for claiming.")

    except Exception as error:
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()

def admin_manage_claims():
    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    query = """
    SELECT
        claims.claim_id,
        items.item_name,
        students.name,
        claims.proof_description,
        claims.claim_status
    FROM claims
    JOIN items ON claims.item_id = items.item_id
    JOIN students ON claims.student_id = students.student_id
    WHERE claims.claim_status = 'PENDING'
    """

    cursor.execute(query)
    records = cursor.fetchall()

    if not records:
        print("No pending claims found.")
        cursor.close()
        connection.close()
        return

    print("\n===== PENDING CLAIMS =====")

    for claim in records:
        print("---------------------------")
        print("Claim ID:", claim[0])
        print("Item:", claim[1])
        print("Student:", claim[2])
        print("Proof:", claim[3])
        print("Status:", claim[4])

    claim_id = int(input("\nEnter Claim ID to manage: "))
    decision = input("Enter A to approve or R to reject: ").upper()

    try:
        if decision == "A":
            cursor.execute(
                "UPDATE claims SET claim_status='APPROVED' WHERE claim_id=%s AND claim_status='PENDING'",
                (claim_id,)
            )
            if cursor.rowcount > 0:
                cursor.execute("""
                    UPDATE items
                    JOIN claims ON items.item_id = claims.item_id
                    SET items.status = 'CLAIMED'
                    WHERE claims.claim_id = %s
                """, (claim_id,))
                connection.commit()
                print("Claim approved successfully!")

            else:
                print("Invalid or already processed Claim ID.")

        elif decision == "R":
            cursor.execute(
                "UPDATE claims SET claim_status='REJECTED' WHERE claim_id=%s AND claim_status='PENDING'",
                (claim_id,)
            )
            connection.commit()

            if cursor.rowcount > 0:
                print("Claim rejected successfully!")
            else:
                print("Invalid or already processed Claim ID.")

        else:
            print("Invalid choice!")

    except Exception as error:
        connection.rollback()
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()


def main_menu():
    while True:
        print("\n===== CAMPUS LOST & FOUND SYSTEM =====")
        print("1. Student Registration")
        print("2. View All Items")
        print("3. Report Lost Item")
        print("4. Report Found Item")
        print("5. Search Items")
        print("6. Claim an Item")
        print("7. Admin Manage Claims")
        print("8. Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            register_student()
        elif choice == "2":
           view_all_items()
        elif choice == "3":
            report_lost_item()
        elif choice == "4":
            report_found_item()
        elif choice == "5":
            search_items()
        elif choice == "6":
            claim_item()

        elif choice == "7":
            admin_manage_claims()

        elif choice == "8":
            print("Thank you for using our system!")
            break

if __name__ == "__main__":
    main_menu()
