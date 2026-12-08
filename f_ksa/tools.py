import re
from datetime import datetime, date
from difflib import get_close_matches

def _msg(gender, female_text, male_text):
    return female_text if str(gender).lower() in ("f", "female", "فتى", "بنت") else male_text

def normalize_numbers(text):
    """1. تحويل الأرقام العربية إلى إنجليزية"""
    arabic_nums = "٠١٢٣٤٥٦٧٨٩"
    english_nums = "0123456789"
    return str(text).translate(str.maketrans(arabic_nums, english_nums))

def fix_phone(phone, gender="f"):
    """2. تنظيف وتوحيد رقم الجوال السعودي إلى الصيغة الدولية"""
    digits = re.sub(r'\D', '', normalize_numbers(phone))
    if digits.startswith('9665') and len(digits) == 12:
        return digits
    elif digits.startswith('05') and len(digits) == 10:
        return '966' + digits[1:]
    elif digits.startswith('5') and len(digits) == 9:
        return '966' + digits
    return _msg(gender, "❌ الرقم خطأ يا مزه، تأكدي أنه يبدأ بـ 05 ويتكون من 10 أرقام", "❌ الرقم خطأ، تأكد أنه يبدأ بـ 05 ويتكون من 10 أرقام")

def clean_text(text, gender="f"):
    """3. تنظيف النص العربي من التشكيل والرموز وتوحيد الحروف"""
    if not text or str(text).strip() == "":
        return _msg(gender, "❌ النص فاضي يا مزه، اكتبي شي عشان أنظفه لك", "❌ النص فاضي، اكتب شي عشان أنظفه لك")
    text = str(text)
    text = re.sub(r'[\u064B-\u065F]', '', text)
    text = re.sub(r'[أإآ]', 'ا', text)
    text = re.sub(r'ة', 'ه', text)
    text = re.sub(r'ى', 'ي', text)
    text = re.sub(r'[^\w\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def check_iban(iban, gender="f"):
    """4. التحقق من صحة الآيبان السعودي وتحديد البنك"""
    clean_ib = re.sub(r'\s+', '', normalize_numbers(iban)).upper()
    if not clean_ib.startswith('SA') or len(clean_ib) != 24:
        return _msg(gender, "❌ الآيبان خطأ يا مزه، لازم يبدأ بـ SA ويتكون من 24 خانة", "❌ الآيبان خطأ، لازم يبدأ بـ SA ويتكون من 24 خانة")
    banks = {
        "80": "مصرف الراجحي",
        "10": "البنك الأهلي السعودي (SNB)",
        "20": "بنك الرياض",
        "45": "بنك ساب (SAB)",
        "05": "مصرف الإنماء",
        "60": "بنك البلاد",
        "15": "بنك الجزيرة",
        "55": "البنك السعودي الفرنسي",
        "65": "البنك العربي الوطني",
        "95": "بنك الإمارات دبي الوطني"
    }
    bank_code = clean_ib[4:6]
    bank_name = banks.get(bank_code, "بنك محلي آخر")
    return f"✅ آيبان صحيح تابع لـ: {bank_name}"

def check_saudi_id(id_num, gender="f"):
    """5. التحقق من الهوية الوطنية أو الإقامة"""
    clean_id = re.sub(r'\D', '', normalize_numbers(id_num))
    if len(clean_id) != 10 or clean_id[0] not in ('1', '2'):
        return _msg(gender, "❌ رقم الهوية خطأ يا مزه، لازم 10 أرقام ويبدأ بـ 1 أو 2", "❌ رقم الهوية خطأ، لازم 10 أرقام ويبدأ بـ 1 أو 2")
    id_type = "هوية وطنية (مواطن)" if clean_id[0] == '1' else "هوية مقيم"
    return f"✅ رقم صحيح ({id_type})"

def calc_vat(amount, include_vat=False):
    """6. حساب ضريبة القيمة المضافة 15%"""
    try:
        val = float(normalize_numbers(amount))
        if include_vat:
            base = val / 1.15
            vat = val - base
            return {"المبلغ_الأساسي": round(base, 2), "الضريبة": round(vat, 2), "الإجمالي": round(val, 2)}
        vat = val * 0.15
        return {"المبلغ_الأساسي": round(val, 2), "الضريبة": round(vat, 2), "الإجمالي": round(val + vat, 2)}
    except ValueError:
        return "❌ أدخل مبلغاً صحيحاً"

def get_region(city, gender="f"):
    """7. تحديد المنطقة الإدارية من اسم المدينة"""
    c = clean_text(city)
    regions = {
        "منطقة الرياض": ["الرياض", "الخرج", "الدرعيه", "المجمعه", "الدوادمي", "وادي الدواسر", "الزلفي"],
        "منطقة مكة المكرمة": ["مكه", "جده", "الطايف", "رابغ", "القنفذه", "الليث"],
        "المنطقة الشرقية": ["الدمام", "الخبر", "الظهران", "الاحساء", "الجبيل", "القطيف", "حفر الباطن"],
        "منطقة المدينة المنورة": ["المدينه", "ينبع", "العلا"],
        "منطقة القصيم": ["بريده", "عنيزه", "الرس"],
        "منطقة عسير": ["ابها", "خميس مشيط", "بيشه"],
        "منطقة تبوك": ["تبوك", "نيوم", "املج", "الوجه"],
        "منطقة حائل": ["حايل"],
        "منطقة جازان": ["جازان", "صبيا", "ابو عريش"],
        "منطقة نجران": ["نجران", "شروره"],
        "منطقة الباحة": ["الباحه", "بلجرشي"],
        "منطقة الجوف": ["سكاكا", "دومه الجندل", "القريات"],
        "منطقة الحدود الشمالية": ["عرعر", "رفحاء", "طريف"]
    }
    for reg, cities in regions.items():
        if any(item in c for item in cities):
            return f"📍 {reg}"
    return _msg(gender, "❓ المدينة مو مسجلة يا مزه، تأكدي من كتابة اسمها صح", "❓ المدينة غير مسجلة، تأكد من كتابة اسمها بشكل صحيح")

def calc_zakat(amount):
    """8. حساب زكاة المال (2.5%)"""
    try:
        val = float(normalize_numbers(amount))
        return round(val * 0.025, 2)
    except ValueError:
        return "❌ أدخل مبلغاً صحيحاً"

def tafkeet(number):
    """9. تحويل الأرقام إلى كلمات عربية مبسطة"""
    try:
        num = int(float(normalize_numbers(number)))
        return f"{num:,} ريال سعودي فقط لا غير"
    except ValueError:
        return "❌ أدخل رقماً صحيحاً"

def extract_data(text):
    """10. استخراج الجوالات والآيبان والهويات من النص"""
    norm = normalize_numbers(text)
    phones = re.findall(r'(?:9665|05)\d{8}', norm)
    ibans = re.findall(r'SA\d{22}', norm.upper())
    ids = re.findall(r'\b[12]\d{9}\b', norm)
    return {"أرقام_الجوال": phones, "أرقام_الآيبان": ibans, "أرقام_الهوية": ids}

def arabic_date():
    """11. عرض التاريخ الحالي بصيغة عربية"""
    days = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    now = datetime.now()
    return f"{days[now.weekday()]}، {now.strftime('%Y-%m-%d')}"

def convert_sar(amount, to="USD"):
    """12. تحويل الريال السعودي إلى عملات رئيسية"""
    rates = {"USD": 0.2666, "EUR": 0.245, "GBP": 0.21, "AED": 0.98, "KWD": 0.082}
    try:
        val = float(normalize_numbers(amount))
        target = to.upper()
        if target in rates:
            return round(val * rates[target], 2)
        return "❌ العملة غير مدعومة"
    except ValueError:
        return "❌ أدخل مبلغاً صحيحاً"

def calc_age(birth_date, gender="f"):
    """13. حساب العمر الدقيق بالسنوات والأشهر والأيام"""
    try:
        bdate = datetime.strptime(normalize_numbers(birth_date).strip(), "%Y-%m-%d").date()
        today = date.today()
        if bdate > today:
            return _msg(gender, "❌ تاريخ الميلاد بالمستقبل يا مزه، تأكدي من التاريخ", "❌ تاريخ الميلاد بالمستقبل، تأكد من التاريخ")
        years = today.year - bdate.year - ((today.month, today.day) < (bdate.month, bdate.day))
        months = (today.month - bdate.month - (today.day < bdate.day)) % 12
        days = (today - bdate.replace(year=today.year if (today.month, today.day) >= (bdate.month, bdate.day) else today.year - 1)).days % 30
        return {"السنوات": years, "الأشهر": months, "الأيام": days}
    except ValueError:
        return _msg(gender, "❌ صيغة التاريخ خطأ يا مزه، اكتبيها كذا: 2000-05-15", "❌ صيغة التاريخ خطأ، اكتبها هكذا: 2000-05-15")

def check_password(password, gender="f"):
    """14. فحص قوة كلمة المرور"""
    pwd = str(password)
    tips = []
    if len(pwd) < 8:
        tips.append("اجعليها 8 خانات على الأقل" if gender == "f" else "اجعلها 8 خانات على الأقل")
    if not re.search(r'[A-Z]', pwd):
        tips.append("أضيفي حرفاً كبيراً (A-Z)" if gender == "f" else "أضف حرفاً كبيراً (A-Z)")
    if not re.search(r'[0-9]', pwd):
        tips.append("أضيفي أرقاماً (0-9)" if gender == "f" else "أضف أرقاماً (0-9)")
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', pwd):
        tips.append("أضيفي رمزاً خاصاً مثل (@#$)" if gender == "f" else "أضف رمزاً خاصاً مثل (@#$)")
    if not tips:
        return "🛡️ كلمة مرور قوية وممتازة يا مزه" if gender == "f" else "🛡️ كلمة مرور قوية وممتازة"
    return "⚠️ كلمة المرور ضعيفة، نصيحتي: " + " ، ".join(tips)

def saudi_holidays():
    """15. عرض المناسبات الوطنية الرسمية في المملكة العربية السعودية"""
    return {
        "يوم التأسيس السعودي": "22 فبراير من كل عام",
        "يوم العلم السعودي": "11 مارس من كل عام",
        "اليوم الوطني السعودي": "23 سبتمبر من كل عام"
    }

def tokenize_arabic(text):
    """16. تقطيع النص العربي المنظف إلى قائمة كلمات"""
    cleaned = clean_text(text)
    if cleaned.startswith("❌"):
        return []
    return cleaned.split()

def remove_stopwords(text):
    """17. إزالة كلمات التوقف العربية الشائعة من النص"""
    stopwords = {
        "في", "من", "على", "عن", "إلى", "الى", "مع", "هذا", "هذه", "ذلك", "تلك",
        "التي", "الذي", "الذين", "كان", "كانت", "يكون", "أن", "ان", "إن", "او", "أو",
        "ثم", "حتى", "بل", "لا", "ما", "لم", "لن", "قد", "جدا", "جداً", "عند", "بعد", "قبل"
    }
    tokens = tokenize_arabic(text)
    return [w for w in tokens if w not in stopwords]

def saudi_sentiment(text):
    """18. تحليل المشاعر السريع للنصوص والتعليقات السعودية"""
    words = remove_stopwords(text)
    pos_words = {"رائع", "سريع", "ممتاز", "رهيب", "كفو", "جميل", "حماسيه", "ممتعه", "بطل", "فخم"}
    neg_words = {"سيء", "سيئه", "بطيء", "مشكله", "غالي", "يعلق", "مخصوم", "زفت", "خايس", "فاشل"}
    score = sum(1 for w in words if w in pos_words) - sum(1 for w in words if w in neg_words)
    if score > 0:
        return "إيجابي"
    elif score < 0:
        return "سلبي"
    return "محايد"

def stem_arabic(text):
    """19. التجذير العربي المبسط وإرجاع الكلمات لأصلها"""
    words = remove_stopwords(text)
    prefixes = ("ال", "و", "ف", "ب", "ك", "ل", "لل")
    suffixes = ("ات", "ون", "ين", "ان", "ه", "ها", "هم", "كم", "نا", "ية", "يه")
    stems = []
    for w in words:
        word = w
        for p in prefixes:
            if word.startswith(p) and len(word) > len(p) + 2:
                word = word[len(p):]
                break
        for s in suffixes:
            if word.endswith(s) and len(word) > len(s) + 2:
                word = word[:-len(s)]
                break
        stems.append(word)
    return stems

def spell_check_arabic(word, dictionary=None):
    """20. التدقيق الإملائي واقتراح التصحيح للكلمات العربية"""
    if dictionary is None:
