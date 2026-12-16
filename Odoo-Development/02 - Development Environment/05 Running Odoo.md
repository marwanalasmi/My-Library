---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 2
kind: chapter
status: complete
---
# 05 Running Odoo

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Configuration File|Configuration File]]
- [[#إعداد Git للمشروع|إعداد Git للمشروع]]
- [[#Odoo Database|Odoo Database]]
- [[#التشغيل وتسجيل الدخول|التشغيل وتسجيل الدخول]]
- [[#Logs|Logs]]
- [[#Command-line Options|Command-line Options]]
- [[#إعادة التشغيل والتحديث|إعادة التشغيل والتحديث]]
- [[#أخطاء التشغيل الشائعة|أخطاء التشغيل الشائعة]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

أصبح الـ Odoo Server جاهزًا للتشغيل بعد الفصل السابق، لكنه لا يعرف بعد أين توجد الـ Custom Modules، ولا أين يحفظ ملفاته، ولا كيف يتصل بالـ Database على Windows. يعالج هذا الفصل ذلك بملف إعدادات، ثم يُنشئ أول Database ويشغّل Odoo عليها.

ويتناول الفصل بعد ذلك مهارة سيستخدمها المطور في كل يوم عمل: قراءة الـ Logs. فمعظم الأخطاء التي يواجهها المطور في Odoo، من Module لا يُثبَّت إلى Field لا يظهر، يُسجَّل سببها في الـ Logs.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب ملف إعدادات يحدد الـ Addons Path والـ Data Directory وبيانات الاتصال بالـ Database.
2. ينشئ Odoo Database ويهيئها من الـ Command Line، ويشغّل الـ Server عليها.
3. يفكك سطر Log إلى أجزائه ويحدد مستوى خطورته ومصدره.
4. يختار بين إعادة تشغيل الـ Server وتحديث الـ Module بحسب نوع التعديل.
5. يشخص أخطاء التشغيل الشائعة من رسائلها.

---

## Configuration File

يمكن تمرير كل إعدادات Odoo في الـ Command Line، لكن الأمر يطول مع كل خيار ويصعب تكراره بدقة. لذلك يقرأ Odoo إعداداته من **Configuration File** بصيغة INI: قسم واحد اسمه `[options]`، وتحته أسطر بالصيغة `key = value`. ولكل خيار في الـ Command Line مقابل في الملف.

### الإعدادات الأساسية

| الإعداد | الوظيفة |
|---|---|
| `addons_path` | المجلدات التي يبحث فيها Odoo عن الـ Modules، مفصولة بفاصلة |
| `data_dir` | مجلد الـ Filestore والـ Sessions |
| `admin_passwd` | الـ Master Password التي تحمي عمليات إدارة الـ Databases من الواجهة، كالإنشاء والحذف والـ Backup |
| ‏`db_host` و`db_port` و`db_user` و`db_password` | بيانات الاتصال بـ PostgreSQL |
| ‏`http_interface` و`http_port` | العنوان والـ Port اللذان يستمع عليهما الـ Server |

### كتابة الملف

يحتاج Odoo إلى Paths كاملة (Absolute Paths). من Project Root:

```bash
# Linux
realpath odoo/addons custom-addons data
```

```powershell
# Windows
Resolve-Path .\odoo\addons, .\custom-addons, .\data
```

ثم أنشئ الملف `config/odoo.conf` بالـ Paths الناتجة.

**Linux:**

```ini
[options]
admin_passwd = CHANGE_ME_master_password

addons_path = /home/user/odoo20-dev/odoo/addons,/home/user/odoo20-dev/custom-addons
data_dir = /home/user/odoo20-dev/data

http_interface = 127.0.0.1
http_port = 8069
```

لا يتضمن الملف على Linux بيانات الاتصال بالـ Database، لأن Odoo يتصل محليًا بـ Role يحمل اسم المستخدم عبر Peer Authentication، كما جُهِّز في الفصل 04.

**Windows:**

```ini
[options]
admin_passwd = CHANGE_ME_master_password

db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = CHANGE_ME_role_password

addons_path = C:/Users/user/odoo20-dev/odoo/addons,C:/Users/user/odoo20-dev/custom-addons
data_dir = C:/Users/user/odoo20-dev/data

http_interface = 127.0.0.1
http_port = 8069
```

تُكتب Paths Windows بالشرطة المائلة `/`، فـ Python يقبلها على كل الأنظمة، وتبقى ملفات الإعدادات متشابهة بين أعضاء الفريق.

بعد كتابة الملف، استبدل `CHANGE_ME_master_password` بـ Password قوية، و`CHANGE_ME_role_password` على Windows بـ Password الـ Role المسمى `odoo`.

الإعداد `http_interface = 127.0.0.1` يجعل الـ Server متاحًا من الجهاز نفسه فقط، لا من الأجهزة الأخرى على الشبكة، وهو الإعداد المناسب للـ Development Environment.

### الـ Addons Path

يتحقق Odoo عند التشغيل من كل Path في الـ `addons_path`. فإذا لم يكن الـ Path موجودًا، أو لم يحتوِ مباشرةً على Module واحد على الأقل، أي مجلد فيه `__init__.py` و`__manifest__.py`، **يتجاهله Odoo ويكمل التشغيل** مع تسجيل تحذير بإحدى الصيغتين:

```text
option addons_path, no such directory '/home/user/odoo20-dev/custom-addon', skipped
option addons_path, invalid addons directory '/home/user/odoo20-dev/odoo', skipped
```

الخطأ في المثال الثاني شائع: الـ Path يشير إلى جذر الـ Source Code، والـ Modules موجودة في المجلد الفرعي `odoo/addons`. ولأن Odoo لا يتوقف عند هذا الخطأ، فقد لا يلاحظه المطور إلا حين يجد أن الـ Module الذي كتبه لا يظهر في قائمة التطبيقات.

> [!NOTE]
> المجلد `custom-addons` فارغ حتى الفصل 07، فسيظهر له تحذير `invalid addons directory` إلى أن يُنشأ فيه أول Module. هذا متوقع ولا يؤثر في التشغيل.

### حماية الملف

يحتوي الملف على Passwords، فيُقيَّد على Linux بحيث يقرؤه مالكه فقط:

```bash
chmod 600 config/odoo.conf
```

---

## إعداد Git للمشروع

يُدار كود المشروع في Git Repository خاص به، منفصل عن Repository الخاص بـ Odoo الموجود في `odoo/`. والملف `odoo.conf` لا يُرفع إليه لأنه يحتوي أسرارًا وPaths خاصة بجهاز المطور، فيُنشأ بدلًا منه ملف مثال بقيم وهمية: `config/odoo.conf.example`.

```ini
[options]
admin_passwd = CHANGE_ME

; Windows only:
; db_host = 127.0.0.1
; db_port = 5432
; db_user = odoo
; db_password = CHANGE_ME

addons_path = /ABSOLUTE/PATH/odoo20-dev/odoo/addons,/ABSOLUTE/PATH/odoo20-dev/custom-addons
data_dir = /ABSOLUTE/PATH/odoo20-dev/data

http_interface = 127.0.0.1
http_port = 8069
```

الأسطر التي تبدأ بـ `;` تعليقات يتجاهلها Odoo.

ثم يُنشأ الملف `.gitignore` في Project Root:

```gitignore
# Odoo source has its own repository
/odoo/

# Local environment and generated files
/.venv/
/data/

# Real configuration contains secrets
/config/*.conf

# Python
__pycache__/
*.py[cod]
*.log
```

الشرطة المائلة في بداية `/data/` تقصر القاعدة على المجلد الموجود في Project Root. فلو كُتبت `data/` لتجاهل Git أيضًا مجلدات `data/` داخل الـ Custom Modules، وهي ملفات من كود المشروع يجب تتبعها.

```bash
git init
git add .gitignore config/odoo.conf.example
git commit -m "Initial project structure"
```

---

## Odoo Database

الـ PostgreSQL Database الفارغة ليست Odoo Database بعد. تصبح كذلك عندما **يُثبَّت فيها الـ Module المسمى `base`**، الذي يُنشئ الـ Tables الأساسية للنظام، كالمستخدمين والشركات وجهات الاتصال والـ Metadata، ويُنشئ أول مستخدم باسم `admin`.

### الإنشاء والتهيئة

```bash
# Linux
createdb hospital_dev
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev -i base --stop-after-init
```

```powershell
# Windows
createdb -h 127.0.0.1 -U odoo -W hospital_dev
.\.venv\Scripts\python.exe odoo\odoo-bin -c config\odoo.conf -d hospital_dev -i base --stop-after-init
```

| الخيار | المعنى |
|---|---|
| `-c config/odoo.conf` | استخدام ملف الإعدادات |
| `-d hospital_dev` | الـ Database التي يعمل عليها الـ Server |
| `-i base` | تثبيت الـ Module المسمى `base` |
| `--stop-after-init` | إيقاف الـ Server بعد اكتمال التثبيت دون تشغيل خدمة HTTP |

تستغرق العملية دقيقة تقريبًا تمر خلالها أسطر Log كثيرة، ثم يعود الـ Command Line. والمطلوب ألا يظهر بينها سطر بمستوى `ERROR` أو `CRITICAL`.

> [!TIP]
> يوفر Odoo 20 أيضًا أمرًا مخصصًا يُنشئ الـ Database ويهيئها في خطوة واحدة:
>
> ```bash
> .venv/bin/python odoo/odoo-bin db -c config/odoo.conf init hospital_dev
> ```
>
> ويقبل خيارات مثل `--with-demo` و`--language` و`--country`. يعتمد المقرر الطريقة الأولى لأنها تعمل في الإصدارات السابقة أيضًا، ولأنها توضح ما يحدث فعليًا.

### Demo Data

منذ Odoo 18.3 لا تُحمَّل الـ Demo Data افتراضيًا عند تثبيت الـ Modules، فتبدأ الـ Database فارغة. وهذا مناسب لمشروع المقرر، إذ سيُدخل الطالب بيانات المستشفى بنفسه. ولاستكشاف التطبيقات القياسية ببيانات تجريبية، يُنصح بإنشاء Database منفصلة وإضافة الخيار `--with-demo` إلى أمر التهيئة.

---

## التشغيل وتسجيل الدخول

يُشغَّل الـ Server بالأمر نفسه دون `-i base` و`--stop-after-init`:

```bash
# Linux
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev
```

```powershell
# Windows
.\.venv\Scripts\python.exe odoo\odoo-bin -c config\odoo.conf -d hospital_dev
```

يبقى الـ Terminal مشغولًا ما دام الـ Server يعمل، ويُوقَف بـ `Ctrl + C`.

افتح `http://127.0.0.1:8069` في المتصفح، وسجّل الدخول بالقيم الافتراضية للـ Database المهيأة من الـ Command Line: `admin` في الحقلين. ثم غيّر الـ Password فورًا من صفحة **Preferences** في قائمة المستخدم، في تبويب **Security**.

![Odoo Login](../assets/screenshots/05-running-odoo-1.png)

*الشكل 5.1: صفحة تسجيل الدخول في Odoo 20.*

![Odoo Apps Menu](../assets/screenshots/05-running-odoo-2.png)

*الشكل 5.2: قائمة التطبيقات بعد الدخول، وفيها Apps وSettings فقط.*

---

## Logs

يكتب الـ Server سطر Log لكل ما يفعله في الـ Terminal افتراضيًا. ولكل سطر بنية ثابتة، يحددها الـ Logging Format في الملف `odoo/logging.py`:

```text
2026-11-30 10:15:02,123 48211 INFO hospital_dev odoo.modules.loading: Modules loaded.
```

| الجزء | القيمة في المثال | المعنى |
|---|---|---|
| Timestamp | `2026-11-30 10:15:02,123` | وقت الـ Event |
| Process ID | `48211` | رقم العملية |
| Level | `INFO` | مستوى الخطورة |
| Database | `hospital_dev` | الـ Database المعنية، أو `?` إن لم يكن الـ Event مرتبطًا بـ Database |
| Logger | `odoo.modules.loading` | الجزء من الكود الذي كتب الرسالة |
| Message | `Modules loaded.` | نص الرسالة |

ومستويات الخطورة من الأدنى إلى الأعلى:

| الـ Level | الدلالة |
|---|---|
| `DEBUG` | تفاصيل للتشخيص، لا تظهر إلا إذا طُلبت |
| `INFO` | سير عادي للعمل |
| `WARNING` | وضع غير سليم لم يوقف العمل، لكنه قد يخفي خطأً حقيقيًا |
| `ERROR` | عملية فشلت فعلًا |
| `CRITICAL` | فشل يمنع النظام من العمل |

مثال على `WARNING` يخفي خطأً في الكود:

```text
2026-11-30 11:02:44,870 48211 WARNING hospital_dev odoo.fields: Field hospital.patient.age: unknown parameter 'requird', if this is an actual parameter you may want to override the method _valid_field_parameter on the relevant model in order to allow it
```

الـ Attribute `required` مكتوبة بشكل خاطئ، فتجاهلها Odoo وأكمل العمل. فالـ Field لم يصبح إلزاميًا، ولن يظهر للمطور أي خطأ في الواجهة. لهذا يُراجع المطور أسطر `WARNING` بعد كل تحديث للـ Module، لا أسطر `ERROR` فقط.

وعندما يظهر `ERROR` يتبعه غالبًا **Traceback**، وهو تسلسل استدعاءات Python التي أدت إلى الخطأ. ويُقرأ من الأسفل إلى الأعلى: السطر الأخير يحدد نوع الـ Exception ورسالته، والأسطر التي فوقه مباشرة تحدد الملف والسطر الذي وقع فيه.

---

## Command-line Options

| الخيار | الصيغة الطويلة | الوظيفة |
|---|---|---|
| `-c` | `--config` | ملف الإعدادات |
| `-d` | `--database` | الـ Database التي يعمل عليها الـ Server |
| `-i` | `--init` | تثبيت Module أو أكثر، مفصولة بفاصلة |
| `-u` | `--update` | تحديث Module مثبت أو أكثر |
| | `--stop-after-init` | الإيقاف بعد التثبيت أو التحديث |
| `-p` | `--http-port` | الـ HTTP Port، والافتراضي `8069` |
| | `--log-level` | مستوى الـ Logs، مثل `debug` و`info` و`warn` و`error` |
| | `--with-demo` | تحميل الـ Demo Data عند تثبيت الـ Modules |
| | `--dev` | ميزات للتطوير، مفصولة بفاصلة |
| | `--save` | حفظ خيارات الـ Command Line الحالية في ملف الإعدادات |

يقبل الخيار `--dev` القيم التالية في Odoo 20:

| القيمة | الأثر |
|---|---|
| `xml` | قراءة الـ Views من ملفات الـ Module مباشرة بدل الـ Database |
| `reload` | إعادة تشغيل الـ Server تلقائيًا عند تعديل كود Python |
| `qweb` | تسجيل الـ QWeb Template المترجم عند حدوث خطأ فيه |
| `access` | تسجيل الـ Traceback عند حدوث Access Error |
| `all` | تفعيل `access` و`qweb` و`reload` و`xml` معًا |

القائمة الكاملة للخيارات تُعرض بالأمر `odoo-bin --help`.

---

## إعادة التشغيل والتحديث

ذكر الفصل 03 أن ملفات Python تُحمَّل في الذاكرة عند بدء الـ Server، وأن ملفات البيانات تُكتب في الـ Database عند تثبيت الـ Module أو تحديثه. ويترتب على ذلك جدول يرجع إليه المطور بعد كل تعديل:

| نوع التعديل | الإجراء المطلوب |
|---|---|
| ‏Method أو منطق داخل ملف Python | إعادة تشغيل الـ Server |
| إضافة Field أو Model في Python | إعادة التشغيل مع تحديث الـ Module (`-u`)، ليُعدَّل الـ Table في الـ Database |
| ‏View أو Menu أو Action في XML | تحديث الـ Module (`-u`) |
| Permissions في CSV | تحديث الـ Module (`-u`) |
| تعديل `__manifest__.py` | تحديث الـ Module، وتحديث قائمة التطبيقات إذا كان الـ Module جديدًا |

مثال تحديث الـ Module المسمى `hospital`، وهو ما سيتكرر من الفصل 07:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev -u hospital
```

وتختصر خيارات `--dev` جزءًا من هذه الدورة أثناء التطوير. فمع `--dev=xml` تُقرأ الـ Views من الملفات مباشرة، فيظهر تعديلها بإعادة تحميل الصفحة. ومع `--dev=reload` يعيد الـ Server تشغيل نفسه عند حفظ ملف Python. لكن إضافة Fields أو تعديل الـ Permissions تحتاج دائمًا إلى تحديث الـ Module.

> [!WARNING]
> يعتمد `--dev=reload` على Package لمراقبة الملفات غير موجودة في `odoo/requirements.txt`: `inotify` على Linux، أو `watchdog` على Windows وmacOS. فإذا لم تكن مثبتة في الـ `.venv`، يسجل Odoo عند التشغيل التحذير `'inotify' module not installed. Code autoreload feature is disabled` ويعمل دون إعادة تشغيل تلقائية. وتُثبَّت بالأمر `.venv/bin/python -m pip install inotify` على Linux، أو `.\.venv\Scripts\python.exe -m pip install watchdog` على Windows.

---

## أخطاء التشغيل الشائعة

| الرسالة أو العَرَض | السبب | الحل |
|---|---|---|
| `OSError: [Errno 98] Address already in use` | ‏Server آخر يعمل على الـ Port نفسه | إيقافه، أو استخدام `-p` بقيمة أخرى |
| `password authentication failed for user "odoo"` | ‏`db_password` غير صحيحة في ملف الإعدادات | تصحيحها أو إعادة تعيينها من pgAdmin |
| `database "hospital_dev" does not exist` | لم تُنشأ الـ Database، أو اسمها مختلف | `createdb hospital_dev` |
| تظهر صفحة Database Manager بدل صفحة الدخول | الـ Server يعمل دون `-d`، وفي PostgreSQL أكثر من Database يملكها الـ Role، فلا يختار Odoo إحداها تلقائيًا | إضافة `-d hospital_dev` |
| ‏`Wrong login/password` بالقيمتين `admin` و`admin` | الـ Database لم تُهيأ بـ `-i base`، أو تغيرت الـ Password | مراجعة خطوة التهيئة |
| الـ Custom Module لا يظهر في قائمة التطبيقات | مساره ليس في `addons_path` | مراجعة تحذيرات `addons_path` في بداية الـ Logs |

---

## Summary

- يجمع ملف `odoo.conf` إعدادات التشغيل، وأهمها `addons_path` و`data_dir` و`admin_passwd` وبيانات الاتصال بالـ Database.
- يتجاهل Odoo أي Path غير صالح في `addons_path` بتحذير دون أن يتوقف.
- الملف الحقيقي لا يُرفع إلى Git، ويُرفع بدلًا منه ملف `.example` بقيم وهمية.
- تصبح الـ PostgreSQL Database قاعدة Odoo بعد تثبيت `base` فيها.
- يتكون سطر الـ Log من الوقت والعملية والمستوى والـ Database والـ Logger والرسالة، وأسطر `WARNING` تستحق المراجعة كأسطر `ERROR`.
- تعديل Python يحتاج إعادة تشغيل، وتعديل XML وCSV وإضافة Fields تحتاج تحديث الـ Module.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Configuration File | ملف INI يقرأ منه Odoo إعداداته، ويُمرَّر بالخيار `-c` |
| Addons Path | قائمة المجلدات التي يبحث فيها Odoo عن الـ Modules |
| Data Directory | المجلد الذي يحفظ فيه Odoo الـ Filestore والـ Sessions |
| Master Password | الـ Password التي تحمي عمليات إدارة الـ Databases من الواجهة |
| Demo Data | بيانات تجريبية تأتي مع الـ Modules وتُحمَّل عند الطلب |
| Log Level | مستوى خطورة رسالة الـ Log |
| Logger | اسم الجزء من الكود الذي كتب رسالة الـ Log |
| Traceback | تسلسل الاستدعاءات الذي أدى إلى Exception في Python |
| Module Update | إعادة تحميل ملفات بيانات الـ Module وتعديل الـ Tables الخاصة به في الـ Database |
| Database Manager | صفحة في Odoo لإنشاء الـ Databases وحذفها ونسخها، تحميها الـ Master Password |

---

## Review Questions

**1.** ما الفرق بين `admin_passwd` و`db_password` في ملف الإعدادات؟

> [!success]- الإجابة
> ‏`admin_passwd` هي الـ Master Password التي تحمي عمليات إدارة الـ Databases من واجهة Odoo. أما `db_password` فهي Password الـ PostgreSQL Role الذي يتصل به الـ Server بالـ Database.

**2.** كتب مطور `addons_path = /home/user/odoo20-dev/odoo,/home/user/odoo20-dev/custom-addons`. ما الذي سيحدث عند التشغيل؟ وكيف سيكتشف الخطأ؟

> [!success]- الإجابة
> سيتجاهل Odoo الـ Path الأول لأنه لا يحتوي Modules مباشرة، ويكمل التشغيل. ويكتشف المطور الخطأ من تحذير `invalid addons directory` في بداية الـ Logs، أو من غياب التطبيقات القياسية من قائمة التطبيقات. والـ Path الصحيح هو `/home/user/odoo20-dev/odoo/addons`.

**3.** لماذا يُكتب في `.gitignore` الـ Path `/data/` وليس `data/`؟

> [!success]- الإجابة
> لتقتصر القاعدة على مجلد `data` في Project Root. فالصيغة `data/` تتجاهل أي مجلد بهذا الاسم في أي مستوى، ومنها مجلدات `data/` داخل الـ Custom Modules، وهي جزء من كود المشروع.

**4.** حدد المستوى والـ Database والـ Logger في السطر التالي، وما الذي يدل عليه:

```text
2026-11-30 09:12:01,331 51022 ERROR hospital_dev odoo.sql_db: bad query: SELECT ...
```

> [!success]- الإجابة
> المستوى `ERROR`، والـ Database هي `hospital_dev`، والـ Logger هو `odoo.sql_db`. يدل على SQL Query فشل في الـ Database، والـ Traceback الذي يليه يحدد الكود الذي ولّده.

**5.** حدد الإجراء المطلوب بعد كل تعديل مما يلي: (أ) تعديل نص رسالة خطأ داخل Method، (ب) إضافة Field جديد إلى Model، (ج) تغيير ترتيب Fields في View.

> [!success]- الإجابة
> - أ) إعادة تشغيل الـ Server.
> - ب) إعادة التشغيل مع تحديث الـ Module بـ `-u`، ليُضاف الـ Column إلى الـ Table.
> - ج) تحديث الـ Module بـ `-u`، أو إعادة تحميل الصفحة فقط إذا كان الـ Server يعمل بـ `--dev=xml`.

**6.** فتح مطور `http://127.0.0.1:8069` فظهرت صفحة Database Manager بدل صفحة الدخول. ما السبب الأرجح؟

> [!success]- الإجابة
> الـ Server يعمل دون تحديد Database بالخيار `-d`. فإذا وُجدت Database واحدة فقط استخدمها Odoo تلقائيًا، أما مع وجود أكثر من Database فلا يعرف أيها يفتح، فيعرض صفحة Database Manager.

---

## Sources

- [Odoo 20 — Command-line Interface (odoo-bin)](https://www.odoo.com/documentation/20.0/developer/reference/cli.html)
- [Odoo 20 — Source Install: Running Odoo](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html)
- [Odoo 20 — `odoo/tools/config.py`](https://github.com/odoo/odoo/blob/20.0/odoo/tools/config.py)
- [Odoo 20 — `odoo/cli/db.py`](https://github.com/odoo/odoo/blob/20.0/odoo/cli/db.py)
- [Git — gitignore](https://git-scm.com/docs/gitignore)

---

**Previous:** [04 Development Environment](04%20Development%20Environment.md) · [Syllabus](../SYLLABUS.md) · **Next:** [06 Development Tools](06%20Development%20Tools.md)
