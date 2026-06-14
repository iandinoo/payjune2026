import os
import asyncio

from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from Media import bot
from Media.config import LOGGER
from Media.modules import saweria 
from Media.helper.database import *

import time
import datetime
from datetime import timedelta

keyboard = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("📜 Tentang Bot 📜", callback_data="about_bot"),
    ],
    [
        InlineKeyboardButton("🛒 Order Bot", callback_data="TOS"),
        InlineKeyboardButton("👁️ Tutorial", url="t.me"),
    ],
    [
        InlineKeyboardButton("💬 Live Chat 💬", callback_data="chat"),
    ],
])

@bot.on_message(filters.command("start") & filters.private)
async def start_client(client, message):
    user_id = message.from_user.id

    gcast = await get_user()
    if not isinstance(gcast, (list, set)):
        gcast = set()
    if user_id not in gcast:
        await add_user(user_id)
        
    if not await get_maintenance():
        return await message.reply("🛠️ BOT SEDANG PERBAIKAN - KEMBALI LAGI NANTI")
    
    try:
        start_button = InlineKeyboardButton("GET LINK", callback_data="rules_bot")
        start_markup = InlineKeyboardMarkup([[start_button]])
        welcome = await get_welcome()
        await message.reply(text=welcome, reply_markup=start_markup)
    except Exception as e:
        await message.reply(text=f"<b>Terjadi Kesalahan:</b> {str(e)}")

@bot.on_callback_query(filters.regex("rules_bot"))
async def rules_bot_media(client, callback_query):
    buttons = await get_buttons()
    button_list = []
    for button in buttons:
        button_id = str(button.get("_id"))
        button_name = button.get("name")
        if not (button_id and button_name):
            print(f"Data tidak lengkap untuk button: {button}")
            continue
        button_list.append(
            InlineKeyboardButton(
                text=button_name,
                callback_data=f"create|{button_id}"
            )
        )
    if not button_list:
        default_button = InlineKeyboardButton(text="MEDIA 2K", callback_data="default_action")
        button_list.append(default_button)
    keyboard = InlineKeyboardMarkup([button_list[i:i + 2] for i in range(0, len(button_list), 2)])
    try:
        rules_text = await get_rules()
        await callback_query.edit_message_text(rules_text, reply_markup=keyboard)
    except Exception as e:
        await callback_query.message.reply(f"<b>Terjadi kesalahan:</b> {str(e)}")


@bot.on_callback_query(filters.regex("default_action"))
async def default_action(_, callback_query):
    try:
        await callback_query.answer("❌ Owner Belum Mengatur Link", show_alert=True)
    except Exception as e:
        await callback_query.answer(f"<b>Terjadi kesalahan:</b> {str(e)}", show_alert=True)

SUCCESS = """
<b>🛍️ Payment Invoice</b>
> {pay}

<b>Details Payment:</b>
- Name: <b>{name}</b>
- Total Harga: <b>{price}</b>

Silahkan Lakukan Pembayaran Yang Sudah Ditentukan.
"""

@bot.on_callback_query(filters.regex("^create\\|"))
async def create_payment_link(client, callback_query):
    user_id = callback_query.from_user.id
    if not await get_saweria():
        return await callback_query.answer("❌ Username Saweria Tidak Ditemukan!", show_alert=True)
    try:
        button_id = callback_query.data.split("|")[1]
        button_data = await get_button_by_id(button_id)
    except (IndexError, ValueError):
        return await callback_query.message.reply("<b>⚠️ Data tombol tidak valid!</b>")
    if not button_data:
        return await callback_query.message.reply("<b>⚠️ Data tombol tidak ditemukan!</b>")
    button_name = button_data.get("name")
    price = button_data.get("price")
    chat_id = button_data.get("chat_id")
    maintenance = await get_maintenance()
    if not maintenance:
        return await callback_query.answer("🛠️ BOT SEDANG PERBAIKAN - KEMBALI LAGI NANTI", show_alert=True)
    try:
        qr_string, transaction_id = saweria.create_payment_qr(await get_saweria(), price, button_name, "bottycustore@gmail.com", chat_id)
        qris_path = f"QR_{callback_query.message.id}.png"
        saweria.create_qris(qr_string, qris_path)
        total_price = f"Rp.{int(price):,}".replace(",", ".")
        LOGGER("INFO").info(f"🌀 Pembayaran Pending {transaction_id}")

        await callback_query.message.reply_photo(
            photo=qris_path,
            caption=SUCCESS.format(pay=transaction_id, name=button_name, price=total_price),
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ Sudah Membayar", callback_data=f"success|{transaction_id}|{chat_id}")],
                [InlineKeyboardButton("Cancel", callback_data="cancel")]
            ])
        )
        os.remove(qris_path)
    except Exception as e:
        await callback_query.message.reply(f"<b>Terjadi kesalahan:</b> {str(e)}")


@bot.on_callback_query(filters.regex("^success\\|"))
async def view_transaction(client, callback_query):
    try:
        data_parts = callback_query.data.split("|")
        if len(data_parts) < 3:
            return await callback_query.message.reply('<b>⚠️ Data transaksi tidak valid!</b>')
        _, pay_invoice, chat_id = data_parts
        status, amount = saweria.cek_status(pay_invoice)
        if status == "SUKSES":
            await callback_query.message.delete()
            LOGGER("INFO").info(f"✅ Pembayaran Berhasil {pay_invoice}")
            await create_chat_invite(callback_query, pay_invoice, chat_id)
            await create_logger_link(callback_query, pay_invoice, amount)
            return
        elif status == "PENDING":
            return await callback_query.answer("⚠️ Pembayaran masih pending, silakan selesaikan!", show_alert=True)
    except Exception as e:
        return await callback_query.message.reply(f"<b>Terjadi kesalahan:</b> {str(e)}")


@bot.on_callback_query(filters.regex("cancel"))
async def cancel(client, callback_query):
    user_id = callback_query.from_user.id
    await callback_query.message.delete()
    LOGGER("INFO").info(f"❌ Pembayaran Dibatalkan.")
    await callback_query.message.reply("<b>❌ Pembayaran Dibatalkan.</b>")
    
async def create_chat_invite(callback_query, pay_invoice, chat_id):
    try:
        expire_time = datetime.datetime.now() + timedelta(hours=1)
        invite_link = await bot.create_chat_invite_link(chat_id, member_limit=1, expire_date=expire_time)
        await callback_query.message.reply(
            "TERIMAKASIH SUDAH JOIN!"
            "LINK HANYA BISA DIAKSES 1x (JANGAN OUT)"
            "LINK HANYA BERLAKU SATU JAM - JANGAN SAMPE EXPIRED\n\n"
            f"{invite_link.invite_link}",
            disable_web_page_preview=True
        )
    except Exception as e:
        await callback_query.message.reply(f"<b>Terjadi kesalahan:</b> `{str(e)}`")
        return

async def create_logger_link(cb, pay_invoice, price):
    if not await get_status_logger() and not await get_logger():
        return
        
    chat = await bot.get_chat(await get_logger())
    nominal = f"Rp.{int(price):,.2f}".replace(",", ".")
    mention = f"@{cb.from_user.username}" if cb.from_user.username else cb.from_user.mention

    view_profile_button = InlineKeyboardButton(
        "Profile", 
        url=f"t.me/{cb.from_user.username}"
    )
    
    try:
        message = await bot.send_message(
            chat_id=chat.id,
            text=(
                f"<b>🆕 Pengguna Membeli Link!</b>\n\n"
                f"<b>👤 Nama:</b> {mention}\n"
                f"<b>💰 Total Harga:</b> {nominal}\n"
                f"<b>🆔 Pay Invoice:</b> `{pay_invoice}`\n"
            ),
            reply_markup=InlineKeyboardMarkup([[view_profile_button]])
        )
    except Exception as e:
        await cb.message.reply(f"<b>Terjadi kesalahan:</b> `{str(e)}`")
        return
