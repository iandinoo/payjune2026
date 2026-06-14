from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from Media.config import MONGO_DB_URL, LOGGER

mongo_client = AsyncIOMotorClient(MONGO_DB_URL)
mongodb = mongo_client.multipay

accesdb = mongodb.acces
gcastdb = mongodb.gcast
loggerdb = mongodb.logger
maintenancedb = mongodb.maintenance
buttons_collection = mongodb.buttons

C20 = """
<b>⚠️ WAJIB BACA RULES!</b>

Kami tidak bertanggung jawab atas segala apa yang terjadi,
*Jika group terban maka akan dibuat group baru(Bayar Lagi)
*Group kena BAN tidak ada refund
*Group tidak memiliki backup
*Join Group = Tau Resiko

KELEBIHAN : grub update setiap hari ( banyak yang viral ) dan video bisa di teruskan, kalian bisa tuker video sesama member grub 

KEKURANGAN : inget guys media itu bukan grup vip jadi kalo keban yah di buat baru dan harus join baru

<b>Melanjutkan Pembayaran Ini Berarti Anda Setuju Dengan Kebijakan Kami.</b>
"""

C15 = """
𝗪𝗔𝗝𝗜𝗕 𝗕𝗔𝗖𝗔 𝗥𝗨𝗟𝗘𝗦❗️

📍ᴊɪᴋᴀ ɢʀᴏᴜᴘ ᴋᴇ ʙᴀɴ ᴍᴀᴋᴀ ᴀᴋᴀɴ ᴅɪʙᴜᴀᴛᴋᴀɴ ɢʀᴏᴜᴘ ʙᴀʀᴜ (ʙᴀʏᴀʀ ʟᴀɢɪ)
📍ɢʀᴏᴜᴘ ᴋᴇ ʙᴀɴ ᴛɪᴅᴀᴋ ᴀᴅᴀ ʀᴇғғᴜɴᴅ 
📍ɢʀᴏᴜᴘ ᴛɪᴅᴀᴋ ᴍᴇᴍɪʟɪᴋɪ ʙᴀᴄᴋᴜᴘ
📍ᴊᴏɪɴ ɢʀᴏᴜᴘ = ᴛᴀᴜ ʀᴇsɪᴋᴏ

⚠️ ᴋᴀᴍɪ ᴛɪᴅᴀᴋ ʙᴇʀᴛᴀɴɢɢᴜɴɢ ᴊᴀᴡᴀʙ ᴀᴛᴀs sᴇɢᴀʟᴀ ᴀᴘᴀ ʏᴀɴɢ ᴛᴇʀᴊᴀᴅɪ
"""
async def save_button(chat_id, button_name, price):
    data = {
        "chat_id": int(chat_id),
        "price": int(price),
        "name": button_name
    }
    result = await buttons_collection.insert_one(data)
    return str(result.inserted_id) 

async def get_buttons():
    buttons = await buttons_collection.find().to_list(None)
    return buttons
 
async def get_button_by_id(button_id):
    return await buttons_collection.find_one({"_id": ObjectId(button_id)})

async def delete_buttons_by_chat_id(chat_id):
    result = await buttons_collection.delete_many({"chat_id": int(chat_id)})
    return result.deleted_count > 0

async def set_saweria(username):
    try:
        await accesdb.users.update_one({"_id": 1}, {"$set": {"saweria": username}}, upsert=True)
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")

async def get_saweria():
    try:
        user = await accesdb.users.find_one({"_id": 1})
        if user:
            return user.get("saweria")
        else:
            return None
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return

async def del_saweria():
    try:
        result = await accesdb.users.update_one({"_id": 1}, {"$unset": {"saweria": ""}})
        if result.modified_count > 0:
            LOGGER("INFO").info("Saweria field deleted successfully.")
        else:
            LOGGER("INFO").info("No document found with _id = 1 or saweria field was not set.")
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        
async def set_logger(chat_id):
    try:
        await accesdb.users.update_one({"_id": 1}, {"$set": {"logger": chat_id}}, upsert=True)
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")

async def get_logger():
    try:
        user = await accesdb.users.find_one({"_id": 1})
        if user:
            return user.get("logger")
        else:
            return 0
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return
        
async def set_rules(text):
    try:
        await accesdb.users.update_one({"_id": 1}, {"$set": {"rules": text}}, upsert=True)
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")

async def get_rules():
    try:
        user = await accesdb.users.find_one({"_id": 1})
        if user:
            return user.get("rules", C20)
        else:
            return C20
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return
        
async def set_welcome(text):
    try:
        await accesdb.users.update_one({"_id": 1}, {"$set": {"welcome": text}}, upsert=True)
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")

async def get_welcome():
    try:
        user = await accesdb.users.find_one({"_id": 1})
        if user:
            return user.get("welcome", C15)
        else:
            return C15
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return
        
async def get_maintenance():
    try:
        setting = await maintenancedb.find_one({"_id": 1, "name": "maintenance"})
        return setting["value"] if setting else True
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return

async def set_maintenance(value):
    try:
        await maintenancedb.update_one(
            {"_id": 1, "name": "maintenance"},
            {"$set": {"value": value}},
            upsert=True
        )
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return

async def get_status_logger():
    try:
        setting = await loggerdb.find_one({"_id": 1, "name": "loggs"})
        return setting["value"] if setting else False
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return
        
async def set_status_logger(value):
    try:
        await loggerdb.update_one(
            {"_id": 1, "name": "loggs"},
            {"$set": {"value": value}},
            upsert=True
        )
    except Exception as e:
        LOGGER("INFO").info(f"Terjadi kesalahan: {e}")
        return

async def get_user() -> list:
    gcast = await gcastdb.find_one({"gcast_id": "gcast_id"})
    if not gcast:
        return []
    return gcast["gcast"]
    
async def add_user(user_id: int) -> bool:
    gcast = await get_user()
    gcast.append(user_id)
    await gcastdb.update_one(
        {"gcast_id": "gcast_id"}, {"$set": {"gcast": gcast}}, upsert=True
    )
    return True

async def remove_user(user_id: int) -> bool:
    gcast = await get_user()
    gcast.remove(user_id)
    await gcastdb.update_one(
        {"gcast_id": "gcast_id"}, {"$set": {"gcast": gcast}}, upsert=True
    )
    return True

async def clear_user() -> bool:
    gcast = await get_user()
    gcast.clear()
    await gcastdb.update_one(
        {"gcast_id": "gcast_id"}, {"$set": {"gcast": gcast}}, upsert=True
    )
    return True
    
