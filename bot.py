import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import requests
import json
import time
import threading
import os
import html
import re
import concurrent.futures
import sys

try:
    from telebot.types import CopyTextButton
    HAS_COPY_BTN = True
except ImportError:
    HAS_COPY_BTN = False

# ==========================================
# --- 🔴 কনফিগারেশন ও হার্ডকোডেড লিংক 🔴 ---
# ==========================================
TOKEN = "8897200296:AAEamY_pXe_93BDZhGHFyH6DlV7xrNeIbqE"  
ADMIN_ID = 7244375873

# 🟢 API Configuration
BASE_URL = "http://xeron.network:8080/XRSB663097/@public/api" 
API_KEY = "XRS68ED6BD"  # 👈 আপনার আসল API Key

# 📢 লিংক এবং গ্রুপ আইডি
MAIN_CHANNEL_LINK = "https://t.me/hardotpsystem10" 
OTP_GROUP_LINK = "https://t.me/+1FcPgJuJ2Tg4ODI1"        
BOT_URL = "https://t.me/Newotprecivernumberbot"          
RANGE_NETWORK_LINK = "https://t.me/+gwrqQSLAiNtjNzM1"

OTP_GROUP_ID = "-1004348738356"  # 👈 যেখানে OTP যাবে
RANGE_GROUP_ID = "-1004309488724" # 👈 যেখানে লাইভ রেঞ্জ আপডেট যাবে (আপনার আসল আইডি বসাবেন)

MASK_TEXT = "ABIROTP" 

bot = telebot.TeleBot(TOKEN)
DATA_FILE = "ABIROTP.json"

api_session = requests.Session()

pending_otps = {}  
traffic_cooldowns = {} 
processed_otps_cache = set() 
last_bot_messages = {} 
data_lock = threading.RLock()

# 🔴 লাইভ ডেটা এবং রেঞ্জ ট্র্যাকার
live_traffic_cache = {}
seen_console_hits = [] # নতুন রেঞ্জ সাথে সাথে ধরার জন্য

daily_stats = {
    "date": time.strftime("%Y-%m-%d"),
    "numbers": 0,
    "otps": 0
}

def update_stats(typ):
    global daily_stats
    current_date = time.strftime("%Y-%m-%d")
    with data_lock:
        if daily_stats["date"] != current_date:
            daily_stats = {"date": current_date, "numbers": 0, "otps": 0}
        if typ == "number":
            daily_stats["numbers"] += 1
        elif typ == "otp":
            daily_stats["otps"] += 1

# ==========================================
# --- ১৯৩+ দেশের ডিকশনারি কালেকশন ---
# ==========================================
CALLING_CODES = {
    "1": "USA", "7": "Russia", "20": "Egypt", "27": "South Africa", "30": "Greece", "31": "Netherlands", "32": "Belgium", "33": "France",
    "34": "Spain", "36": "Hungary", "39": "Italy", "40": "Romania", "41": "Switzerland", "43": "Austria", "44": "United Kingdom", 
    "45": "Denmark", "46": "Sweden", "47": "Norway", "48": "Poland", "49": "Germany", "51": "Peru", "52": "Mexico", "53": "Cuba",
    "54": "Argentina", "55": "Brazil", "56": "Chile", "57": "Colombia", "58": "Venezuela", "60": "Malaysia", "61": "Australia", 
    "62": "Indonesia", "63": "Philippines", "64": "New Zealand", "65": "Singapore", "66": "Thailand", "81": "Japan", "82": "South Korea", 
    "84": "Vietnam", "86": "China", "90": "Turkey", "91": "India", "92": "Pakistan", "93": "Afghanistan", "94": "Sri Lanka", "95": "Myanmar",
    "98": "Iran", "211": "South Sudan", "212": "Morocco", "213": "Algeria", "216": "Tunisia", "218": "Libya", "220": "Gambia", 
    "221": "Senegal", "222": "Mauritania", "223": "Mali", "224": "Guinea", "225": "Ivory Coast", "226": "Burkina Faso", "227": "Niger", 
    "228": "Togo", "229": "Benin", "230": "Mauritius", "231": "Liberia", "232": "Sierra Leone", "233": "Ghana", "234": "Nigeria", 
    "235": "Chad", "236": "Central African Republic", "237": "Cameroon", "238": "Cape Verde", "239": "Sao Tome and Principe", 
    "240": "Equatorial Guinea", "241": "Gabon", "242": "Congo", "243": "DR Congo", "244": "Angola", "245": "Guinea-Bissau", 
    "246": "Diego Garcia", "247": "Ascension", "248": "Seychelles", "249": "Sudan", "250": "Rwanda", "251": "Ethiopia", "252": "Somalia", 
    "253": "Djibouti", "254": "Kenya", "255": "Tanzania", "256": "Uganda", "257": "Burundi", "258": "Mozambique", "260": "Zambia", 
    "261": "Madagascar", "262": "Reunion", "263": "Zimbabwe", "264": "Namibia", "265": "Malawi", "266": "Lesotho", "267": "Botswana", 
    "268": "Eswatini", "269": "Comoros", "290": "Saint Helena", "291": "Eritrea", "297": "Aruba", "298": "Faroe Islands", "299": "Greenland", 
    "350": "Gibraltar", "351": "Portugal", "352": "Luxembourg", "353": "Ireland", "354": "Iceland", "355": "Albania", "356": "Malta", 
    "357": "Cyprus", "358": "Finland", "359": "Bulgaria", "370": "Lithuania", "371": "Latvia", "372": "Estonia", "373": "Moldova", 
    "374": "Armenia", "375": "Belarus", "376": "Andorra", "377": "San Marino", "378": "Monaco", "380": "Ukraine", "381": "Serbia", 
    "382": "Montenegro", "383": "Kosovo", "385": "Croatia", "386": "Slovenia", "387": "Bosnia", "389": "North Macedonia", 
    "420": "Czech Republic", "421": "Slovakia", "423": "Liechtenstein", "500": "Falkland Islands", "501": "Belize", "502": "Guatemala", 
    "503": "El Salvador", "504": "Honduras", "505": "Nicaragua", "506": "Costa Rica", "507": "Panama", "508": "St. Pierre & Miquelon", 
    "509": "Haiti", "590": "Guadeloupe", "591": "Bolivia", "592": "Guyana", "593": "Ecuador", "594": "French Guiana", "595": "Paraguay", 
    "596": "Martinique", "597": "Suriname", "598": "Uruguay", "599": "Curacao", "670": "East Timor", "672": "Antarctica", "673": "Brunei", 
    "674": "Nauru", "675": "Papua New Guinea", "676": "Tonga", "677": "Solomon Islands", "678": "Vanuatu", "679": "Fiji", "680": "Palau", 
    "681": "Wallis and Futuna", "682": "Cook Islands", "683": "Niue", "685": "Samoa", "686": "Kiribati", "687": "New Caledonia", 
    "688": "Tuvalu", "689": "French Polynesia", "690": "Tokelau", "691": "Micronesia", "692": "Marshall Islands", "850": "North Korea", 
    "852": "Hong Kong", "853": "Macau", "855": "Cambodia", "856": "Laos", "880": "Bangladesh", "886": "Taiwan", "960": "Maldives", 
    "961": "Lebanon", "962": "Jordan", "963": "Syria", "964": "Iraq", "965": "Kuwait", "966": "Saudi Arabia", "967": "Yemen", "968": "Oman", 
    "970": "Palestine", "971": "UAE", "972": "Israel", "973": "Bahrain", "974": "Qatar", "975": "Bhutan", "976": "Mongolia", "977": "Nepal", 
    "992": "Tajikistan", "993": "Turkmenistan", "994": "Azerbaijan", "995": "Georgia", "996": "Kyrgyzstan", "998": "Uzbekistan"
}

COUNTRY_FLAGS = {
    "afghanistan": "🇦🇫", "albania": "🇦🇱", "algeria": "🇩🇿", "andorra": "🇦🇩", "angola": "🇦🇴", "argentina": "🇦🇷", "armenia": "🇦🇲", "australia": "🇦🇺",
    "austria": "🇦🇹", "azerbaijan": "🇦🇿", "bahamas": "🇧🇸", "bahrain": "🇧🇭", "bangladesh": "🇧🇩", "barbados": "🇧🇧", "belarus": "🇧🇾", "belgium": "🇧🇪",
    "belize": "🇧🇿", "benin": "🇧🇯", "bhutan": "🇧🇹", "bolivia": "🇧🇴", "bosnia": "🇧🇦", "botswana": "🇧🇼", "brazil": "🇧🇷", "brunei": "🇧🇳",
    "bulgaria": "🇧🇬", "burkina faso": "🇧🇫", "burundi": "🇧🇮", "cambodia": "🇰🇭", "cameroon": "🇨🇲", "canada": "🇨🇦", "central african republic": "🇨🇫", "chad": "🇹🇩", "chile": "🇨🇱", "china": "🇨🇳",
    "colombia": "🇨🇴", "comoros": "🇰🇲", "congo": "🇨🇬", "dr congo": "🇨🇩", "costa rica": "🇨🇷", "croatia": "🇭🇷", "cuba": "🇨🇺", "cyprus": "🇨🇾", "czech republic": "🇨🇿", "denmark": "🇩🇰",
    "djibouti": "🇩🇯", "dominican republic": "🇩🇴", "ecuador": "🇪🇨", "egypt": "🇪🇬", "el salvador": "🇸🇻", "equatorial guinea": "🇬🇶", "eritrea": "🇪🇷", "estonia": "🇪🇪", "ethiopia": "🇪🇹", "fiji": "🇫🇯",
    "finland": "🇫🇮", "france": "🇫🇷", "gabon": "🇬🇦", "gambia": "🇬🇲", "georgia": "🇬🇪", "germany": "🇩🇪", "ghana": "🇬🇭", "greece": "🇬🇷", "guatemala": "🇬🇹", "guinea": "🇬🇳", "guinea-bissau": "🇬🇼",
    "guyana": "🇬🇾", "haiti": "🇭🇹", "honduras": "🇭🇳", "hungary": "🇭🇺", "iceland": "🇮🇸", "india": "🇮🇳", "indonesia": "🇮🇩", "iran": "🇮🇷", "iraq": "🇮🇶", "ireland": "🇮🇪", "israel": "🇮🇱", "italy": "🇮🇹", "jamaica": "🇯🇲", "japan": "🇯🇵", "jordan": "🇯🇴",
    "kazakhstan": "🇰🇿", "kenya": "🇰🇪", "kuwait": "🇰🇼", "kyrgyzstan": "🇰🇬", "laos": "🇱🇦", "latvia": "🇱🇻", "lebanon": "🇱🇧", "lesotho": "🇱🇸", "liberia": "🇱🇷", "libya": "🇱🇾", "liechtenstein": "🇱🇮",
    "lithuania": "🇱🇹", "luxembourg": "🇱🇺", "madagascar": "🇲🇬", "malawi": "🇲🇼", "malaysia": "🇲🇾", "maldives": "🇲🇻", "mali": "🇲🇱", "malta": "🇲🇹", "mauritania": "🇲🇷", "mauritius": "🇲🇺", "mexico": "🇲🇽", "moldova": "🇲🇩", "mongolia": "🇲🇳", "morocco": "🇲🇦", "mozambique": "🇲🇿", "myanmar": "🇲🇲", "namibia": "🇳🇦",
    "nepal": "🇳🇵", "netherlands": "🇳🇱", "new zealand": "🇳🇿", "nicaragua": "🇳🇮", "niger": "🇳🇪", "nigeria": "🇳🇬", "norway": "🇳🇴", "oman": "🇴🇲",
    "pakistan": "🇵🇰", "palestine": "🇵🇸", "panama": "🇵🇦", "paraguay": "🇵🇾", "peru": "🇵🇪", "philippines": "🇵🇭", "poland": "🇵🇱", "portugal": "🇵🇹",
    "qatar": "🇶🇦", "romania": "🇷🇴", "russia": "🇷🇺", "rwanda": "🇷🇼", "saudi arabia": "🇸🇦", "senegal": "🇸🇳", "serbia": "🇷🇸", "singapore": "🇸🇬",
    "slovakia": "🇸🇰", "slovenia": "🇸🇮", "somalia": "🇸🇴", "south africa": "🇿🇦", "south korea": "🇰🇷", "spain": "🇪🇸", "sri lanka": "🇱🇰", "sudan": "🇸🇩",
    "sweden": "🇸🇪", "switzerland": "🇨🇭", "syria": "🇸🇾", "taiwan": "🇹🇼", "tajikistan": "🇹🇯", "tanzania": "🇹🇿", "thailand": "🇹🇭", "togo": "🇹🇬",
    "tunisia": "🇹🇳", "turkey": "🇹🇷", "uganda": "🇺🇬", "ukraine": "🇺🇦", "united arab emirates": "🇦🇪", "united kingdom": "🇬🇧", "united states": "🇺🇸",
    "uruguay": "🇺🇾", "uzbekistan": "🇺🇿", "venezuela": "🇻🇪", "vietnam": "🇻🇳", "yemen": "🇾🇪", "zambia": "🇿🇲", "zimbabwe": "🇿🇼",
    "usa": "🇺🇸", "uk": "🇬🇧", "uae": "🇦🇪", "hong kong": "🇭🇰", "universal": "🌍", "global": "🌍"
}

COUNTRY_ISO = {
    "bangladesh": "BD", "india": "IN", "pakistan": "PK", "cameroon": "CM", "vietnam": "VN", "indonesia": "ID", "united states": "US", "usa": "US",
    "united kingdom": "GB", "uk": "GB", "russia": "RU", "brazil": "BR", "nigeria": "NG", "philippines": "PH", "egypt": "EG", "turkey": "TR",
    "thailand": "TH", "myanmar": "MM", "south africa": "ZA", "colombia": "CO", "kenya": "KE", "argentina": "AR", "algeria": "DZ", "sudan": "SD",
    "uae": "AE", "canada": "CA", "australia": "AU", "germany": "DE", "france": "FR", "italy": "IT", "spain": "ES", "japan": "JP",
    "china": "CN", "mexico": "MX", "saudi arabia": "SA", "malaysia": "MY", "singapore": "SG", "netherlands": "NL", "sweden": "SE", "norway": "NO",
    "denmark": "DK", "finland": "FI", "ireland": "IE", "belgium": "BE", "switzerland": "CH", "austria": "AT", "poland": "PL", "ukraine": "UA",
    "romania": "RO", "czech republic": "CZ", "hungary": "HU", "portugal": "PT", "greece": "GR", "israel": "IL", "south korea": "KR", "taiwan": "TW",
    "hong kong": "HK", "new zealand": "NZ", "chile": "CL", "peru": "PE", "morocco": "MA", "tunisia": "TN", "ghana": "GH", "ethiopia": "ET",
    "tanzania": "TZ", "uganda": "UG", "rwanda": "RW", "mozambique": "MZ", "senegal": "SN", "mali": "ML", "niger": "NE", "burkina faso": "BF",
    "benin": "BJ", "togo": "TG", "liberia": "LR", "sierra leone": "SL", "guinea": "GN", "gambia": "GM", "mauritania": "MR", "zambia": "ZM",
    "zimbabwe": "ZW", "malawi": "MW", "botswana": "BW", "namibia": "NA", "lesotho": "LS", "mauritius": "MU", "seychelles": "SC", "comoros": "KM",
    "madagascar": "MG", "somalia": "SO", "djibouti": "DJ", "eritrea": "ER", "burundi": "BI", "chad": "TD", "congo": "CG", "central african republic": "CF",
    "equatorial guinea": "GQ", "libya": "LY", "yemen": "YE", "oman": "OM", "qatar": "QA", "bahrain": "BH", "kuwait": "KW", "jordan": "JO",
    "lebanon": "LB", "iraq": "IQ", "syria": "SY", "iran": "IR", "afghanistan": "AF", "turkmenistan": "TM", "uzbekistan": "UZ", "kazakhstan": "KZ",
    "kyrgyzstan": "KG", "tajikistan": "TJ", "azerbaijan": "AZ", "georgia": "GE", "armenia": "AM", "mongolia": "MN", "nepal": "NP", "bhutan": "BT",
    "sri lanka": "LK", "maldives": "MV", "brunei": "BN", "cambodia": "KH", "laos": "LA", "fiji": "FJ", "venezuela": "VE",
    "panama": "PA", "costa rica": "CR", "nicaragua": "NI", "honduras": "HN", "el salvador": "SV", "guatemala": "GT", "belize": "BZ", "cuba": "CU",
    "jamaica": "JM", "haiti": "HT", "dominican republic": "DO", "bahamas": "BS", "barbados": "BB", "iceland": "IS", "luxembourg": "LU", "slovenia": "SI",
    "croatia": "HR", "bosnia": "BA", "montenegro": "ME", "albania": "AL", "moldova": "MD", "belarus": "BY", "lithuania": "LT", "latvia": "LV",
    "estonia": "EE", "slovakia": "SK", "bulgaria": "BG", "serbia": "RS", "paraguay": "PY", "uruguay": "UY", "ecuador": "EC", "bolivia": "BO"
}

EMOJI_COLLECTION = {
    "facebook": "📘", "whatsapp": "💚", "telegram": "✈️", "instagram": "📷", "tiktok": "🎵", "google": "🔍", "gmail": "📧",
    "done": "✅", "cross": "❌", "warning": "⚠️", "waiting": "🔄", "world": "🌐", "user": "👤", "crown": "👑", "star": "⭐", "fire": "🔥"
}

def get_country_from_range(rng):
    clean_rng = str(rng).upper().replace("X", "").replace("+", "")
    for length in [4, 3, 2, 1]:
        if len(clean_rng) >= length:
            prefix = clean_rng[:length]
            if prefix in CALLING_CODES: return CALLING_CODES[prefix]
    return "Global"

def get_country_flag(country_name):
    if not country_name: return "🌍"
    name = str(country_name).lower().strip()
    if name in COUNTRY_FLAGS: return COUNTRY_FLAGS[name]
    for key, flag in COUNTRY_FLAGS.items():
        if key in name: return flag
    return "🌍"

def get_iso_code(country_name):
    if not country_name: return "UN"
    name = str(country_name).lower().strip()
    if name in COUNTRY_ISO: return COUNTRY_ISO[name]
    for key, iso in COUNTRY_ISO.items():
        if key in name: return iso
    return name[:2].upper() if len(name) >= 2 else "UN"

def emo(keyword, default="✨"):
    if not keyword: return default
    kw = str(keyword).lower().strip()
    if kw in EMOJI_COLLECTION: return EMOJI_COLLECTION[kw]
    for key, val in EMOJI_COLLECTION.items():
        if key in kw: return val
    return default

def mask_number(phone):
    phone_str = str(phone).replace('+', '')
    if len(phone_str) > 8:
        first_part = phone_str[:len(phone_str)-5]
        if len(first_part) > 5: first_part = phone_str[:5]
        return f"+{first_part}{MASK_TEXT}{phone_str[-4:]}"
    return f"+{phone_str}"

def extract_code(text):
    match_with_space = re.search(r'\b(\d{3})[-\s]?(\d{3,4})\b', text)
    if match_with_space: return match_with_space.group(1) + match_with_space.group(2)
    match = re.search(r'\b\d{4,8}\b', text)
    return match.group(0) if match else text

def detect_service_from_sms(sms, default_service):
    sms_lower = str(sms).lower()
    if "instagram" in sms_lower or "ig" in sms_lower: return "Instagram"
    elif "facebook" in sms_lower or "fb" in sms_lower: return "Facebook"
    elif "whatsapp" in sms_lower or "wa" in sms_lower: return "WhatsApp"
    elif "telegram" in sms_lower or "tg" in sms_lower: return "Telegram"
    return default_service

# ==========================================
# --- Data Management (JSON Cache) ---
# ==========================================
cached_db = None 
def load_data():
    global cached_db
    with data_lock:
        if cached_db is not None: return cached_db
        if not os.path.exists(DATA_FILE):
            default_data = {"users": [], "watermark": "VIP NUMBER CLUB", "bulk_limit": 1, "user_stats": {}, "banned": []}
            with open(DATA_FILE, "w", encoding='utf-8') as f: json.dump(default_data, f, indent=4)
            cached_db = default_data
            return default_data
        try:
            with open(DATA_FILE, "r", encoding='utf-8') as f:
                data = json.loads(f.read().strip())
                if "bulk_limit" not in data: data["bulk_limit"] = 1
                if "users" not in data: data["users"] = []
                if "banned" not in data: data["banned"] = []
                if "user_stats" not in data: data["user_stats"] = {}
                cached_db = data
                return data
        except: return {"users": [], "bulk_limit": 1, "user_stats": {}, "banned": []}

def save_data(data):
    global cached_db
    with data_lock:
        cached_db = data
        threading.Thread(target=lambda d: json.dump(d, open(DATA_FILE, "w", encoding='utf-8'), indent=4), args=(data,), daemon=True).start()

def add_user(user_id):
    data = load_data()
    if user_id not in data.get("users", []):
        data.setdefault("users", []).append(user_id)
        save_data(data)

def is_user_banned(user_id):
    data = load_data()
    return user_id in data.get("banned", [])

def get_api_headers(): 
    return {'mauthapi': API_KEY, 'API-Key': API_KEY, 'Authorization': f'Bearer {API_KEY}', 'Content-Type': 'application/json'}

# ==========================================
# --- 🔴 LIVE TRAFFIC MONITOR (INSTANT ALERTS) ---
# ==========================================
def background_traffic_monitor():
    while True:
        try:
            res = api_session.get(f"{BASE_URL}/console", headers=get_api_headers(), timeout=10).json()
            if res.get("meta", {}).get("code") == 200:
                current_time = time.time()
                data_field = res.get("data", [])
                hits = data_field.get("hits", []) if isinstance(data_field, dict) else data_field
                
                for hit in hits:
                    rng = str(hit.get("range", hit.get("number", ""))).strip()
                    sid = str(hit.get("sid", "unknown")).strip().lower()
                    hit_time = str(hit.get("time", "0")) # API থেকে ইউনিক টাইম স্ট্যাম্প
                    
                    if rng and sid:
                        clean_rng = rng.upper().replace("X", "").replace("+", "")
                        
                        # ১. ইউজার মেনুর জন্য ক্যাশ আপডেট
                        if sid not in live_traffic_cache:
                            live_traffic_cache[sid] = {}
                        live_traffic_cache[sid][clean_rng] = current_time
                        
                        # ২. 🔴 রেঞ্জ গ্রুপে সাথে সাথে আপডেট পাঠানো (কোনো ৩০ মিনিটের লিমিট নেই)
                        try:
                            # ইউনিক সিগনেচার দিয়ে চেক করা (যেন একই ডেটা বারবার না যায়)
                            hit_signature = f"{sid}_{clean_rng}_{hit_time}"
                            
                            if hit_signature not in seen_console_hits:
                                seen_console_hits.append(hit_signature)
                                
                                # লিস্ট যেন বেশি বড় না হয়, তাই পুরনো ডেটা মুছে ফেলা
                                if len(seen_console_hits) > 1000:
                                    seen_console_hits.pop(0)
                                
                                c_name = get_country_from_range(clean_rng)
                                flag = get_country_flag(c_name)
                                srv_emoji = emo(sid)
                                
                                msg = f"🔥 <b>NEW LIVE TRAFFIC DETECTED</b> 🔥\n━━━━━━━━━━━━━━━━━━\n{flag} <b>Country:</b> {c_name.upper()}\n{srv_emoji} <b>Service:</b> {sid.capitalize()}\n🎯 <b>Range:</b> <code>{clean_rng}</code>"
                                
                                markup = InlineKeyboardMarkup()
                                markup.add(InlineKeyboardButton("🤖 Get Number (Bot)", url=BOT_URL))
                                
                                if RANGE_GROUP_ID and RANGE_GROUP_ID != "-100XXXXXXXXXX":
                                    bot.send_message(RANGE_GROUP_ID, msg, parse_mode="HTML", reply_markup=markup)
                        except: pass
        except Exception as e:
            pass
            
        time.sleep(8)

def clean_and_send(chat_id, text, reply_markup=None, user_msg=None, is_main_menu=False):
    if user_msg:
        try: bot.delete_message(chat_id, user_msg.message_id)
        except: pass
    if chat_id in last_bot_messages:
        try: bot.delete_message(chat_id, last_bot_messages[chat_id])
        except: pass
    try:
        clean_text = re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', text)
        sent_msg = bot.send_message(chat_id, clean_text, parse_mode="HTML", reply_markup=reply_markup)
        if not is_main_menu: last_bot_messages[chat_id] = sent_msg.message_id
        else:
            if chat_id in last_bot_messages: del last_bot_messages[chat_id]
        return sent_msg
    except: return None

# ==========================================
# --- Menus ---
# ==========================================
def get_main_menu(user_id):
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(KeyboardButton("📱 GET NUMBER"), KeyboardButton("📊 TRAFFIC"))
    markup.add(KeyboardButton("📋 Available Country"), KeyboardButton("🔍 Search Range"))
    markup.add(KeyboardButton("👤 My Account"), KeyboardButton("🌐 Range Network"))
    if user_id == ADMIN_ID: markup.add(KeyboardButton("⚙️ ADMIN PANEL"))
    return markup

def get_admin_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🚫 /ban", callback_data="adm_cmd_ban"),
        InlineKeyboardButton("✅ /unban", callback_data="adm_cmd_unban"),
        InlineKeyboardButton("📊 /stats", callback_data="adm_cmd_stats"),
        InlineKeyboardButton("🔄 /restart", callback_data="adm_cmd_restart")
    )
    markup.add(InlineKeyboardButton("🔢 Set Bulk Number Limit", callback_data="admin_set_bulk"))
    return markup

def run_async(func, *args, **kwargs):
    threading.Thread(target=func, args=args, kwargs=kwargs, daemon=True).start()

# ==========================================
# --- Handlers ---
# ==========================================
@bot.message_handler(commands=['start', 'menu'])
def send_welcome(message):
    add_user(message.from_user.id)
    if is_user_banned(message.from_user.id): return
    run_async(show_main_menu, message.chat.id, message.from_user.first_name, message)

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    user_id = message.from_user.id
    text = message.text.strip()
    bot.clear_step_handler_by_chat_id(message.chat.id)
    add_user(user_id)

    if is_user_banned(user_id): return

    if text.startswith('/ban ') and user_id == ADMIN_ID:
        try:
            target_id = int(text.split(' ')[1])
            data = load_data()
            if target_id not in data["banned"]:
                data["banned"].append(target_id)
                save_data(data)
                bot.reply_to(message, f"✅ User {target_id} banned successfully.")
            else: bot.reply_to(message, "User is already banned.")
        except: bot.reply_to(message, "Invalid format. Use: /ban user_id")
        return
        
    elif text.startswith('/unban ') and user_id == ADMIN_ID:
        try:
            target_id = int(text.split(' ')[1])
            data = load_data()
            if target_id in data["banned"]:
                data["banned"].remove(target_id)
                save_data(data)
                bot.reply_to(message, f"✅ User {target_id} unbanned successfully.")
            else: bot.reply_to(message, "User is not banned.")
        except: bot.reply_to(message, "Invalid format. Use: /unban user_id")
        return

    if "GET NUMBER" in text: run_async(show_live_services, message.chat.id, message) 
    elif "TRAFFIC" in text: run_async(show_traffic_search, message.chat.id, message)
    elif "Available Country" in text: run_async(show_available_stock, message.chat.id, message)
    elif "Search Range" in text: clean_and_send(message.chat.id, f"🔍 <b>Send your target Range:</b>\nExample: <code>26134</code>", None, user_msg=message)
    # 🔴 ফিক্স: My Account বাটনের কাজ ফিরিয়ে আনা হয়েছে
    elif "My Account" in text: run_async(show_account_info, message.chat.id, user_id, message)
    # 🔴 ফিক্স: Range Network বাটনের লিংক ফিক্স করা হয়েছে
    elif "Range Network" in text:
        markup = InlineKeyboardMarkup().add(InlineKeyboardButton("➡️ Go to Range Network", url=RANGE_NETWORK_LINK))
        clean_and_send(message.chat.id, "Click below to open Range Network:", markup, user_msg=message)
    elif "ADMIN PANEL" in text and user_id == ADMIN_ID: run_async(show_admin_panel, message.chat.id, message)
    elif re.match(r'^\d+[Xx]*$', text):
        clean_text = text.upper().replace("X", "")
        service_info = {'service_name': "Custom Search", 'country_name': 'Universal', 'range': clean_text}
        run_async(fetch_number, message.chat.id, service_info, True)
    else: run_async(show_main_menu, message.chat.id, message.from_user.first_name, message)

def show_main_menu(chat_id, first_name="User", user_msg=None):
    text = f"👋 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 {html.escape(first_name).upper()}\n\n⭐ 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐎𝐓𝐏 𝐒𝐄𝐑𝐕𝐈𝐂𝐄"
    bot.send_message(chat_id, "Menu Loaded:", reply_markup=get_main_menu(chat_id))
    clean_and_send(chat_id, text, None, user_msg=user_msg, is_main_menu=True)

# 🔴 ফিক্স: My Account এর ইনফরমেশন দেখানোর ফাংশন
def show_account_info(chat_id, user_id, user_msg=None):
    data = load_data()
    stats = data.get("user_stats", {}).get(str(user_id), {"total": 0, "services": {}})
    text = f"👤 <b>MY ACCOUNT</b>\n━━━━━━━━━━━━━━━━━━\n🆔 <b>ID:</b> <code>{user_id}</code>\n✅ <b>Total OTP Received:</b> {stats['total']}\n\n📊 <b>OTP by Service:</b>\n"
    if stats['services']:
        for srv, count in stats['services'].items(): text += f" ┣ {emo(srv)} {srv.capitalize()}: {count}\n"
    else: text += " ┗ No OTPs received yet.\n"
    markup = InlineKeyboardMarkup().add(InlineKeyboardButton("❌ Close", callback_data="close_menu"))
    clean_and_send(chat_id, text, markup, user_msg=user_msg)

def show_admin_panel(chat_id, user_msg=None):
    text = f"👑 <b>ADMIN DASHBOARD</b>"
    clean_and_send(chat_id, text, get_admin_menu(), user_msg=user_msg)

# ==========================================
# --- 🔴 LIVE DYNAMIC MENUS ---
# ==========================================
def show_live_services(chat_id, user_msg=None):
    active_sids = set()
    current_time = time.time()
    
    for sid, ranges in live_traffic_cache.items():
        for rng, last_seen in ranges.items():
            if (current_time - last_seen) <= 1200: # 20 mins
                active_sids.add(sid)
                break

    markup = InlineKeyboardMarkup(row_width=2)
    buttons = []
    
    if "whatsapp" in active_sids: buttons.append(InlineKeyboardButton("💚 WhatsApp", callback_data="lsrv|whatsapp"))
    if "telegram" in active_sids: buttons.append(InlineKeyboardButton("✈️ Telegram", callback_data="lsrv|telegram"))
    if "facebook" in active_sids or "instagram" in active_sids: buttons.append(InlineKeyboardButton("📘📷 FB/INSTAGRAM", callback_data="lsrv|facebook"))
    
    if buttons: markup.add(*buttons)
    markup.add(InlineKeyboardButton("❌ Close Menu", callback_data="close_menu"))
    clean_and_send(chat_id, "🟢 <b>LIVE SERVICES</b> 🟢\n━━━━━━━━━━━━━━━━━━\nSelect a top service below:", markup, user_msg=user_msg)

def show_live_countries(chat_id, target_sid, call_msg_id=None):
    current_time = time.time()
    country_set = set()
    
    ranges_for_sid = live_traffic_cache.get(target_sid, {})
    for rng, last_seen in ranges_for_sid.items():
        if (current_time - last_seen) <= 1200:
            c_name = get_country_from_range(rng)
            country_set.add(c_name)
            
    markup = InlineKeyboardMarkup(row_width=2)
    buttons = []
    for c_name in sorted(country_set):
        flag = get_country_flag(c_name)
        iso = get_iso_code(c_name)
        buttons.append(InlineKeyboardButton(text=f"{flag} {c_name}", callback_data=f"lcnt_c|{iso}|{target_sid}"))
        
    if buttons: markup.add(*buttons)
    markup.add(InlineKeyboardButton("🔙 Back", callback_data="back_to_live_services"))
    
    try: bot.edit_message_text(f"🌍 <b>SELECT COUNTRY FOR {target_sid.upper()}</b>", chat_id, call_msg_id, parse_mode="HTML", reply_markup=markup)
    except: pass

def show_ranges_for_country(chat_id, iso_code, target_sid, call_msg_id=None):
    current_time = time.time()
    markup = InlineKeyboardMarkup(row_width=2)
    buttons = []
    
    ranges_for_sid = live_traffic_cache.get(target_sid, {})
    c_name_full = "Unknown"
    
    for rng, last_seen in ranges_for_sid.items():
        if (current_time - last_seen) <= 1200:
            c_name = get_country_from_range(rng)
            if get_iso_code(c_name) == iso_code:
                c_name_full = c_name
                buttons.append(InlineKeyboardButton(text=f"🎯 {rng}", callback_data=f"fetch_rng|{rng}|{target_sid}"))

    if buttons: markup.add(*buttons)
    markup.add(InlineKeyboardButton("🔙 Back to Countries", callback_data=f"lsrv|{target_sid}"))

    flag = get_country_flag(c_name_full)
    try: bot.edit_message_text(f"{flag} <b>SELECT RANGE FOR {c_name_full.upper()}</b>", chat_id, call_msg_id, parse_mode="HTML", reply_markup=markup)
    except: pass

def show_available_stock(chat_id, user_msg=None):
    current_time = time.time()
    res_text = f"📊 <b>Top Live Stock Under 20m:</b>\n\n"
    has_stock = False
    
    for sid, ranges in live_traffic_cache.items():
        active_ranges = [(rng, last) for rng, last in ranges.items() if (current_time - last) <= 1200]
        if active_ranges:
            has_stock = True
            res_text += f"🔷 <b>{sid.upper()}:</b>\n"
            for rng, last in active_ranges[:5]: 
                c_name = get_country_from_range(rng)
                flag = get_country_flag(c_name)
                res_text += f"   ┗ {flag} {c_name} <code>{rng}</code>\n"
            res_text += "\n"
            
    if not has_stock: res_text = "❌ No active traffic found right now."
    markup = InlineKeyboardMarkup().add(InlineKeyboardButton("❌ Close", callback_data="close_menu"))
    clean_and_send(chat_id, res_text, markup, user_msg=user_msg)

def show_traffic_search(chat_id, user_msg=None):
    markup = InlineKeyboardMarkup().add(InlineKeyboardButton("❌ Close", callback_data="close_menu"))
    msg = clean_and_send(chat_id, f"📊 <b>TRAFFIC CHECK</b>\n━━━━━━━━━━━━━━━━━━\nType service name (e.g. WhatsApp) to check live hits:\nSend /cancel to stop.", markup, user_msg=user_msg)
    if msg: bot.register_next_step_handler_by_chat_id(chat_id, process_api_traffic_search)

def process_api_traffic_search(message):
    if message.text == '/cancel': return
    service_query = message.text.strip().lower()
    ranges_count = {}
    
    try:
        res = api_session.get(f"{BASE_URL}/console", headers=get_api_headers(), timeout=15).json()
        data_field = res.get("data", [])
        hits = data_field.get("hits", []) if isinstance(data_field, dict) else data_field
        for hit in hits:
            if service_query in str(hit.get("sid", "")).lower():
                rng = str(hit.get("range", hit.get("number", "Unknown"))).upper().replace("X", "").replace("+", "")
                ranges_count[rng] = ranges_count.get(rng, 0) + 1
    except: pass 
    
    markup = InlineKeyboardMarkup().add(InlineKeyboardButton("❌ Close", callback_data="close_menu"))
    if ranges_count:
        sorted_ranges = sorted(ranges_count.items(), key=lambda x: x[1], reverse=True)
        res_text = f"📊 <b>Live Hits for {service_query.title()}:</b>\n\n"
        for rng, count in sorted_ranges[:10]: res_text += f"🌍 <code>{rng}</code> [{count} Live Hits]\n"
    else: res_text = f"❌ <b>No active traffic found for this service.</b>"
    
    clean_and_send(message.chat.id, res_text, markup)

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    try: bot.answer_callback_query(call.id)
    except: pass
    chat_id, msg_id, user_id = call.message.chat.id, call.message.message_id, call.from_user.id
    data = load_data()

    if is_user_banned(user_id): return

    if call.data == "close_menu":
        try: bot.delete_message(chat_id, msg_id)
        except: pass
        return

    if call.data == "adm_cmd_ban":
        bot.send_message(chat_id, "To ban a user, type: /ban <user_id>")
    elif call.data == "adm_cmd_unban":
        bot.send_message(chat_id, "To unban a user, type: /unban <user_id>")
    elif call.data == "adm_cmd_stats":
        stats_text = f"📊 <b>BOT STATS</b>\n\n👥 Total Users: {len(data.get('users', []))}\n📱 Numbers Today: {daily_stats['numbers']}\n📩 OTP Today: {daily_stats['otps']}"
        bot.send_message(chat_id, stats_text, parse_mode="HTML")
    elif call.data == "adm_cmd_restart":
        bot.send_message(chat_id, "🔄 <b>Restarting Bot...</b>", parse_mode="HTML")
        os.execl(sys.executable, sys.executable, *sys.argv)

    elif call.data == "admin_set_bulk":
        markup = InlineKeyboardMarkup(row_width=3)
        markup.add(
            InlineKeyboardButton("20", callback_data="set_bulk_20"),
            InlineKeyboardButton("50", callback_data="set_bulk_50"),
            InlineKeyboardButton("100+", callback_data="set_bulk_100")
        )
        markup.add(
            InlineKeyboardButton("1 (Default)", callback_data="set_bulk_1"),
            InlineKeyboardButton("5", callback_data="set_bulk_5"),
            InlineKeyboardButton("10", callback_data="set_bulk_10")
        )
        markup.add(InlineKeyboardButton("🔙 Cancel", callback_data="back_to_admin"))
        try: bot.edit_message_text(f"🔢 <b>Select Bulk Number Limit:</b>\nCurrent Limit: {data.get('bulk_limit', 1)}", chat_id, msg_id, parse_mode="HTML", reply_markup=markup)
        except: pass
        
    elif call.data.startswith("set_bulk_"):
        limit_str = call.data.split("_")[2]
        limit = int(limit_str.replace("+", ""))
        data["bulk_limit"] = limit
        save_data(data)
        try: bot.edit_message_text(f"✅ Users will now get {limit_str} numbers at once!", chat_id, msg_id)
        except: pass
        
    elif call.data == "back_to_admin": run_async(show_admin_panel, chat_id)
    elif call.data == "back_to_live_services": run_async(show_live_services, chat_id)
    elif call.data.startswith("lsrv|"): run_async(show_live_countries, chat_id, call.data.split("|")[1], msg_id)
    elif call.data.startswith("lcnt_c|"): 
        parts = call.data.split("|")
        run_async(show_ranges_for_country, chat_id, parts[1], parts[2], msg_id)
        
    elif call.data.startswith("fetch_rng|") or call.data.startswith("chg_d|"):
        parts = call.data.split("|")
        range_id, sid_actual = parts[1], parts[2]
        c_name = get_country_from_range(str(range_id).upper().replace("X", ""))
        service_info = {'service_name': sid_actual, 'country_name': c_name, 'range': range_id}
        try: bot.delete_message(chat_id, msg_id)
        except: pass
        run_async(fetch_number, chat_id, service_info, False)

# ==========================================
# --- 🔴 CORE API: GET NUMBER & RECEIVE OTP ---
# ==========================================
def fetch_number(chat_id, service_info, is_custom=False):
    bot.send_message(chat_id, f"{emo('waiting')} <b>Extracting numbers...</b>", parse_mode="HTML")
    data = load_data()
    bulk_limit = data.get("bulk_limit", 1)  
    
    payload = {"range": service_info['range']} 
    allocated_numbers = []
    
    def fetch_single():
        try:
            response = api_session.post(f"{BASE_URL}/getnum", json=payload, headers=get_api_headers(), timeout=10)
            res_data = response.json()
            if res_data.get("meta", {}).get("code") == 200:
                number = res_data["data"]["full_number"]
                clean_number = res_data["data"]["no_plus_number"]
                return (number, clean_number)
        except: pass
        return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=bulk_limit) as executor:
        futures = [executor.submit(fetch_single) for _ in range(bulk_limit)]
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            if res:
                allocated_numbers.append(res)
                update_stats("number")

    if not allocated_numbers:
        bot.send_message(chat_id, "❌ Range Out of Stock or API Error!")
        return

    markup = InlineKeyboardMarkup(row_width=1)
    for idx, (num, c_num) in enumerate(allocated_numbers, 1):
        flag = get_country_flag(service_info['country_name'])
        markup.add(InlineKeyboardButton(text=f"{flag} 📋 {num}", copy_text=CopyTextButton(text=str(num))) if HAS_COPY_BTN else InlineKeyboardButton(text=f"{flag} 📋 {num}", callback_data="ignore"))
        
        with data_lock:
            pending_otps[c_num] = {"chat_id": chat_id, "phone_number": num, "service_info": service_info, "start_time": time.time()}

    markup.row(InlineKeyboardButton("🔄 Change Numbers", callback_data=f"chg_d|{service_info['range']}|{service_info['service_name']}"))
    markup.row(InlineKeyboardButton("🌐 Change Country", callback_data=f"lsrv|{service_info['service_name']}"))

    flag = get_country_flag(service_info['country_name'])
    srv_emoji = emo(service_info['service_name'])
    text = f"{flag} <b>{html.escape(service_info['country_name']).upper()}</b> {srv_emoji} <b>{html.escape(service_info['service_name']).capitalize()}</b>\n\n🎉 <b>New Stock Added</b>"
    bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=markup)

def global_otp_poller():
    while True:
        if not pending_otps:
            time.sleep(3)
            continue
            
        try:
            res = api_session.get(f"{BASE_URL}/success-otp", headers=get_api_headers(), timeout=15)
            s_data = res.json()
            
            if s_data.get("meta", {}).get("code") == 200 and s_data.get("data", {}).get("otps"):
                for otp_item in s_data["data"]["otps"]:
                    clean_number = str(otp_item.get("number")).strip()
                    otp_code = str(otp_item.get("message")).strip()
                    otp_signature = f"{clean_number}:{otp_code}"
                    
                    with data_lock:
                        if clean_number in pending_otps and otp_signature not in processed_otps_cache:
                            processed_otps_cache.add(otp_signature) 
                            update_stats("otp")
                            
                            user_data = pending_otps[clean_number]
                            chat_id = user_data["chat_id"]
                            phone_number = user_data["phone_number"]
                            detected_service = detect_service_from_sms(otp_code, user_data["service_info"]["service_name"])
                            
                            # 🔴 ফিক্স: My Account স্ট্যাটাস আপডেটের লজিক 
                            data = load_data()
                            stats = data.setdefault("user_stats", {}).setdefault(str(chat_id), {"total": 0, "services": {}})
                            stats["total"] += 1
                            stats["services"][detected_service.lower()] = stats["services"].get(detected_service.lower(), 0) + 1
                            save_data(data)
                            
                            flag = get_country_flag(user_data["service_info"]['country_name'])
                            srv_emoji = emo(detected_service)
                            extracted_code = html.escape(extract_code(otp_code))
                            
                            # ১. ইউজারের ইনবক্সে পাঠানো
                            inbox_msg = f"{flag} {srv_emoji} <b>{html.escape(detected_service).capitalize()}</b>\n\n📞 <code>{html.escape(phone_number)}</code>"
                            inbox_markup = InlineKeyboardMarkup()
                            inbox_markup.add(InlineKeyboardButton(text=f"📋 {extracted_code}", copy_text=CopyTextButton(text=str(extracted_code))) if HAS_COPY_BTN else InlineKeyboardButton(text=f"📋 {extracted_code}", callback_data="ignore"))
                            
                            try: bot.send_message(chat_id, inbox_msg, parse_mode="HTML", reply_markup=inbox_markup)
                            except: pass
                            
                            # ২. 🔴 OTP গ্রুপে পাঠানো
                            try:
                                masked_phone = mask_number(phone_number)
                                iso = get_iso_code(user_data["service_info"]['country_name'])
                                clean_range_val = str(user_data["service_info"].get('range', 'Unknown')).upper().replace("X", "")
                                
                                group_msg = f"{flag} #{iso} {srv_emoji} {masked_phone}\n{html.escape(detected_service).capitalize()}\n🎯 Range: <code>{html.escape(clean_range_val)}</code>"
                                
                                grp_markup = InlineKeyboardMarkup(row_width=1)
                                if HAS_COPY_BTN:
                                    grp_markup.add(InlineKeyboardButton(text=f"📋 Copy Code: {extracted_code}", copy_text=CopyTextButton(text=str(extracted_code))))
                                else:
                                    grp_markup.add(InlineKeyboardButton(text=f"📋 Copy Code: {extracted_code}", callback_data="ignore"))
                                    
                                grp_markup.row(InlineKeyboardButton("🤖 GET NUMBER (BOT)", url=BOT_URL))
                                
                                bot.send_message(OTP_GROUP_ID, group_msg, parse_mode="HTML", reply_markup=grp_markup)
                            except: pass
                            
                            del pending_otps[clean_number]
        except: pass
            
        current_time = time.time()
        with data_lock:
            # 🔴 ২০ মিনিট (১২০০ সেকেন্ড) পর নাম্বার expire হবে
            expired_nums = [num for num, details in pending_otps.items() if current_time - details["start_time"] > 1200]
            for exp_num in expired_nums: del pending_otps[exp_num]

        time.sleep(3)

if __name__ == "__main__":
    print("Bot is successfully running with ALL FIXED Features...")
    threading.Thread(target=background_traffic_monitor, daemon=True).start()
    threading.Thread(target=global_otp_poller, daemon=True).start()
    bot.infinity_polling()