# 🏛️ نظام إدارة مكتب المحامي - المواصفات الشاملة للذكاء الاصطناعي
## Law Office Management System — Full AI Blueprint

---

## 📋 نظرة عامة على المشروع

**اسم المشروع:** LexOffice Pro  
**التقنيات:** Python 3.12 + Django 5.x + PostgreSQL 16 + Django REST Framework  
**الواجهة الأمامية:** HTML5 + TailwindCSS + Alpine.js + Chart.js  
**الذكاء الاصطناعي:** OpenAI GPT-4o API (أو Anthropic Claude API)  
**النشر:** Docker + Nginx + Gunicorn  
**اللغة:** عربي + إنجليزي (i18n كامل)

---

## 🗂️ هيكل المشروع الكامل والمفصّل

```
lexoffice_pro/                              🏛️ مجلد المشروع الجذري
│
├── 📄 manage.py                            أداة إدارة Django
├── 📄 requirements.txt                     مكتبات Python المطلوبة
├── 📄 requirements-dev.txt                 مكتبات بيئة التطوير فقط
├── 📄 .env                                 المتغيرات السرية (لا تُرفع لـ Git)
├── 📄 .env.example                         نموذج المتغيرات البيئية
├── 📄 .gitignore                           ملفات مستثناة من Git
├── 📄 docker-compose.yml                   إعداد Docker للتطوير
├── 📄 docker-compose.prod.yml              إعداد Docker للإنتاج
├── 📄 Dockerfile                           صورة Docker للتطبيق
├── 📄 Makefile                             أوامر مختصرة (make run / make migrate)
├── 📄 README.md                            توثيق المشروع
│
│
├── 📁 nginx/                               ══════ إعدادات Nginx ══════
│   ├── 📄 nginx.conf                       إعداد الخادم الرئيسي
│   └── 📄 ssl/                             شهادات SSL/TLS
│       ├── 📄 cert.pem
│       └── 📄 key.pem
│
│
├── 📁 lexoffice/                           ══════ إعدادات المشروع الرئيسي ══════
│   ├── 📄 __init__.py
│   ├── 📄 asgi.py                          إعداد ASGI (WebSocket + HTTP)
│   ├── 📄 wsgi.py                          إعداد WSGI للإنتاج
│   ├── 📄 urls.py                          مسارات URL الرئيسية
│   ├── 📄 celery.py                        إعداد Celery للمهام الخلفية
│   │
│   └── 📁 settings/                        ── إعدادات متعددة البيئات ──
│       ├── 📄 __init__.py
│       ├── 📄 base.py                      الإعدادات المشتركة بين البيئات
│       ├── 📄 development.py               بيئة التطوير (DEBUG=True)
│       ├── 📄 production.py                بيئة الإنتاج (DEBUG=False)
│       └── 📄 testing.py                   بيئة الاختبار (قاعدة بيانات مؤقتة)
│
│
├── 📁 apps/                                ══════ تطبيقات Django ══════
│   │
│   │
│   ├── 📁 accounts/                        ── 👤 المستخدمون والصلاحيات ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py                     تسجيل نماذج لوحة الإدارة
│   │   ├── 📄 apps.py                      إعداد التطبيق
│   │   ├── 📄 models.py                    نموذج المستخدم المخصص + الأدوار
│   │   ├── 📄 views.py                     صفحات تسجيل الدخول/الخروج/الملف
│   │   ├── 📄 urls.py                      مسارات URL للحسابات
│   │   ├── 📄 forms.py                     نماذج تسجيل الدخول والتسجيل
│   │   ├── 📄 serializers.py               DRF Serializers
│   │   ├── 📄 permissions.py               صلاحيات مخصصة لكل دور
│   │   ├── 📄 signals.py                   إنشاء ملف تعريف عند إنشاء مستخدم
│   │   ├── 📄 backends.py                  مصادقة مخصصة (بريد + هاتف)
│   │   └── 📁 migrations/                  هجرات قاعدة البيانات
│   │       └── 📄 0001_initial.py
│   │
│   │
│   ├── 📁 clients/                         ── 🧑‍💼 إدارة العملاء ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    Client + ClientContact + ClientNote
│   │   ├── 📄 views.py                     CRUD + بحث + فلترة + تصدير
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py                     نماذج إضافة/تعديل العميل
│   │   ├── 📄 serializers.py
│   │   ├── 📄 filters.py                   فلاتر django-filter
│   │   ├── 📄 signals.py                   إشعار عند إضافة عميل
│   │   ├── 📄 utils.py                     توليد رقم العميل + صادرات
│   │   ├── 📄 resources.py                 استيراد/تصدير Excel (django-import-export)
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 cases/                           ── ⚖️ إدارة القضايا ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    Case + CaseUpdate + CaseTimeline
│   │   ├── 📄 views.py                     CRUD + لوحة القضية + الجدول الزمني
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 filters.py
│   │   ├── 📄 signals.py                   إشعار عند تغيير حالة القضية
│   │   ├── 📄 utils.py                     توليد رقم القضية
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 calendar_app/                    ── 📅 التقويم والمواعيد ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    CalendarEvent + Reminder + Holiday
│   │   ├── 📄 views.py                     عرض شهري/أسبوعي/يومي + API أحداث
│   │   ├── 📄 urls.py
│   │   ├── 📄 serializers.py               تنسيق FullCalendar.js
│   │   ├── 📄 utils.py                     حساب المواعيد + الإجازات الرسمية
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 sessions/                        ── 🏛️ جلسات المحكمة ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    CourtSession + SessionResult
│   │   ├── 📄 views.py                     CRUD + لوحة الجلسات اليومية
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 filters.py
│   │   ├── 📄 signals.py                   تحديث موعد الجلسة في القضية
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 documents/                       ── 📁 إدارة المستندات ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    Document + DocumentVersion + DocumentTag
│   │   ├── 📄 views.py                     رفع + تحميل + معاينة + بحث
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 storage.py                   إعداد S3/محلي للملفات
│   │   ├── 📄 utils.py                     ضغط + تحويل PDF + معاينة
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 invoices/                        ── 🧾 الفواتير ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    Invoice + InvoiceItem + InvoiceTemplate
│   │   ├── 📄 views.py                     CRUD + إصدار PDF + إرسال بالبريد
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 signals.py                   إشعار عند تأخر الفاتورة
│   │   ├── 📄 pdf_generator.py             توليد PDF للفاتورة بـ ReportLab
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 payments/                        ── 💳 المدفوعات ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    Payment + PaymentMethod + Receipt
│   │   ├── 📄 views.py                     تسجيل دفعة + إيصال + كشف حساب
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 signals.py                   تحديث رصيد الفاتورة عند الدفع
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 expenses/                        ── 💸 المصروفات ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    Expense + ExpenseCategory + ExpenseReceipt
│   │   ├── 📄 views.py                     CRUD + تقرير المصروفات + رفع إيصال
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   ├── 📄 serializers.py
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 reports/                         ── 📊 التقارير والإحصاءات ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 views.py                     لوحة التقارير + توليد + تصدير
│   │   ├── 📄 urls.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 generators/                  ── مولّدات التقارير ──
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 financial.py             تقارير مالية (إيرادات/مصروفات/أرباح)
│   │   │   ├── 📄 cases.py                 تقارير القضايا (نشطة/مغلقة/معدل نجاح)
│   │   │   ├── 📄 clients.py               تقارير العملاء (نشاط/رصيد/توزيع)
│   │   │   ├── 📄 sessions.py              تقارير الجلسات (يومي/أسبوعي/شهري)
│   │   │   └── 📄 performance.py           تقارير أداء المحامين
│   │   └── 📁 exports/                     ── مصدّرات ──
│   │       ├── 📄 __init__.py
│   │       ├── 📄 pdf_exporter.py          تصدير PDF بـ ReportLab
│   │       └── 📄 excel_exporter.py        تصدير Excel بـ openpyxl
│   │
│   │
│   ├── 📁 notifications/                   ── 🔔 نظام الإشعارات الذكي ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    NotificationTemplate + Notification + Preferences + Log
│   │   ├── 📄 views.py                     API الإشعارات (قراءة/حذف/إعدادات)
│   │   ├── 📄 urls.py
│   │   ├── 📄 serializers.py
│   │   ├── 📄 consumers.py                 WebSocket Consumer (Django Channels)
│   │   ├── 📄 engine.py                    SmartNotificationEngine
│   │   ├── 📄 tasks.py                     مهام Celery المجدولة
│   │   ├── 📄 routing.py                   مسارات WebSocket
│   │   └── 📁 migrations/
│   │
│   │
│   ├── 📁 settings_app/                    ── ⚙️ إعدادات البرنامج ──
│   │   ├── 📄 __init__.py
│   │   ├── 📄 admin.py
│   │   ├── 📄 apps.py
│   │   ├── 📄 models.py                    OfficeSettings + InvoiceTemplate + CourtList
│   │   ├── 📄 views.py                     صفحات الإعدادات العامة
│   │   ├── 📄 urls.py
│   │   ├── 📄 forms.py
│   │   └── 📁 migrations/
│   │
│   │
│   └── 📁 ai_assistant/                    ── 🤖 المساعد الذكي ──
│       ├── 📄 __init__.py
│       ├── 📄 apps.py
│       ├── 📄 models.py                    AIConversation + AIMessage + AIUsageLog
│       ├── 📄 views.py                     واجهة المحادثة + API
│       ├── 📄 urls.py
│       ├── 📄 serializers.py
│       ├── 📄 engine.py                    LangChain + OpenAI/Claude integration
│       ├── 📄 prompts.py                   قوالب الـ Prompts القانونية
│       ├── 📄 tools.py                     LangChain Tools (بحث/تلخيص/صياغة)
│       └── 📄 consumers.py                 WebSocket للمحادثة الفورية
│
│
├── 📁 templates/                           ══════ قوالب HTML ══════
│   │
│   ├── 📄 base.html                        القالب الأساسي (Sidebar + Navbar + Scripts)
│   ├── 📄 base_auth.html                   قالب صفحات تسجيل الدخول
│   │
│   ├── 📁 components/                      ── مكونات قابلة لإعادة الاستخدام ──
│   │   ├── 📄 sidebar.html                 القائمة الجانبية
│   │   ├── 📄 navbar.html                  شريط التنقل العلوي
│   │   ├── 📄 notification_bell.html       جرس الإشعارات + اللوحة
│   │   ├── 📄 breadcrumb.html              مسار التنقل
│   │   ├── 📄 stats_card.html              بطاقة إحصائية
│   │   ├── 📄 data_table.html              جدول بيانات مع فلترة وترتيب
│   │   ├── 📄 modal.html                   نافذة حوارية عامة
│   │   ├── 📄 confirm_delete.html          نافذة تأكيد الحذف
│   │   ├── 📄 empty_state.html             حالة القائمة الفارغة
│   │   ├── 📄 loading_spinner.html         مؤشر التحميل
│   │   ├── 📄 alert_messages.html          رسائل النجاح/الخطأ/التحذير
│   │   ├── 📄 search_bar.html              شريط البحث العام
│   │   ├── 📄 filter_panel.html            لوحة الفلاتر المتقدمة
│   │   ├── 📄 pagination.html              ترقيم الصفحات
│   │   └── 📄 file_upload.html             منطقة رفع الملفات (Drag & Drop)
│   │
│   ├── 📁 dashboard/                       ── لوحة التحكم الرئيسية ──
│   │   └── 📄 index.html                   لوحة التحكم (إحصاء + رسوم + مهام)
│   │
│   ├── 📁 accounts/                        ── صفحات الحسابات ──
│   │   ├── 📄 login.html
│   │   ├── 📄 profile.html
│   │   ├── 📄 change_password.html
│   │   └── 📄 user_list.html
│   │
│   ├── 📁 clients/                         ── صفحات العملاء ──
│   │   ├── 📄 list.html                    قائمة العملاء (جدول + بطاقات)
│   │   ├── 📄 detail.html                  ملف العميل الكامل
│   │   ├── 📄 create.html                  إضافة عميل جديد
│   │   ├── 📄 edit.html                    تعديل بيانات العميل
│   │   └── 📄 statement.html               كشف حساب العميل
│   │
│   ├── 📁 cases/                           ── صفحات القضايا ──
│   │   ├── 📄 list.html                    قائمة القضايا (Kanban + جدول)
│   │   ├── 📄 detail.html                  ملف القضية الكامل + الجدول الزمني
│   │   ├── 📄 create.html
│   │   └── 📄 edit.html
│   │
│   ├── 📁 calendar/                        ── صفحات التقويم ──
│   │   ├── 📄 index.html                   عرض التقويم (شهري/أسبوعي/يومي)
│   │   └── 📄 event_form.html              إضافة/تعديل حدث
│   │
│   ├── 📁 sessions/                        ── صفحات الجلسات ──
│   │   ├── 📄 list.html                    قائمة الجلسات + فلتر تاريخ
│   │   ├── 📄 today.html                   جلسات اليوم
│   │   ├── 📄 detail.html
│   │   ├── 📄 create.html
│   │   └── 📄 edit.html
│   │
│   ├── 📁 documents/                       ── صفحات المستندات ──
│   │   ├── 📄 list.html                    مستعرض المستندات (شبكة + قائمة)
│   │   ├── 📄 detail.html                  معاينة المستند + التاريخ
│   │   ├── 📄 upload.html                  رفع مستند جديد
│   │   └── 📄 folder_view.html             عرض مجلدات القضية
│   │
│   ├── 📁 invoices/                        ── صفحات الفواتير ──
│   │   ├── 📄 list.html
│   │   ├── 📄 detail.html                  عرض الفاتورة + زر PDF
│   │   ├── 📄 create.html                  إنشاء فاتورة (إضافة بنود ديناميكي)
│   │   ├── 📄 edit.html
│   │   └── 📄 pdf_template.html            قالب PDF للفاتورة
│   │
│   ├── 📁 payments/                        ── صفحات المدفوعات ──
│   │   ├── 📄 list.html
│   │   ├── 📄 create.html
│   │   └── 📄 receipt.html                 إيصال الدفع (قابل للطباعة)
│   │
│   ├── 📁 expenses/                        ── صفحات المصروفات ──
│   │   ├── 📄 list.html
│   │   ├── 📄 create.html
│   │   └── 📄 categories.html              إدارة فئات المصروفات
│   │
│   ├── 📁 reports/                         ── صفحات التقارير ──
│   │   ├── 📄 index.html                   لوحة التقارير الرئيسية
│   │   ├── 📄 financial.html               التقارير المالية + رسوم بيانية
│   │   ├── 📄 cases.html                   تقارير القضايا
│   │   ├── 📄 sessions.html                تقارير الجلسات
│   │   ├── 📄 clients.html                 تقارير العملاء
│   │   └── 📄 custom.html                  تقرير بفترة مخصصة
│   │
│   ├── 📁 notifications/                   ── صفحات الإشعارات ──
│   │   ├── 📄 list.html                    كل الإشعارات مع فلتر
│   │   ├── 📄 preferences.html             إعدادات الإشعارات الشخصية
│   │   ├── 📄 email_template.html          قالب بريد الإشعار
│   │   └── 📄 digest_email.html            قالب الملخص اليومي
│   │
│   ├── 📁 settings/                        ── صفحات الإعدادات ──
│   │   ├── 📄 general.html                 الإعدادات العامة للمكتب
│   │   ├── 📄 users.html                   إدارة المستخدمين والأدوار
│   │   ├── 📄 courts.html                  قائمة المحاكم
│   │   ├── 📄 invoice_settings.html        إعدادات الفواتير والضريبة
│   │   ├── 📄 backup.html                  النسخ الاحتياطي
│   │   └── 📄 integrations.html            تكاملات خارجية (SMS/Email/WhatsApp)
│   │
│   └── 📁 ai_assistant/                    ── صفحات المساعد الذكي ──
│       ├── 📄 chat.html                    واجهة المحادثة
│       └── 📄 history.html                 سجل المحادثات
│
│
├── 📁 static/                              ══════ الملفات الثابتة ══════
│   │
│   ├── 📁 css/                             ── أوراق الأنماط ──
│   │   ├── 📄 app.css                      الأنماط الرئيسية + Tailwind
│   │   ├── 📄 rtl.css                      دعم اتجاه RTL (عربي)
│   │   ├── 📄 print.css                    أنماط الطباعة
│   │   └── 📄 themes/
│   │       ├── 📄 light.css                الثيم الفاتح
│   │       └── 📄 dark.css                 الثيم الداكن
│   │
│   ├── 📁 js/                              ── ملفات JavaScript ──
│   │   ├── 📄 app.js                       الملف الرئيسي (Alpine.js init)
│   │   ├── 📄 notifications.js             منطق الإشعارات (WebSocket + Toast)
│   │   ├── 📄 charts.js                    رسوم Chart.js المشتركة
│   │   ├── 📄 datatable.js                 إعداد جداول البيانات
│   │   ├── 📄 calendar.js                  إعداد FullCalendar
│   │   ├── 📄 file_upload.js               Drag & Drop رفع الملفات
│   │   ├── 📄 invoice_builder.js           منشئ بنود الفاتورة الديناميكي
│   │   ├── 📄 search.js                    البحث الفوري (debounce)
│   │   ├── 📄 theme_toggle.js              تبديل الثيم فاتح/داكن
│   │   └── 📄 utils.js                     دوال مساعدة مشتركة
│   │
│   ├── 📁 images/                          ── الصور والأيقونات ──
│   │   ├── 📄 logo.svg                     شعار المكتب
│   │   ├── 📄 logo-dark.svg                شعار للثيم الداكن
│   │   ├── 📄 favicon.ico
│   │   ├── 📄 avatar-default.png           صورة مستخدم افتراضية
│   │   └── 📁 icons/                       أيقونات SVG مخصصة
│   │
│   └── 📁 vendor/                          ── مكتبات خارجية (محلية) ──
│       ├── 📁 tailwindcss/
│       ├── 📁 alpinejs/
│       ├── 📁 chartjs/
│       ├── 📁 fullcalendar/
│       └── 📁 select2/
│
│
├── 📁 media/                               ══════ ملفات المستخدمين ══════
│   ├── 📁 documents/                       مستندات القضايا
│   │   └── 📁 {case_number}/               مجلد كل قضية
│   ├── 📁 avatars/                         صور المستخدمين
│   ├── 📁 receipts/                        إيصالات المصروفات
│   └── 📁 backups/                         النسخ الاحتياطية
│
│
├── 📁 locale/                              ══════ الترجمة i18n ══════
│   ├── 📁 ar/
│   │   └── 📁 LC_MESSAGES/
│   │       ├── 📄 django.po                ملف الترجمة العربية
│   │       └── 📄 django.mo                ملف الترجمة المُجمَّع
│   └── 📁 en/
│       └── 📁 LC_MESSAGES/
│           ├── 📄 django.po
│           └── 📄 django.mo
│
│
└── 📁 tests/                               ══════ الاختبارات ══════
    ├── 📄 __init__.py
    ├── 📄 conftest.py                      إعدادات Pytest العامة
    ├── 📄 factories.py                     Factory Boy لإنشاء بيانات اختبار
    ├── 📁 test_accounts/
    │   └── 📄 test_models.py
    ├── 📁 test_clients/
    │   ├── 📄 test_models.py
    │   └── 📄 test_views.py
    ├── 📁 test_cases/
    │   ├── 📄 test_models.py
    │   └── 📄 test_views.py
    ├── 📁 test_notifications/
    │   ├── 📄 test_engine.py
    │   └── 📄 test_tasks.py
    └── 📁 test_reports/
        └── 📄 test_generators.py
```

---

## 🗂️ هيكل كل تطبيق Django (قاعدة موحدة)

> كل تطبيق في مجلد `apps/` يتبع هذا الهيكل الموحد دون استثناء:

```
apps/اسم_التطبيق/
│
├── 📄 __init__.py                 ← دائماً فارغ
├── 📄 apps.py                     ← اسم التطبيق + إعداد signals
│
├── 📄 models.py                   ← نماذج قاعدة البيانات
│   # قاعدة: كل نموذج في ملف واحد
│   # إذا تجاوز 300 سطر → قسّمه لـ models/ مجلد
│
├── 📄 views.py                    ← المنطق + عرض الصفحات
│   # Class-Based Views بشكل رئيسي
│   # إذا تجاوز 500 سطر → قسّمه لـ views/ مجلد
│
├── 📄 urls.py                     ← مسارات URL الخاصة بالتطبيق
│
├── 📄 forms.py                    ← نماذج HTML (Django Forms)
│
├── 📄 serializers.py              ← DRF Serializers للـ API
│
├── 📄 admin.py                    ← تسجيل النماذج في لوحة /admin
│
├── 📄 filters.py                  ← فلاتر django-filter
│
├── 📄 signals.py                  ← Django Signals (post_save, etc.)
│
├── 📄 utils.py                    ← دوال مساعدة خاصة بالتطبيق
│
├── 📄 tasks.py                    ← مهام Celery خاصة بالتطبيق
│       # (إذا احتاج التطبيق مهام خلفية)
│
├── 📄 permissions.py              ← صلاحيات DRF مخصصة
│       # (اختياري حسب الحاجة)
│
├── 📄 resources.py                ← استيراد/تصدير (django-import-export)
│       # (في apps: clients, cases, expenses)
│
└── 📁 migrations/                 ← هجرات قاعدة البيانات (auto-generated)
    ├── 📄 __init__.py
    └── 📄 0001_initial.py
```

---

## 📐 قواعد التسمية والتنظيم

```
✅ أسماء الملفات:       حروف صغيرة + شرطة سفلية   →   case_update.py
✅ أسماء الكلاسات:      PascalCase                  →   CaseUpdateView
✅ أسماء الدوال:        snake_case                  →   get_active_cases()
✅ أسماء المتغيرات:     snake_case                  →   client_balance
✅ أسماء URL:           kebab-case                  →   /cases/case-detail/
✅ أسماء القوالب:       snake_case.html             →   case_detail.html
✅ أسماء الـ Static:    kebab-case.js/css           →   invoice-builder.js

❌ لا تستخدم:           CamelCase للملفات
❌ لا تستخدم:           أسماء مبهمة (data.py / helper.py)
❌ لا تستخدم:           ملفات views.py بأكثر من 600 سطر
❌ لا تستخدم:           منطق عمل في القوالب HTML
```

---

## 🔗 مسارات URL الكاملة (lexoffice/urls.py)

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # لوحة إدارة Django
    path('django-admin/', admin.site.urls),
    
    # لوحة التحكم الرئيسية
    path('', include('apps.dashboard.urls')),           # /
    
    # الحسابات والمصادقة
    path('accounts/', include('apps.accounts.urls')),   # /accounts/login/
    
    # التطبيقات الرئيسية
    path('clients/', include('apps.clients.urls')),     # /clients/
    path('cases/', include('apps.cases.urls')),         # /cases/
    path('calendar/', include('apps.calendar_app.urls')), # /calendar/
    path('sessions/', include('apps.sessions.urls')),   # /sessions/
    path('documents/', include('apps.documents.urls')), # /documents/
    path('invoices/', include('apps.invoices.urls')),   # /invoices/
    path('payments/', include('apps.payments.urls')),   # /payments/
    path('expenses/', include('apps.expenses.urls')),   # /expenses/
    path('reports/', include('apps.reports.urls')),     # /reports/
    
    # النظام والدعم
    path('notifications/', include('apps.notifications.urls')), # /notifications/
    path('settings/', include('apps.settings_app.urls')),       # /settings/
    path('ai/', include('apps.ai_assistant.urls')),             # /ai/
    
    # REST API
    path('api/', include([
        path('clients/', include('apps.clients.api_urls')),
        path('cases/', include('apps.cases.api_urls')),
        path('sessions/', include('apps.sessions.api_urls')),
        path('documents/', include('apps.documents.api_urls')),
        path('invoices/', include('apps.invoices.api_urls')),
        path('payments/', include('apps.payments.api_urls')),
        path('notifications/', include('apps.notifications.urls')),
        path('calendar/', include('apps.calendar_app.api_urls')),
        path('reports/', include('apps.reports.api_urls')),
    ])),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 🐳 ملفات Docker (docker-compose.yml)

```yaml
version: '3.9'

services:
  
  # ── قاعدة البيانات ──
  db:
    image: postgres:16-alpine
    container_name: lexoffice_db
    restart: always
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
  
  # ── Redis (Celery + Channels) ──
  redis:
    image: redis:7-alpine
    container_name: lexoffice_redis
    restart: always
    volumes:
      - redis_data:/data
  
  # ── تطبيق Django ──
  web:
    build: .
    container_name: lexoffice_web
    restart: always
    command: gunicorn lexoffice.wsgi:application --bind 0.0.0.0:8000 --workers 4
    volumes:
      - .:/app
      - media_files:/app/media
      - static_files:/app/staticfiles
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    env_file:
      - .env
  
  # ── Django Channels (ASGI / WebSocket) ──
  asgi:
    build: .
    container_name: lexoffice_asgi
    restart: always
    command: daphne -b 0.0.0.0 -p 8001 lexoffice.asgi:application
    volumes:
      - .:/app
    depends_on:
      - db
      - redis
    env_file:
      - .env
  
  # ── Celery Worker ──
  celery:
    build: .
    container_name: lexoffice_celery
    restart: always
    command: celery -A lexoffice worker --loglevel=info --concurrency=4
    volumes:
      - .:/app
    depends_on:
      - db
      - redis
    env_file:
      - .env
  
  # ── Celery Beat (المجدول) ──
  celery_beat:
    build: .
    container_name: lexoffice_beat
    restart: always
    command: celery -A lexoffice beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    volumes:
      - .:/app
    depends_on:
      - db
      - redis
    env_file:
      - .env
  
  # ── Nginx ──
  nginx:
    image: nginx:alpine
    container_name: lexoffice_nginx
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/conf.d/default.conf
      - static_files:/app/staticfiles
      - media_files:/app/media
    depends_on:
      - web
      - asgi

volumes:
  postgres_data:
  redis_data:
  media_files:
  static_files:
```

---

## 📋 Makefile — أوامر التطوير المختصرة

```makefile
# ══════════════════════════════════════════
#   LexOffice Pro — Makefile
# ══════════════════════════════════════════

.PHONY: run migrate shell test lint build up down logs

# تشغيل خادم التطوير
run:
	python manage.py runserver --settings=lexoffice.settings.development

# تطبيق هجرات قاعدة البيانات
migrate:
	python manage.py makemigrations
	python manage.py migrate

# Django Shell Plus
shell:
	python manage.py shell_plus --ipython

# تشغيل الاختبارات
test:
	pytest tests/ -v --cov=apps --cov-report=html

# فحص جودة الكود
lint:
	flake8 apps/ --max-line-length=120
	black apps/ --check

# تنسيق الكود
format:
	black apps/
	isort apps/

# تشغيل Celery Worker
worker:
	celery -A lexoffice worker --loglevel=info

# تشغيل Celery Beat
beat:
	celery -A lexoffice beat --loglevel=info

# جمع الملفات الثابتة
collectstatic:
	python manage.py collectstatic --noinput

# Docker: بناء وتشغيل
build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f web

# إنشاء مستخدم admin
superuser:
	python manage.py createsuperuser

# تحميل بيانات أولية
loaddata:
	python manage.py loaddata fixtures/initial_data.json
```

---

## ⚙️ ملف requirements.txt

```txt
Django==5.1.4
psycopg2-binary==2.9.10
djangorestframework==3.15.2
django-cors-headers==4.4.0
django-filter==24.3
django-crispy-forms==2.3
crispy-tailwind==1.0.3
Pillow==11.0.0
python-decouple==3.8
django-storages==1.14.4
boto3==1.35.0
celery==5.4.0
redis==5.2.0
django-celery-beat==2.7.0
django-celery-results==2.5.1
reportlab==4.2.5
openpyxl==3.1.5
pandas==2.2.3
openai==1.54.0
anthropic==0.39.0
langchain==0.3.7
langchain-openai==0.2.8
django-allauth==65.2.0
django-guardian==2.4.0
django-audit-log==0.7.0
channels==4.1.0
channels-redis==4.2.0
django-import-export==4.1.1
django-simple-history==3.7.0
django-extensions==3.2.3
whitenoise==6.8.2
gunicorn==23.0.0
coverage==7.6.4
factory-boy==3.3.1
faker==30.8.0
```

---

## 🗄️ قاعدة البيانات — النماذج الكاملة (Models)

### 1. نموذج المستخدم (accounts/models.py)

```python
from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'مدير النظام'),
        ('lawyer', 'محامي'),
        ('assistant', 'مساعد قانوني'),
        ('accountant', 'محاسب'),
        ('receptionist', 'موظف استقبال'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='assistant')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bar_number = models.CharField(max_length=50, blank=True, verbose_name='رقم النقابة')
    specialization = models.CharField(max_length=100, blank=True, verbose_name='التخصص')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'مستخدم'
        verbose_name_plural = 'المستخدمون'
    
    def __str__(self):
        return f"{self.get_full_name()} - {self.get_role_display()}"
```

### 2. نموذج العميل (clients/models.py)

```python
from django.db import models
import uuid

class Client(models.Model):
    CLIENT_TYPE_CHOICES = [
        ('individual', 'فرد'),
        ('company', 'شركة'),
        ('government', 'جهة حكومية'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'نشط'),
        ('inactive', 'غير نشط'),
        ('potential', 'عميل محتمل'),
        ('blacklisted', 'محظور'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client_number = models.CharField(max_length=20, unique=True, verbose_name='رقم العميل')
    client_type = models.CharField(max_length=20, choices=CLIENT_TYPE_CHOICES, default='individual')
    
    # بيانات الفرد
    first_name = models.CharField(max_length=100, verbose_name='الاسم الأول')
    last_name = models.CharField(max_length=100, verbose_name='الاسم الأخير')
    national_id = models.CharField(max_length=50, blank=True, verbose_name='رقم الهوية')
    
    # بيانات الشركة
    company_name = models.CharField(max_length=200, blank=True, verbose_name='اسم الشركة')
    commercial_register = models.CharField(max_length=50, blank=True, verbose_name='السجل التجاري')
    tax_number = models.CharField(max_length=50, blank=True, verbose_name='الرقم الضريبي')
    
    # بيانات التواصل
    email = models.EmailField(blank=True, verbose_name='البريد الإلكتروني')
    phone = models.CharField(max_length=20, verbose_name='رقم الهاتف')
    phone_secondary = models.CharField(max_length=20, blank=True, verbose_name='هاتف بديل')
    whatsapp = models.CharField(max_length=20, blank=True, verbose_name='واتساب')
    
    # العنوان
    country = models.CharField(max_length=100, default='الكويت', verbose_name='الدولة')
    governorate = models.CharField(max_length=100, blank=True, verbose_name='المحافظة')
    area = models.CharField(max_length=100, blank=True, verbose_name='المنطقة')
    address_details = models.TextField(blank=True, verbose_name='تفاصيل العنوان')
    
    # الحالة والمالية
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    balance = models.DecimalField(max_digits=12, decimal_places=3, default=0, verbose_name='الرصيد')
    credit_limit = models.DecimalField(max_digits=12, decimal_places=3, default=0, verbose_name='حد الائتمان')
    
    # الملاحظات
    notes = models.TextField(blank=True, verbose_name='ملاحظات')
    tags = models.JSONField(default=list, verbose_name='التصنيفات')
    
    # الإسناد
    assigned_lawyer = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='clients', verbose_name='المحامي المسؤول'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True,
        related_name='created_clients'
    )
    
    class Meta:
        verbose_name = 'عميل'
        verbose_name_plural = 'العملاء'
        ordering = ['-created_at']
    
    def __str__(self):
        if self.client_type == 'individual':
            return f"{self.first_name} {self.last_name}"
        return self.company_name
    
    @property
    def full_name(self):
        if self.client_type == 'company':
            return self.company_name
        return f"{self.first_name} {self.last_name}"
    
    def save(self, *args, **kwargs):
        if not self.client_number:
            last = Client.objects.order_by('-created_at').first()
            num = (int(last.client_number.replace('CL', '')) + 1) if last else 1
            self.client_number = f"CL{num:05d}"
        super().save(*args, **kwargs)


class ClientContact(models.Model):
    """جهات الاتصال الإضافية للعميل"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=100, verbose_name='الاسم')
    position = models.CharField(max_length=100, blank=True, verbose_name='المنصب')
    phone = models.CharField(max_length=20, verbose_name='الهاتف')
    email = models.EmailField(blank=True, verbose_name='البريد')
    is_primary = models.BooleanField(default=False, verbose_name='جهة اتصال رئيسية')
    
    class Meta:
        verbose_name = 'جهة اتصال'
        verbose_name_plural = 'جهات الاتصال'
```

### 3. نموذج القضية (cases/models.py)

```python
from django.db import models
import uuid

class Case(models.Model):
    CASE_TYPE_CHOICES = [
        ('civil', 'مدني'),
        ('criminal', 'جنائي'),
        ('commercial', 'تجاري'),
        ('family', 'أسرة وأحوال شخصية'),
        ('labor', 'عمالي'),
        ('administrative', 'إداري'),
        ('real_estate', 'عقاري'),
        ('intellectual_property', 'ملكية فكرية'),
        ('arbitration', 'تحكيم'),
        ('consultation', 'استشارة قانونية'),
        ('other', 'أخرى'),
    ]
    
    STATUS_CHOICES = [
        ('new', 'جديدة'),
        ('active', 'نشطة'),
        ('on_hold', 'موقوفة'),
        ('closed_won', 'مغلقة - كسبنا'),
        ('closed_lost', 'مغلقة - خسرنا'),
        ('closed_settled', 'مغلقة - تسوية'),
        ('appeal', 'استئناف'),
        ('cassation', 'تمييز/نقض'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'منخفضة'),
        ('medium', 'متوسطة'),
        ('high', 'عالية'),
        ('urgent', 'عاجلة'),
    ]
    
    COURT_TYPE_CHOICES = [
        ('primary', 'ابتدائية'),
        ('appeal', 'استئناف'),
        ('cassation', 'تمييز'),
        ('administrative', 'إدارية'),
        ('commercial', 'تجارية'),
        ('labor', 'عمالية'),
        ('personal_status', 'أحوال شخصية'),
        ('constitutional', 'دستورية'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case_number = models.CharField(max_length=30, unique=True, verbose_name='رقم القضية الداخلي')
    court_case_number = models.CharField(max_length=50, blank=True, verbose_name='رقم القضية بالمحكمة')
    case_year = models.IntegerField(null=True, blank=True, verbose_name='سنة القضية')
    
    title = models.CharField(max_length=300, verbose_name='عنوان القضية')
    case_type = models.CharField(max_length=30, choices=CASE_TYPE_CHOICES, verbose_name='نوع القضية')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # الأطراف
    client = models.ForeignKey(
        'clients.Client', on_delete=models.PROTECT,
        related_name='cases', verbose_name='العميل'
    )
    opponent_name = models.CharField(max_length=200, blank=True, verbose_name='الخصم')
    opponent_lawyer = models.CharField(max_length=200, blank=True, verbose_name='محامي الخصم')
    
    # المحكمة
    court_type = models.CharField(max_length=20, choices=COURT_TYPE_CHOICES, blank=True)
    court_name = models.CharField(max_length=200, blank=True, verbose_name='اسم المحكمة')
    court_circuit = models.CharField(max_length=100, blank=True, verbose_name='الدائرة')
    judge_name = models.CharField(max_length=200, blank=True, verbose_name='القاضي')
    
    # المالية
    case_value = models.DecimalField(max_digits=15, decimal_places=3, null=True, blank=True, verbose_name='قيمة الدعوى')
    agreed_fee = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True, verbose_name='الأتعاب المتفق عليها')
    fee_type = models.CharField(
        max_length=20,
        choices=[('fixed', 'مبلغ ثابت'), ('percentage', 'نسبة مئوية'), ('hourly', 'بالساعة'), ('mixed', 'مختلط')],
        default='fixed', verbose_name='نوع الأتعاب'
    )
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True, verbose_name='سعر الساعة')
    
    # التواريخ
    filing_date = models.DateField(null=True, blank=True, verbose_name='تاريخ رفع القضية')
    opening_date = models.DateField(auto_now_add=True, verbose_name='تاريخ فتح الملف')
    closing_date = models.DateField(null=True, blank=True, verbose_name='تاريخ الإغلاق')
    next_session_date = models.DateField(null=True, blank=True, verbose_name='موعد الجلسة القادمة')
    
    # الفريق
    lead_lawyer = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True,
        related_name='lead_cases', verbose_name='المحامي المسؤول'
    )
    team_members = models.ManyToManyField(
        'accounts.User', blank=True,
        related_name='team_cases', verbose_name='فريق العمل'
    )
    
    # الوصف والملاحظات
    description = models.TextField(blank=True, verbose_name='وصف القضية')
    internal_notes = models.TextField(blank=True, verbose_name='ملاحظات داخلية')
    outcome = models.TextField(blank=True, verbose_name='نتيجة القضية')
    
    tags = models.JSONField(default=list, verbose_name='التصنيفات')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True,
        related_name='created_cases'
    )
    
    class Meta:
        verbose_name = 'قضية'
        verbose_name_plural = 'القضايا'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.case_number} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.case_number:
            import datetime
            year = datetime.date.today().year
            count = Case.objects.filter(created_at__year=year).count() + 1
            self.case_number = f"CASE-{year}-{count:04d}"
        super().save(*args, **kwargs)


class CaseUpdate(models.Model):
    """سجل تحديثات القضية"""
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='updates')
    update_text = models.TextField(verbose_name='نص التحديث')
    update_date = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    is_important = models.BooleanField(default=False, verbose_name='مهم')
    
    class Meta:
        ordering = ['-update_date']
```

### 4. نموذج الجلسات (sessions/models.py)

```python
from django.db import models
import uuid

class CourtSession(models.Model):
    SESSION_TYPE_CHOICES = [
        ('hearing', 'جلسة استماع'),
        ('ruling', 'جلسة حكم'),
        ('pleading', 'مرافعة'),
        ('investigation', 'تحقيق'),
        ('mediation', 'وساطة'),
        ('arbitration', 'تحكيم'),
        ('other', 'أخرى'),
    ]
    
    RESULT_CHOICES = [
        ('postponed', 'مؤجلة'),
        ('ruled', 'صدر حكم'),
        ('pleaded', 'ترافعنا'),
        ('adjourned', 'أُرجئت'),
        ('settled', 'انتهت بتسوية'),
        ('absent', 'غياب'),
        ('cancelled', 'ملغاة'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey('cases.Case', on_delete=models.CASCADE, related_name='sessions')
    session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES, default='hearing')
    
    scheduled_date = models.DateField(verbose_name='تاريخ الجلسة المقررة')
    scheduled_time = models.TimeField(null=True, blank=True, verbose_name='الوقت المقرر')
    actual_date = models.DateField(null=True, blank=True, verbose_name='التاريخ الفعلي')
    
    court_name = models.CharField(max_length=200, blank=True, verbose_name='المحكمة')
    court_room = models.CharField(max_length=50, blank=True, verbose_name='قاعة المحكمة')
    judge_name = models.CharField(max_length=200, blank=True, verbose_name='القاضي')
    
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, blank=True, verbose_name='نتيجة الجلسة')
    next_session_date = models.DateField(null=True, blank=True, verbose_name='موعد الجلسة القادمة')
    
    notes = models.TextField(blank=True, verbose_name='ملاحظات')
    ruling_details = models.TextField(blank=True, verbose_name='تفاصيل الحكم')
    
    attending_lawyer = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True,
        related_name='sessions', verbose_name='المحامي الحاضر'
    )
    
    reminder_sent = models.BooleanField(default=False)
    reminder_days_before = models.IntegerField(default=3, verbose_name='تذكير قبل (أيام)')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'جلسة'
        verbose_name_plural = 'الجلسات'
        ordering = ['scheduled_date', 'scheduled_time']
    
    def __str__(self):
        return f"جلسة {self.case.case_number} - {self.scheduled_date}"
```

### 5. نموذج المستندات (documents/models.py)

```python
from django.db import models
import uuid
import os

def document_upload_path(instance, filename):
    return f"documents/{instance.case.case_number}/{filename}" if instance.case else f"documents/general/{filename}"

class Document(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('contract', 'عقد'),
        ('power_of_attorney', 'وكالة'),
        ('court_order', 'أمر قضائي'),
        ('ruling', 'حكم'),
        ('correspondence', 'مراسلات'),
        ('evidence', 'مستند إثبات'),
        ('pleading', 'مذكرة مرافعة'),
        ('invoice', 'فاتورة'),
        ('other', 'أخرى'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300, verbose_name='عنوان المستند')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPE_CHOICES, verbose_name='نوع المستند')
    
    case = models.ForeignKey(
        'cases.Case', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='documents', verbose_name='القضية المرتبطة'
    )
    client = models.ForeignKey(
        'clients.Client', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='documents', verbose_name='العميل المرتبط'
    )
    
    file = models.FileField(upload_to=document_upload_path, verbose_name='الملف')
    file_size = models.PositiveBigIntegerField(null=True, blank=True, verbose_name='حجم الملف (bytes)')
    file_type = models.CharField(max_length=20, blank=True, verbose_name='نوع الملف')
    
    description = models.TextField(blank=True, verbose_name='الوصف')
    document_date = models.DateField(null=True, blank=True, verbose_name='تاريخ المستند')
    expiry_date = models.DateField(null=True, blank=True, verbose_name='تاريخ انتهاء الصلاحية')
    
    is_confidential = models.BooleanField(default=False, verbose_name='سري')
    is_signed = models.BooleanField(default=False, verbose_name='موقّع')
    
    tags = models.JSONField(default=list, verbose_name='التصنيفات')
    version = models.IntegerField(default=1, verbose_name='الإصدار')
    
    uploaded_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True,
        related_name='uploaded_documents'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'مستند'
        verbose_name_plural = 'المستندات'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
            self.file_type = os.path.splitext(self.file.name)[1].lower().replace('.', '')
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
```

### 6. نموذج الفواتير (invoices/models.py)

```python
from django.db import models
import uuid
from decimal import Decimal

class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'مسودة'),
        ('sent', 'مرسلة'),
        ('paid', 'مدفوعة'),
        ('partial', 'مدفوعة جزئياً'),
        ('overdue', 'متأخرة'),
        ('cancelled', 'ملغاة'),
        ('refunded', 'مستردة'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_number = models.CharField(max_length=30, unique=True, verbose_name='رقم الفاتورة')
    
    client = models.ForeignKey('clients.Client', on_delete=models.PROTECT, related_name='invoices')
    case = models.ForeignKey('cases.Case', on_delete=models.SET_NULL, null=True, blank=True, related_name='invoices')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    invoice_date = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True, verbose_name='تاريخ الاستحقاق')
    
    subtotal = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    
    class Meta:
        verbose_name = 'فاتورة'
        verbose_name_plural = 'الفواتير'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.invoice_number
    
    @property
    def remaining_amount(self):
        return self.total - self.paid_amount


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=300, verbose_name='البيان')
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=3)
    total = models.DecimalField(max_digits=12, decimal_places=3)
    
    class Meta:
        verbose_name = 'بند فاتورة'
```

---

## 🔔 نظام الإشعارات الذكي — Smart Notification System

### 7. نموذج الإشعارات (notifications/models.py)

```python
from django.db import models
import uuid

class NotificationTemplate(models.Model):
    """قوالب الإشعارات القابلة للتخصيص"""
    
    EVENT_CHOICES = [
        # القضايا
        ('case_created', 'إنشاء قضية جديدة'),
        ('case_status_changed', 'تغيير حالة القضية'),
        ('case_assigned', 'إسناد قضية'),
        ('case_deadline', 'اقتراب موعد نهائي'),
        # الجلسات
        ('session_reminder_7d', 'تذكير جلسة - 7 أيام'),
        ('session_reminder_3d', 'تذكير جلسة - 3 أيام'),
        ('session_reminder_1d', 'تذكير جلسة - يوم واحد'),
        ('session_reminder_2h', 'تذكير جلسة - ساعتان'),
        ('session_result_entered', 'إدخال نتيجة جلسة'),
        # الفواتير والمدفوعات
        ('invoice_created', 'إنشاء فاتورة'),
        ('invoice_sent', 'إرسال فاتورة'),
        ('invoice_overdue', 'تأخر سداد فاتورة'),
        ('invoice_overdue_7d', 'تأخر سداد - 7 أيام'),
        ('invoice_overdue_30d', 'تأخر سداد - 30 يوم'),
        ('payment_received', 'استلام دفعة'),
        # المستندات
        ('document_uploaded', 'رفع مستند جديد'),
        ('document_expiry_30d', 'انتهاء صلاحية مستند - 30 يوم'),
        ('document_expiry_7d', 'انتهاء صلاحية مستند - 7 أيام'),
        # العملاء
        ('client_created', 'إضافة عميل جديد'),
        ('client_birthday', 'عيد ميلاد عميل'),
        # المهام
        ('task_assigned', 'إسناد مهمة'),
        ('task_due_soon', 'اقتراب موعد مهمة'),
        ('task_overdue', 'تأخر مهمة'),
        # النظام
        ('system_backup', 'اكتمال النسخ الاحتياطي'),
        ('system_alert', 'تنبيه نظام'),
        ('login_new_device', 'تسجيل دخول من جهاز جديد'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(max_length=50, choices=EVENT_CHOICES, unique=True)
    name = models.CharField(max_length=100, verbose_name='اسم القالب')
    
    # محتوى القالب (يدعم متغيرات ديناميكية)
    title_ar = models.CharField(max_length=200, verbose_name='العنوان (عربي)')
    title_en = models.CharField(max_length=200, blank=True, verbose_name='العنوان (إنجليزي)')
    body_ar = models.TextField(verbose_name='نص الإشعار (عربي)')
    body_en = models.TextField(blank=True, verbose_name='نص الإشعار (إنجليزي)')
    email_subject = models.CharField(max_length=200, blank=True)
    email_html_template = models.TextField(blank=True)
    
    # قنوات الإرسال
    channels = models.JSONField(
        default=list,
        verbose_name='قنوات الإرسال',
        help_text='["in_app", "email", "sms", "whatsapp", "push"]'
    )
    
    is_active = models.BooleanField(default=True)
    is_customizable = models.BooleanField(default=True)
    
    PRIORITY_CHOICES = [('low','منخفض'),('medium','متوسط'),('high','عالي'),('critical','حرج')]
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'قالب إشعار'
        verbose_name_plural = 'قوالب الإشعارات'
    
    def render(self, context: dict, lang='ar') -> dict:
        from django.template import Template, Context
        return {
            'title': Template(getattr(self, f'title_{lang}')).render(Context(context)),
            'body': Template(getattr(self, f'body_{lang}')).render(Context(context)),
        }


class Notification(models.Model):
    STATUS_CHOICES = [
        ('pending','في الانتظار'), ('sent','مرسل'), ('delivered','تم التوصيل'),
        ('read','مقروء'), ('failed','فشل الإرسال'), ('dismissed','تم الإغلاق'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(NotificationTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    recipient = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    
    title = models.CharField(max_length=200)
    body = models.TextField()
    channel = models.CharField(max_length=20,
        choices=[('in_app','داخل التطبيق'),('email','بريد إلكتروني'),
                 ('sms','رسالة نصية'),('whatsapp','واتساب'),('push','إشعار فوري')])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    entity_type = models.CharField(max_length=50, blank=True)
    entity_id = models.CharField(max_length=50, blank=True)
    action_url = models.CharField(max_length=500, blank=True)
    
    icon = models.CharField(max_length=50, default='bell')
    color = models.CharField(max_length=20, default='blue')
    
    scheduled_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    extra_data = models.JSONField(default=dict)
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'إشعار'
        verbose_name_plural = 'الإشعارات'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'status']),
            models.Index(fields=['recipient', 'read_at']),
            models.Index(fields=['scheduled_at', 'status']),
        ]
    
    def mark_as_read(self):
        from django.utils import timezone
        self.status = 'read'
        self.read_at = timezone.now()
        self.save(update_fields=['status', 'read_at'])


class UserNotificationPreference(models.Model):
    """إعدادات الإشعارات لكل مستخدم"""
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='notification_preferences')
    
    in_app_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    whatsapp_enabled = models.BooleanField(default=False)
    push_enabled = models.BooleanField(default=True)
    
    quiet_hours_enabled = models.BooleanField(default=False)
    quiet_start = models.TimeField(null=True, blank=True, default='22:00')
    quiet_end = models.TimeField(null=True, blank=True, default='08:00')
    
    event_preferences = models.JSONField(default=dict)
    digest_enabled = models.BooleanField(default=False)
    digest_time = models.TimeField(null=True, blank=True, default='08:00')
    language = models.CharField(max_length=5, choices=[('ar','عربي'),('en','English')], default='ar')
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'إعدادات الإشعارات'


class NotificationLog(models.Model):
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=50)
    timestamp = models.DateTimeField(auto_now_add=True)
    provider_response = models.JSONField(default=dict)
    error = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-timestamp']
```

---

### 8. محرك الإشعارات الذكي (notifications/engine.py)

```python
"""
محرك الإشعارات الذكي — Smart Notification Engine
يتولى: إنشاء الإشعارات، جدولتها، إرسالها عبر قنوات متعددة.
"""

import logging
from datetime import timedelta
from django.utils import timezone
from .models import Notification, NotificationTemplate, UserNotificationPreference

logger = logging.getLogger(__name__)


class SmartNotificationEngine:
    """
    الاستخدام:
        engine = SmartNotificationEngine()
        engine.notify(
            event_type='session_reminder_1d',
            recipients=[user1, user2],
            context={'case_number': 'CASE-2025-0042', 'session_date': '2025-12-10'},
            entity_type='session',
            entity_id=str(session.id)
        )
    """

    def notify(self, event_type, recipients, context, entity_type='',
               entity_id='', action_url='', schedule_at=None, override_channels=None):
        try:
            template = NotificationTemplate.objects.get(event_type=event_type, is_active=True)
        except NotificationTemplate.DoesNotExist:
            logger.warning(f"No active template for event: {event_type}")
            return []

        created = []
        for recipient in recipients:
            prefs = self._get_preferences(recipient)
            channels = override_channels or self._resolve_channels(template, prefs, event_type)
            if not channels:
                continue

            if prefs.quiet_hours_enabled and self._is_quiet_time(prefs):
                schedule_at = self._next_active_time(prefs)

            rendered = template.render(context, lang=prefs.language)
            icon, color = self._get_icon_color(event_type)

            for channel in channels:
                notif = Notification.objects.create(
                    template=template, recipient=recipient,
                    title=rendered['title'], body=rendered['body'],
                    channel=channel, entity_type=entity_type, entity_id=entity_id,
                    action_url=action_url, icon=icon, color=color,
                    scheduled_at=schedule_at or timezone.now(),
                    extra_data=context,
                )
                created.append(notif)
                if not schedule_at:
                    self._dispatch(notif)
        return created

    def _resolve_channels(self, template, prefs, event_type):
        channel_map = {
            'in_app': prefs.in_app_enabled, 'email': prefs.email_enabled,
            'sms': prefs.sms_enabled, 'whatsapp': prefs.whatsapp_enabled,
            'push': prefs.push_enabled,
        }
        event_prefs = prefs.event_preferences.get(event_type, {})
        return [ch for ch in template.channels
                if event_prefs.get(ch, channel_map.get(ch, False))]

    def _get_preferences(self, user):
        prefs, _ = UserNotificationPreference.objects.get_or_create(user=user)
        return prefs

    def _is_quiet_time(self, prefs):
        now = timezone.localtime().time()
        s, e = prefs.quiet_start, prefs.quiet_end
        return (now >= s or now <= e) if s > e else s <= now <= e

    def _next_active_time(self, prefs):
        from django.utils import timezone
        now = timezone.localtime()
        e = prefs.quiet_end
        next_t = now.replace(hour=e.hour, minute=e.minute, second=0)
        if next_t <= now:
            next_t += timedelta(days=1)
        return next_t

    def _get_icon_color(self, event_type):
        mapping = {
            'session_reminder_7d': ('calendar', 'blue'),
            'session_reminder_3d': ('calendar', 'orange'),
            'session_reminder_1d': ('calendar', 'red'),
            'session_reminder_2h': ('alarm', 'red'),
            'invoice_overdue': ('credit-card', 'red'),
            'invoice_overdue_30d': ('credit-card', 'red'),
            'payment_received': ('check-circle', 'green'),
            'case_created': ('briefcase', 'blue'),
            'case_status_changed': ('refresh-cw', 'purple'),
            'document_uploaded': ('file-text', 'teal'),
            'document_expiry_7d': ('alert-triangle', 'orange'),
            'task_overdue': ('clock', 'red'),
            'login_new_device': ('shield', 'yellow'),
            'system_alert': ('alert-circle', 'red'),
        }
        return mapping.get(event_type, ('bell', 'gray'))

    def _dispatch(self, notification):
        dispatchers = {
            'in_app': self._send_in_app, 'email': self._send_email,
            'sms': self._send_sms, 'whatsapp': self._send_whatsapp, 'push': self._send_push,
        }
        fn = dispatchers.get(notification.channel)
        if fn:
            try:
                fn(notification)
                notification.status = 'sent'
                notification.sent_at = timezone.now()
            except Exception as e:
                notification.status = 'failed'
                notification.error_message = str(e)
                notification.retry_count += 1
                logger.error(f"Dispatch failed [{notification.channel}]: {e}")
            notification.save(update_fields=['status', 'sent_at', 'error_message', 'retry_count'])

    def _send_in_app(self, notification):
        """WebSocket عبر Django Channels"""
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{notification.recipient.id}",
            {"type": "notification.message", "id": str(notification.id),
             "title": notification.title, "body": notification.body,
             "icon": notification.icon, "color": notification.color,
             "action_url": notification.action_url,
             "created_at": notification.created_at.isoformat()}
        )

    def _send_email(self, notification):
        from django.core.mail import EmailMultiAlternatives
        from django.template.loader import render_to_string
        html = render_to_string('notifications/email_template.html', {
            'title': notification.title, 'body': notification.body,
            'action_url': notification.action_url,
            'recipient_name': notification.recipient.get_full_name(),
        })
        msg = EmailMultiAlternatives(
            subject=notification.title, body=notification.body,
            from_email='noreply@lexoffice.com', to=[notification.recipient.email],
        )
        msg.attach_alternative(html, "text/html")
        msg.send()

    def _send_sms(self, notification):
        """SMS عبر Twilio أو بوابة SMS محلية"""
        import requests
        from django.conf import settings
        phone = notification.recipient.phone
        if not phone:
            raise ValueError("No phone number")
        requests.post(settings.SMS_GATEWAY_URL, json={
            'to': phone, 'message': f"{notification.title}\n{notification.body}",
            'api_key': settings.SMS_API_KEY,
        }, timeout=10)

    def _send_whatsapp(self, notification):
        """واتساب عبر Green API أو Twilio"""
        import requests
        from django.conf import settings
        phone = notification.recipient.whatsapp or notification.recipient.phone
        if not phone:
            raise ValueError("No WhatsApp number")
        requests.post(f"{settings.WHATSAPP_API_URL}/sendMessage", json={
            'chatId': f"{phone}@c.us",
            'message': f"*{notification.title}*\n\n{notification.body}",
            'apiKey': settings.WHATSAPP_API_KEY,
        }, timeout=10)

    def _send_push(self, notification):
        """Firebase Cloud Messaging"""
        import requests
        from django.conf import settings
        token = notification.extra_data.get('fcm_token')
        if not token:
            raise ValueError("No FCM token")
        requests.post('https://fcm.googleapis.com/fcm/send',
            headers={'Authorization': f'key={settings.FCM_SERVER_KEY}',
                     'Content-Type': 'application/json'},
            json={'to': token,
                  'notification': {'title': notification.title, 'body': notification.body},
                  'data': {'action_url': notification.action_url}},
            timeout=10)
```

---

### 9. مهام Celery المجدولة (notifications/tasks.py)

```python
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task(name='notifications.process_scheduled')
def process_scheduled_notifications():
    """كل دقيقة: معالجة الإشعارات المجدولة التي حان وقتها."""
    from .models import Notification
    from .engine import SmartNotificationEngine
    engine = SmartNotificationEngine()
    pending = Notification.objects.filter(status='pending', scheduled_at__lte=timezone.now())
    for notif in pending:
        engine._dispatch(notif)
    logger.info(f"Processed {pending.count()} scheduled notifications")


@shared_task(name='notifications.session_reminders')
def send_session_reminders():
    """كل يوم 7:00 صباحاً: تذكيرات الجلسات القادمة (7/3/1 يوم)."""
    from apps.sessions.models import CourtSession
    from .engine import SmartNotificationEngine
    engine = SmartNotificationEngine()
    today = timezone.localdate()
    
    for days_before, event_type in [(7,'session_reminder_7d'),(3,'session_reminder_3d'),(1,'session_reminder_1d')]:
        target_date = today + timedelta(days=days_before)
        sessions = CourtSession.objects.filter(
            scheduled_date=target_date, result=''
        ).select_related('case', 'case__client', 'attending_lawyer', 'case__lead_lawyer')
        
        for session in sessions:
            recipients = list(filter(None, [session.attending_lawyer, session.case.lead_lawyer]))
            engine.notify(
                event_type=event_type, recipients=recipients,
                context={
                    'case_number': session.case.case_number,
                    'case_title': session.case.title,
                    'client_name': session.case.client.full_name,
                    'session_date': str(session.scheduled_date),
                    'session_time': str(session.scheduled_time or '--:--'),
                    'court_name': session.court_name,
                    'days_remaining': days_before,
                },
                entity_type='session', entity_id=str(session.id),
                action_url=f"/sessions/{session.id}/",
            )


@shared_task(name='notifications.invoice_overdue_alerts')
def send_invoice_overdue_alerts():
    """كل يوم 8:00 صباحاً: تنبيهات الفواتير المتأخرة."""
    from apps.invoices.models import Invoice
    from .engine import SmartNotificationEngine
    engine = SmartNotificationEngine()
    today = timezone.localdate()
    
    for days_late, event_type in [(7,'invoice_overdue_7d'),(30,'invoice_overdue_30d')]:
        invoices = Invoice.objects.filter(
            due_date=today - timedelta(days=days_late),
            status__in=['sent', 'partial', 'overdue']
        ).select_related('client', 'created_by')
        for invoice in invoices:
            invoice.status = 'overdue'
            invoice.save(update_fields=['status'])
            if invoice.created_by:
                engine.notify(
                    event_type=event_type, recipients=[invoice.created_by],
                    context={
                        'invoice_number': invoice.invoice_number,
                        'client_name': invoice.client.full_name,
                        'total': str(invoice.total),
                        'remaining': str(invoice.remaining_amount),
                        'due_date': str(invoice.due_date),
                        'days_late': days_late,
                    },
                    entity_type='invoice', entity_id=str(invoice.id),
                    action_url=f"/invoices/{invoice.id}/",
                )


@shared_task(name='notifications.document_expiry_alerts')
def send_document_expiry_alerts():
    """كل يوم 9:00 صباحاً: تنبيهات انتهاء صلاحية المستندات."""
    from apps.documents.models import Document
    from .engine import SmartNotificationEngine
    engine = SmartNotificationEngine()
    today = timezone.localdate()
    
    for days, event_type in [(30,'document_expiry_30d'),(7,'document_expiry_7d')]:
        for doc in Document.objects.filter(expiry_date=today + timedelta(days=days)).select_related('uploaded_by','case'):
            if doc.uploaded_by:
                engine.notify(
                    event_type=event_type, recipients=[doc.uploaded_by],
                    context={
                        'document_title': doc.title,
                        'expiry_date': str(doc.expiry_date),
                        'days_remaining': days,
                        'case_number': doc.case.case_number if doc.case else 'عام',
                    },
                    entity_type='document', entity_id=str(doc.id),
                    action_url=f"/documents/{doc.id}/",
                )


@shared_task(name='notifications.retry_failed')
def retry_failed_notifications():
    """كل 30 دقيقة: إعادة محاولة الإشعارات الفاشلة (حتى 3 مرات)."""
    from .models import Notification
    from .engine import SmartNotificationEngine
    engine = SmartNotificationEngine()
    failed = Notification.objects.filter(
        status='failed', retry_count__lt=3,
        created_at__gte=timezone.now() - timedelta(hours=24)
    )
    for notif in failed:
        engine._dispatch(notif)


@shared_task(name='notifications.daily_digest')
def send_daily_digest():
    """كل يوم 7:30 صباحاً: الملخص اليومي لمن فعّل هذا الخيار."""
    from .models import UserNotificationPreference, Notification
    from django.core.mail import EmailMultiAlternatives
    from django.template.loader import render_to_string
    
    for pref in UserNotificationPreference.objects.filter(digest_enabled=True, email_enabled=True).select_related('user'):
        unread = Notification.objects.filter(
            recipient=pref.user, channel='in_app',
            created_at__gte=timezone.now() - timedelta(days=1),
            read_at__isnull=True,
        ).order_by('-created_at')[:20]
        if not unread:
            continue
        html = render_to_string('notifications/digest_email.html', {
            'user': pref.user, 'notifications': unread, 'count': unread.count()
        })
        msg = EmailMultiAlternatives(
            subject=f"ملخص إشعاراتك اليومية - LexOffice Pro ({unread.count()} إشعار)",
            body='', from_email='digest@lexoffice.com', to=[pref.user.email],
        )
        msg.attach_alternative(html, "text/html")
        msg.send()
```

---

### 10. WebSocket Consumer (notifications/consumers.py)

```python
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class NotificationConsumer(AsyncWebsocketConsumer):
    
    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close()
            return
        self.group_name = f"user_{user.id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        count = await self._get_unread_count(user)
        await self.send(text_data=json.dumps({'type': 'unread_count', 'count': count}))
    
    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        if data.get('type') == 'mark_read':
            await self._mark_read(data.get('notification_id'))
            count = await self._get_unread_count(self.scope['user'])
            await self.send(text_data=json.dumps({'type': 'unread_count', 'count': count}))
    
    async def notification_message(self, event):
        await self.send(text_data=json.dumps(
            {'type': 'new_notification', **{k:v for k,v in event.items() if k!='type'}}
        ))
    
    @database_sync_to_async
    def _get_unread_count(self, user):
        from .models import Notification
        return Notification.objects.filter(recipient=user, channel='in_app', read_at__isnull=True).count()
    
    @database_sync_to_async
    def _mark_read(self, notif_id):
        from .models import Notification
        try:
            Notification.objects.get(id=notif_id).mark_as_read()
        except Notification.DoesNotExist:
            pass
```

---

### 11. Celery Beat Schedule — الجدول الزمني (إضافة إلى settings/base.py)

```python
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'process-scheduled-notifications': {
        'task': 'notifications.process_scheduled',
        'schedule': 60.0,                              # كل دقيقة
    },
    'session-reminders-daily': {
        'task': 'notifications.session_reminders',
        'schedule': crontab(hour=7, minute=0),         # يومياً 7:00 ص
    },
    'invoice-overdue-alerts-daily': {
        'task': 'notifications.invoice_overdue_alerts',
        'schedule': crontab(hour=8, minute=0),         # يومياً 8:00 ص
    },
    'document-expiry-alerts-daily': {
        'task': 'notifications.document_expiry_alerts',
        'schedule': crontab(hour=9, minute=0),         # يومياً 9:00 ص
    },
    'retry-failed-notifications': {
        'task': 'notifications.retry_failed',
        'schedule': crontab(minute='*/30'),             # كل 30 دقيقة
    },
    'daily-digest': {
        'task': 'notifications.daily_digest',
        'schedule': crontab(hour=7, minute=30),        # يومياً 7:30 ص
    },
}
```

---

### 12. متغيرات البيئة للإشعارات (.env)

```env
# البريد الإلكتروني
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=your_app_password

# SMS - Twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+965xxxxxxxx
SMS_GATEWAY_URL=https://api.twilio.com/2010-04-01/Accounts/.../Messages.json
SMS_API_KEY=your_sms_key

# واتساب - Green API
WHATSAPP_API_URL=https://api.green-api.com/waInstance12345
WHATSAPP_API_KEY=your_whatsapp_key

# Firebase Push
FCM_SERVER_KEY=AAAA_your_firebase_server_key

# Celery + Redis
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

# Django Channels
CHANNEL_LAYERS_HOST=localhost
CHANNEL_LAYERS_PORT=6379
```

---

### 13. مخطط هيكل نظام الإشعارات الكامل

```
┌──────────────────────────────────────────────────────────────┐
│              🔔 Smart Notification System                     │
│               نظام الإشعارات الذكي - LexOffice Pro          │
└───────────────────────────┬──────────────────────────────────┘
                            │
          ┌─────────────────┼─────────────────┐
          ▼                 ▼                  ▼
   [Django Signals]   [Celery Beat]    [Manual API Call]
   أحداث تلقائية     مهام مجدولة       استدعاء يدوي
          │                 │                  │
          └─────────────────┼──────────────────┘
                            ▼
                 [SmartNotificationEngine]
                  ┌─────────────────────┐
                  │  1. جلب القالب      │
                  │  2. تحديد القنوات   │
                  │  3. فحص ساعات صمت  │
                  │  4. تصيير المحتوى  │
                  │  5. إنشاء السجل    │
                  │  6. الإرسال        │
                  └─────────────────────┘
                            │
          ┌─────────────────┼──────────────────────┐
          ▼                 ▼           ▼           ▼          ▼
    [In-App]          [Email]        [SMS]    [WhatsApp]    [Push]
    WebSocket        SMTP/HTML      Twilio   Green API      FCM
    فوري             بريد HTML      رسالة    واتساب         إشعار
          │
          ▼
   [NotificationLog]          [Retry Queue]
    سجل كل العمليات           إعادة المحاولة
                                (حتى 3 مرات)
          │
          ▼
   [Daily Digest]
    ملخص يومي بالبريد
```