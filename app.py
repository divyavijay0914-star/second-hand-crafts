import os, sqlite3, random
from flask import Flask, request, redirect, session, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "craft-secret"
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

STYLE = """<style>body{font-family:Arial;background:#fff5f7;margin:0}
.top{background:#e91e63;color:#fff;padding:15px;text-align:center}
.top a{color:#fff;margin:0 10px;text-decoration:none;font-weight:bold}
.card{background:#fff;border-radius:12px;padding:12px;margin:12px;box-shadow:0 2px 8px #ddd;text-align:center}
.card img{width:100%;max-height:220px;object-fit:cover;border-radius:10px}
.btn{background:#e91e63;color:#fff;padding:10px 18px;border-radius:20px;border:none;text-decoration:none;display:inline-block}
input,select{width:90%;padding:10px;margin:6px;border:1px solid #ddd;border-radius:8px}
.step{padding:8px;margin:5px;border-radius:8px;background:#eee}
.done{background:#c8e6c9}
</style>"""

def db():
    con = sqlite3.connect("craft.db")
    con.execute("CREATE TABLE IF NOT EXISTS users(name TEXT, phone TEXT PRIMARY KEY, pass TEXT, role TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, price TEXT, desc TEXT, seller TEXT, category TEXT, photo TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT, item_title TEXT, price TEXT, shipping TEXT, total TEXT, buyer_name TEXT, address TEXT, pincode TEXT, status TEXT, seller TEXT, payment TEXT)")
    if con.execute("SELECT count(*) FROM items").fetchone()[0]==0:
        con.execute("INSERT INTO items(title,price,desc,seller,category,photo) VALUES('Smart Watch','999','New style smart watch, best quality','Ankita','Electronics','https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=500')")
        con.execute("INSERT INTO items(title,price,desc,seller,category,photo) VALUES('Handmade Bag','499','Beautiful handmade bag for daily use','Divya','Fashion','https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=500')")
        con.execute("INSERT INTO items(title,price,desc,seller,category,photo) VALUES('Wooden Showpiece','299','Strong and beautiful showpiece for home','Ankita','Home Decor','https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=500')")
    con.commit()
    return con

def header():
    u = session.get('user','')
    return f"<div class='top'><h2>CraftKart - Buy Direct From Seller</h2><a href='/'>Home</a> <a href='/myorders'>My Orders</a> <a href='/post'>Sell Item</a> <a href='/track'>Track Order</a> <a href='/logout'>Logout ({u})</a></div>"

@app.route('/')
def home():
    con=db(); q=request.args.get('q','')
    items=con.execute("SELECT * FROM items WHERE title LIKE ? ORDER BY id DESC",('%'+q+'%',)).fetchall(); con.close()
    h="<form style='text-align:center'><input name='q' placeholder='Search items...'><button class='btn'>Search</button></form>"
    for i in items:
        h+=f"<div class='card'><img src='{i[6]}'><h3>{i[1]} - Rs {i[2]}</h3><p>{i[3]}</p><p>Seller: {i[4]} | Category: {i[5]}</p><a class='btn' href='/item/{i[0]}'>View Details</a></div>"
    if not items: h+="<p style='text-align:center'>No items found</p>"
    return f"<html><head>{STYLE}</head><body>{header()}{h}</body></html>"

@app.route('/item/<int:item_id>')
def item_detail(item_id):
    con=db(); i=con.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone(); con.close()
    if not i: return "Item not found <a href='/'>Home</a>"
    img=f"<img src='{i[6]}' style='width:100%;border-radius:12px;max-height:300px;object-fit:cover'>" if i[6] else "<div style='background:#ffe0e6;padding:50px;text-align:center'>No Photo</div>"
    # Delete button only for owner
    del_btn = f"<br><br><a class='btn' style='background:red' href='/delete/{i[0]}'>Delete My Item</a>" if session.get('user')==i[4] else ""
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>Item Details</h2></div><div class='card'>{img}<h2>{i[1]}</h2><h3 style='color:#ff6b35'>Price: Rs {i[2]}</h3><p>{i[3]}</p><p>Seller: {i[4]} | Category: {i[5]}</p><a class='btn' href='/buy/{i[0]}'>Buy Now</a>{del_btn}</div></body></html>"

@app.route('/delete/<int:item_id>')
def delete_item(item_id):
    con=db(); con.execute("DELETE FROM items WHERE id=?",(item_id,)); con.commit(); con.close()
    return redirect('/')

@app.route('/buy/<int:item_id>', methods=['GET','POST'])
def buy(item_id):
    con=db(); i=con.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone(); con.close()
    if not i: return "Item not found"
    if request.method=='POST':
        oid="SHC"+str(random.randint(1000,9999))
        total=str(int(i[2])+50)
        payment=request.form.get('payment','Cash on Delivery (COD)')
        con=db(); con.execute("INSERT INTO orders(order_id,item_title,price,shipping,total,buyer_name,address,pincode,status,seller,payment) VALUES(?,?,?,?,?,?,?,?,?,?,?)",(oid,i[1],i[2],'50',total,request.form['name'],request.form['address'],request.form['pincode'],'Placed',i[4],payment)); con.commit(); con.close()
        return f"<html><head>{STYLE}</head><body><div class='top'><h2>Order Placed!</h2></div><div class='card'><h2>Order Successful!</h2><p>Order ID: {oid}</p><p>Payment: {payment}</p><p>Total: Rs {total}</p><a class='btn' href='/track?oid={oid}'>Track Order</a></div></body></html>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>Buy - Shipping Details</h2></div><div class='card'><h3>{i[1]} - Rs {i[2]}</h3><p>Shipping: Rs 50 | Total: Rs {int(i[2])+50}</p><form method='post'><input name='name' placeholder='Your Full Name' required><input name='address' placeholder='Full Address' required><input name='pincode' placeholder='Pincode' required><select name='payment'><option>Cash on Delivery (COD)</option><option>Online Payment - UPI</option></select><button class='btn'>Place Order</button></form></div></body></html>"

@app.route('/track')
def track():
    oid=request.args.get('oid','')
    if not oid: return redirect('/')
    con=db(); o=con.execute("SELECT * FROM orders WHERE order_id=?",(oid,)).fetchone(); con.close()
    if not o: return f"<h2 style='text-align:center;font-family:Arial'>Order {oid} not found <br><a href='/'>Home</a></h2>"
    steps=["Placed","Packed","Shipped","Delivered"]
    cur=steps.index(o[9]) if o[9] in steps else 0
    html=""
    for idx,s in enumerate(steps):
        cls="done" if idx<=cur else ""
        tick="✅ " if idx<=cur else "⏳ "
        html+=f"<div class='step {cls}'>{tick}{s}</div>"
    return f"<html><head>{STYLE}</head><body>{header()}<div class='card'><h2>Tracking - {oid}</h2><h3>{o[2]}</h3><p>Total: Rs {o[5]} | Payment: {o[11] if len(o)>11 else 'COD'}</p>{html}</div></body></html>"

@app.route('/myorders')
def myorders():
    if 'user' not in session: return redirect('/login')
    con=db(); orders=con.execute("SELECT * FROM orders WHERE buyer_name=? ORDER BY id DESC",(session['user'],)).fetchall(); con.close()
    h=""
    for o in orders:
        h+=f"<div class='card'><h3>{o[2]} - Rs {o[5]}</h3><p>Order ID: {o[1]} | Status: <b>{o[9]}</b></p><a class='btn' href='/track?oid={o[1]}'>Track Order</a></div>"
    if not h: h="<p style='text-align:center'>No orders yet</p>"
    return f"<html><head>{STYLE}</head><body>{header()}<h2 style='text-align:center'>My Orders</h2>{h}</body></html>"

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        con=db()
        try: con.execute("INSERT INTO users VALUES(?,?,?,?)",(request.form['name'],request.form['phone'],request.form['pass'],request.form['role'])); con.commit()
        except: return "This phone is already registered! <a href='/login'>Login</a>"
        con.close(); session['user']=request.form['name']; return redirect('/')
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>Register</h2></div><div class='card'><form method='post'><input name='name' placeholder='Your Name' required><input name='phone' placeholder='Phone Number' required><input type='password' name='pass' placeholder='Password' required><select name='role'><option value='Customer'>I am a Customer - I want to Buy</option><option value='Seller'>I am a Seller - I want to Sell</option></select><button class='btn'>Register</button></form><p>Free, 30 sec only</p></div></body></html>"

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        con=db(); u=con.execute("SELECT * FROM users WHERE phone=? AND pass=?",(request.form['phone'],request.form['pass'])).fetchone(); con.close()
        if u: session['user']=u[0]; return redirect('/')
        return "Wrong Phone / Password! <a href='/login'>Try Again</a>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>Login</h2></div><div class='card'><form method='post'><input name='phone' placeholder='Phone Number' required><input type='password' name='pass' placeholder='Password' required><button class='btn'>Login</button></form></div></body></html>"

@app.route('/post', methods=['GET','POST'])
def post():
    if 'user' not in session: return redirect('/login')
    if request.method=='POST':
        file=request.files.get('photo_file'); photo_url=request.form['photo']
        if file and file.filename!='':
            fn=secure_filename(file.filename); file.save(os.path.join(app.config['UPLOAD_FOLDER'],fn)); photo_url='/static/uploads/'+fn
        con=db(); con.execute("INSERT INTO items(title,price,desc,seller,category,photo) VALUES(?,?,?,?,?,?)",(request.form['title'],request.form['price'],request.form['desc'],session['user'],request.form['category'],photo_url)); con.commit(); con.close(); return redirect('/')
    return f"<html><head>{STYLE}</head><body>{header()}<div class='card'><h2>Post Your Item</h2><form method='post' enctype='multipart/form-data'><input name='title' placeholder='Item Name' required><input name='price' placeholder='Price' required><input name='desc' placeholder='Description' required><input name='category' placeholder='Category - Electronics / Fashion'><p>Upload Photo Directly:</p><input type='file' name='photo_file'><p>OR Paste Photo Link (Optional):</p><input name='photo' placeholder='Photo Link'><button class='btn'>Post Item</button></form></div></body></html>"

@app.route('/logout')
def logout():
    session.clear(); return redirect('/')

@app.route('/static/uploads/<f>')
def up(f): return send_from_directory(UPLOAD_FOLDER,f)

if __name__=='__main__':
    app.run(host='0.0.0.0', port=10000)
