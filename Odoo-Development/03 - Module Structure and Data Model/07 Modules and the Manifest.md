---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: chapter
status: complete
---
# 07 Modules and the Manifest

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#ما الذي يجعل المجلد Module|ما الذي يجعل المجلد Module]]
- [[#Technical Name|Technical Name]]
- [[#Module Structure|Module Structure]]
- [[#Manifest|Manifest]]
- ‏[[#‏Data Files وترتيب تحميلها|Data Files وترتيب تحميلها]]
- [[#Scaffold|Scaffold]]
- [[#بناء الـ Module المسمى hospital|بناء الـ Module المسمى hospital]]
- ‏[[#‏Installation وUpgrade وUninstallation|Installation وUpgrade وUninstallation]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

عرض الفصل 03 الـ Module بوصفه الوحدة التي تُبنى بها كل وظيفة في Odoo. يتناول هذا الفصل الـ Module من الداخل: الشروط التي يجب أن يستوفيها المجلد ليتعرف عليه Odoo، والملف الذي يصفه، وطريقة تنظيم محتواه، ومراحل حياته من التثبيت إلى الإزالة.

وينتهي الفصل ببناء أول نسخة من الـ Module المسمى `hospital` وتثبيتها. هذه النسخة لا تحتوي Models أو واجهات بعد، لكنها الإطار الذي ستُضاف إليه كل Components المشروع في الفصول التالية.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يحدد الشروط التي تجعل Odoo يتعرف على مجلد بوصفه Module.
2. يكتب Manifest يتضمن الـ Keys الأساسية بقيم صحيحة، ويشرح أثر كل Key.
3. ينظم ملفات الـ Module وفق الأعراف المتبعة في Odoo.
4. يرتب الـ Data Files في الـ Manifest بحسب اعتماد بعضها على بعض.
5. يثبت الـ Module ويحدثه ويزيله من الواجهة ومن الـ Command Line.

---

## ما الذي يجعل المجلد Module

يعتبر Odoo أي مجلد داخل أحد Paths الـ `addons_path` Module إذا تحقق فيه شرطان:

1. أن يحتوي ملف `__init__.py`، أي أن يكون Python Package.
2. أن يحتوي ملف `__manifest__.py`، وهو الملف الذي يصف الـ Module.

وهذان الشرطان نفسهما ما يفحصه Odoo في كل Path من Paths الـ `addons_path` عند التشغيل، كما ذكر الفصل 05. فإذا غاب أحدهما، تجاهل Odoo المجلد دون رسالة خطأ.

---

## Technical Name

اسم مجلد الـ Module هو الـ **Technical Name** الخاص به، ويُستخدم في كل مكان يشير إليه: في الـ Dependencies، وفي أوامر التثبيت، وفي الـ External IDs التي يعرضها الفصل التالي. ولذلك يخضع لقواعد:

- يتكون من حروف إنجليزية وأرقام وشرطات سفلية `_` فقط، دون مسافات أو شرطات `-`.
- يُكتب بأحرف صغيرة (Lowercase) وفق العرف المتبع.
- يكون فريدًا بين كل الـ Modules في الـ `addons_path`، بما فيها الـ Modules القياسية.

ومن الأعراف الشائعة أن تُسمى الـ Modules التي تربط بين Module وآخر باسميهما معًا، مثل `sale_stock` الذي يربط `sale` بـ `stock`، وأن تبدأ Modules الجهة الواحدة بـ Prefix مشترك. وسيبدأ المقرر بـ Module واحد اسمه `hospital`، ثم يضيف إليه Modules أخرى مثل `hospital_account` عندما يحتاج إلى فصل التكامل مع المحاسبة.

---

## Module Structure

يتبع تنظيم ملفات الـ Module أعرافًا تلتزم بها الـ Modules القياسية، وتسهّل على أي مطور Odoo فهم أي Module يفتحه لأول مرة:

```text
hospital/
├── __init__.py
├── __manifest__.py
├── README.md
├── models/
│   ├── __init__.py
│   └── hospital_patient.py
├── security/
│   ├── hospital_security.xml
│   └── ir.access.csv
├── views/
│   ├── hospital_patient_views.xml
│   └── hospital_menus.xml
├── data/
│   └── hospital_data.xml
├── demo/
│   └── hospital_demo.xml
├── report/
├── wizard/
├── controllers/
├── tests/
└── static/
    └── description/
        └── icon.png
```

| المجلد | المحتوى |
|---|---|
| `models/` | الـ Models، ملف لكل Model رئيسي يحمل اسمه بشرطات سفلية |
| `security/` | تعريف الـ Groups والـ Access Rights |
| `views/` | الـ Views والـ Actions، وملف مستقل للـ Menus |
| `data/` | البيانات التي يحتاجها الـ Module ليعمل، كالـ Sequences |
| `demo/` | الـ Demo Data |
| ‏`report/` و`wizard/` و`controllers/` | التقارير والـ Wizards والـ HTTP Routes |
| `tests/` | الـ Tests الآلية |
| `static/` | ملفات الـ Frontend، و`static/description/icon.png` أيقونة الـ Module في قائمة التطبيقات |

لا يُشترط وجود كل هذه المجلدات؛ يُنشأ كل منها عند الحاجة إليه.

### ملفات `__init__.py`

يستورد Odoo الـ Module بوصفه Python Package، فلا يُحمَّل من كود Python إلا ما يُستورد صراحةً عبر سلسلة ملفات `__init__.py`:

```python
# hospital/__init__.py
from . import models
```

```python
# hospital/models/__init__.py
from . import hospital_patient
```

إذا نُسي استيراد ملف، فإن الـ Model المعرّف فيه لا يُحمَّل، ولا يُنشأ الـ Table الخاص به، ولا يظهر أي خطأ في Python. لكن الخطأ يظهر لاحقًا عند تحميل Data File يشير إلى هذا الـ Model.

---

## Manifest

الـ **Manifest** هو الملف `__manifest__.py`، ويحتوي `dict` واحدًا من Python يصف الـ Module. يقرؤه Odoo دون تنفيذ أي كود آخر في الـ Module، ليعرف اسمه وDependencies الخاصة به والملفات التي يحمّلها.

```python
{
    "name": "Hospital Management",
    "summary": "Patients, doctors and appointments",
    "version": "20.0.1.0.0",
    "category": "Services",
    "author": "Your Name",
    "website": "https://github.com/your-account/odoo-hospital",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [],
    "application": True,
}
```

### الـ Keys الأساسية

| الـ Key | الوظيفة |
|---|---|
| `name` | الاسم المعروض في قائمة التطبيقات |
| `summary` | وصف من سطر واحد يظهر تحت الاسم |
| `description` | وصف مطول. إذا لم يُحدَّد يُقرأ من ملف `README` في مجلد الـ Module |
| `version` | رقم إصدار الـ Module |
| `category` | تصنيف الـ Module في قائمة التطبيقات |
| ‏`author` و`website` | الجهة المطورة وموقعها |
| `license` | ترخيص الـ Module |
| `depends` | الـ Modules التي يجب تثبيتها قبله |
| `data` | ملفات البيانات التي تُحمَّل عند التثبيت والتحديث، بالترتيب المكتوب |
| `demo` | ملفات الـ Demo Data، ولا تُحمَّل إلا عند طلبها |
| `application` | ‏`True` إذا كان الـ Module تطبيقًا يظهر في قائمة التطبيقات الرئيسية |
| `installable` | ‏`False` يمنع تثبيت الـ Module، والقيمة الافتراضية `True` |
| `auto_install` | ‏`True` يثبت الـ Module تلقائيًا متى ثُبِّتت كل الـ Dependencies الخاصة به |
| `assets` | ملفات JavaScript وCSS التي يضيفها الـ Module إلى الواجهة (الفصل 29) |
| `external_dependencies` | ‏Python Packages أو برامج خارجية يحتاجها الـ Module |

الـ Keys `author` و`license` إلزاميان وفق الـ Source Code لـ Odoo 20. فإذا غابا، يسجل Odoo تحذيرًا ويستخدم قيمة افتراضية: `LGPL-3` للترخيص، وقيمة `contributors` أو `maintainer` للمؤلف.

### `version`

يقبل Odoo 20 رقم الإصدار بإحدى أربع صيغ: `x.y` أو `x.y.z` أو `20.0.x.y` أو `20.0.x.y.z`. وإذا لم يبدأ الرقم برقم إصدار Odoo، يضيفه Odoo تلقائيًا، فتصبح `1.0` مثلًا `20.0.1.0`. أما الـ Module الذي يبدأ رقمه بإصدار مختلف، مثل `19.0.1.0`، فيُعامَل على أنه غير متوافق ويصبح غير قابل للتثبيت.

والعرف المتبع في الـ Community هو الصيغة `20.0.x.y.z`، حيث تتغير `x` عند التغييرات الكبيرة غير المتوافقة مع ما قبلها، و`y` عند إضافة ميزات، و`z` عند الإصلاحات. ولرقم الإصدار أثر عملي يتجاوز التوثيق: فـ Odoo يقارنه عند التحديث ليقرر أي Migration Scripts ينفذ، وهو ما يعرضه الفصل 33.

### `license`

يقبل Odoo قيمًا محددة لهذا الـ Key، منها `LGPL-3` و`AGPL-3` و`GPL-3` و`OPL-1` و`Other OSI approved licence` و`Other proprietary`. واختيار الترخيص قرار قانوني يتخذه صاحب الكود، ويجب أن يتوافق مع تراخيص الـ Modules التي يعتمد عليها.

يستخدم مشروع المقرر الترخيص `LGPL-3`، وهو ترخيص Odoo Community نفسه، والأكثر شيوعًا في الـ Modules المفتوحة.

### `depends`

يحدد هذا الـ Key الـ Modules التي يستخدم الـ Module شيئًا منها: Model، أو View، أو Group، أو أي Record آخر. ويترتب عليه أمران:

- عند تثبيت الـ Module، يثبت Odoo الـ Dependencies الناقصة أولًا.
- عند تحميل الـ Modules، يُحمَّل كل Module بعد الـ Dependencies الخاصة به، فيستطيع أن يشير إلى ما عرفته وأن يوسّعه.

> [!IMPORTANT]
> كل Module يُستخدم منه شيء يجب أن يُذكر في `depends` صراحةً، حتى لو كان مثبتًا بالفعل على جهاز المطور. فقد يعمل الـ Module على جهاز المطور لأن الـ Dependency مثبتة بالصدفة، ثم يفشل على جهاز آخر أو في Production.

---

## ‏Data Files وترتيب تحميلها

يحمّل Odoo الملفات المذكورة في الـ Key `data` **بالترتيب المكتوب في القائمة**. ولأن كثيرًا من هذه الملفات يشير بعضها إلى بعض، فإن الترتيب يجب أن يحترم هذا الاعتماد:

```python
"data": [
    "security/hospital_security.xml",   # Groups
    "security/ir.access.csv",           # Access rules referencing the groups
    "data/hospital_data.xml",           # Sequences and default records
    "views/hospital_patient_views.xml", # Views and actions
    "views/hospital_menus.xml",         # Menus referencing the actions
],
```

| الترتيب | السبب |
|---|---|
| الـ Groups قبل الـ Access Rights | كل Access Rule تشير إلى Group يجب أن يكون معرّفًا قبلها |
| الـ Actions قبل الـ Menus | كل Menu Item يشير إلى Action يفتحه |
| الـ Views قبل الـ Menus | يستقر العرف على تحميل الـ Menus في النهاية، لأنها تشير إلى معظم ما سبقها |

إذا أشار ملف إلى Record في ملف لم يُحمَّل بعد، يتوقف تثبيت الـ Module بخطأ يذكر اسم الـ Record المفقود. أما الـ Models المعرّفة في Python فتُحمَّل قبل كل الـ Data Files، فيمكن لأي ملف أن يشير إليها.

---

## Scaffold

يوفر Odoo أمرًا يُنشئ هيكلًا مبدئيًا لـ Module جديد:

```bash
.venv/bin/python odoo/odoo-bin scaffold hospital custom-addons
```

يُنشئ الأمر المجلدات الأساسية وملفات بمحتوى نموذجي معلّق في أغلبه. وهو مفيد لمعرفة البنية المعتادة، لكن يُنصح بمراجعة ما يُنشئه قبل الاعتماد عليه. فالـ Template المرفق بـ Odoo 20 ما زال يُنشئ ملف Permissions بالصيغة القديمة `ir.model.access.csv`، في حين يعتمد Odoo 20 صيغة جديدة يعرضها الفصل 10. لذلك يبني المقرر الـ Module يدويًا، ليكون كل ملف فيه مفهومًا ومقصودًا.

---

## بناء الـ Module المسمى hospital

أنشئ داخل `custom-addons/` الملفات التالية.

**`custom-addons/hospital/__init__.py`**

```python
from . import models
```

**`custom-addons/hospital/models/__init__.py`**

```python
# Models are added here starting from chapter 09.
```

**`custom-addons/hospital/__manifest__.py`**

```python
{
    "name": "Hospital Management",
    "summary": "Patients, doctors and appointments",
    "version": "20.0.1.0.0",
    "category": "Services",
    "author": "Your Name",
    "website": "https://github.com/your-account/odoo-hospital",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [],
    "application": True,
}
```

وأضف أيقونة بصيغة PNG في `custom-addons/hospital/static/description/icon.png`، ويُفضَّل أن تكون مربعة. وإذا لم توجد، يعرض Odoo أيقونة افتراضية.

يعتمد الـ Module الآن على `base` وحده. وستُضاف Dependencies أخرى، مثل `mail` و`account`، في الفصول التي تحتاج إليها، حتى يبقى كل Dependency مبررًا بما يستخدمه منه الـ Module فعلًا.

---

## ‏Installation وUpgrade وUninstallation

### من الواجهة

لا يرى Odoo الـ Module الجديد إلا بعد تحديث قائمة الـ Modules المعروفة في الـ Database:

1. فعّل الـ Developer Mode.
2. افتح **Apps**، واختر من القائمة العلوية **Update Apps List**، ثم أكّد.
3. احذف الـ Filter المسمى **Apps** من شريط البحث إذا كان الـ Module لا يظهر، ثم ابحث عن `hospital`.
4. اضغط **Activate**.

![Apps Hospital](../assets/screenshots/07-modules-and-the-manifest-1.png)

*الشكل 7.1: نتيجة البحث عن `hospital` في صفحة Apps.*

### من الـ Command Line

```bash
# Install
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev -i hospital --stop-after-init

# Upgrade
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev -u hospital --stop-after-init
```

ويوفر Odoo 20 أيضًا الأمر `module` بصيغة أوضح:

```bash
.venv/bin/python odoo/odoo-bin module install -c config/odoo.conf -d hospital_dev hospital
.venv/bin/python odoo/odoo-bin module upgrade -c config/odoo.conf -d hospital_dev hospital
.venv/bin/python odoo/odoo-bin module uninstall -c config/odoo.conf -d hospital_dev hospital
```

التثبيت من الـ Command Line يحدّث قائمة الـ Modules تلقائيًا، فلا يحتاج إلى خطوة **Update Apps List**.

### Module States

يحتفظ Odoo لكل Module بحالة في الـ Table `ir_module_module`:

| الحالة | المعنى |
|---|---|
| `uninstalled` | معروف لـ Odoo وغير مثبت |
| `installed` | مثبت |
| `to install` / `to upgrade` / `to remove` | عملية مجدولة لم تكتمل |
| `uninstallable` | لا يمكن تثبيته، كأن يكون `installable` بقيمة `False` أو رقم إصداره لإصدار آخر |

### Uninstallation

إزالة الـ Module تحذف كل ما أنشأه: الـ Tables وبياناتها، والـ Views، والـ Menus، والـ Permissions، كما تزيل الـ Modules التي تعتمد عليه. ولذلك تطلب الواجهة تأكيدًا وتعرض قائمة بما سيُحذف. ولا يُعدّ ذلك مشكلة في الـ Development Environment، لكنه في الـ Production عملية لا رجعة فيها إلا من Backup.

---

## Summary

- المجلد يصبح Module إذا احتوى `__init__.py` و`__manifest__.py`، واسمه هو الـ Technical Name.
- تتبع ملفات الـ Module تنظيمًا متعارفًا عليه: `models/` و`security/` و`views/` و`data/` وغيرها.
- لا يُحمَّل من Python إلا ما يُستورد عبر ملفات `__init__.py`.
- الـ Manifest يصف الـ Module، و`author` و`license` إلزاميان، ورقم الإصدار يُربط بإصدار Odoo.
- كل Module يُستخدم منه شيء يُذكر في `depends`.
- الـ Data Files تُحمَّل بالترتيب المكتوب، فيُراعى أن يأتي كل Record بعد ما يشير إليه.
- يُثبَّت الـ Module من الواجهة بعد Update Apps List، أو من الـ Command Line بـ `-i` أو `module install`.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Module | مجلد يحتوي `__init__.py` و`__manifest__.py` ويضيف وظيفة إلى Odoo |
| Technical Name | اسم مجلد الـ Module، ويُشار به إليه في الكود والأوامر |
| Manifest | الملف `__manifest__.py` الذي يصف الـ Module |
| Dependency | ‏Module يعتمد عليه Module آخر ويُذكر في `depends` |
| Data File | ملف XML أو CSV يُكتب محتواه في الـ Database عند التثبيت والتحديث |
| Demo Data | بيانات تجريبية في الـ Key `demo` تُحمَّل عند الطلب |
| Application | ‏Module بقيمة `application: True` يظهر تطبيقًا مستقلًا |
| Auto Install | تثبيت الـ Module تلقائيًا عند تثبيت كل الـ Dependencies الخاصة به |
| Scaffold | أمر يُنشئ هيكلًا مبدئيًا لـ Module جديد |
| Module State | حالة الـ Module في الـ Database، مثل `installed` و`uninstalled` |

---

## Review Questions

**1.** أنشأ مطور مجلدًا باسم `hospital-management` يحتوي الملفين المطلوبين، ووضعه في `custom-addons`. ما المشكلة في هذا الاسم؟

> [!success]- الإجابة
> الـ Technical Name لا يقبل الشرطة `-`، فهو يتكون من حروف وأرقام وشرطات سفلية فقط. والاسم الصحيح `hospital_management`.

**2.** أضاف مطور الملف `models/hospital_doctor.py` وعرّف فيه Model، ثم حدّث الـ Module، فلم يُنشأ الـ Table ولم يظهر خطأ. ما السبب؟

> [!success]- الإجابة
> لم يُستورد الملف في `models/__init__.py`، فلم يحمّله Python، ولم يعرف Odoo بالـ Model. الحل إضافة `from . import hospital_doctor`.

**3.** ما الإصدار الذي يحفظه Odoo 20 لـ Module رقمه في الـ Manifest `1.2`؟ وماذا يحدث إذا كان الرقم `19.0.1.2`؟

> [!success]- الإجابة
> يحفظه بالصيغة `20.0.1.2` بعد إضافة رقم إصدار Odoo. أما `19.0.1.2` فيُعامَل على أنه لإصدار آخر، فيصبح الـ Module غير قابل للتثبيت مع تسجيل تحذير.

**4.** يحتوي الـ Key `data` على الترتيب التالي، وفشل التثبيت بخطأ يذكر Record غير موجود. ما الخطأ؟

```python
"data": [
    "views/hospital_menus.xml",
    "views/hospital_patient_views.xml",
    "security/ir.access.csv",
    "security/hospital_security.xml",
],
```

> [!success]- الإجابة
> الـ Menus تُحمَّل قبل الـ Actions التي تشير إليها، والـ Access Rights تُحمَّل قبل الـ Groups التي تشير إليها. الترتيب الصحيح: الـ Groups، ثم الـ Access Rights، ثم الـ Views والـ Actions، ثم الـ Menus.

**5.** يستخدم الـ Module المسمى `hospital` الـ Model المسمى `account.move`، و`depends` فيه `["base"]` فقط. يعمل الـ Module على جهاز المطور. لماذا قد يفشل في Production؟

> [!success]- الإجابة
> لأن `account` مثبت على جهاز المطور لسبب آخر، فالـ Model متاح بالصدفة. في Production قد لا يكون `account` مثبتًا، أو قد يُحمَّل بعد `hospital`، فيفشل الـ Module. والحل إضافة `account` إلى `depends`.

**6.** لماذا لا يظهر Module جديد في صفحة Apps بعد إضافة مجلده إلى `custom-addons` وإعادة تشغيل الـ Server؟

> [!success]- الإجابة
> لأن قائمة الـ Modules المعروفة محفوظة في الـ Database، ولا تُحدَّث تلقائيًا عند إضافة مجلد. يجب تنفيذ **Update Apps List** من الـ Developer Mode، أو تثبيت الـ Module من الـ Command Line.

---

## Sources

- [Odoo 20 — Module Manifests](https://www.odoo.com/documentation/20.0/developer/reference/backend/module.html)
- [Odoo 20 — Server Framework 101: A New Application](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/02_newapp.html)
- [Odoo 20 — Coding Guidelines](https://www.odoo.com/documentation/20.0/contributing/development/coding_guidelines.html)
- [Odoo 20 — `odoo/modules/module.py`](https://github.com/odoo/odoo/blob/20.0/odoo/modules/module.py)
- [Odoo 20 — `odoo/cli/module.py`](https://github.com/odoo/odoo/blob/20.0/odoo/cli/module.py)

---

**Previous:** [Project 2 - Hospital Development Setup](../02%20-%20Development%20Environment/Project%202%20-%20Hospital%20Development%20Setup.md) · [Syllabus](../SYLLABUS.md) · **Next:** [08 Data Files and External IDs](08%20Data%20Files%20and%20External%20IDs.md)
