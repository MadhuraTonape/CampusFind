
from flask import Flask, render_template, request, session, redirect
from db_connection import create_connection
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
import os
from dotenv import load_dotenv

load_dotenv()

app.secret_key = os.getenv("SECRET_KEY")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        name = request.form["name"]
        usn = request.form["usn"]
        email = request.form["email"]
        phone = request.form["phone"]

        connection = create_connection()

        if connection:
            cursor = connection.cursor()

            query = """
            INSERT INTO students (name, usn, email, phone)
            VALUES (%s, %s, %s, %s)
            """

            values = (name, usn, email, phone)

            try:
                cursor.execute(query, values)
                connection.commit()

                cursor.close()
                connection.close()

                return "<h2>Registration Successful!</h2><a href='/'>Go Home</a>"

            except Exception as error:
                connection.rollback()
                cursor.close()
                connection.close()
                return f"Registration Failed: {error}"

        return "Database connection failed!"

    return render_template("register.html")


@app.route("/report-lost", methods=["GET", "POST"])
def report_lost():

    if request.method == "POST":

        student_id = request.form["student_id"]
        item_name = request.form["item_name"]
        category_id = request.form["category_id"]
        description = request.form["description"]
        location = request.form["location"]

        connection = create_connection()

        if connection:
            cursor = connection.cursor()

            query = """
            INSERT INTO items
            (student_id, category_id, item_name,
             description, report_type, location)
            VALUES (%s, %s, %s, %s, 'LOST', %s)
            """

            values = (
                student_id,
                category_id,
                item_name,
                description,
                location
            )

            try:
                cursor.execute(query, values)
                connection.commit()

                cursor.close()
                connection.close()

                return "<h2>Lost Item Report Submitted Successfully!</h2><a href='/'>Go Home</a>"

            except Exception as error:
                connection.rollback()
                cursor.close()
                connection.close()
                return f"Report Failed: {error}"

        return "Database connection failed!"

    return render_template("lost_item.html")

@app.route("/report-found", methods=["GET", "POST"])
def report_found():

    if request.method == "POST":

        student_id = request.form["student_id"]
        item_name = request.form["item_name"]
        category_id = request.form["category_id"]
        description = request.form["description"]
        location = request.form["location"]

        connection = create_connection()

        if connection:
            cursor = connection.cursor()

            query = """
            INSERT INTO items
            (student_id, category_id, item_name,
             description, report_type, location)
            VALUES (%s, %s, %s, %s, 'FOUND', %s)
            """

            values = (
                student_id,
                category_id,
                item_name,
                description,
                location
            )

            try:
                cursor.execute(query, values)
                connection.commit()

                cursor.close()
                connection.close()

                return "<h2>Found Item Report Submitted Successfully!</h2><a href='/'>Go Home</a>"

            except Exception as error:
                connection.rollback()
                cursor.close()
                connection.close()
                return f"Report Failed: {error}"

        return "Database connection failed!"

    return render_template("found_item.html")

@app.route("/items")
def view_items():

    connection = create_connection()

    if connection:
        cursor = connection.cursor()

        query = """
        SELECT
            i.item_id,
            i.item_name,
            i.report_type,
            c.category_name,
            i.description,
            i.location,
            s.name,
            i.status
        FROM items i
        JOIN categories c ON i.category_id = c.category_id
        JOIN students s ON i.student_id = s.student_id
        ORDER BY i.item_id DESC
        """

        cursor.execute(query)
        items = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template("items.html", items=items)

    return "Database connection failed!"

@app.route("/search", methods=["GET"])
def search_items():

    item_name = request.args.get("item_name", "")

    items = []
    searched = False

    if item_name:
        searched = True

        connection = create_connection()

        if connection:
            cursor = connection.cursor()

            query = """
            SELECT
                i.item_name,
                i.report_type,
                c.category_name,
                i.location,
                i.status
            FROM items i
            JOIN categories c
            ON i.category_id = c.category_id
            WHERE i.item_name LIKE %s
            """

            cursor.execute(query, ("%" + item_name + "%",))
            items = cursor.fetchall()

            cursor.close()
            connection.close()

    return render_template(
        "search.html",
        items=items,
        searched=searched
    )

@app.route("/claim", methods=["GET", "POST"])
def claim_item():

    if request.method == "POST":

        student_id = request.form["student_id"]
        item_id = request.form["item_id"]
        proof_description = request.form["proof_description"]

        connection = create_connection()

        if connection:
            cursor = connection.cursor()

            query = """
            INSERT INTO claims
            (item_id, student_id, proof_description)
            VALUES (%s, %s, %s)
            """

            values = (item_id, student_id, proof_description)

            try:
                cursor.execute(query, values)
                connection.commit()

                cursor.close()
                connection.close()

                return "<h2>Claim Submitted Successfully!</h2><a href='/'>Go Home</a>"

            except Exception as error:
                connection.rollback()
                cursor.close()
                connection.close()
                return f"Claim Failed: {error}"

        return "Database connection failed!"

    return render_template("claims.html")


@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        connection = create_connection()

        if connection:
            cursor = connection.cursor()

            query = """
            SELECT admin_id, password FROM admins
            WHERE username = %s
            """

            cursor.execute(query, (username,))
            admin = cursor.fetchone()

            cursor.close()
            connection.close()

            if admin and check_password_hash(admin[1], password):
                session["admin_id"] = admin[0]
                return redirect("/admin")

            return "<h2>Invalid Username or Password!</h2><a href='/admin-login'>Try Again</a>"

        return "Database connection failed!"

    return render_template("admin_login.html")

@app.route("/admin")
def admin_panel():
    if "admin_id" not in session:
        return redirect("/admin-login")

    connection = create_connection()

    if connection:
        cursor = connection.cursor()

        query = """
        SELECT
            c.claim_id,
            i.item_name,
            s.name,
            c.proof_description,
            c.claim_status,
            finder.name,
            finder.phone,
            finder.email
        FROM claims c
        JOIN items i ON c.item_id = i.item_id
        JOIN students s ON c.student_id = s.student_id
        JOIN students finder ON i.student_id = finder.student_id
        ORDER BY c.claim_id DESC
        """
        cursor.execute(query)
        claims = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template("admin.html", claims=claims)

    return "Database connection failed!"

@app.route("/manage-claim", methods=["POST"])
def manage_claim():
    if "admin_id" not in session:
        return redirect("/admin-login")

    claim_id = request.form["claim_id"]
    action = request.form["action"]

    if action not in ["APPROVED", "REJECTED"]:
        return "Invalid action!"

    connection = create_connection()

    if connection:
        cursor = connection.cursor()

        try:
            query = """
            UPDATE claims
            SET claim_status = %s
            WHERE claim_id = %s
            """
            cursor.execute(query, (action, claim_id))

            if action == "APPROVED":
                query = """
                UPDATE items
                SET status = 'CLAIMED'
                WHERE item_id = (
                    SELECT item_id FROM claims WHERE claim_id = %s
                )
                """
                cursor.execute(query, (claim_id,))

            connection.commit()
            return "<h2>Claim Updated Successfully!</h2><a href='/admin'>Back to Admin Panel</a>"

        except Exception as error:
            connection.rollback()
            return f"Error: {error}"

        finally:
            cursor.close()
            connection.close()

    return "Database connection failed!"

if __name__ == "__main__":
    app.run(debug=True)
