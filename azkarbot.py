from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import random
import json
import os
import requests
from datetime import datetime
import arabic_reshaper
from bidi.algorithm import get_display

# توكن البوت الجديد
BOT_TOKEN = "8228457729:AAHkWsFq2KH9kEw8ycmmT-hq9dBNss5yphU"

# معرف المطور
المطور_ID = 7115442868

# اسم البوت
اسم_البوت = "✨ Azkar | أذكار"

# ملف تخزين المستخدمين
USER_FILE = "users.json"

# -------------------- الدول العربية (أكبر 10 دول من حيث عدد السكان) --------------------
الدول_العربية = {
    "مصر": {
        "مدن": ["القاهرة", "الإسكندرية", "الجيزة", "شبرا الخيمة", "بورسعيد", "السويس", "المحلة الكبرى", "طنطا", "المنصورة", "أسيوط"],
        "البلد": "Egypt"
    },
    "الجزائر": {
        "مدن": ["الجزائر", "وهران", "قسنطينة", "عنابة", "البليدة", "باتنة", "الجلفة", "سطيف", "ورقلة", "بسكرة"],
        "البلد": "Algeria"
    },
    "السعودية": {
        "مدن": ["الرياض", "جدة", "مكة", "المدينة", "الدمام", "الطائف", "تبوك", "بريدة", "خميس مشيط", "الهفوف"],
        "البلد": "Saudi Arabia"
    },
    "المغرب": {
        "مدن": ["الدار البيضاء", "الرباط", "فاس", "مراكش", "طنجة", "أكادير", "مكناس", "وجدة", "القنيطرة", "تطوان"],
        "البلد": "Morocco"
    },
    "تونس": {
        "مدن": ["تونس", "صفاقس", "سوسة", "القيروان", "بنزرت", "قابس", "أريانة", "قفصة", "المنستير", "نابل"],
        "البلد": "Tunisia"
    },
    "العراق": {
        "مدن": ["بغداد", "البصرة", "الموصل", "أربيل", "كركوك", "النجف", "كربلاء", "السليمانية", "الحلة", "الناصرية"],
        "البلد": "Iraq"
    },
    "الأردن": {
        "مدن": ["عمان", "الزرقاء", "إربد", "الرصيفة", "السلط", "المفرق", "جرش", "عجلون", "الكرك", "معان"],
        "البلد": "Jordan"
    },
    "الإمارات": {
        "مدن": ["دبي", "أبوظبي", "الشارقة", "العين", "عجمان", "رأس الخيمة", "الفجيرة", "أم القيوين", "خورفكان", "دبا"],
        "البلد": "UAE"
    },
    "ليبيا": {
        "مدن": ["طرابلس", "بنغازي", "مصراتة", "الخمس", "زليتن", "صبراتة", "درنة", "طبرق", "سبها", "البيضاء"],
        "البلد": "Libya"
    },
    "قطر": {
        "مدن": ["الدوحة", "الريان", "الوكرة", "الخور", "الشيحانية", "مسيعيد", "دخان", "أم صلال", "الشمال", "الجميلية"],
        "البلد": "Qatar"
    }
}

# -------------------- بيانات دينية --------------------
آيات = [
    {
        "نص": "إِنَّ اللَّهَ لَا يُغَيِّرُ مَا بِقَوْمٍ حَتَّى يُغَيِّرُوا مَا بِأَنْفُسِهِمْ",
        "سورة": "الرعد",
        "رقم": 11
    },
    {
        "نص": "رَبِّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي",
        "سورة": "طه",
        "رقم": "25-26"
    },
    {
        "نص": "وَمَنْ يَتَّقِ اللَّهَ يَجْعَلْ لَهُ مَخْرَجًا وَيَرْزُقْهُ مِنْ حَيْثُ لَا يَحْتَسِبُ",
        "سورة": "الطلاق",
        "رقم": "2-3"
    },
    {
        "نص": "فَإِنَّ مَعَ الْعُسْرِ يُسْرًا إِنَّ مَعَ الْعُسْرِ يُسْرًا",
        "سورة": "الشرح",
        "رقم": "5-6"
    },
    {
        "نص": "وَعَسَى أَنْ تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَكُمْ",
        "سورة": "البقرة",
        "رقم": 216
    },
    {
        "نص": "وَمَا تَوْفِيقِي إِلَّا بِاللَّهِ",
        "سورة": "هود",
        "رقم": 88
    },
    {
        "نص": "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ",
        "سورة": "البقرة",
        "رقم": 201
    },
    {
        "نص": "إِنَّ اللَّهَ مَعَ الصَّابِرِينَ",
        "سورة": "البقرة",
        "رقم": 153
    },
    {
        "نص": "وَذَكِّرْ فَإِنَّ الذِّكْرَى تَنْفَعُ الْمُؤْمِنِينَ",
        "سورة": "الذاريات",
        "رقم": 55
    },
    {
        "نص": "الَّذِينَ آمَنُوا وَتَطْمَئِنُّ قُلُوبُهُمْ بِذِكْرِ اللَّهِ أَلا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ",
        "سورة": "الرعد",
        "رقم": 28
    }
]

أذكار_صباح = [
    "أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ",
    "اللَّهُمَّ بِكَ أَصْبَحْنَا وَبِكَ أَمْسَيْنَا، وَبِكَ نَحْيَا وَبِكَ نَمُوتُ وَإِلَيْكَ النُّشُورُ",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْعَفْوَ وَالْعَافِيَةَ فِي الدُّنْيَا وَالْآخِرَةِ",
    "حَسْبِيَ اللَّهُ لَا إِلَهَ إِلَّا هُوَ عَلَيْهِ تَوَكَّلْتُ وَهُوَ رَبُّ الْعَرْشِ الْعَظِيمِ",
    "بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ",
    "اللَّهُمَّ مَا أَصْبَحَ بِي مِنْ نِعْمَةٍ فَمِنْكَ وَحْدَكَ لَا شَرِيكَ لَكَ",
    "اللَّهُمَّ عَافِنِي فِي بَدَنِي، اللَّهُمَّ عَافِنِي فِي سَمْعِي، اللَّهُمَّ عَافِنِي فِي بَصَرِي",
    "لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ"
]

أذكار_مساء = [
    "أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ",
    "اللَّهُمَّ بِكَ أَمْسَيْنَا وَبِكَ أَصْبَحْنَا، وَبِكَ نَحْيَا وَبِكَ نَمُوتُ وَإِلَيْكَ الْمَصِيرُ",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَنِ، وَأَعُوذُ بِكَ مِنَ الْعَجْزِ وَالْكَسَلِ",
    "اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَهَ إِلَّا أَنْتَ، خَلَقْتَنِي وَأَنَا عَبْدُكَ",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْجَنَّةَ وَمَا قَرَّبَ إِلَيْهَا مِنْ قَوْلٍ أَوْ عَمَلٍ",
    "رَضِيتُ بِاللَّهِ رَبًّا، وَبِالْإِسْلَامِ دِينًا، وَبِمُحَمَّدٍ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ نَبِيًّا",
    "اللَّهُمَّ بِكَ أَمْسَيْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ، وَإِلَيْكَ النُّشُورُ",
    "سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، عَدَدَ خَلْقِهِ، وَرِضَا نَفْسِهِ، وَزِنَةَ عَرْشِهِ، وَمِدَادَ كَلِمَاتِهِ"
]

أحاديث = [
    "عَنْ أَبِي هُرَيْرَةَ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'الدُّعَاءُ هُوَ الْعِبَادَةُ' (رَوَاهُ التِّرْمِذِيُّ)",
    "عَنْ أَبِي هُرَيْرَةَ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'مَنْ سَلَكَ طَرِيقًا يَلْتَمِسُ فِيهِ عِلْمًا سَهَّلَ اللَّهُ لَهُ طَرِيقًا إِلَى الْجَنَّةِ' (رَوَاهُ مُسْلِمٌ)",
    "عَنْ أَبِي ذَرٍّ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'تَبَسُّمُكَ فِي وَجْهِ أَخِيكَ صَدَقَةٌ' (رَوَاهُ التِّرْمِذِيُّ)",
    "عَنْ عَبْدِ اللَّهِ بْنِ عَمْرٍو رَضِيَ اللَّهُ عَنْهُمَا قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'الْمُسْلِمُ مَنْ سَلِمَ الْمُسْلِمُونَ مِنْ لِسَانِهِ وَيَدِهِ' (مُتَّفَقٌ عَلَيْهِ)",
    "عَنْ أَنَسِ بْنِ مَالِكٍ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'لَا يُؤْمِنُ أَحَدُكُمْ حَتَّى يُحِبَّ لِأَخِيهِ مَا يُحِبُّ لِنَفْسِهِ' (مُتَّفَقٌ عَلَيْهِ)",
    "عَنْ أَبِي هُرَيْرَةَ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'الْكَلِمَةُ الطَّيِّبَةُ صَدَقَةٌ' (مُتَّفَقٌ عَلَيْهِ)",
    "عَنْ أَبِي هُرَيْرَةَ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'أَكْثِرُوا ذِكْرَ اللَّهِ حَتَّى يَقُولُوا مَجْنُونٌ' (رَوَاهُ أَحْمَدُ)",
    "عَنْ مُعَاذِ بْنِ جَبَلٍ رَضِيَ اللَّهُ عَنْهُ قَالَ: قَالَ رَسُولُ اللَّهِ ﷺ: 'مَا مِنْ نَفْسٍ تَمُوتُ تَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللَّهُ وَأَنِّي رَسُولُ اللَّهِ يَرْجِعُ ذَلِكَ إِلَى قَلْبٍ مُوقِنٍ إِلَّا غَفَرَ اللَّهُ لَهَا' (رَوَاهُ أَحْمَدُ)"
]

أسماء_الله = [
    "الرَّحْمَنُ", "الرَّحِيمُ", "الْمَلِكُ", "الْقُدُّوسُ", "السَّلَامُ", "الْمُؤْمِنُ", "الْمُهَيْمِنُ", "الْعَزِيزُ",
    "الْجَبَّارُ", "الْمُتَكَبِّرُ", "الْخَالِقُ", "الْبَارِئُ", "الْمُصَوِّرُ", "الْغَفَّارُ", "الْقَهَّارُ", "الْوَهَّابُ",
    "الرَّزَّاقُ", "الْفَتَّاحُ", "الْعَلِيمُ", "الْقَابِضُ", "الْبَاسِطُ", "الْخَافِضُ", "الرَّافِعُ", "الْمُعِزُّ",
    "الْمُذِلُّ", "السَّمِيعُ", "الْبَصِيرُ", "الْحَكَمُ", "الْعَدْلُ", "اللَّطِيفُ", "الْخَبِيرُ", "الْحَلِيمُ",
    "الْعَظِيمُ", "الْغَفُورُ", "الشَّكُورُ", "الْعَلِيُّ", "الْكَبِيرُ", "الْحَفِيظُ", "الْمُقِيتُ", "الْحَسِيبُ"
]

أدعية = [
    "اللَّهُمَّ اغْفِرْ لِي ذَنْبِي كُلَّهُ، دِقَّهُ وَجِلَّهُ، أَوَّلَهُ وَآخِرَهُ، عَلَانِيَتَهُ وَسِرَّهُ",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنْ زَوَالِ نِعْمَتِكَ، وَتَحَوُّلِ عَافِيَتِكَ، وَفُجَاءَةِ نِقْمَتِكَ، وَجَمِيعِ سَخَطِكَ",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْهُدَى وَالتُّقَى وَالْعَفَافَ وَالْغِنَى",
    "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ",
    "اللَّهُمَّ أَصْلِحْ لِي دِينِيَ الَّذِي هُوَ عِصْمَةُ أَمْرِي، وَأَصْلِحْ لِي دُنْيَايَ الَّتِي فِيهَا مَعَاشِي",
    "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْعَجْزِ وَالْكَسَلِ، وَالْجُبْنِ وَالْبُخْلِ، وَالْهَرَمِ وَعَذَابِ الْقَبْرِ",
    "اللَّهُمَّ إِنِّي أَسْأَلُكَ الْجَنَّةَ وَأَعُوذُ بِكَ مِنَ النَّارِ",
    "اللَّهُمَّ إِنَّكَ عَفُوٌّ تُحِبُّ الْعَفْوَ فَاعْفُ عَنِّي"
]

# -------------------- وظائف مساعدة --------------------
def تشكيل_النص(text):
    """إضافة تشكيل بسيط للنصوص العربية"""
    reshaped_text = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped_text)
    return bidi_text

def get_current_date():
    """جلب التاريخ الهجري والميلادي"""
    now = datetime.now()
    
    # تاريخ ميلادي
    ميلادي = now.strftime("%Y/%m/%d")
    
    # تاريخ هجري (تقريبي - يفضل استخدام API)
    # هذا تقريب بسيط، للأفضل استخدام API متخصص
    هجري = now.strftime("%Y/%m/%d")  # سيتم تحديثه عبر API لاحقاً
    
    return ميلادي, هجري

async def get_hijri_date():
    """جلب التاريخ الهجري من API"""
    try:
        url = f"http://api.aladhan.com/v1/gToH/{datetime.now().strftime('%d-%m-%Y')}"
        response = requests.get(url)
        data = response.json()
        
        if data['code'] == 200:
            hijri = data['data']['hijri']
            return f"{hijri['day']} {hijri['month']['ar']} {hijri['year']}"
    except:
        pass
    return "غير متاح"

async def get_prayer_times(city, country):
    """جلب مواقيت الصلاة من API"""
    try:
        # تحديد البلد بالاسم الانجليزي
        country_map = {
            "مصر": "Egypt",
            "الجزائر": "Algeria", 
            "السعودية": "Saudi Arabia",
            "المغرب": "Morocco",
            "تونس": "Tunisia",
            "العراق": "Iraq",
            "الأردن": "Jordan",
            "الإمارات": "UAE",
            "ليبيا": "Libya",
            "قطر": "Qatar"
        }
        
        country_en = country_map.get(country, "Saudi Arabia")
        
        url = f"http://api.aladhan.com/v1/timingsByCity/{datetime.now().strftime('%d-%m-%Y')}?city={city}&country={country_en}&method=4"
        response = requests.get(url)
        data = response.json()
        
        if data['code'] == 200:
            timings = data['data']['timings']
            return {
                'الفجر': timings['Fajr'],
                'الشروق': timings['Sunrise'],
                'الظهر': timings['Dhuhr'],
                'العصر': timings['Asr'],
                'المغرب': timings['Maghrib'],
                'العشاء': timings['Isha']
            }
    except Exception as e:
        print(f"خطأ في جلب المواقيت: {e}")
    return None

# -------------------- وظائف تخزين المستخدمين --------------------
def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, 'r') as f:
            return json.load(f)
    return []

def save_user(user_id, username, first_name):
    users = load_users()
    if user_id not in users:
        users.append(user_id)
        with open(USER_FILE, 'w') as f:
            json.dump(users, f)
    
    print(f"👤 مستخدم جديد: {first_name} (@{username}) - ID: {user_id}")
    print(f"📊 إجمالي المستخدمين: {len(users)}")
    return len(users)

# -------------------- القوائم --------------------
async def القائمة_الرئيسية():
    ميلادي, هجري = get_current_date()
    تاريخ_هجري = await get_hijri_date()
    
    keyboard = [
        [InlineKeyboardButton("📖 آية قرآنية", callback_data='اية')],
        [InlineKeyboardButton("📿 ذكر", callback_data='ذكر')],
        [InlineKeyboardButton("🕌 حديث نبوي", callback_data='حديث')],
        [InlineKeyboardButton("🤲 دعاء", callback_data='دعاء')],
        [InlineKeyboardButton("✨ أسماء الله الحسنى", callback_data='اسماء')],
        [InlineKeyboardButton("⏰ مواقيت الصلاة", callback_data='صلاة')],
        [InlineKeyboardButton("🌅 أذكار الصباح", callback_data='صباح')],
        [InlineKeyboardButton("🌇 أذكار المساء", callback_data='مساء')],
        [InlineKeyboardButton("ℹ️ معلومات البوت", callback_data='معلومات')]
    ]
    
    return InlineKeyboardMarkup(keyboard), تاريخ_هجري

# -------------------- أوامر البوت --------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id, user.username or "لا يوجد", user.first_name)
    
    keyboard, تاريخ_هجري = await القائمة_الرئيسية()
    ميلادي, _ = get_current_date()
    
    await update.message.reply_text(
        f"✨ **{اسم_البوت}** ✨\n\n"
        f"أهلاً بك {user.first_name} 🌹\n\n"
        f"📅 **التاريخ:**\n"
        f"• ميلادي: {ميلادي}\n"
        f"• هجري: {تاريخ_هجري}\n\n"
        f"اختر ما تريد من الأزرار أدناه:",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

async def users_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id == المطور_ID:
        users = load_users()
        await update.message.reply_text(f"📊 عدد مستخدمي البوت: {len(users)}")
    else:
        await update.message.reply_text("❌ هذا الأمر للمطور فقط.")

# -------------------- معالج الأزرار --------------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == 'اية':
        اية = random.choice(آيات)
        keyboard = [[InlineKeyboardButton("🔁 آية أخرى", callback_data='اية')],
                    [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"📖 **آية قرآنية:**\n\n"
            f"{تشكيل_النص(اية['نص'])}\n\n"
            f"({اية['سورة']}: {اية['رقم']})",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'ذكر':
        keyboard = [[InlineKeyboardButton("🔁 ذكر آخر", callback_data='ذكر')],
                    [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"📿 **ذكر:**\n\n{تشكيل_النص(random.choice(أذكار_صباح))}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'حديث':
        حديث = random.choice(أحاديث)
        keyboard = [[InlineKeyboardButton("🔁 حديث آخر", callback_data='حديث')],
                    [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"🕌 **حديث نبوي:**\n\n{تشكيل_النص(حديث)}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'دعاء':
        دعاء = random.choice(أدعية)
        keyboard = [[InlineKeyboardButton("🔁 دعاء آخر", callback_data='دعاء')],
                    [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"🤲 **دعاء:**\n\n{تشكيل_النص(دعاء)}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'اسماء':
        اسم = random.choice(أسماء_الله)
        keyboard = [[InlineKeyboardButton("🔁 اسم آخر", callback_data='اسماء')],
                    [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"✨ **من أسماء الله الحسنى:**\n\n{تشكيل_النص(اسم)}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'صباح':
        اذكار = "\n\n".join([تشكيل_النص(ذكر) for ذكر in random.sample(أذكار_صباح, 3)])
        keyboard = [[InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"🌅 **أذكار الصباح:**\n\n{اذكار}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'مساء':
        اذكار = "\n\n".join([تشكيل_النص(ذكر) for ذكر in random.sample(أذكار_مساء, 3)])
        keyboard = [[InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
        await query.message.reply_text(
            f"🌇 **أذكار المساء:**\n\n{اذكار}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'صلاة':
        # عرض الدول
        keyboard = []
        for دولة in الدول_العربية.keys():
            keyboard.append([InlineKeyboardButton(دولة, callback_data=f'دولة_{دولة}')])
        keyboard.append([InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')])
        
        await query.message.reply_text(
            "⏰ **اختر دولتك:**",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif query.data.startswith('دولة_'):
        الدولة = query.data.replace('دولة_', '')
        # عرض مدن الدولة
        keyboard = []
        for مدينة in الدول_العربية[الدولة]["مدن"]:
            keyboard.append([InlineKeyboardButton(مدينة, callback_data=f'مدينة_{الدولة}_{مدينة}')])
        keyboard.append([InlineKeyboardButton("🔙 الدول", callback_data='صلاة')])
        keyboard.append([InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')])
        
        await query.message.reply_text(
            f"🇸🇦 **اختر مدينة من {الدولة}:**",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif query.data.startswith('مدينة_'):
        parts = query.data.split('_')
        الدولة = parts[1]
        المدينة = parts[2]
        
        await query.message.reply_text(f"🔄 جاري جلب مواقيت الصلاة لـ {المدينة}...")
        
        prayers = await get_prayer_times(المدينة, الدولة)
        if prayers:
            نص = f"⏰ **مواقيت الصلاة في {المدينة} - {الدولة}**\n\n"
            نص += f"📅 {datetime.now().strftime('%Y/%m/%d')}\n\n"
            for صلاة, وقت in prayers.items():
                نص += f"• {صلاة}: {وقت}\n"
            
            keyboard = [[InlineKeyboardButton("🔄 تحديث", callback_data=f'مدينة_{الدولة}_{المدينة}')],
                        [InlineKeyboardButton("🔙 المدن", callback_data=f'دولة_{الدولة}')],
                        [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]]
            await query.message.reply_text(
                نص,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        else:
            await query.message.reply_text("❌ تعذر جلب مواقيت الصلاة. حاول مرة أخرى.")
    
    elif query.data == 'معلومات':
        keyboard = [
            [InlineKeyboardButton("👨‍💻 المطور", url="https://t.me/islamba_07")],
            [InlineKeyboardButton("ℹ️ بوت ديني", callback_data='عن_البوت')],
            [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='رجوع')]
        ]
        
        await query.message.reply_text(
            f"✨ **{اسم_البوت}** ✨\n\n"
            f"اختر ما تريد:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif query.data == 'عن_البوت':
        keyboard = [[InlineKeyboardButton("🔙 معلومات", callback_data='معلومات')]]
        await query.message.reply_text(
            f"🕌 **{اسم_البوت}**\n\n"
            f"بوت ديني متكامل يقدم:\n"
            f"• آيات قرآنية مع التشكيل\n"
            f"• أذكار الصباح والمساء\n"
            f"• أحاديث نبوية صحيحة\n"
            f"• أدعية مأثورة\n"
            f"• أسماء الله الحسنى\n"
            f"• مواقيت الصلاة (10 دول عربية)\n\n"
            f"🌙 **لا تنسونا من صالح دعائكم**",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif query.data == 'رجوع':
        keyboard, تاريخ_هجري = await القائمة_الرئيسية()
        ميلادي, _ = get_current_date()
        
        await query.message.reply_text(
            f"✨ **{اسم_البوت}** ✨\n\n"
            f"📅 **التاريخ:**\n"
            f"• ميلادي: {ميلادي}\n"
            f"• هجري: {تاريخ_هجري}\n\n"
            f"اختر ما تريد:",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

def main():
    app = Applic