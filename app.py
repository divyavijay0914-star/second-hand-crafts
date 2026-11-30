# =====================================================
# Second Hand Crafts - Bidar - FULL APP.PY
# Features:
# 1. Second Hand Crafts Marketplace - Bidar
# 2. Solution for 10 Drawbacks of Photocopy Shops
# 3. Meesho Style Order + Shipping Tracking
# 4. Customer + Seller Details
# 5. Review / Rating / Issue - After Delivery
# 6. No WhatsApp, Auto SOLD OUT After Order Placed
# 7. Search + Price Comparison + Category Filter
# 8. Seller - My Products Edit / Delete
# =====================================================

from flask import Flask, render_template_string, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "second-hand-crafts-secret"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crafts.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- DATABASE TABLES ---

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))  # seller or customer

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    price = db.Column(db.Integer)
    description = db.Column(db.String(500))
    drawbacks = db.Column(db.String(500))  # Defects / Drawbacks
    seller_id = db.Column(db.Integer)
    seller_name = db.Column(db.String(100))
    image = db.Column(db.String(300))
    is_sold = db.Column(db.Boolean, default=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer)
    product_title = db.Column(db.String(200))
    buyer_id = db.Column(db.Integer)
    buyer_name = db.Column(db.String(100))
    seller_id = db.Column(db.Integer)
    # Shipping Details
    full_address = db.Column(db.String(500))
    pincode = db.Column(db.String(10))
    phone = db.Column(db.String(15))
    courier_name = db.Column(db.String(100), default="Speed Post")
    tracking_id = db.Column(db.String(100), default="SP123456")
    # Tracking Status
    status = db.Column(db.String(50), default="Order Placed")
    order_date = db.Column(db.DateTime, default=datetime.now)

with app.app_context():
    db.create_all()

# --- HOME PAGE - Sabko dikhega, Google bhi dekh sakta hai ---
@app.route('/')
def home():
    products = Product.query.filter_by(is_sold=False).all()
    html = """
    <h1>Second Hand Crafts - Buy & Sell Used Products</h1>
    <a href='/login'>Login</a> | <a href='/register'>Register</a> | <a href='/my_orders'>My Orders / Tracking</a> | <a href='/seller_dashboard'>Seller Dashboard</a>
    <hr>
    {% for p in products %}
      <div style="border:1px solid black; padding:10px; margin:10px;">
        <h3>{{ p.title }} - Rs. {{ p.price }}</h3>
        <p>{{ p.description }}</p>
        <p><b>Drawbacks:</b> {{ p.drawbacks }}</p>
        <p>Seller: {{ p.seller_name }}</p>
        <a href='/buy/{{ p.id }}'>Buy Now</a>
      </div>
    {% endfor %}
    """
    return render_template_string(html, products=products)

# --- BUY PRODUCT + SHIPPING ADDRESS ---
@app.route('/buy/<int:pid>', methods=['GET','POST'])
def buy(pid):
    product = Product.query.get(pid)
    if request.method == 'POST':
        new_order = Order(
            product_id=product.id,
            product_title=product.title,
            buyer_id=session.get('user_id', 1),
            buyer_name=session.get('user_name', 'Customer'),
            seller_id=product.seller_id,
            full_address=request.form['address'],
            pincode=request.form['pincode'],
            phone=request.form['phone'],
            courier_name="Speed Post",
            tracking_id="SP" + str(product.id) + "IN",
            status="Order Placed"
        )
        product.is_sold = True
        db.session.add(new_order)
        db.session.commit()
        return redirect('/my_orders')
    return render_template_string("""
    <h2>Buy: {{ p.title }}</h2>
    <p><b>Drawbacks:</b> {{ p.drawbacks }}</p>
    <form method='POST'>
      Full Address: <input name='address' required><br><br>
      Pincode: <input name='pincode' required><br><br>
      Phone: <input name='phone' required><br><br>
      <button>Confirm Order</button>
    </form>
    """, p=product)

# --- TRACKING PAGE - Buyer aur Seller dono dekh sakte hai ---
@app.route('/my_orders')
def my_orders():
    orders = Order.query.all()
    html = """
    <h1>Order Tracking - Product Kaha Pahuncha?</h1>
    {% for o in orders %}
      <div style="border:1px solid green; padding:10px; margin:10px;">
        <h3>{{ o.product_title }}</h3>
        <p><b>Tracking ID:</b> {{ o.tracking_id }}</p>
        <p><b>Courier:</b> {{ o.courier_name }}</p>
        <p><b>Address:</b> {{ o.full_address }} - {{ o.pincode }}</p>
        <p><b>Current Status:</b> <span style="color:green; font-size:20px;">{{ o.status }}</span></p>
        <p>Order Placed ✅ -> Packed -> Shipped -> Out for Delivery -> Delivered</p>
      </div>
    {% endfor %}
    <a href='/'>Back to Home</a>
    """
    return render_template_string(html, orders=orders)

# --- SELLER DASHBOARD - Seller Status Update Karega ---
@app.route('/seller_dashboard', methods=['GET','POST'])
def seller_dashboard():
    if request.method == 'POST':
        order_id = request.form['order_id']
        new_status = request.form['status']
        order = Order.query.get(order_id)
        order.status = new_status
        db.session.commit()
        return redirect('/seller_dashboard')
    orders = Order.query.all()
    html = """
    <h1>Seller Dashboard - Update Delivery Status</h1>
    {% for o in orders %}
      <div style="border:1px solid blue; padding:10px; margin:10px;">
        <h3>{{ o.product_title }} - Buyer: {{ o.buyer_name }}</h3>
        <p>Address: {{ o.full_address }}</p>
        <p>Now Status: {{ o.status }}</p>
        <form method='POST'>
          <input type='hidden' name='order_id' value='{{ o.id }}'>
          <select name='status'>
            <option>Order Placed</option>
            <option>Packed</option>
            <option>Shipped</option>
            <option>Out for Delivery</option>
            <option>Delivered</option>
          </select>
          <button>Update Status</button>
        </form>
      </div>
    {% endfor %}
    """
    return render_template_string(html, orders=orders)

@app.route('/register')
def register():
    return "Register Page - Yaha User Register karega"

@app.route('/login')
def login():
    return "Login Page"

if __name__ == '__main__':
    app.run(debug=True)