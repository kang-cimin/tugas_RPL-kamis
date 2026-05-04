from flask import Flask, render_template, request, redirect, session
from markupsafe import escape
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret123'

 
menu = [
    {"id": 1, "name": "Nasi Goreng", "harga": 10000},
    {"id": 2, "name": "Mie Goreng", "harga": 10000},
    {"id": 3, "name": "Es Teh", "harga": 3000},
    {"id": 4, "name": "Es Teh Manis", "harga": 5000},
    {"id": 5, "name": "Es Teh Hangat", "harga": 7000},
] 
orders = []
pembeli_counter = 1

#route untuk menu
@app.route('/menu')
def menu_page():
    last_order = session.get('last_order',{})
    return render_template("menu.html", data_menu=menu, last_order=last_order)

#route untuk statistic
@app.route('/statistic')
def statistic():
    return render_template("statistic.html")

#route untuk checkout
@app.route('/checkout',methods=['POST'])
def checkout_page():

    session['last_order'] = request.form

    total = 0 
    pesanan = []

    for item in menu:
        jumlah = int(request.form.get(f'jumlah_{item["id"]}') or 0)
        if jumlah > 0:
            subtotal = jumlah * item['harga']
            total += subtotal

            pesanan.append({
                "nama": item['name'],
                "jumlah": jumlah,
                "subtotal": subtotal
            })
    if not pesanan:
        return "Tidak ada pesanan"
    return render_template("checkout.html", pesanan=pesanan, total=total)

@app.route('/detail/<int:index>')
def detail(index):
    if index >= len(orders):
        return "Data tidak ditemukan"

    order = orders[index]

    return render_template("detail.html", order=order)
    
#route untuk bayar
@app.route('/bayar',methods=['POST'])
def bayar():
    global pembeli_counter

    metode = request.form.get('metode_pembayaran')
    nama = request.form.get('nama_pembeli')

    if not nama:
        nama = f"pembeli {pembeli_counter}"
        pembeli_counter += 1

    last_order = session.get('last_order',{})

    pesanan = []
    total = 0 

    for item in menu:
        jumlah = int(last_order.get(f'jumlah_{item["id"]}') or 0)

        if jumlah > 0: 
            subtotal = jumlah * item['harga']
            total += subtotal
            
            pesanan.append({
                "nama": item['name'],
                "jumlah": jumlah,
                "subtotal": subtotal
            })

    if metode == 'cash':
        orders.append({
            "nama_pembeli": nama,
            "metode": "cash",
            "status": "paid",
            "total": total,
            "items": pesanan,
            "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        session.pop('last_order', None)

        return render_template('cash.html')

    elif metode == 'qris':
        session['pending_order'] = {
            "nama_pembeli": nama,
            "items": pesanan,
            "total": total,
        }

    return redirect('/qris')
#route untuk bayar

#route untuk qris
@app.route('/qris')
def qris_page():
    data = session.get('pending_order')

    if not data:
        return "Tidak ada transaksi!"
    return render_template("qris.html", data=data)

#route untuk qris_sukses
@app.route('/qris-success', methods=['POST'])
def qris_sukses():

    data = session.get('pending_order')

    if not data:
        return 'Tidak ada transaksi!'
    
    orders.append({
        "nama_pembeli": data["nama_pembeli"],
        "items": data["items"],
        "total": data['total'],
        "status": "paid",
        "metode": "qris",
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    #hapus session
    session.pop('pending_order', None)
    session.pop('last_order', None)

    return redirect('/dashboard')

#route untuk login
@app.route('/',methods=['GET','POST'])
def login():

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == "admin" and password == "admin":
            session['username'] = username
            return redirect('/dashboard')

        return render_template("login.html", error="username atau password salah")
    return render_template("login.html")

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/')

    total_pemasukan = sum(order["total"] for order in orders)
    today = datetime.now().strftime("%Y-%m-%d")

    total_hari_ini = 0
    jumlah_hari_ini = 0

    for order in orders:
        if order["waktu"].startswith(today):
            total_hari_ini += order["total"]
            jumlah_hari_ini += 1

    return render_template("dashboard.html", 
    orders=orders,
    total_pemasukan=total_pemasukan,
    total_hari_ini=total_hari_ini,
    jumlah_hari_ini=jumlah_hari_ini)

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/contact')
def contact():
    return render_template("contact.html")
    
#route untuk profile
@app.route('/profile', methods=['GET'])
@app.route('/profile/<int:nilai>', methods=['GET'])
def profile_name(nilai=None):
    if nilai is None:
        return "<h1>Home</h1>"
    else:
        nilai = nilai + 100
        return "<h1>Hello %s!</h1>" % nilai

@app.route('/htmlescape/<code>')
def htmlescape(code):
    return "<h1>%s</h1>" % escape(code)

if __name__ == "__main__":
    app.run(debug=True, port=5001)