from aiogram import Bot, Dispatcher, F
from dotenv import load_dotenv
from aiogram.types import (Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton,
                           InlineKeyboardButton, InlineKeyboardMarkup)
import os
import asyncio
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from database import connect, create_tables, add_item_db, show_items, show_item_info, order_item, my_orders

class AddItem(StatesGroup):
    title = State()
    category = State()
    price = State()
    photo_id = State()

#fsm  
load_dotenv()
def menu_buttons(user_id):
    if user_id==5139356674:
        buttons = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='➕ Add Item'), KeyboardButton(text='Menu')],
            [KeyboardButton(text='🛒My Order'), KeyboardButton(text='🆘Help')],
        ], resize_keyboard=True
        )
        return buttons
    else:
        buttons = ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text='Menu')],
                    [KeyboardButton(text='🛒My Order'), KeyboardButton(text='🆘Help')],
                ], resize_keyboard=True
                )
        return buttons
        

bot = Bot(token=os.getenv('BOT_TOKEN'))
dp = Dispatcher()


@dp.message(F.text == '/start')
async def start_bot(message: Message):
    user = message.from_user
    await message.answer(f'Welocme to our bot {message.from_user.first_name}', reply_markup=menu_buttons(user.id))




@dp.message(F.text == 'Cancel')
async def start_bot(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    await message.answer('Canceled the operation', reply_markup=menu_buttons(user.id))

    


@dp.message(F.text == '➕ Add Item', F.from_user.id==5139356674)
async def add_item(message: Message, state: FSMContext):
    cancel = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='Cancel')]
        ]
    )

    await message.answer(f'Plz send item title  ', reply_markup=cancel )
    await state.set_state(AddItem.title)



@dp.message(AddItem.title)  ## Title
async def get_item_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer(f'Plz now send us a item category')
    await state.set_state(AddItem.category)  


@dp.message(AddItem.category)  ## 
async def get_item_title(message: Message, state: FSMContext):
    await state.update_data(category=message.text)
    await message.answer(f'Plz now send us a item price')
    await state.set_state(AddItem.price)    

@dp.message(AddItem.price)  ##  if dar holati price vorid kardan boshad
async def get_item_title(message: Message, state: FSMContext):
    await state.update_data(price=message.text)
    await message.answer(f'Plz now send us a item photo')
    await state.set_state(AddItem.photo_id)

@dp.message(AddItem.photo_id)  ## 
async def get_item_title(message: Message, state: FSMContext):
    
    photo_id = message.photo[-1].file_id
    data = await state.get_data()
    
    result = await add_item_db(data['title'], data['category'], float(data['price']), photo_id)
    if result:
        await message.answer(f'Ur item has been added to db')
    else :
        await message.answer('Item has not added to db')
    await state.clear()
    print(data)






@dp.message(F.text == 'Menu')
async def menu(message: Message):
    items = await show_items()
    buttons = []

    for i in items:
        print(i)
        button = InlineKeyboardButton(text=f"{i['title']} {i['price']}tjs", callback_data=f"item:{i['id']}")  #item:2
        buttons.append([button])

    markup = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(f'Here u are plz choose from our menu', reply_markup=markup)


@dp.callback_query(F.data.startswith('item:'))
async def show_info(call: CallbackQuery ):  
    id = int(call.data.split(':')[-1]) #['item' '2']
    
    item = await show_item_info(id)
    await call.message.delete()
    order_button = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='✅ Order now', callback_data=f'order:{item["id"]}')]
        ]
    )
    await call.message.answer_photo(photo=item['photo_id'],
                            caption=f"Title: {item['title']}\n"
                            f"Price: {item['price']} tjs\n"
                            f"Category: {item['category']} tjs\n"
                            , reply_markup=order_button)
    


@dp.callback_query(F.data.startswith('order:'))
async def show_info(call: CallbackQuery ):  
    id = int(call.data.split(':')[-1]) #['order' '2']
    user = call.from_user
    print(user.first_name, user.id)
    item = await order_item(user.id, id)
    await call.message.delete()
    if item:
        await call.message.answer('U order has been accepted')
    else:
        await call.message.answer('U order has been not accepted')



@dp.message(F.text == '🛒My Order')
async def my_order_view(message: Message):
    user = message.from_user
    orders = await   my_orders(user.id) 
    if not orders:
        await message.answer(f'U dont have any order yet')
        return
    else:
        text = ''
        for order in orders:
            text += f'Item_Title: {order["title"]} || Price: {order["price"]} tjs\n'

        await message.answer(text) 



async def main():
    print('Started bot')
    await connect()
    await create_tables()
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())