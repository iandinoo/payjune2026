import json
import uuid

import httpx
import qrcode
import random
import aiohttp
import hashlib
import aiohttp
import requests

from PIL import Image
from io import BytesIO
from bs4 import BeautifulSoup

from pyrogram import Client

from httpx import AsyncClient, HTTPStatusError

def create_payment_string(saweria_username, amount: int, sender: str, email: str, pesan: str) -> dict:
    if not saweria_username or not amount or not sender or not email or not pesan:
        raise ValueError("Parameter is missing!")

    response = requests.get(f"https://saweria.co/{saweria_username}")
    soup = BeautifulSoup(response.text, "html.parser")
    
    next_data_script = soup.find(id='__NEXT_DATA__')
    if not next_data_script:
        raise ValueError("Saweria account not found")
    
    next_data = json.loads(next_data_script.text)
    user_id = next_data.get("props", {}).get("pageProps", {}).get("data", {}).get("id")
    if not user_id:
        raise ValueError("Saweria account not found")
    
    payload = {
        "agree": True,
        "notUnderage": True,
        "message": pesan,
        "amount": int(amount),
        "payment_type": "qris",
        "vote": "",
        "currency": "IDR",
        "customer_info": {
            "first_name": sender,
            "email": email,
            "phone": ""
        }
    }
    ps = requests.post(f"https://backend.saweria.co/donations/{user_id}", json=payload)
    pc = ps.json()["data"]
    return pc
    
def create_payment_qr(saweria_username, amount: int, sender: str, email: str, pesan: str) -> list:
    payment_details = create_payment_string(saweria_username, amount, sender, email, pesan)  
    return [payment_details["qr_string"], payment_details["id"]]
    
def cek_status(pay_invoice):
    url = f"https://backend.saweria.co/donations/qris/{pay_invoice}"
    response = requests.get(url)
    result = response.text
    try:
        hasil = json.loads(result)
        status = hasil['data']['qr_string']
        amount = hasil['data']['amount_raw']
        if status == "":
            return "SUKSES", amount
        else:
            return "PENDING", amount
    except Exception as e:
        return "❌ Pembayaran Gagal"

def create_qris(data, path):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )

    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill='black', back_color='white')
    
    img.save(path)
    return path
    
