from flask import Flask, request, redirect, session
import sqlite3, os, random

app = Flask(__name__)
app.secret_key = "second-hand-crafts-secret"

def db():
    c = sqlite3.connect("crafts.db")
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, phone TEXT UNIQUE, pass TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, title TEXT, price TEXT, desc TEXT, seller TEXT, category TEXT, photo TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, order_id TEXT, item_title TEXT, price TEXT, shipping TEXT, total TEXT, buyer_name TEXT, address TEXT, pincode TEXT, status TEXT, seller TEXT)")
    if c.execute("SELECT count(*) FROM items").fetchone()[0]==0:
        c.execute("INSERT INTO items (title,price,desc,seller,category,photo) VALUES (?,?,?,?,?,?)", ("Handmade Flower Pot","199","Ekdam naya jaisa, handmade. Ghar ko sundar banayega.","Divya","Pot",""))
        c.execute("INSERT INTO items (title,price,desc,seller,category,photo) VALUES (?,?,?,?,?,?)", ("Diwali Diya Set - 6 pcs","149","Bilkul naya, festival ke liye best. 6 pcs set.","Divya","Diya",""))
        c.execute("INSERT INTO items (title,price,desc,seller,category,photo) VALUES (?,?,?,?,?,?)", ("Jute Basket","299","Strong aur sundar, ghar ke liye best.","Divya","Basket",""))
        c.commit()
    return c

STYLE = """<meta name='viewport' content='width=device-width, initial-scale=1'>
<style>
body{font-family:Arial;background:#fff7ed;margin:0;padding-bottom:20px}
.top{background:#ff6b35;color:white;padding:18px;text-align:center}
.top h1{margin:0;font-size:26px}
.search{background:white;margin:12px;padding:10px;border-radius:12px;display:flex;gap:5px}
.search input{flex:1;border:1px solid #ddd;padding:11px;border-radius:8px}
.search button{background:#ff6b35;color:white;border:none;padding:11px 15px;border-radius:8px;font-weight:bold}
.cats{display:flex;gap:8px;overflow:auto;padding:0 12px}
.cats a{background:white;padding:8px 14px;border-radius:20px;text-decoration:none;color:#333;border:1px solid #ddd;white-space:nowrap}
.cats a.active{background:#ff6b35;color:white}
.card{background:white;margin:12px;padding:14px;border-radius:14px;box-shadow:0 2px 8px #ddd}
.card img{width:100%;border-radius:10px;max-height:220px;object-fit:cover}
input,textarea,select{width:92%;padding:12px;margin:7px;border:1px solid #ddd;border-radius:10px}
.btn{background:#ff6b35;color:white;padding:13px;border:none;border-radius:10px;width:96%;font-weight:bold;font-size:16px}
.btn2{display:block;background:white;color:#ff6b35;border:2px solid #ff6b35;padding:12px;text-align:center;border-radius:10px;text-decoration:none;margin:10px;font-weight:bold}
.buy{display:block;background:#25D366;color:white;text-align:center;padding:12px;border-radius:10px;text-decoration:none;font-weight:bold;margin-top:8px}
.track-box{background:white;margin:12px;padding:15px;border-radius:14px}
.step{padding:8px;border-left:4px solid #ddd;margin:5px 0}
.step.done{border-color:green;color:green;font-weight:bold}
a{color:#ff6b35;text-decoration:none}
</style>"""

@app.route('/')
def home():
    q = request.args.get('q','').lower()
    cat = request.args.get('cat','All')
    con=db(); items=con.execute("SELECT * FROM items ORDER BY id DESC").fetchall(); con.close()
    user=session.get('user','')
    cards=""
    for i in items:
        if q and q not in (i[1]+i[3]).lower(): continue
        if cat!='All' and i[5]!=cat: continue
        img=f"<img src='{i[6]}'>" if i[6] else "<div style='background:#ffe8d6;padding:30px;text-align:center;font-size:40px;border-radius:10px'>🎨</div>"
        cards+=f"<div class='card'><a href='/item/{i[0]}'>{img}<h3 style='margin:8px 0;color:#333'>{i[1]} - Rs {i[2]}</h3></a><p>{i[3][:80]}...</p><p>🏷️ {i[5]} | 👤 Seller: {i[4]}</p><a class='buy' href='/item/{i[0]}'>👀 Details Dekho</a></div>"
    if not cards: cards="<p style='text-align:center;padding:20px'>Koi item nahi mila 😔</p>"
    login_part=f"<p style='text-align:center'>Namaste, <b>{user}</b> | <a href='/logout'>Logout</a> | <a href='/myorders'>📦 Mere Orders</a></p><a class='btn2' href='/post'>➕ Apna Item Post Karo</a>" if user else "<a class='btn2' href='/register'>✨ Register Karo</a><a class='btn2' href='/login'>🔑 Login Karo</a>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h1>🛍️ Second Hand Crafts</h1><p>Saste me Sundar Crafts - Direct Seller se</p></div>{login_part}<form class='search' method='get'><input name='q' placeholder='🔍 Search - Pot, Diya...' value='{q}'><button>Search</button></form><div class='cats'><a href='/?cat=All' class='{'active' if cat=='All' else ''}'>Sab</a><a href='/?cat=Pot' class='{'active' if cat=='Pot' else ''}'>🏺 Pot</a><a href='/?cat=Diya' class='{'active' if cat=='Diya' else ''}'>🪔 Diya</a><a href='/?cat=Basket' class='{'active' if cat=='Basket' else ''}'>🧺 Basket</a><a href='/?cat=Other' class='{'active' if cat=='Other' else ''}'>✨ Other</a></div><h3 style='padding:0 12px'>Latest Items:</h3>{cards}<div class='track-box'><h3>📍 Order Track Karo</h3><form method='get' action='/track'><input name='oid' placeholder='Order ID daalo - jaise SHC1234' required><button class='btn'>Track Karo</button></form></div><p style='text-align:center;color:#888'>Made with ❤️ in India | Number Hide Hai - Safe Hai</p></body></html>"

@app.route('/item/<int:item_id>')
def item_detail(item_id):
    con=db(); i=con.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone(); con.close()
    if not i: return "Item nahi mila <a href='/'>Home</a>"
    img=f"<img src='{i[6]}' style='width:100%;border-radius:12px;max-height:300px;object-fit:cover'>" if i[6] else "<div style='background:#ffe8d6;padding:50px;text-align:center;font-size:60px;border-radius:12px'>🎨</div>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>📦 Item Details</h2></div><div class='card'>{img}<h2>{i[1]}</h2><h3 style='color:#ff6b35'>Price: Rs {i[2]} + Shipping Rs 50 = Total Rs {int(i[2])+50}</h3><p><b>Description:</b><br>{i[3]}</p><p>🏷️ Category: {i[5]}<br>👤 Seller: {i[4]}<br>🚚 Delivery: 3-5 din me<br>🔒 Seller ka number hide hai - safe hai</p><a class='buy' href='/buy/{i[0]}'>🛒 Abhi Buy Karo</a><br><a href='/'>⬅ Back to Home</a></div></body></html>"

@app.route('/buy/<int:item_id>', methods=['GET','POST'])
def buy(item_id):
    con=db(); i=con.execute("SELECT * FROM items WHERE id=?",(item_id,)).fetchone(); con.close()
    if not i: return "Item nahi mila"
    if request.method=='POST':
        oid="SHC"+str(random.randint(1000,9999))
        total=str(int(i[2])+50)
        con=db(); con.execute("INSERT INTO orders (order_id,item_title,price,shipping,total,buyer_name,address,pincode,status,seller) VALUES (?,?,?,?,?,?,?,?,?,?)",(oid,i[1],i[2],"50",total,request.form['name'],request.form['address'],request.form['pincode'],"Placed",i[4])); con.commit(); con.close()
        return f"<html><head>{STYLE}</head><body><div class='top'><h2>🎉 Order Ho Gaya!</h2></div><div class='card' style='text-align:center'><h2>Order ID: {oid}</h2><p>{i[1]} - Total Rs {total}</p><p>Is Order ID ko sambhal ke rakho.</p><a class='btn2' href='/track?oid={oid}'>📍 Abhi Track Karo</a><a class='btn2' href='/'>Home pe Jao</a></div></body></html>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>🛒 Buy - Shipping Details</h2></div><div class='card'><h3>{i[1]} - Rs {i[2]}</h3><p>🚚 Shipping Charge: Rs 50<br>💰 <b>Total: Rs {int(i[2])+50}</b><br>📦 Delivery: 3-5 din</p><form method='post'><input name='name' placeholder='Tumhara Naam' required><textarea name='address' placeholder='Poora Address - Ghar, Gali, City' required></textarea><input name='pincode' placeholder='Pincode' required><button class='btn'>Order Confirm Karo - Cash on Delivery</button></form><p style='font-size:12px;color:#888'>Note: Tumhara number seller ko nahi dikhega. Sirf Order ID se tracking hogi.</p></div><p style='text-align:center'><a href='/'>Back</a></p></body></html>"

@app.route('/track')
def track():
    oid=request.args.get('oid','')
    if not oid: return redirect('/')
    con=db(); o=con.execute("SELECT * FROM orders WHERE order_id=?",(oid,)).fetchone(); con.close()
    if not o: return f"<h2 style='text-align:center;font-family:Arial'>Order {oid} nahi mila 😔<br><a href='/'>Home</a></h2>"
    # o = id,order_id,item_title,price,shipping,total,buyer,address,pincode,status,seller
    steps=["Placed","Packed","Shipped","Delivered"]
    cur=steps.index(o[9]) if o[9] in steps else 0
    html=""
    for idx,s in enumerate(steps):
        cls="done" if idx<=cur else ""
        tick="✅" if idx<=cur else "⏳"
        html+=f"<div class='step {cls}'>{tick} {s}</div>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>📍 Tracking - {oid}</h2></div><div class='track-box'><h3>{o[2]}</h3><p>💰 Total: Rs {o[5]} | 🚚 Delivery: 3-5 din<br>📦 Address: {o[7]}, {o[8]}</p><h3>Status:</h3>{html}<p>Current Status: <b>{o[9]}</b></p><p style='color:#888'>Seller ka number hide hai, isliye tracking yahin se hogi.</p></div><p style='text-align:center'><a href='/'>Home</a></p></body></html>"

@app.route('/myorders')
def myorders():
    if 'user' not in session: return redirect('/login')
    con=db(); orders=con.execute("SELECT * FROM orders WHERE buyer_name=? ORDER BY id DESC",(session['user'],)).fetchall(); con.close()
    h=""
    for o in orders: h+=f"<div class='card'><h3>{o[2]} - Rs {o[5]}</h3><p>Order ID: {o[1]} | Status: <b>{o[9]}</b></p><a href='/track?oid={o[1]}'>Track Karo</a></div>"
    if not h: h="<p style='text-align:center'>Abhi koi order nahi hai</p>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>📦 Mere Orders</h2></div>{h}<p style='text-align:center'><a href='/'>Home</a></p></body></html>"

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        con=db()
        try: con.execute("INSERT INTO users (name,phone,pass) VALUES (?,?,?)",(request.form['name'],request.form['phone'],request.form['pass'])); con.commit()
        except: return "Ye phone pehle se hai! <a href='/login'>Login karo</a>"
        con.close(); session['user']=request.form['name']; return redirect('/')
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>✨ Register Karo</h2><p>Free hai, 30 sec me</p></div><form method='post' style='padding:15px;text-align:center;background:white;margin:12px;border-radius:14px'><input name='name' placeholder='Apna Naam' required><input name='phone' placeholder='Phone Number' required><input type='password' name='pass' placeholder='Password' required><button class='btn'>Register Ho Jao</button><p>Pehele se hai? <a href='/login'>Login</a></p></form><p style='text-align:center'><a href='/'>Back</a></p></body></html>"

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        con=db(); u=con.execute("SELECT * FROM users WHERE phone=? AND pass=?",(request.form['phone'],request.form['pass'])).fetchone(); con.close()
        if u: session['user']=u[1]; return redirect('/')
        return "Galat Phone / Password! <a href='/login'>Fir try karo</a>"
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>🔑 Login Karo</h2></div><form method='post' style='padding:15px;text-align:center;background:white;margin:12px;border-radius:14px'><input name='phone' placeholder='Phone Number' required><input type='password' name='pass' placeholder='Password' required><button class='btn'>Login Karo</button><p>Naya ho? <a href='/register'>Register</a></p></form><p style='text-align:center'><a href='/'>Back</a></p></body></html>"

@app.route('/post', methods=['GET','POST'])
def post():
    if 'user' not in session: return redirect('/login')
    if request.method=='POST':
        con=db(); con.execute("INSERT INTO items (title,price,desc,seller,category,photo) VALUES (?,?,?,?,?,?)",(request.form['title'],request.form['price'],request.form['desc'],session['user'],request.form['category'],request.form['photo'])); con.commit(); con.close(); return redirect('/')
    return f"<html><head>{STYLE}</head><body><div class='top'><h2>➕ Apna Item Post Karo</h2></div><form method='post' style='padding:15px;text-align:center;background:white;margin:12px;border-radius:14px'><input name='title' placeholder='Item ka Naam' required><input name='price' placeholder='Price - jaise 199' required><select name='category'><option>Pot</option><option>Diya</option><option>Basket</option><option>Other</option></select><input name='photo' placeholder='Photo ka Link (agar ho toh)'><textarea name='desc' placeholder='Item ke baare me poora likho - kitna purana, koi kharabi hai kya?'></textarea><button class='btn'>Post Kar Do</button></form><p style='text-align:center'><a href='/'>Back</a></p></body></html>"

@app.route('/logout')
def logout():
    session.clear(); return redirect('/')

if __name__=='__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT",10000)))
