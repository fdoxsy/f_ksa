import re
from datetime import datetime, date

def _msg(gender, female_text, male_text):
    return female_text if str(gender).lower() in ['f', 'female', 'بنت', 'انثى'] else male_text

def normalize_numbers(text):
    arabic_nums = "٠١٢٣٤٥٦٧٨٩"
    english_nums = "0123456789"
    return str(text).translate(str.maketrans(arabic_nums, english_nums))

def fix_phone(phone, gender="f"):
    digits = re.sub(r'\D', '', normalize_numbers(phone))
    if digits.startswith('9665') and len(digits) == 12:
        return digits
    elif digits.startswith('05') and len(digits) == 10:
        return '966' + digits[1:]
    elif digits.startswith('5') and len(digits) == 9:
        return '966' + digits
    return _msg(gender, "❌ الرقم خطأ يا مزه، تأكدي إنه يبدأ بـ 05 ويتكون من 10 أرقام", "❌ الرقم خطأ، تأكد إنه يبدأ بـ 05 ويتكون من 10 أرقام")

def clean_text(text, gender="f"):
    if not text or str(text).strip() == "":
        return _msg(gender, "❌ النص فاضي يا مزه، اكتبي شي عشان أنظفه لك", "❌ النص فاضي، اكتب شي عشان أنظفه لك")
    text = str(text)
    text = re.sub(r'[\u064B-\u065F]', '', text)
    text = re.sub(r'[أإآ]', 'ا', text)
    text = text.replace('ى', 'ي').replace('ة', 'ه')
    text = re.sub(r'[^\w\s\u0600-\u06FF]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def check_iban(iban, gender="f"):
    iban = normalize_numbers(iban).replace(" ", "").upper()
    if not iban.startswith("SA") or len(iban) != 24 or not iban[2:].isdigit():
        return _msg(gender, "❌ الآيبان خطأ يا مزه، لازم يبدأ بـ SA ويتكون من 24 خانة", "❌ الآيبان خطأ، لازم يبدأ بـ SA ويتكون من 24 خانة")
    banks = {
        "10": "البنك الأهلي السعودي (SNB)", "20": "بنك الرياض", "45": "بنك ساب (SAB)",
        "55": "البنك السعودي الفرنسي", "60": "بنك الجزيرة", "65": "البنك السعودي للاستثمار",
        "80": "مصرف الراجحي", "05": "مصرف الإنماء", "15": "بنك البلاد",
        "30": "البنك العربي الوطني (ANB)", "90": "بنك الخليج الدولي"
    }
    bank_name = banks.get(iban[4:6], "بنك سعودي معتمد")
    return _msg(gender, f"✅ الآيبان صحيح يا مزه! البنك التابع له: {bank_name}", f"✅ الآيبان صحيح! البنك التابع له: {bank_name}")

def check_saudi_id(id_num, gender="f"):
    id_str = normalize_numbers(id_num).strip()
    if len(id_str) != 10 or not id_str.isdigit() or id_str[0] not in ['1', '2']:
        return _msg(gender, "❌ الرقم خطأ يا مزه، لازم يتكون من 10 أرقام ويبدأ بـ 1 أو 2", "❌ الرقم خطأ، لازم يتكون من 10 أرقام ويبدأ بـ 1 أو 2")
    total = 0
    for i in range(10):
        digit = int(id_str[i])
        if i % 2 == 0:
            doubled = digit * 2
            total += doubled if doubled < 10 else doubled - 9
        else:
            total += digit
    if total % 10 == 0:
        id_type = "هوية وطنية 🇸🇦" if id_str[0] == '1' else "إقامة مقيم 🪪"
        return _msg(gender, f"✅ الرقم صحيح يا مزه ({id_type})", f"✅ الرقم صحيح ({id_type})")
    return _msg(gender, "❌ رقم الهوية/الإقامة غير صحيح يا مزه", "❌ رقم الهوية/الإقامة غير صحيح")

def calc_vat(amount, include_vat=False, gender="f"):
    try:
        amount = float(normalize_numbers(amount))
    except ValueError:
        return _msg(gender, "❌ المبلغ خطأ يا مزه، اكتبي رقم صحيح", "❌ المبلغ خطأ، اكتب رقم صحيح")
    if include_vat:
        base = round(amount / 1.15, 2)
        return {"المبلغ_الأساسي": base, "الضريبة_15%": round(amount - base, 2), "الإجمالي": round(amount, 2)}
    vat = round(amount * 0.15, 2)
    return {"المبلغ_الأساسي": round(amount, 2), "الضريبة_15%": vat, "الإجمالي": round(amount + vat, 2)}

def get_region(city, gender="f"):
    c = clean_text(city)
    regions = {
        "الرياض": "منطقة الرياض", "الخرج": "منطقة الرياض", "الدرعيه": "منطقة الرياض", "المجمعه": "منطقة الرياض",
        "مكه": "منطقة مكة المكرمة", "جده": "منطقة مكة المكرمة", "الطايف": "منطقة مكة المكرمة", "رابغ": "منطقة مكة المكرمة",
        "المدينه": "منطقة المدينة المنورة", "ينبع": "منطقة المدينة المنورة", "العلا": "منطقة المدينة المنورة",
        "الدمام": "المنطقة الشرقية", "الخبر": "المنطقة الشرقية", "الظهران": "المنطقة الشرقية", "الاحساء": "المنطقة الشرقية", "الجبيل": "المنطقة الشرقية",
        "ابها": "منطقة عسير", "خميس مشيط": "منطقة عسير", "النماص": "منطقة عسير",
        "بريده": "منطقة القصيم", "عنيزه": "منطقة القصيم", "الرس": "منطقة القصيم",
        "تبوك": "منطقة تبوك", "نيوم": "منطقة تبوك", "حقل": "منطقة تبوك",
        "حايل": "منطقة حائل", "عرعر": "منطقة الحدود الشمالية", "سكاكا": "منطقة الجوف",
        "جازان": "منطقة جازان", "نجران": "منطقة نجران", "الباحه": "منطقة الباحة"
    }
    for key, val in regions.items():
        if key in c:
            return f"📍 {val}"
    return _msg(gender, "❓ المدينة مو مسجلة يا مزه، تأكدي من كتابة اسمها صح", "❓ المدينة مو مسجلة، تأكد من كتابة اسمها صح")

def calc_zakat(amount, gender="f"):
    try:
        amount = float(normalize_numbers(amount))
        zakat = round(amount / 40, 2)
        return {"إجمالي_المبلغ": amount, "مقدار_الزكاة": zakat, "المتبقي_بعد_الزكاة": round(amount - zakat, 2)}
    except ValueError:
        return _msg(gender, "❌ المبلغ خطأ يا مزه، اكتبي رقم صحيح", "❌ المبلغ خطأ، اكتب رقم صحيح")

def tafkeet(number, gender="f"):
    try:
        num = int(float(normalize_numbers(number)))
    except ValueError:
        return _msg(gender, "❌ الرقم خطأ يا مزه", "❌ الرقم خطأ")
    if num == 0:
        return "صفر ريال سعودي"
    if num < 0 or num > 999999:
        return _msg(gender, "⚠️ الرقم كبير يا مزه (الحد الأقصى 999,999)", "⚠️ الرقم كبير (الحد الأقصى 999,999)")
    ones = ["", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة"]
    tens = ["", "عشرة", "عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون"]
    teens = ["عشرة", "أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر", "ستة عشر", "سبعة عشر", "ثمانية عشر", "تسعة عشر"]
    hundreds = ["", "مائة", "مائتان", "ثلاثمائة", "أربعمائة", "خمسمائة", "ستمائة", "سبعمائة", "ثمانمائة", "تسعمائة"]
    def _u1000(n):
        parts = []
        h, rem = n // 100, n % 100
        if h > 0: parts.append(hundreds[h])
        if 10 <= rem <= 19: parts.append(teens[rem - 10])
        else:
            t, o = rem // 10, rem % 10
            if o > 0: parts.append(ones[o])
            if t > 0: parts.append(tens[t])
        return " و".join(parts)
    thousands, rest = num // 1000, num % 1000
    result = []
    if thousands > 0:
        if thousands == 1: result.append("ألف")
        elif thousands == 2: result.append("ألفان")
        elif 3 <= thousands <= 10: result.append(f"{ones[thousands]} آلاف")
        else: result.append(f"{_u1000(thousands)} ألف")
    if rest > 0:
        result.append(_u1000(rest))
    return " و".join(result) + " ريال سعودي فقط لا غير"

def extract_data(text):
    clean = normalize_numbers(text)
    return {
        "أرقام_الجوال": re.findall(r'(?:\+9665|9665|05)\d{8}', clean),
        "أرقام_الآيبان": re.findall(r'SA\d{22}', clean.upper()),
        "الإيميلات": re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', clean)
    }

def arabic_date(dt=None):
    if dt is None: dt = datetime.now()
    days = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    months = ["", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    return f"{days[dt.weekday()]}، {dt.day} {months[dt.month]} {dt.year} م"

def convert_sar(amount, currency="USD", gender="f"):
    try:
        amount = float(normalize_numbers(amount))
        rates = {"USD": 3.75, "EUR": 4.08, "AED": 1.02, "KWD": 12.20, "GBP": 4.78}
        curr = currency.upper().strip()
        if curr not in rates:
            return _msg(gender, "❌ العملة غير مدعومة يا مزه (جربي USD, EUR, AED, KWD, GBP)", "❌ العملة غير مدعومة")
        return {f"من_{curr}_إلى_ريال": round(amount * rates[curr], 2), f"من_ريال_إلى_{curr}": round(amount / rates[curr], 2)}
    except ValueError:
        return _msg(gender, "❌ المبلغ خطأ يا مزه، اكتبي رقم صحيح", "❌ المبلغ خطأ، اكتب رقم صحيح")

def calc_age(birth_date, gender="f"):
    try:
        bdate = datetime.strptime(normalize_numbers(birth_date).strip(), "%Y-%m-%d").date()
        today = date.today()
        if bdate > today:
            return _msg(gender, "❌ تاريخ الميلاد بالمستقبل يا مزه، تأكدي من التاريخ", "❌ تاريخ الميلاد بالمستقبل")
        years = today.year - bdate.year - ((today.month, today.day) < (bdate.month, bdate.day))
        months = (today.month - bdate.month - (today.day < bdate.day)) % 12
        days = (today - bdate.replace(year=today.year if (today.month, today.day) >= (bdate.month, bdate.day) else today.year - 1)).days
        return {"السنوات": years, "الأشهر": months, "الأيام": days, "الوصف": f"{years} سنة و {months} شهر و {days} يوم 🎂"}
    except ValueError:
        return _msg(gender, "❌ صيغة التاريخ خطأ يا مزه، اكتبيها كذا: 2000-05-15", "❌ صيغة التاريخ خطأ، اكتبها كذا: 2000-05-15")

def check_password(password, gender="f"):
    pwd = str(password)
    tips = []
    if len(pwd) < 8: tips.append("اجعليها 8 خانات على الأقل" if gender == "f" else "اجعلها 8 خانات على الأقل")
    if not re.search(r'[A-Z]', pwd): tips.append("أضيفي حرفاً كبيراً (A-Z)" if gender == "f" else "أضف حرفاً كبيراً (A-Z)")
    if not re.search(r'[0-9]', pwd): tips.append("أضيفي أرقاماً (0-9)" if gender == "f" else "أضف أرقاماً (0-9)")
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', pwd): tips.append("أضيفي رمزاً خاصاً مثل (@#$)" if gender == "f" else "أضف رمزاً خاصاً مثل (@#$)")
    if not tips: return _msg(gender, "🛡️ كلمة مرور قوية وممتازة يا مزه", "🛡️ كلمة مرور قوية وممتازة")
    return _msg(gender, f"⚠️ كلمة المرور ضعيفة يا مزه، نصيحتي: {' + '.join(tips)}", f"⚠️ كلمة المرور ضعيفة، نصيحتي: {' + '.join(tips)}")

def saudi_holidays():
    return {
        "يوم التأسيس السعودي": "22 فبراير من كل عام",
        "يوم العلم السعودي": "11 مارس من كل عام",
        "اليوم الوطني السعودي": "23 سبتمبر من كل عام"
    }
