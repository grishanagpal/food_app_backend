from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import JWTError, jwt
import sqlite3
from fastapi.middleware.cors import CORSMiddleware

pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")

conn = sqlite3.connect("users.db",check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Accounts (
    username TEXT PRIMARY KEY,
    password TEXT,
    Email TEXT,
    Phone_no INT,
    Address TEXT
)""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Items (
    Item_Id INTEGER PRIMARY KEY,
    Name TEXT,
    Price INT,
    Category TEXT,
    Availability TEXT
)""")


menu_items = [

    # ================= BREAKFAST =================

    ("Masala Dosa", 149, "Breakfast", "Yes"),
    ("Plain Dosa", 119, "Breakfast", "Yes"),
    ("Idli Sambar", 99, "Breakfast", "Yes"),
    ("Poha", 79, "Breakfast", "Yes"),
    ("Aloo Paratha", 129, "Breakfast", "Yes"),
    ("Pancakes", 179, "Breakfast", "Yes"),
    ("French Toast", 159, "Breakfast", "Yes"),

    # ================= PIZZA =================

    ("Margherita Pizza", 299, "Pizza", "Yes"),
    ("Farmhouse Pizza", 399, "Pizza", "Yes"),
    ("Cheese Burst Pizza", 499, "Pizza", "Yes"),
    ("Veggie Supreme Pizza", 449, "Pizza", "Yes"),
    ("Pepperoni Pizza", 549, "Pizza", "Yes"),

    # ================= BURGERS =================

    ("Veg Burger", 149, "Burger", "Yes"),
    ("Chicken Burger", 199, "Burger", "Yes"),
    ("Paneer Burger", 179, "Burger", "Yes"),
    ("Cheese Burger", 229, "Burger", "Yes"),

    # ================= SNACKS =================

    ("French Fries", 99, "Snacks", "Yes"),
    ("Peri Peri Fries", 129, "Snacks", "Yes"),
    ("Garlic Bread", 159, "Snacks", "Yes"),
    ("Nachos", 179, "Snacks", "Yes"),
    ("Onion Rings", 149, "Snacks", "Yes"),

    # ================= PASTA =================

    ("White Sauce Pasta", 249, "Pasta", "Yes"),
    ("Red Sauce Pasta", 229, "Pasta", "Yes"),
    ("Mac & Cheese Pasta", 279, "Pasta", "Yes"),
    ("Pink Sauce Pasta", 259, "Pasta", "Yes"),

    # ================= MOMOS =================

    ("Veg Momos", 119, "Momos", "Yes"),
    ("Chicken Momos", 149, "Momos", "Yes"),
    ("Tandoori Momos", 179, "Momos", "Yes"),
        ("Cheese Momos", 199, "Momos", "Yes"),

    # ================= CHINESE =================

    ("Hakka Noodles", 199, "Chinese", "Yes"),
    ("Fried Rice", 189, "Chinese", "Yes"),
    ("Manchurian", 179, "Chinese", "Yes"),
    ("Chilli Paneer", 249, "Chinese", "Yes"),

    # ================= INDIAN =================

    ("Butter Chicken", 349, "Indian", "Yes"),
    ("Paneer Butter Masala", 299, "Indian", "Yes"),
    ("Dal Makhani", 249, "Indian", "Yes"),
    ("Shahi Paneer", 319, "Indian", "Yes"),

    # ================= BREAD =================

    ("Butter Naan", 49, "Bread", "Yes"),
    ("Garlic Naan", 69, "Bread", "Yes"),
    ("Tandoori Roti", 39, "Bread", "Yes"),

    # ================= WRAPS =================

    ("Paneer Wrap", 189, "Wraps", "Yes"),
    ("Chicken Wrap", 219, "Wraps", "Yes"),
    ("Mexican Wrap", 229, "Wraps", "Yes"),

    # ================= SANDWICH =================

    ("Veg Sandwich", 129, "Sandwich", "Yes"),
    ("Grilled Sandwich", 169, "Sandwich", "Yes"),
    ("Club Sandwich", 219, "Sandwich", "Yes"),

    # ================= SALADS =================

    ("Caesar Salad", 199, "Salad", "Yes"),
    ("Greek Salad", 229, "Salad", "Yes"),

    # ================= DESSERTS =================

    ("Chocolate Brownie", 139, "Dessert", "Yes"),
    ("Cheesecake", 199, "Dessert", "Yes"),
    ("Ice Cream Sundae", 159, "Dessert", "Yes"),
    ("Red Velvet Pastry", 149, "Dessert", "Yes"),
    ("Chocolate Lava Cake", 179, "Dessert", "Yes"),
    ("Tiramisu", 249, "Dessert", "Yes"),

    # ================= BEVERAGES =================

    ("Cold Coffee", 129, "Beverage", "Yes"),
    ("Chocolate Shake", 149, "Beverage", "Yes"),
    ("Oreo Shake", 169, "Beverage", "Yes"),
    ("Mango Smoothie", 189, "Beverage", "Yes"),
    ("Strawberry Shake", 159, "Beverage", "Yes"),

    # ================= DRINKS =================

    ("Coke", 49, "Drinks", "Yes"),
    ("Sprite", 49, "Drinks", "Yes"),
    ("Fanta", 49, "Drinks", "Yes"),
    ("Lemon Soda", 79, "Drinks", "Yes"),
]
# 🔥 AUTO INSERT MENU ONLY IF TABLE EMPTY

cursor.execute("SELECT COUNT(*) FROM Items")

count = cursor.fetchone()[0]

if count == 0:

    cursor.executemany(
        """
        INSERT INTO Items (Name, Price, Category, Availability)
        VALUES (?, ?, ?, ?)
        """,
        menu_items
    )

    conn.commit()

    print("✅ Default Menu Added Successfully")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Orders (
    Order_Id INTEGER PRIMARY KEY,
    user_id INTEGER,
    total_price INTEGER,
    Status TEXT,
    DATE DATETIME
)""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Order_item (
    Order_Id INTEGER ,
    Item_id INTEGER,
    Quantity INTEGER
)""")

SECRET_KEY = "secretkey"
ALGORITMH = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # sabko allow (frontend)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class User(BaseModel):
    username: str
    password: str
    Email: str
    Phone_no: int
    Address: str 

class items(BaseModel):
   Name: str
   Price: int
   Category: str
   Availability: str

class OrderItem(BaseModel):
    item_id: int
    quantity: int

class OrderRequest(BaseModel):
    items: list[OrderItem]  

class UpdateStatus(BaseModel):
    order_id: int
    status: str

class CancelOrder(BaseModel):
    order_id: int

class MenuList(BaseModel):
    items: list[items]

# Helper Functions
def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp" : expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITMH)

def verify_token(token: str):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITMH])
        return payload
    except JWTError:
        
        raise HTTPException(status_code=401, detail="Invalid token")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain, hashed):
    
    return pwd_context.verify(plain, hashed)
 
# Routes
@app.post("/signup")
def signup(user: User):
    cursor.execute("SELECT * FROM Accounts WHERE username=?", (user.username,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="User already exists")
    
    hashed = hash_password(user.password)

    cursor.execute(
        "INSERT INTO Accounts (username, password, Email, Phone_no, Address) VALUES (?, ?, ?, ?, ?)",
        (user.username, hashed, user.Email, user.Phone_no, user.Address)
    )
    conn.commit()

    return {"message": "User created successfully"}
      
@app.post("/login")
def login(user: User):
    cursor.execute("SELECT * FROM Accounts WHERE username=?", (user.username,))
    db_user = cursor.fetchone()

    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")
    
    stored_password = db_user[1]

    if not verify_password(user.password, stored_password):
        raise HTTPException(status_code=400, detail="Wrong password")

    token = create_token({"sub": user.username})

    return { "access_token": token, "token_type": "bearer"}

@app.get("/protected")
def protected(token: str):
    verified_token = verify_token(token)
    username = verified_token.get("sub")


    cursor.execute("SELECT * FROM Accounts WHERE username=?", (username,))
    user = cursor.fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return {
        "message": f"Hello {username}",
        "data": {"key": "value", "project": "JWT + SQLite"}
    }

@app.get("/menu")
def menu(token: str):
    verified_token = verify_token(token)

    print("TOKEN RECEIVED:", token)
    print("DECODED:", verified_token)

    if not verified_token:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = verified_token.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")
    
    cursor.execute("SELECT * FROM Items")
    rows = cursor.fetchall()

    menu = []
    for row in rows:
        item = {
            "id": row[0],
            "name": row[1],
            "price": row[2],
            "category": row[3],
            "availability": row[4]
        }
        menu.append(item)

    return {"menu": menu}

@app.post("/menu")
def add_menu(item: items, token: str):
    verified_token = verify_token(token)
    username = verified_token.get("sub")
    if not username:
      raise HTTPException(status_code=401, detail="Invalid user")
    
    cursor.execute(
        "INSERT INTO Items (Name, Price, Category, Availability) VALUES (?, ?, ?, ?)",
        (item.Name, item.Price, item.Category, item.Availability)
    )
    conn.commit()

    return {"message": "Item added successfully"}

@app.post("/menu/bulk")
def add_bulk_menu(data: MenuList, token: str):

    payload = verify_token(token)
    username = payload.get("sub")

    for item in data.items:
        cursor.execute(
            "INSERT INTO Items (Name, Price, Category, Availability) VALUES (?, ?, ?, ?)",
            (item.Name, item.Price, item.Category, item.Availability)
        )

    conn.commit()

    return {"message": "Bulk menu added"}

@app.post("/orders")
def create_order(order: OrderRequest, token: str):

    # 🔹 Verify user
    verified_token = verify_token(token)
    username = verified_token.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")

    if not order.items:
        raise HTTPException(status_code=400, detail="No items in order")

    total_price = 0

    # 🔹 Step 1: Calculate total price
    for item in order.items:
        cursor.execute("SELECT Price FROM Items WHERE Item_Id = ?", (item.item_id,))
        result = cursor.fetchone()

        if not result:
            raise HTTPException(status_code=404, detail=f"Item {item.item_id} not found")

        price = result[0]

        if item.quantity <= 0:
            raise HTTPException(status_code=400, detail="Invalid quantity")

        total_price += price * item.quantity

    # 🔹 Step 2: Insert into Orders (ONLY ONCE)
    cursor.execute(
        "INSERT INTO Orders (user_id, total_price, Status, DATE) VALUES (?, ?, ?, ?)",
        (username, total_price, "pending", datetime.utcnow())
    )
    conn.commit()

    order_id = cursor.lastrowid

    # 🔹 Step 3: Insert items into Order_item
    for item in order.items:
        cursor.execute(
            "INSERT INTO Order_item (Order_Id, Item_id, Quantity) VALUES (?, ?, ?)",
            (order_id, item.item_id, item.quantity)
        )

    conn.commit()

    # 🔹 Final response
    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "user": username,
        "total_price": total_price
    }

@app.post("/update-status")
def update_api(data: UpdateStatus, token: str):
    verified_token = verify_token(token)
    username = verified_token.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")

    cursor.execute("SELECT * FROM Orders WHERE Order_id=?",(data.order_id,))
    order = cursor.fetchone()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    cursor.execute(
        "UPDATE Orders SET Status = ? WHERE Order_Id = ?",
        (data.status, data.order_id)
    )
    conn.commit()

    return {
        "message": "Status updated",
        "order_id": data.order_id,
        "new_status": data.status
    }

@app.get("/order-history")
def order_history(token: str):

    verified_token = verify_token(token)

    username = verified_token.get("sub")

    cursor.execute("SELECT * FROM Orders")

    rows = cursor.fetchall()

    orders = []

    for row in rows:

        # row structure:
        # 0 = first column
        # 1 = second column
        # 2 = third column
        # etc

        if row[1] == username:

            orders.append({
                "order_id": row[0],
                "username": row[1],
                "total_price": row[2],
                "status": row[3],
                "created_at": row[4]
            })

    return {
        "orders": orders
    }

@app.get("/current-orders")
def currentorder(token: str):

    verified_token = verify_token(token)
    username = verified_token.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")

    cursor.execute(
        "SELECT * FROM Orders WHERE user_id = ? AND Status != ?",
        (username, "delivered")
    )
    rows = cursor.fetchall()

    if not rows:
        return {"message": "No current orders"}

    current_orders = []

    for row in rows:
        order_id = row[0]

        # fetch items
        cursor.execute(
        """
        SELECT Items.Name, Order_item.Quantity
        FROM Order_item
        JOIN Items ON Order_item.Item_id = Items.Item_Id
        WHERE Order_Id = ?
        """,
        (order_id,)
    )
        items = cursor.fetchall()

        item_list = []
        for i in items:
            item_list.append({
                "name": i[0],
                "quantity": i[1]
            })

        order = {
            "order_id": row[0],
            "total_price": row[2],
            "status": row[3],
            "date": row[4],
            "items": item_list
        }

        current_orders.append(order)

    return {
        "current_orders": current_orders
    }

@app.post("/cancel-order")
def cancel_order(data: CancelOrder, token: str):

    # 🔹 Step 1: Verify user
    payload = verify_token(token)
    username = payload.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")

    # 🔹 Step 2: Fetch order from DB
    cursor.execute(
        "SELECT * FROM Orders WHERE Order_Id = ?",
        (data.order_id,)
    )
    order = cursor.fetchone()

    # 🔹 Step 3: Check order exists
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # 🔹 Step 4: Check order belongs to user
    if order[1] != username:
        raise HTTPException(status_code=403, detail="Not your order")

    # 🔹 Step 5: Check status
    if order[3] != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending orders can be cancelled"
        )

    # 🔹 Step 6: Update status to cancelled
    cursor.execute(
        "UPDATE Orders SET Status = ? WHERE Order_Id = ?",
        ("cancelled", data.order_id)
    )
    conn.commit()

    # 🔹 Step 7: Return response
    return {
        "message": "Order cancelled successfully",
        "order_id": data.order_id,
        "status": "cancelled"
    }

@app.get("/order/{order_id}")
def get_order(order_id: int, token: str):

    payload = verify_token(token)
    username = payload.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")

    cursor.execute(
        "SELECT * FROM Orders WHERE Order_Id = ?",
        (order_id,)
    )
    order = cursor.fetchone()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order[1] != username:
        raise HTTPException(status_code=403, detail="Not your order")

    cursor.execute(
        """
        SELECT Items.Name, Order_item.Quantity
        FROM Order_item
        JOIN Items ON Order_item.Item_id = Items.Item_Id
        WHERE Order_Id = ?
        """,
        (order_id,)
    )
    items = cursor.fetchall()

    item_list = []
    for i in items:
        item_list.append({
            "name": i[0],
            "quantity": i[1]
        })

    return {
        "order_id": order[0],
        "user": order[1],
        "total_price": order[2],
        "status": order[3],
        "date": order[4],
        "items": item_list
    }

@app.get("/analytics")
def totalrevenue(token: str):

    payload = verify_token(token)
    username = payload.get("sub")

    if not username:
        raise HTTPException(status_code=401, detail="Invalid user")

    cursor.execute(
        "SELECT COUNT(*), SUM(total_price) FROM Orders WHERE Status = ?",
        ("delivered",)
    )

    result = cursor.fetchone()
    total_orders = result[0]
    total_revenue = result[1]

    if total_revenue is None:
        total_revenue = 0

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue
    }