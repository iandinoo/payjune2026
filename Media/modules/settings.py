import re
import asyncio

from bson import ObjectId
from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from Media import bot
from Media.config import OWNER_ID
from Media.helper.database import *
from Media.helper.tools import SETTING_TEXT, SETTINGS_TEXT

keyboard = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("ᴀᴅᴅʙᴜᴛᴛᴏɴ", callback_data="addbutton"),
        InlineKeyboardButton("ᴅᴇʟʙᴜᴛᴛᴏɴ", callback_data="remove_button"),
    ],
    [
        InlineKeyboardButton("ꜱᴀᴡᴇʀɪᴀ", callback_data="setusn"),
        InlineKeyboardButton("ʀᴜʟᴇꜱ", callback_data="setrules"),
    ],
    [
        InlineKeyboardButton("ᴡᴇʟᴄᴏᴍᴇ", callback_data="setwelcome"),
        InlineKeyboardButton("ʟᴏɢɢᴇʀ", callback_data="setlogger"),
    ],
    [
        InlineKeyboardButton("ꜱᴇʟᴀɴᴊᴜᴛɴʏᴀ", callback_data="callback_two"),
    ],
])

@bot.on_message(filters.command("setting") & filters.private & filters.user(OWNER_ID))
async def setting(client, message):
    try:
        await message.delete()
    except Exception as e:
        await message.reply_text(f"<b>Terjadi Kesalahan:</b> {str(e)}")

    try:
        await message.reply_text(SETTING_TEXT, reply_markup=keyboard)
    except Exception as e:
        await message.reply_text(f"<b>Terjadi Kesalahan:</b> {str(e)}")

@bot.on_callback_query(filters.regex("menu_callback"))
async def menu_callback(client, callback_query):
    try:
        await callback_query.edit_message_text(SETTING_TEXT, reply_markup=keyboard)
    except Exception as e:
        await callback_query.edit_message_text(f"<b>Terjadi Kesalahan:</b> {str(e)}")

@bot.on_callback_query(filters.regex("callback_two"))
async def callback_two(client, callback_query):
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ", callback_data="toggle_maintenance"),
        ],
        [
            InlineKeyboardButton("ᴏɴ/ᴏꜰꜰ ʟᴏɢɢᴇʀ", callback_data="toggle_logger"),
        ],
        [
            InlineKeyboardButton("ʏᴏᴜʀ ᴘʀᴏꜰɪʟᴇ", callback_data="toggle_profile"),
        ],
        [
            InlineKeyboardButton("ᴋᴇᴍʙᴀʟɪ", callback_data="menu_callback"),
        ],
    ])

    try:
        await callback_query.edit_message_text(SETTINGS_TEXT, reply_markup=keyboard)
    except Exception as e:
        await callback_query.edit_message_text(f"<b>Terjadi Kesalahan:</b> {str(e)}")

@bot.on_callback_query(filters.regex("toggle_profile"))
async def toggle_profile(client, callback_query):

    profile = (
        f"<b>👤 Profile {client.me.first_name}</b>\n\n"
        f"<b>• Jumlah User:</b> {len(await get_user())} user\n"
        f"<b>• Username Saweria:</b> {await get_saweria()}\n\n"
        f"<b>Command Lainnya:</b>\n• /broadcast Untuk menyiarkan pesan ke seluruh pengguna bot anda."
    )
        
    try:
        profile_button = InlineKeyboardButton("🔙 Kembali", callback_data="callback_two")
        profile_markup = InlineKeyboardMarkup([[profile_button]])
        await callback_query.edit_message_text(profile, reply_markup=profile_markup)
    except Exception as e:
        await callback_query.edit_message_text(text=f"<b>Terjadi Kesalahan:</b> {str(e)}")
        
@bot.on_callback_query(filters.regex("setlogger"))
async def setlogger(client, callback_query):
    user_id = callback_query.from_user.id
    
    callback = await callback_query.edit_message_text(
        "<b>🤖 Bot:</b> Silakan masukan chat_id grup/channel anda untuk membuat logger anda, gunakan -100?\n\n"
        "/cancel - Untuk Membatalkan!\n\n"
    )

    while True:
        try:
            message = await client.listen(user_id, filters.text)
                
            if message.text.startswith("/"):
                await message.delete()
                await callback.edit(SETTING_TEXT, reply_markup=keyboard)
                break
                
            chat_id = int(message.text)

            try:
                await set_logger(chat_id)
                await client.send_message(chat_id, "<b>✅ Groups/Channel Ini Berhasil Diatur Untuk Logger.</b>")
                await callback.edit(
                    f"<b>✅ Groups/Channel Berhasil Diatur Untuk Logger!</b>\n\n<b>• chat_id:</b> {chat_id}",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔙 Kembali", callback_data="menu_callback")]
                    ])
                )
                
                await asyncio.sleep(2)
                await message.delete()
                break
                
            except Exception as e:
                xx = await callback_query.message.reply(f"<b>❌ Terjadi kesalahan saat memeriksa keanggotaan bot di chat.</b> `{e}`")
                await asyncio.sleep(2)
                await message.delete()
                await xx.delete()
                continue

        except ValueError:
            xx = await callback_query.message.reply_text("<b>❌ Harap masukkan chat_id yang valid.</b>")
            await asyncio.sleep(2)
            await message.delete()
            await xx.delete()
            continue
        except Exception as e:
            xx = await callback_query.message.reply(f"<b>❌ Terjadi kesalahan saat mengatur logging.</b> `{e}`")
            await asyncio.sleep(2)
            await message.delete()
            await xx.delete()
            continue
            
@bot.on_callback_query(filters.regex("setwelcome"))
async def setwelcome(client, callback_query):
    user_id = callback_query.from_user.id
    
    callback = await callback_query.edit_message_text(
        "<b>🤖 Bot:</b> Silakan masukkan pesan welcome yang baru?\n\n"
        "/cancel - Untuk Membatalkan!"
    )
    
    try:
        user_response = await client.listen(user_id, filters.text)
        user_input = user_response.text.strip()
        
        if await cancel(callback, user_input):
            await user_response.delete()
            return
            
        await set_welcome(user_input)

        await callback.edit(
            f"<b>✅ Berhasil Menyimpan Pesan Selamat Datang!</b>\n\n`{user_input}`",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Kembali", callback_data="menu_callback")]
            ])
        )

        await user_response.delete()

    except Exception as e:
        await callback_query.message.reply(f"<b>Terjadi Kesalahan:</b> `{e}`")

@bot.on_callback_query(filters.regex("setusn"))
async def setusn(client, callback_query):
    user_id = callback_query.from_user.id

    callback = await callback_query.edit_message_text(
        "<b>🤖 Bot:</b> Silakan masukkan username [saweria](https://saweria.co/profile) anda? (Hati Hati Kesalahan Username)\n\n"
        "/cancel - Untuk Membatalkan!"
    )
    
    try:
        user_response = await client.listen(user_id, filters.text, timeout=60)
        user_input = user_response.text.strip()
        
        if await cancel(callback, user_input):
            await user_response.delete()
            return
            
        await set_saweria(user_input)

        await callback.edit(
            f"<b>✅ Berhasil Menyimpan Username Saweria Anda!</b>\n\n<b>• Username:</b> {user_input}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Kembali", callback_data="menu_callback")]
            ])
        )

        await user_response.delete()

    except Exception as e:
        await callback_query.message.reply(f"<b>Terjadi Kesalahan:</b> `{e}`")

@bot.on_callback_query(filters.regex("setrules"))
async def setrules(client, callback_query):
    user_id = callback_query.from_user.id
    
    callback = await callback_query.edit_message_text(
        "<b>🤖 Bot:</b> Silakan masukkan pesan rules yang baru?\n\n"
        "/cancel - Untuk Membatalkan!"
    )
    
    try:
        user_response = await client.listen(user_id, filters.text)
        user_input = user_response.text.strip()
        
        if await cancel(callback, user_input):
            await user_response.delete()
            return
            
        await set_rules(user_input)

        await callback.edit(
            f"<b>✅ Berhasil Menyimpan Pesan Rules!</b>\n\n`{user_input}`",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Kembali", callback_data="menu_callback")]
            ])
        )

        await user_response.delete()

    except Exception as e:
        await callback_query.message.reply(f"<b>Terjadi Kesalahan:</b> `{e}`")
        
@bot.on_callback_query(filters.regex("addbutton"))
async def addbutton(client, callback_query):
    user_id = callback_query.from_user.id
    callback = await callback_query.edit_message_text(
        "<b>🤖 Bot:</b> Silakan masukan nama button anda maksimal 15 karakter?\n\n"
        "/cancel - Untuk Membatalkan!"
    )
    while True:
        try:
            message = await client.listen(user_id, filters.text)       
            if message.text.startswith("/"):
                await message.delete()
                await callback.edit(SETTING_TEXT, reply_markup=keyboard)
                return
            button_name = message.text
            if len(button_name) > 15:
                await message.delete()
                clbk = await message.reply("<b>❌ Nama tombol terlalu panjang! Maksimal 15 karakter.</b>")
                await asyncio.sleep(2)
                await clbk.delete()
                continue
            break
        except Exception as e:
            return await callback_query.edit(f"<b>Terjadi Kesalahan:</b> {str(e)}", reply_markup=keyboard)
    await message.delete()
    await callback.edit(
        "<b>🤖 Bot:</b> Silakan masukan harga tombol (angka)?\n\n"
        "/cancel - Untuk Membatalkan!"
    )
    while True:
        try:
            message = await client.listen(user_id, filters.text)       
            if message.text.startswith("/"):
                await message.delete()
                await callback.edit(SETTING_TEXT, reply_markup=keyboard)
                return
            price = message.text
            if not price.isdigit():
                await message.delete()
                clbk = await message.reply("<b>❌ Harga Harus berupa angka.</b>")
                await asyncio.sleep(2)
                await clbk.delete()
                continue
            break
        except Exception as e:
            return await callback_query.edit("<b>Terjadi Kesalahan:</b> {str(e)}", reply_markup=keyboard)
    await message.delete()
    await callback.edit(
        "<b>🤖 Bot:</b> Silakan masukan ID channel/grup anda (awalan -100):\n\n"
        "/cancel - Untuk Membatalkan!"
    )
    while True:
        try:
            message = await client.listen(user_id, filters.text, timeout=60)       
            if message.text.startswith("/"):
                await message.delete()
                await callback.edit(SETTING_TEXT, reply_markup=keyboard)
                return
            chat_id = message.text
            if not chat_id.startswith("-100") or not chat_id[4:].isdigit():
                await message.delete()
                clbk = await message.reply("❌ ID channel/grup tidak valid! Harus diawali dengan '-100' dan diikuti angka.")
                await asyncio.sleep(2)
                await clbk.delete()
                continue      
            break
        except Exception as e:
            return await callback_query.edit("<b>Terjadi Kesalahan:</b> {str(e)}", reply_markup=keyboard)
    back_button = InlineKeyboardButton(text="🔙 Kembali", callback_data="menu_callback")
    back_button = InlineKeyboardMarkup([[back_button]])
    try:
        chat = await client.get_chat(chat_id)
        await client.send_message(chat.id, "<b>✅ Berhasil Disimpan!</b>")
    except Exception:
        await message.delete()
        await callback.edit(f"<b>❌ Gagal Menyimpan, Pastikan Bot Admin Di Channel/Groups Yang Diminta!</b>\n\nSilahkann Mulai Dari Awal!", reply_markup=back_button)
        return
    await message.delete()
    await save_button(chat_id, button_name, price)
    await callback.edit(
        f"<b>✅ Tombol berhasil disimpan!</b>\n\n"
        f"<b>• Nama:</b> {button_name}\n"
        f"<b>• Harga:</b> {price}\n"
        f"<b>• Tujuan Button:</b> {chat_id}",
        reply_markup=back_button
    )

@bot.on_callback_query(filters.regex("remove_button"))
async def list_buttons_to_remove(client, callback_query):
    buttons_data = await get_buttons()
    if not buttons_data:
        await callback_query.edit_message_text("⚠️ Tidak ada tombol yang tersimpan.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Kembali", callback_data="menu_callback")]]))
        return
    keyboard = []
    row = []
    for i, btn in enumerate(buttons_data):
        btn_label = f"{btn['name']}"
        row.append(InlineKeyboardButton(btn_label, callback_data=f"confirm_delete:{str(btn['_id'])}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔙 Kembali", callback_data="menu_callback")])
    await callback_query.edit_message_text(
        "<b>🗑 Berikut adalah daftar button yang tersimpan dalam database</b>\n\n<b>Pilih tombol yang ingin dihapus:</b>",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Konfirmasi penghapusan
@bot.on_callback_query(filters.regex(r"^confirm_delete:(.+)"))
async def confirm_delete_button(client, callback_query):
    button_id = callback_query.data.split(":")[1]
    button_data = await get_button_by_id(button_id)
    if not button_data:
        await callback_query.edit_message_text("❌ Tombol tidak ditemukan!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Kembali", callback_data="remove_button")]]))
        return
    confirm_keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Ya, hapus", callback_data=f"delete_button:{button_id}"),
            InlineKeyboardButton("❌ Batal", callback_data="remove_button")
        ]
    ])
    await callback_query.edit_message_text(
        f"<b>⚠️ Konfirmasi Hapus:</b>\n\n"
        f"Nama: {button_data['name']}\n"
        f"Chat ID: {button_data['chat_id']}\n\n"
        f"Apakah kamu yakin ingin menghapus tombol ini?",
        reply_markup=confirm_keyboard,
    )

# Eksekusi penghapusan
@bot.on_callback_query(filters.regex(r"^delete_button:(.+)"))
async def delete_selected_button(client, callback_query):
    button_id = callback_query.data.split(":")[1]
    result = await buttons_collection.delete_one({"_id": ObjectId(button_id)})
    if result.deleted_count:
        await callback_query.edit_message_text("✅ Tombol berhasil dihapus!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Kembali", callback_data="remove_button")]]))
    else:
        await callback_query.edit_message_text("❌ Gagal menghapus tombol.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Kembali", callback_data="remove_button")]]))

        
@bot.on_callback_query(filters.regex("toggle_maintenance"))
async def toggle_maintenance(client, callback_query):
    try:
        new_status = not await get_maintenance()
        await set_maintenance(new_status)
        status = "❌ Maintenance Dimatikan." if new_status else "✅ Maintenance Dihidupkan."
        await callback_query.answer(f"{status}", show_alert=True)
    except Exception as e:
        await callback_query.answer(f"Terjadi Kemahalan: {str(e)}", show_alert=True)

@bot.on_callback_query(filters.regex("toggle_logger"))
async def toggle_logger(client, callback_query):
    try:
        new_status = not await get_status_logger()
        await set_status_logger(new_status)
        status = "❌ Logger Dimatikan." if new_status else "✅ Logger Dihidupkan."
        await callback_query.answer(f"{status}", show_alert=True)
    except Exception as e:
        await callback_query.answer(f"Terjadi Kemahalan: {str(e)}", show_alert=True)

async def cancel(callback, text):
    if text.startswith("/"):
        await callback.edit(SETTING_TEXT, reply_markup=keyboard)
        return True
    else:
        return False
