from flask import Flask, request, redirect, session, url_for, render_template_string
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "customer_shipment_secret"

DATABASE = "logistics.db"


def db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS shipments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        product TEXT,
        destination TEXT,
        status TEXT
    )
    """)

    user = conn.execute(
        "SELECT * FROM users WHERE username='admin'"
    ).fetchone()

    if not user:
        conn.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            (
                "admin",
                generate_password_hash("Admin123!")
            )
        )

    conn.commit()
    conn.close()


create_database()


@app.route("/")
def home():

    if "user" not in session:
        return redirect("/login")

    return render_template_string("""
    <h1>Customer and Shipment Management System</h1>

    <h3>Welcome {{user}}</h3>

    <a href="/add">Add Shipment</a>
    |
    <a href="/shipments">View Shipments</a>
    |
    <a href="/logout">Logout</a>

    """, user=session["user"])



@app.route("/login", methods=["GET","POST"])
def login():

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]

        conn=db()

        user=conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

        conn.close()


        if user and check_password_hash(user["password"],password):

            session["user"]=username

            return redirect("/")

    return """
    <h2>Login</h2>

    <form method="post">

    Username:
    <input name="username">

    <br>

    Password:
    <input type="password" name="password">

    <br>

    <button>Login</button>

    </form>

    <p>
    Admin login:<br>
    admin / Admin123!
    </p>
    """



@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")



@app.route("/add", methods=["GET","POST"])
def add():

    if "user" not in session:
        return redirect("/login")


    if request.method=="POST":

        conn=db()

        conn.execute("""
        INSERT INTO shipments
        (customer,product,destination,status)

        VALUES(?,?,?,?)
        """,
        (
        request.form["customer"],
        request.form["product"],
        request.form["destination"],
        request.form["status"]
        ))

        conn.commit()
        conn.close()

        return redirect("/shipments")


    return """

    <h2>Add Shipment</h2>

    <form method="post">

    Customer:
    <input name="customer"><br>

    Product:
    <input name="product"><br>

    Destination:
    <input name="destination"><br>

    Status:
    <select name="status">
    <option>Pending</option>
    <option>In Transit</option>
    <option>Delivered</option>
    </select>

    <br>

    <button>Add</button>

    </form>

    """



@app.route("/shipments")
def shipments():

    if "user" not in session:
        return redirect("/login")


    conn=db()

    data=conn.execute(
        "SELECT * FROM shipments"
    ).fetchall()

    conn.close()


    html="""

    <h2>Shipment List</h2>

    <a href="/">Dashboard</a>

    <table border="1">

    <tr>
    <th>Customer</th>
    <th>Product</th>
    <th>Destination</th>
    <th>Status</th>
    </tr>

    """


    for s in data:

        html+=f"""

        <tr>

        <td>{s['customer']}</td>

        <td>{s['product']}</td>

        <td>{s['destination']}</td>

        <td>{s['status']}</td>

        </tr>

        """


    html+="</table>"


    return html



if __name__=="__main__":
    app.run()
