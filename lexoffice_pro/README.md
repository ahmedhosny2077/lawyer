# LexOffice Pro - نظام إدارة مكتب المحامي

نظام متكامل لإدارة مكاتب المحاماة مبني بـ Django 5.x مع واجهة عربية حديثة.

## المميزات

- **إدارة العملاء**: ملفات شاملة، بحث وفلترة، كشف حساب
- **إدارة القضايا**: تتبع كامل، جدول زمني، فريق عمل
- **جلسات المحكمة**: جدولة، تذكيرات، نتائج
- **إدارة المستندات**: رفع وتخزين، إصدارات، معاينة
- **الفواتير والمدفوعات**: إنشاء فواتير PDF، تتبع المدفوعات
- **المصروفات**: تصنيف وتتبع مصروفات المكتب
- **التقارير**: تقارير مالية وقانونية شاملة مع رسوم بيانية
- **التقويم**: عرض شهري/أسبوعي/يومي مع FullCalendar
- **الإشعارات الذكية**: متعددة القنوات (تطبيق، بريد، SMS، واتساب)
- **المساعد الذكي**: مدعوم بـ OpenAI GPT-4o
- **ثنائي اللغة**: عربي + إنجليزي

## التقنيات

| التقنية | الإصدار |
|---------|---------|
| Python | 3.12 |
| Django | 5.1.4 |
| PostgreSQL | 16 |
| Redis | 7 |
| Celery | 5.4 |
| TailwindCSS | CDN |
| Alpine.js | 3.x |
| Chart.js | Latest |

## التثبيت المحلي

```bash
# استنساخ المشروع
git clone <repo-url>
cd lexoffice_pro

# إنشاء بيئة افتراضية
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# تثبيت المكتبات
pip install -r requirements.txt

# نسخ ملف البيئة
cp .env.example .env
# عدّل .env بإعداداتك

# تطبيق الهجرات
python manage.py makemigrations
python manage.py migrate

# إنشاء مستخدم admin
python manage.py createsuperuser

# تشغيل الخادم
python manage.py runserver --settings=lexoffice.settings.development
```

## التشغيل بـ Docker

```bash
# نسخ ملف البيئة
cp .env.example .env

# بناء وتشغيل
docker-compose up -d

# تطبيق الهجرات
docker-compose exec web python manage.py migrate

# إنشاء مستخدم admin
docker-compose exec web python manage.py createsuperuser
```

## هيكل المشروع

```
lexoffice_pro/
├── apps/                   # تطبيقات Django
│   ├── accounts/           # المستخدمون والصلاحيات
│   ├── clients/            # إدارة العملاء
│   ├── cases/              # إدارة القضايا
│   ├── sessions/           # جلسات المحكمة
│   ├── calendar_app/       # التقويم والمواعيد
│   ├── documents/          # إدارة المستندات
│   ├── invoices/           # الفواتير
│   ├── payments/           # المدفوعات
│   ├── expenses/           # المصروفات
│   ├── reports/            # التقارير
│   ├── notifications/      # الإشعارات
│   ├── settings_app/       # الإعدادات
│   ├── ai_assistant/       # المساعد الذكي
│   └── dashboard/          # لوحة التحكم
├── templates/              # قوالب HTML
├── static/                 # CSS + JS + Images
├── tests/                  # الاختبارات
├── locale/                 # الترجمة
├── nginx/                  # إعدادات Nginx
└── lexoffice/              # إعدادات المشروع
```

## الاختبارات

```bash
pytest tests/ -v --cov=apps
```

## الترخيص

حقوق الطبع والنشر محفوظة.
