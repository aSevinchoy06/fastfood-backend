
import os
from dotenv import load_dotenv
from aiogram import Bot

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


async def send_order_notification(order, order_products):
    token = os.getenv("BOT_TOKEN")
    group_id = os.getenv("GROUP_ID")

    if not token or not group_id:
        print("Telegram sozlamalari topilmadi!")
        return False

    bot = Bot(token=token)

    try:
        products_text = ""

        for product, quantity in order_products:
            products_text += (
                f"\n🍔 {product.name}"
                f"\n   {quantity} ta x {product.price:,.0f} so'm\n"
            )

        message = f"""
🛒 YANGI BUYURTMA!

📦 Buyurtma: #{order.id}
👤 Mijoz: {order.customer_name}
📞 Telefon: {order.phone}
📍 Manzil: {order.address}

🧾 MAHSULOTLAR:
{products_text}

💰 JAMI: {order.total_price:,.0f} so'm
📌 Holati: Yangi buyurtma
"""

        await bot.send_message(
            chat_id=int(group_id),
            text=message
        )

        print("Telegram guruhiga yuborildi!")
        return True

    except Exception as error:
        print("Telegram xatosi:", repr(error))
        return False

    finally:
        await bot.session.close()
