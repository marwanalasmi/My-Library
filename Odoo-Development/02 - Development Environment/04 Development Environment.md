---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 2
kind: chapter
status: complete
---
# 04 Development Environment

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Components الـ Development Environment|Components الـ Development Environment]]
- [[#Project Structure|Project Structure]]
- [[#Fedora|Fedora]]
- [[#Ubuntu|Ubuntu]]
- [[#Windows|Windows]]
- [[#Odoo Source Code|Odoo Source Code]]
- ‏[[#‏Virtual Environment وPython Dependencies|Virtual Environment وPython Dependencies]]
- ‏[[#‏rtlcss ودعم اللغة العربية|rtlcss ودعم اللغة العربية]]
- [[#التحقق من البيئة|التحقق من البيئة]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

يجهز هذا الفصل Development Environment محلية لـ Odoo 20 Community على جهاز الطالب. والطريقة المعتمدة في المقرر، وهي الطريقة التي يوصي بها التوثيق الرسمي للمطورين، هي **Source Installation**: تحميل الـ Source Code الخاص بـ Odoo من GitHub وتشغيله مباشرة بـ Python، بدل تثبيته كـ Package جاهزة.

تتيح هذه الطريقة للمطور قراءة كود الـ Modules القياسية، ووضع Breakpoints داخلها، والعمل على أكثر من إصدار بنسخة مستقلة من الكود لكل إصدار، وتحديث الكود بآخر الإصلاحات. وهذه كلها أمور يحتاجها في كل فصل لاحق.

يغطي الفصل ثلاثة أنظمة تشغيل: Fedora وUbuntu وWindows. يتبع الطالب قسم نظامه فقط في خطوات تثبيت المتطلبات، ثم تتوحد الخطوات من قسم Odoo Source Code.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يعدد Components الـ Development Environment ووظيفة كل منها.
2. يثبت Python وPostgreSQL والأدوات المطلوبة بالإصدارات التي يدعمها Odoo 20، ويتحقق منها.
3. ينشئ PostgreSQL Role مناسبًا لتشغيل Odoo، ويبرر الـ Permissions التي يمنحها له.
4. يحمّل الـ Source Code الخاص بـ Odoo 20 وينشئ Virtual Environment يثبت فيه الـ Dependencies.
5. يشخص أخطاء التثبيت الشائعة من رسائلها.

---

## Components الـ Development Environment

| الـ Component | الإصدار المطلوب | الدور |
|---|---|---|
| Python | 3.12 إلى 3.14 | تشغيل الـ Odoo Server |
| PostgreSQL | 16 أو أحدث | الـ Data Tier |
| Git | أي إصدار حديث | تحميل الـ Source Code وإدارة كود المشروع |
| Build Tools | — | بناء بعض الـ Python Packages التي تحتوي كودًا بلغة C |
| ‏Node.js و`rtlcss` | — | معالجة الـ CSS للغات التي تُكتب من اليمين إلى اليسار |
| Code Editor | — | ‏VS Code في هذا المقرر، ويعرضه الفصل 06 |

> [!IMPORTANT]
> رفع Odoo 20 الحد الأدنى إلى **Python 3.12** و**PostgreSQL 16**. وأعلى إصدار Python مدعوم رسميًا هو 3.14، ومع أي إصدار أحدث يعمل Odoo لكنه يسجل تحذيرًا عند التشغيل بأن الإصدار غير مدعوم. هذه القيم مأخوذة من الملف `odoo/release.py` في الـ Source Code، وتستحق المراجعة عند العمل على أي إصدار آخر.

**‏PostgreSQL Role.** لا يتصل Odoo بالـ Database باسم المطور، بل بحساب داخل PostgreSQL يسمى **Role**. يحتاج هذا الـ Role إلى Permission إنشاء Databases، لأن Odoo يُنشئ Database لكل بيئة أو تجربة، ولا يحتاج إلى Permissions الـ Superuser. وتقليل الـ Permissions هنا قرار أمني: أي ثغرة في Module لا تمنح المهاجم أكثر مما يملكه هذا الـ Role.

ويجب التمييز بين ثلاثة حسابات ستظهر في هذا الباب:

| الحساب | الاستخدام |
|---|---|
| PostgreSQL Role | اتصال الـ Odoo Server بالـ Database |
| Master Password (`admin_passwd`) | حماية عمليات إدارة الـ Databases من واجهة Odoo (الفصل 05) |
| المستخدم `admin` | تسجيل الدخول إلى واجهة Odoo داخل Database معينة (الفصل 05) |

---

## Project Structure

يعتمد المقرر التنظيم التالي لمجلد المشروع:

```text
odoo20-dev/                 ← Project Root
├── .venv/                  ← Virtual Environment
├── odoo/                   ← Odoo 20 Community Source Code
├── custom-addons/          ← الـ Custom Modules، ومنها hospital
├── config/                 ← ملفات الإعدادات (الفصل 05)
└── data/                   ← Filestore والـ Sessions
```

يفصل هذا التنظيم بين ما يملكه المطور وما لا يملكه. فمجلد `odoo/` نسخة من Repository خاص بـ Odoo S.A. ولا يُعدَّل، ومجلد `custom-addons/` هو كود المشروع الذي يُدار في Repository مستقل، ومجلدا `.venv/` و`data/` يولّدان محليًا ولا يُرفعان إلى Git.

---

## Fedora

نفّذ الأوامر التالية في Terminal، وتحقق من نتيجة كل خطوة قبل الانتقال إلى التالية.

### ‏1. Git وPython

```bash
sudo dnf install git python3.12 python3.12-devel
python3.12 --version
```

يُتوقع أن يبدأ الناتج بـ `Python 3.12`. وإذا لم تتوفر الـ Package `python3.12` في إصدار Fedora المستخدم، فاستخدم إصدارًا بين 3.12 و3.14 متاحًا في المستودعات، واستبدل اسمه في كل أوامر المقرر.

### ‏2. Build Tools والـ Development Libraries

```bash
sudo dnf install gcc gcc-c++ make \
  libxml2-devel libxslt-devel openldap-devel cyrus-sasl-devel \
  libjpeg-turbo-devel zlib-devel libffi-devel openssl-devel
```

الـ Packages المنتهية بـ `-devel` توفر الـ Headers التي تحتاجها Python Packages مثل `python-ldap` و`lxml` عند بنائها.

### 3. PostgreSQL

```bash
sudo dnf install postgresql postgresql-server postgresql-contrib libpq-devel
sudo postgresql-setup --initdb --unit postgresql
sudo systemctl enable --now postgresql
pg_isready
```

الناتج المتوقع للأمر الأخير:

```text
/var/run/postgresql:5432 - accepting connections
```

> [!WARNING]
> الأمر `postgresql-setup --initdb` يهيئ PostgreSQL لأول مرة فقط. لا تنفذه إذا كان PostgreSQL مثبتًا ومستخدمًا مسبقًا، لأنه مخصص لتثبيت جديد بلا Databases.

ثم انتقل إلى [[#‏PostgreSQL Role على Linux]].

---

## Ubuntu

الخطوات التالية لـ Ubuntu 24.04 LTS، الذي يأتي بـ Python 3.12 وPostgreSQL 16 كإصدارين افتراضيين.

### 1. الأدوات والـ Libraries

```bash
sudo apt update
sudo apt install git python3.12 python3.12-venv python3.12-dev \
  build-essential libxml2-dev libxslt1-dev libldap2-dev libsasl2-dev \
  libjpeg-dev zlib1g-dev libffi-dev libssl-dev
```

### 2. PostgreSQL

```bash
sudo apt install postgresql postgresql-client libpq-dev
pg_isready
```

على Ubuntu تبدأ خدمة PostgreSQL تلقائيًا بعد التثبيت، فلا حاجة إلى خطوة تهيئة منفصلة. والناتج المتوقع للأمر `pg_isready` هو نفسه المذكور في قسم Fedora. ثم انتقل إلى القسم التالي.

---

### ‏PostgreSQL Role على Linux

هذه الخطوة مشتركة بين Fedora وUbuntu.

```bash
sudo -u postgres createuser -d -R -S "$USER"
```

| الجزء | المعنى |
|---|---|
| `sudo -u postgres` | تنفيذ الأمر بحساب `postgres`، وهو المدير الافتراضي لـ PostgreSQL |
| `-d` | السماح للـ Role بإنشاء Databases |
| `-R` | منعه من إنشاء Roles أخرى |
| `-S` | عدم منحه Permissions الـ Superuser |
| `"$USER"` | اسم الـ Role، ويُستبدل تلقائيًا باسم مستخدم النظام الحالي |

إنشاء Role باسم مستخدم النظام نفسه يسمح بالاتصال المحلي دون Password، لأن PostgreSQL يعتمد افتراضيًا على Linux لإثبات هوية المستخدم في الاتصالات المحلية، وهي طريقة تسمى **Peer Authentication**. وبذلك لا يحتاج ملف إعدادات Odoo إلى Password على Linux.

تحقق من الاتصال:

```bash
psql -d postgres -c "SELECT current_user, version();"
```

يُتوقع أن يظهر اسم المستخدم، وسطر يبدأ بـ `PostgreSQL 16` أو أحدث. ثم انتقل إلى [[#Odoo Source Code]].

---

## Windows

> [!NOTE]
> شاشات برامج التثبيت تتغير بين الإصدارات. إذا اختلفت الصورة عن الشاشة الفعلية، فاعتمد على اسم الخيار.

تُنفَّذ الأوامر في **PowerShell**. وبعد تثبيت أي أداة، يجب إغلاق نوافذ PowerShell المفتوحة وفتح نافذة جديدة، لأن النوافذ المفتوحة لا ترى التعديلات الجديدة على الـ `PATH`.

### 1. Git

حمّل Git for Windows من [git-scm.com](https://git-scm.com/download/win) وثبته بالخيارات الافتراضية، ثم تحقق:

```powershell
git --version
```

### 2. Python 3.12

حمّل **Windows installer (64-bit)** لإصدار 3.12 من [python.org](https://www.python.org/downloads/windows/). وفي شاشة التثبيت الأولى:

1. فعّل الخيار **Add python.exe to PATH**.
2. اختر **Customize installation** وتأكد من تفعيل **pip** و**py launcher**.

![Python Installation on Windows](../assets/development-environment/windows-python-install.png)

*الشكل 4.1: خيارات تثبيت Python على Windows.*

```powershell
py -3.12 --version
py -3.12 -m pip --version
```

يُستخدم `py -3.12` بدل `python` لضمان اختيار الإصدار الصحيح إذا كان الجهاز يحتوي أكثر من إصدار.

### 3. Build Tools for Visual Studio

بعض الـ Python Packages تحتاج C++ Compiler على Windows. حمّل **Build Tools for Visual Studio** من [موقع Visual Studio](https://visualstudio.microsoft.com/downloads/)، واختر في المثبت الـ Workload المسمى **Desktop development with C++**.

![Desktop development with C++](../assets/development-environment/windows-build-tools-cpp.png)

*الشكل 4.2: اختيار الـ Workload المطلوب في Build Tools.*

### 4. PostgreSQL

حمّل مثبت PostgreSQL **16 أو أحدث** من [postgresql.org](https://www.postgresql.org/download/windows/). وأثناء التثبيت:

- أبقِ Components **PostgreSQL Server** و**pgAdmin 4** و**Command Line Tools** مفعلة.
- اختر Password للمستخدم الإداري `postgres` واحتفظ بها.
- أبقِ الـ Port على القيمة الافتراضية `5432`.

![PostgreSQL Components](../assets/development-environment/windows-postgresql-setup.png)

*الشكل 4.3: Components تثبيت PostgreSQL.*

إذا لم يتعرف PowerShell على الأمر `psql` بعد التثبيت، فأضف مجلد `bin` الخاص بـ PostgreSQL إلى الـ `PATH`. ويكون عادةً بالصيغة `C:\Program Files\PostgreSQL\<version>\bin`، حيث `<version>` رقم الإصدار المثبت.

![Edit PATH](../assets/development-environment/windows-edit-path.gif)

*الشكل 4.4: إضافة مجلد PostgreSQL إلى الـ `PATH`.*

```powershell
psql --version
pg_isready -h 127.0.0.1 -p 5432
```

### ‏5. PostgreSQL Role على Windows

لا تتوفر Peer Authentication على Windows، فيُنشأ Role باسم `odoo` بـ Password، ويُكتب الـ Password لاحقًا في ملف الإعدادات.

1. افتح **pgAdmin 4** واتصل بالـ Server بـ Password المستخدم `postgres`.
2. انقر بالزر الأيمن على **Login/Group Roles**، ثم **Create**، ثم **Login/Group Role**.

![Create Role in pgAdmin](../assets/development-environment/windows-pgadmin-create-role.gif)

*الشكل 4.5: إنشاء Role من pgAdmin.*

3. في تبويب **General** أدخل الاسم `odoo`.
4. في تبويب **Definition** حدد Password واحتفظ بها.
5. في تبويب **Privileges** فعّل **Can login?** و**Create databases?**، وأبقِ **Inherit rights from the parent roles?** على قيمته الافتراضية، واترك بقية الخيارات معطلة.

![Role Privileges](../assets/development-environment/windows-pgadmin-role-privileges.png)

*الشكل 4.6: Permissions الـ Role المسمى `odoo`.*

6. احفظ الـ Role، ثم تحقق من الاتصال:

```powershell
psql -h 127.0.0.1 -p 5432 -U odoo -W -d postgres -c "SELECT current_user, version();"
```

> [!CAUTION]
> لا تستخدم الحساب الإداري `postgres` لتشغيل Odoo. فهو يملك Permissions كاملة على الـ Server، وأي ثغرة في Module ستمنح المهاجم هذه الـ Permissions.

---

## Odoo Source Code

من هذا القسم تتوحد الخطوات بين الأنظمة، مع اختلاف صيغة بعض الأوامر بين Linux وPowerShell.

أنشئ مجلد المشروع:

```bash
# Linux
mkdir -p ~/odoo20-dev/{custom-addons,config,data}
cd ~/odoo20-dev
```

```powershell
# Windows
mkdir "$HOME\odoo20-dev"
cd "$HOME\odoo20-dev"
mkdir custom-addons, config, data
```

ثم حمّل Odoo 20 Community:

```bash
git clone --branch 20.0 --single-branch --depth 1 https://github.com/odoo/odoo.git odoo
```

| الخيار | الغرض |
|---|---|
| `--branch 20.0` | تحميل الـ Branch الخاص بالإصدار 20 |
| `--single-branch` | عدم تحميل الـ Branches الأخرى |
| `--depth 1` | تحميل آخر Commit فقط دون الـ History الكامل، لأنه كبير جدًا ولا يحتاجه التطوير |

تحقق من الـ Branch:

```bash
git -C odoo branch --show-current
```

الناتج المتوقع: `20.0`. ولتحديث الكود لاحقًا بآخر الإصلاحات يُستخدم الأمر `git -C odoo pull`.

---

## ‏Virtual Environment وPython Dependencies

الـ **Virtual Environment** مجلد يحتوي نسخة مستقلة من Python وPackages خاصة بمشروع واحد. يمنع هذا العزلُ التعارضَ بين إصدارات الـ Packages التي يحتاجها Odoo وتلك التي يحتاجها النظام أو مشاريع أخرى، ويسمح بوجود أكثر من إصدار من Odoo على الجهاز نفسه.

```bash
# Linux
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip setuptools wheel
.venv/bin/python -m pip install -r odoo/requirements.txt
```

```powershell
# Windows
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -r odoo\requirements.txt
```

يستدعي المقرر Python من داخل `.venv` بمسارها الكامل بدل تفعيل الـ Virtual Environment بالأمر `activate`. هذا يضمن استخدام البيئة الصحيحة في كل Terminal جديد دون الاعتماد على تذكر التفعيل.

> [!CAUTION]
> إذا فشل تثبيت Package، فلا تعدّل أرقام الإصدارات في `requirements.txt` لتجاوز الخطأ. اقرأ اسم الـ Package والسبب في رسالة الخطأ؛ والسبب في الغالب System Library ناقصة.

### أخطاء التثبيت الشائعة

| رسالة الخطأ | السبب | الحل |
|---|---|---|
| ‏`fatal error: lber.h: No such file or directory` مع `Failed building wheel for python-ldap` | ‏Headers Library OpenLDAP غير مثبتة | ‏`openldap-devel` على Fedora، أو `libldap2-dev libsasl2-dev` على Ubuntu |
| `Failed building wheel for psycopg2` | ‏Headers PostgreSQL Library غير مثبتة | ‏`libpq-devel` على Fedora، أو `libpq-dev` على Ubuntu |
| `Microsoft Visual C++ 14.0 or greater is required` | ‏Build Tools غير مثبتة على Windows | الخطوة 3 في قسم Windows |
| ‏`ModuleNotFoundError` عند تشغيل Odoo | التشغيل بـ Python النظام بدل Python الـ `.venv` | استدعاء `.venv/bin/python` (أو `.\.venv\Scripts\python.exe` على Windows) بمسارها الكامل |

---

## ‏rtlcss ودعم اللغة العربية

يُنتج Odoo ملفات الـ CSS الخاصة بالواجهة بالاتجاه من اليسار إلى اليمين، ويستخدم أداة اسمها `rtlcss` لتحويلها عند تفعيل لغة تُكتب من اليمين إلى اليسار كالعربية. ولا تُثبَّت هذه الأداة مع الـ Python Dependencies لأنها تعمل على Node.js. وبدونها تظهر الواجهة العربية بتنسيق غير صحيح.

```bash
# Fedora
sudo dnf install nodejs npm
sudo npm install -g rtlcss
```

```bash
# Ubuntu
sudo apt install nodejs npm
sudo npm install -g rtlcss
```

على Windows: ثبّت Node.js بإصدار LTS من [nodejs.org](https://nodejs.org/)، ثم في PowerShell جديد:

```powershell
npm install -g rtlcss
```

وإذا لم يتعرف PowerShell على الأمر `rtlcss` بعدها، فأضف إلى الـ `PATH` المجلد الذي يحتوي `rtlcss.cmd`، ويكون عادةً `C:\Users\<username>\AppData\Roaming\npm`.

> [!NOTE]
> يحتاج Odoo أيضًا إلى أداة `wkhtmltopdf` لتوليد تقارير PDF. لا يحتاجها الطالب قبل الفصل 21، وسيُشرح تثبيتها هناك.

---

## التحقق من البيئة

```bash
# Linux
.venv/bin/python -m pip check
.venv/bin/python odoo/odoo-bin --version
rtlcss --version
```

```powershell
# Windows
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe odoo\odoo-bin --version
rtlcss --version
```

الناتج المتوقع لأول أمرين:

```text
No broken requirements found.
Odoo Server 20.0
```

الملف `odoo-bin` هو نقطة تشغيل الـ Odoo Server، وسيُستخدم في كل أمر تشغيل في المقرر. ولم تُنشأ أي Database حتى الآن؛ هذا موضوع الفصل التالي.

---

## Summary

- تعتمد الـ Development Environment على Source Installation، التي تتيح قراءة كود Odoo وتتبعه، والعمل على أكثر من إصدار بنسخة مستقلة لكل إصدار.
- يحتاج Odoo 20 إلى Python من 3.12 إلى 3.14، وPostgreSQL 16 أو أحدث، وBuild Tools، و`rtlcss` للغة العربية.
- يتصل Odoo بـ PostgreSQL عبر Role يملك Permission إنشاء Databases فقط. على Linux يحمل الـ Role اسم المستخدم ويتصل دون Password، وعلى Windows يُنشأ Role باسم `odoo` بـ Password.
- يفصل تنظيم المشروع بين Odoo Source Code والـ Custom Modules والإعدادات والبيانات المولدة.
- تُثبَّت الـ Dependencies داخل Virtual Environment، وتُستدعى Python منها بمسارها الكامل.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Source Installation | تشغيل Odoo من الـ Source Code مباشرة بدل Package جاهزة |
| PostgreSQL Role | حساب داخل PostgreSQL يتصل به Odoo |
| Superuser | ‏Role يملك كل الـ Permissions على PostgreSQL Server |
| Peer Authentication | إثبات هوية الاتصال المحلي بالاعتماد على مستخدم نظام التشغيل |
| Virtual Environment | بيئة Python مستقلة بـ Packages خاصة بمشروع واحد |
| `requirements.txt` | ملف يحدد الـ Python Packages التي يحتاجها Odoo وإصداراتها |
| Build Tools | أدوات بناء الـ Packages التي تحتوي كودًا بلغة C أو C++ |
| `rtlcss` | أداة تحول الـ CSS إلى اتجاه اليمين لليسار |
| `odoo-bin` | الملف الذي يُشغَّل به الـ Odoo Server |
| Project Root | المجلد الرئيسي للمشروع، وتُنفَّذ منه كل الأوامر |

---

## Review Questions

**1.** لماذا يُفضَّل الـ Source Installation على تثبيت Odoo كـ Package جاهزة في الـ Development Environment؟

> [!success]- الإجابة
> لأنها تتيح قراءة كود الـ Modules القياسية ووضع Breakpoints داخلها، والعمل على أكثر من إصدار بنسخة مستقلة لكل إصدار، وتحديث الكود بآخر الإصلاحات عبر Git.

**2.** نفّذ مطور `python3.12 -m pip list` من Project Root، فلم تظهر الـ Packages الخاصة بـ Odoo مع أنه ثبتها. ما السبب؟

> [!success]- الإجابة
> الأمر يستخدم Python النظام وليس Python الموجودة في `.venv`. الـ Packages مثبتة داخل الـ Virtual Environment، ويُعرض محتواها بالأمر `.venv/bin/python -m pip list`.

**3.** لماذا لا يُمنح الـ PostgreSQL Role الخاص بـ Odoo Permission Superuser؟

> [!success]- الإجابة
> لأن Odoo يحتاج إلى إنشاء Databases فقط. منحه Permissions أكبر يعني أن أي ثغرة في Module أو في الإعدادات تمنح المهاجم تحكمًا كاملًا في PostgreSQL Server.

**4.** على Linux، ظهرت الرسالة التالية عند الاتصال بـ PostgreSQL. ما السبب وما الحل؟

```text
FATAL:  role "fahad" does not exist
```

> [!success]- الإجابة
> الـ PostgreSQL Server يعمل، لكن لا يوجد Role باسم مستخدم النظام `fahad`. الحل إنشاؤه بالأمر `sudo -u postgres createuser -d -R -S "$USER"`.

**5.** مطور يحتاج Odoo 19 لمشروع عميل وOdoo 20 لمشروع آخر على الجهاز نفسه. كيف يُنظِّم ذلك دون تعارض؟

> [!success]- الإجابة
> ينشئ لكل إصدار Project Root مستقلًا، فيه Clone من الـ Branch المناسب (`19.0` أو `20.0`) وVirtual Environment خاص به. الـ Dependencies معزولة في كل `.venv`، فلا تتعارض إصداراتها.

**6.** لماذا تظهر الواجهة العربية بتنسيق غير صحيح في بعض البيئات مع أن Odoo يدعم العربية؟

> [!success]- الإجابة
> لأن تحويل الـ CSS إلى اتجاه اليمين لليسار يعتمد على أداة `rtlcss`، وهي لا تُثبَّت مع الـ Python Dependencies. يجب تثبيتها عبر npm والتأكد من وجودها في الـ `PATH`.

---

## Sources

- [Odoo 20 — Source Install](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html)
- [Odoo 20 — Setup Guide (Developer Tutorials)](https://www.odoo.com/documentation/20.0/developer/tutorials/setup_guide.html)
- [Odoo 20 — `odoo/release.py`](https://github.com/odoo/odoo/blob/20.0/odoo/release.py)
- [PostgreSQL — createuser](https://www.postgresql.org/docs/current/app-createuser.html)
- [PostgreSQL — Authentication Methods](https://www.postgresql.org/docs/current/auth-methods.html)
- [Python — venv](https://docs.python.org/3/library/venv.html)

---

**Previous:** [Project 1 - Hospital Requirements Analysis](../01%20-%20Introduction%20to%20ERP%20and%20Odoo/Project%201%20-%20Hospital%20Requirements%20Analysis.md) · [Syllabus](../SYLLABUS.md) · **Next:** [05 Running Odoo](05%20Running%20Odoo.md)
