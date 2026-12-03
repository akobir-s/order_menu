import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()
conn = None


async  def connect():
    global conn
    try:
        conn = await asyncpg.create_pool(
            database=os.getenv('DATABASE'), 
            password=os.getenv('PASSWORD'),
            user=os.getenv('USER_DB'),
            port=5432,
            host='localhost'
        )
        print('Connected to db')
    except Exception as e:
        print(e, ' didnt conect to db')


async def create_tables():
    try:
        await conn.execute("""CREATE TABLE  IF NOT EXISTS items(
            id SERIAL PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            category VARCHAR(255),
            price NUMERIC(10, 2) CHECK(price > 0),
            photo_id VARCHAR(255) 
        );
        create table if not exists orders(
            id SERIAL PRIMARY KEY,
            user_tg_id  bigint not null,
            item_id int references items(id),
            created_at timestamp default now()
        )
    """)
        print('table created successfully')
    except Exception as e:
        print(e, 'didnt created anu table')

     

async def add_item_db(title, category, price, photo_id):
        try:
            await conn.execute("""INSERT INTO items(title, category, price, photo_id )
            VALUES($1, $2, $3, $4)""", title, category, price, photo_id)
            print('added to db an item')
            return True
        except Exception as e:
             print(e, 'didnt add item')
             return False

async def show_items():
        try:
            item = await conn.fetch("SELECT * FROM items")
            print('added to db an item')
            return item
        except Exception as e:
             print(e, 'didnt add item')
             return False

async def show_item_info(id):
        try:
            item = await conn.fetchrow("SELECT * FROM items where id = $1", id)
            print('added to db an item')
            return item
        except Exception as e:
             print(e, 'didnt add item')
             return False

async def order_item(user_tg_id, item_id):
    try:
        res = await  conn.execute("INSERT INTO orders(user_tg_id, item_id) values($1, $2)", 
                       user_tg_id, item_id)
        print('Order added')
        return res
    except Exception as e:
        print('didnt add  order')
        return None

async def user_have_it(user_tg_id, item_id):
     res = await conn.fetchval('select 1 from orders where user_tg_id = $1 and item_id = $2', user_tg_id, item_id)
     return res
     

async def my_orders(user_tg_id):
    try:
        res = await  conn.fetch("""SELECT i.title, i.price from items as i 
        join orders as o on i.id = o.item_id
        where o.user_tg_id = $1
        order by created_at desc
        
        """, 
                       user_tg_id)
        print('Order added')
        print(res, 'res. ====', user_tg_id)

        return res
    
    except Exception as e:
        print('didnt add  order')
        return None