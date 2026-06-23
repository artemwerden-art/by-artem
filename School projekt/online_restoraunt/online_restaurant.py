from flask import Flask, render_template, request, redirect, url_for, flash, session
from online_restaurant_db import Database
from functools import wraps

app = Flask(__name__)
app.secret_key = 'cyberpunk_2077_secret_key_neon_nights'
db = Database('database.db')

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Access denied. Please login first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/menu')
def menu():
    menu_items = db.get_all_menu_items()
    return render_template('menu.html', menu_items=menu_items)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        if db.get_user_by_username(username):
            flash('Username already exists in the matrix.', 'error')
            return redirect(url_for('register'))
        
        db.add_user(username, password, email)
        flash('Registration successful! Welcome to Night City.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = db.get_user_by_username(username)
        if user and user[2] == password:
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[3]
            flash('Access granted. Welcome to the network.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials. Access denied.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Disconnected from the network.', 'info')
    return redirect(url_for('index'))

@app.route('/create_order', methods=['GET', 'POST'])
@login_required
def create_order():
    if request.method == 'POST':
        item_id = request.form['item_id']
        quantity = int(request.form['quantity'])
        special_instructions = request.form.get('special_instructions', '')
        
        item = db.get_menu_item(item_id)
        if item:
            total_price = float(item[2]) * quantity
            order_id = db.create_order(
                session['user_id'], 
                item_id, 
                quantity, 
                total_price, 
                special_instructions
            )
            flash(f'Order #{order_id} confirmed. Processing...', 'success')
            return redirect(url_for('my_orders'))
    
    menu_items = db.get_all_menu_items()
    return render_template('create_order.html', menu_items=menu_items)

@app.route('/my_orders')
@login_required
def my_orders():
    orders = db.get_user_orders(session['user_id'])
    return render_template('my_orders.html', orders=orders)

@app.route('/order/<int:order_id>')
@login_required
def my_order(order_id):
    order = db.get_order(order_id)
    if order and order[1] == session['user_id']:
        return render_template('my_order.html', order=order)
    flash('Order not found in the network.', 'error')
    return redirect(url_for('my_orders'))

@app.route('/reservation', methods=['GET', 'POST'])
@login_required
def reservation():
    if request.method == 'POST':
        date = request.form['date']
        time = request.form['time']
        guests = request.form['guests']
        special_requests = request.form.get('special_requests', '')
        
        reservation_id = db.create_reservation(
            session['user_id'],
            date,
            time,
            guests,
            special_requests
        )
        flash('Reservation confirmed. See you in Night City.', 'success')
        return redirect(url_for('my_orders'))
    
    return render_template('reservation.html')

@app.route('/vines')
def vines():
    vines_list = db.get_all_vines()
    return render_template('vines.html', vines=vines_list)

@app.route('/admin/add_position', methods=['GET', 'POST'])
@admin_required
def add_position():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category = request.form['category']
        image_url = request.form.get('image_url', '')
        
        db.add_menu_item(name, description, price, category, image_url)
        flash('New item added to the menu matrix.', 'success')
        return redirect(url_for('menu'))
    
    return render_template('add_position.html')

@app.route('/admin/edit_position/<int:item_id>', methods=['GET', 'POST'])
@admin_required
def edit_position(item_id):
    item = db.get_menu_item(item_id)
    if not item:
        flash('Item not found in the database.', 'error')
        return redirect(url_for('menu'))
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category = request.form['category']
        image_url = request.form.get('image_url', '')
        
        db.update_menu_item(item_id, name, description, price, category, image_url)
        flash('Menu item updated in the matrix.', 'success')
        return redirect(url_for('menu'))
    
    return render_template('edit_position.html', item=item)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)