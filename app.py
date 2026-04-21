from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="My_SqlPass@95",
        database="electric_store"
    )

@app.route('/')
def home():
    db = connect_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    db.close()

    return render_template("index.html", products=products)

# ADD PRODUCT
@app.route('/add', methods=['POST'])
def add_product():
    name = request.form['name']
    category = request.form['category']
    price = request.form['price']
    stock = request.form['stock']

    db = connect_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO products (product_name, category, price, stock_quantity) VALUES (%s, %s, %s, %s)",
        (name, category, price, stock)
    )
    db.commit()
    db.close()

    return redirect('/')

# SALE ROUTE
@app.route('/sale', methods=['POST'])
def make_sale():
    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("SELECT price, stock_quantity FROM products WHERE product_id=%s", (product_id,))
    result = cursor.fetchone()

    if result:
        price, stock = result

        if stock >= quantity:
            total = price * quantity

            cursor.execute(
                "INSERT INTO sales (product_id, quantity, total_price) VALUES (%s, %s, %s)",
                (product_id, quantity, total)
            )

            cursor.execute(
                "UPDATE products SET stock_quantity = stock_quantity - %s WHERE product_id=%s",
                (quantity, product_id)
            )

            db.commit()

    db.close()
    return redirect('/')

@app.route('/unsynced_sales')
def unsynced_sales():
    db = connect_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM sales WHERE synced = 0")
    data = cursor.fetchall()

    db.close()
    return data


@app.route('/mark_synced', methods=['POST'])
def mark_synced():
    sale_id = request.form['sale_id']

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("UPDATE sales SET synced = 1 WHERE sale_id=%s", (sale_id,))
    db.commit()
    db.close()

    return "OK"

if __name__ == "__main__":
    app.run(debug=True)