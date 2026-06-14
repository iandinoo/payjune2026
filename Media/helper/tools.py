import pytz, asyncio, calendar
from datetime import datetime, timedelta

from Media import bot
from Media.config import LOGGER
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

SETTING_TEXT = """
<b>⚙ Pengaturan</b>

<b>- ᴀᴅᴅʙᴜᴛᴛᴏɴ</b>
Add Button Untuk Mengatur Groups/Channel Media Anda!

<b>- ʀᴜʟᴇꜱ</b>
Tetapkan Pesan Rules Untuk Pengguna Bot Anda!

<b>- ꜱᴀᴡᴇʀɪᴀ</b>
Masukan username saweria anda terlebih dahulu.

<b>- ᴡᴇʟᴄᴏᴍᴇ</b>
Tetapkan pesan pada bagian /start pada bot anda.

<b>- ʟᴏɢɢᴇʀ</b>
Buatlah logger dan mengetahui pembelian pada bot anda.
"""

SETTINGS_TEXT = """
<b>⚙ Pengaturan</b>

<b>- ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ</b>
On/Off Untuk maintenance bot anda, jika terjadi kendala.

<b>- ᴏɴ/ᴏꜰꜰ ʟᴏɢɢᴇʀ</b>
Untuk mengaktifkan dan menonaktifkan logger anda.

<b>- ʏᴏᴜʀ ᴘʀᴏꜰɪʟᴇ</b>
Melihat informasi data yang telah diisi sebelumnya.
"""

def custom_time(*args):
    utc_time = datetime.utcnow()
    local_time = utc_time.replace(tzinfo=utc).astimezone(zones("Asia/Jakarta"))
    return local_time.timetuple()

START_TIME = datetime.utcnow()
START_TIME_ISO = START_TIME.replace(microsecond=0).isoformat()
TIME_DURATION_UNITS = (
    ("week", 60 * 60 * 24 * 7),
    ("day", 60**2 * 24),
    ("hour", 60**2),
    ("min", 60),
    ("sec", 1),
)

async def _human_time_duration(seconds):
    if seconds == 0:
        return "inf"
    parts = []
    for unit, div in TIME_DURATION_UNITS:
        amount, seconds = divmod(int(seconds), div)
        if amount > 0:
            parts.append(f'{amount} {unit}{"" if amount == 1 else "s"}')
    return ", ".join(parts)

notified_bots = {}
last_notified = {}

async def send_notification(bot_id):
    global last_notified
    now = datetime.now(pytz.timezone("Asia/Jakarta"))
    
    if bot_id in last_notified:
        if (now - last_notified[bot_id]).total_seconds() < 86400:
            return

    time_data = await cek_time()
    for item in time_data:
        if item["name"] != bot_id:
            continue
        expiry_str = item['aktif'].strip()
        try:
            expiry_date = parse_date(expiry_str)
            expiry_date = pytz.timezone("Asia/Jakarta").localize(expiry_date)
        except ValueError as e:
            LOGGER("INFO").info(f"🤖 Format Tanggal Salah Untuk Bot [{bot_id}] {expiry_str}: {str(e)}")
            continue

        remaining = expiry_date - now
        if remaining.days in [1, 2, 3]:
            message_time = f"{remaining.days} hari lagi"
        else:
            continue
        client = bot._bot.get(bot_id, None)
        # owner_value = await cek_owner(bot_id)
        if not owner_value:
            LOGGER("INFO").info(f"Skip {bot_id}: Tidak memiliki owner!")
            continue
        owner_id = owner_value[0].get('owner', None)
        notif_text = (
            f"Hi, sayangnya masa aktif bot anda tersisa {message_time} yang akan berakhir pada {expiry_str}\n\n"
        )
        
        try:
            await client.send_message(owner_id, notif_text)
        except Exception as e:
            LOGGER("INFO").info(f"Terjadi Kesalahan: {str(e)}")
            
def parse_date(date_str):
    formats = ["%d-%m-%Y %H:%M", "%Y-%m-%d %H:%M:%S"]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"❌ Tanggal Tidak Dapat Diparse: {date_str}")

async def check_exp():
    while True:
        now = datetime.now(pytz.timezone("Asia/Jakarta"))
        # data_time = await cek_time()
        notif = []
        stop_bots = []
        
        for time in data_time:
            bot_id = str(time["name"])
            expiry_str = time["aktif"]
            try:
                expiry_date = parse_date(expiry_str)
                expiry_date = pytz.timezone("Asia/Jakarta").localize(expiry_date)
                
                if now >= expiry_date:
                    stop_bots.append(bot_id)
                else:
                    if (expiry_date - now).days in [1, 2, 3]:
                        notif.append(bot_id)

            except ValueError:
                LOGGER("INFO").info(f"🤖 Format Tanggal Salah Untuk Bot [{bot_id}] {expiry_str}")
        
        for bot_id in notif:
            await send_notification(bot_id)
        for bot_id in stop_bots:
            await stop_client(bot_id)
        
        await asyncio.sleep(60)
        
async def stop_client(bot_id):
    client = bot._bot.get(bot_id, None)
    if client and client.is_connected:
        await client.stop()
        LOGGER("INFO").info(f"Bot @{client.me.username} telah dihentikan karena masa aktifnya telah habis.")
