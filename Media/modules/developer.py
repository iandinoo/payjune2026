import sys, os
import asyncio
import traceback
from io import BytesIO, StringIO

from pyrogram import filters
from pyrogram.errors import FloodWait, InputUserDeactivated, UserIsBlocked

from Media import bot
from Media.config import OWNER_ID
from Media.helper.database import *

bc = False

@bot.on_message(filters.command(["broadcast", "gcast"]) & filters.private & filters.user(OWNER_ID))
async def send_text(c, m):
    if not m.reply_to_message:
        return await m.reply("__Silahkan balas ke pesan__", quote=True)
    users = await get_user()
    if not users:
        return await m.reply("Tidak ada pengguna yang terdaftar untuk menerima broadcast.", quote=True)
    broadcast_msg = m.reply_to_message
    total, successful, blocked, deleted, unsuccessful = 0, 0, 0, 0, 0
    pls_wait = await m.reply("ʙʀᴏᴀᴅᴄᴀsᴛɪɴɢ ᴍᴇssᴀɢᴇ, sɪʟᴀʜᴋᴀɴ ᴛᴜɴɢɢᴜ sᴇʙᴇɴᴛᴀʀ", quote=True)
    
    for user_id in users[:]:
        try:
            await broadcast_msg.copy(user_id)
            successful += 1
        except FloodWait as e:
            await asyncio.sleep(e.x)
            await broadcast_msg.copy(user_id)
            successful += 1
        except UserIsBlocked:
            await remove_user(user_id)
            blocked += 1
        except InputUserDeactivated:
            await remove_user(user_id)
            deleted += 1
        except Exception:
            await remove_user(user_id)
            unsuccessful += 1
        total += 1
    
    status = f"""<u>ʙʀᴏᴀᴅᴄᴀsᴛ sᴜᴄᴄᴇss</u>
ᴛᴏᴛᴀʟ ᴜsᴇʀs: <code>{total}</code>
ᴛᴇʀᴋɪʀɪᴍ: <code>{successful}</code>
ᴛɪᴅᴀᴋ ᴛᴇʀᴋɪʀɪᴍ: <code>{unsuccessful}</code>
ʙʟᴏᴄᴋ ᴘᴇɴɢɢᴜɴᴀ: <code>{blocked}</code>
ᴀᴋᴜɴ ᴛᴇʀʜᴀᴘᴜs: <code>{deleted}</code></b>"""
    await pls_wait.edit(status)


@bot.on_message(filters.command("cancel") & filters.private & filters.user(OWNER_ID))
async def cancel_bcast(client, message):
    try:
        global bc
        msg = await client.send_message(message.chat.id, "`Silahkan tunggu...`")
        if bc:
            bc = False
            await msg.edit("<b>❌ Broadcast dibatalkan!</b>")
        else:
            await msg.edit("<b>❌ Tidak ada broadcast yang berlangsung.</b>")
    except Exception as e:
        await message.reply_text(f"<b>Terjadi Kesalahan:</b> {str(e)}")
        return


async def aexec(code, client, message):
    exec(
        "async def __aexec(client, message): "
        + "\n chat = message.chat.id"
        + "\n r = message.reply_to_message"
        + "\n c = client"
        + "\n m = message"
        + "\n p = print"
        + "".join(f"\n {l_}" for l_ in code.split("\n"))
    )
    return await locals()["__aexec"](client, message)

@bot.on_message(filters.user(OWNER_ID) & filters.command("e"))
async def _(client, message):
    cmd = message.text.split(" ", maxsplit=1)[1]
    if len(message.command) < 2:
        return await message.reply("Silahkan kombinasikan dengan kode")
    status_message = await message.reply_text("Processing ...")
    reply_to_ = message
    if message.reply_to_message:
        reply_to_ = message.reply_to_message

    old_stderr = sys.stderr
    old_stdout = sys.stdout
    redirected_output = sys.stdout = StringIO()
    redirected_error = sys.stderr = StringIO()
    stdout, stderr, exc = None, None, None

    try:
        await aexec(cmd, client, message)
    except Exception:
        exc = traceback.format_exc()

    stdout = redirected_output.getvalue()
    stderr = redirected_error.getvalue()
    sys.stdout = old_stdout
    sys.stderr = old_stderr

    evaluation = ""
    if exc:
        evaluation = exc
    elif stderr:
        evaluation = stderr
    elif stdout:
        evaluation = stdout
    else:
        evaluation = "Success"

    final_output = f"""
<b>EVAL</b>:
```
{cmd}
```
<b>OUTPUT</b>:
```
{evaluation.strip()}
```
"""

    if len(final_output) > 4096:
        with BytesIO(str.encode(final_output)) as out_file:
            out_file.name = "eval.text"
            await reply_to_.reply_document(
                document=out_file,
                caption=cmd[: 4096 // 4 - 1],
                disable_notification=True,
                quote=True,
            )
    else:
        await reply_to_.reply_text(final_output, quote=True)
    await status_message.delete()

@bot.on_message(filters.command("gitpull"))
async def cmd_git(c, m):
    os.system(f"kill -9 {os.getpid()} && git pull && python3 -m Media")
