from flask import Flask, render_template, request, redirect, session
import MySQLdb

app = Flask(__name__)
app.secret_key = "secretkey"

db = MySQLdb.connect(
    host="localhost",
    user="retail_user",
    passwd="retail123",
    db="retail_db"
)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/products')
def products():
    cursor = db.cursor()
    cursor.execute("SELECT * FROM products")
    data = cursor.fetchall()
    return render_template("products.html", products=data)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        cursor = db.cursor()
        cursor.execute("INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
                       (name,email,password))
        db.commit()
        return redirect('/login')
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s",
                       (email,password))
        user = cursor.fetchone()
        if user:
            session['user_id'] = user[0]
            return redirect('/products')
    return render_template("login.html")

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    user_id = session.get('user_id')
    cursor = db.cursor()
    cursor.execute("INSERT INTO cart(user_id,product_id,quantity) VALUES(%s,%s,1)",
                   (user_id,id))
    db.commit()
    return redirect('/products')

@app.route('/cart')
def view_cart():
    cursor = db.cursor()
    cursor.execute("""
        SELECT products.name, products.price, cart.quantity
        FROM cart
        JOIN products ON cart.product_id = products.id
    """)
    items = cursor.fetchall()
    return render_template("cart.html", items=items)

if __name__ == '__main__':
    app.run(debug=True)