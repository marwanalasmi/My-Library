---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 8
kind: chapter
status: complete
---
# 33 Translations and Upgrades

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Translations|Translations]]
- [[#Module Upgrades|Module Upgrades]]
- [[#Major Version Upgrades|Major Version Upgrades]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

بعد نشر النظام يبدأ عمر طويل من التغيير: يحتاج المستخدمون واجهته بلغتهم، وتصدر نسخ جديدة من الـ Modules بتحسينات وإصلاحات، وتصدر Odoo كل عام إصدارًا رئيسيًا جديدًا. وكل تغيير من هذه يجب أن يُطبق على Production دون فقد أي بيان.

يعرض هذا الفصل ترجمة الـ Modules إلى العربية، ثم Upgrade الـ Module بنسخة جديدة مع نقل بياناته بالـ Migration Scripts، ثم التخطيط للانتقال بين إصدارات Odoo الرئيسية. ويُختبر كل ذلك على نسخة Staging كما شرح الفصل السابق.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يولّد ملفات الترجمة للـ Module ويترجمها إلى العربية.
2. يكتب Migration Script ينقل البيانات عند تغيير بنيتها بين نسختين من الـ Module.
3. يحدد مرحلة تنفيذ الـ Migration Script المناسبة: `pre` أو `post` أو `end`.
4. يخطط لـ Upgrade نظام بين إصدارين رئيسيين من Odoo.

---

## Translations

تُكتب النصوص في الكود بالإنجليزية، وتُترجم بملفات **PO** في مجلد `i18n/` داخل الـ Module. وهذا ما أعدّت له الفصول السابقة بكتابة الرسائل بـ `self.env._()`: فكل نص يمر بها، وكل `string` في الـ Fields والـ Views، يصبح قابلًا للترجمة.

### توليد ملف الترجمة

```bash
.venv/bin/python odoo/odoo-bin i18n loadlang -c config/odoo.conf -d hospital_dev -l ar_001
.venv/bin/python odoo/odoo-bin i18n export -c config/odoo.conf -d hospital_dev hospital -l ar
```

يفعّل الأمر الأول اللغة العربية في الـ Database، لأن التصدير يرفض لغة غير مفعلة برسالة `No valid language has been provided`. و`ar_001` هو الـ Code الذي يعرّف به Odoo اللغة العربية، و`ar` هو الـ ISO Code الخاص بها، ويقبل الأمران أيًّا منهما. ويولد الأمر الثاني ملفًا اسمه بالـ ISO Code، أي `ar.po`، في `hospital/i18n/`، يحتوي كل النصوص القابلة للترجمة في الـ Module. ودون `-l` يولد الـ Template `hospital.pot`، الذي تُبنى منه ترجمات أي لغة.

> [!WARNING]
> يُكتب اسم الـ Module قبل `-l`. فالخيار `-l` يقبل أكثر من لغة، فإذا كُتب الأمر بصيغة `-l ar hospital` عُدَّت `hospital` لغة ثانية، وفشل الأمر برسالة `the following arguments are required: MODULE`.

### ملف PO

```po
#. module: hospital
#: model:ir.model.fields,field_description:hospital.field_hospital_patient__blood_type
msgid "Blood Type"
msgstr "فصيلة الدم"

#. module: hospital
#. odoo-python
#: code:addons/hospital/models/hospital_appointment.py:0
msgid "Only draft appointments can be confirmed."
msgstr "لا يمكن تأكيد إلا المواعيد التي في حالة المسودة."
```

يحدد `msgid` النص الأصلي، و`msgstr` ترجمته، ويحدد التعليق مصدره. وتُحمَّل الترجمات تلقائيًا عند تثبيت الـ Module أو تحديثه إذا كانت اللغة مفعلة. ويستطيع المستخدم أيضًا تعديل الترجمات من الواجهة، في **Settings ‣ Translations**، وتظهر هذه القائمة في وضع المطور.

> [!NOTE]
> منذ Odoo 20 تُخزن ترجمات بيانات الـ Manifest نفسه، كاسم الـ Module ووصفه، في ملفات الترجمة الخاصة بكل Module، بدل ملفات الـ Module المسمى `base`.

---

## Module Upgrades

حين تُنشر نسخة جديدة من `hospital` على Production، يُحدَّث الـ Module بـ `-u` كما في التطوير. وتكفي هذه الخطوة ما دامت التغييرات إضافات: Fields جديدة، وViews معدلة، وقواعد جديدة. لكن بعض التغييرات تحتاج إلى نقل البيانات القائمة، كأن يُعاد تسمية Field، أو تُقسم قيمة على Field وآخر، أو يُعطى Required Field جديد قيمًا للـ Records القائمة.

### Migration Scripts

يُنفذ Odoo عند تحديث الـ Module الـ **Migration Scripts** المرتبطة بكل نسخة بين النسخة المثبتة والنسخة الجديدة، من مجلد `migrations/`:

```text
hospital/
└── migrations/
    └── 20.0.1.5.0/
        ├── pre-migrate.py
        └── post-migrate.py
```

| البادئة | وقت التنفيذ |
|---|---|
| `pre-` | قبل تحميل النسخة الجديدة من الـ Module، والـ Database ما زالت بالبنية القديمة |
| `post-` | بعد تحميل الـ Module وتحديث بنيته |
| `end-` | بعد تحديث كل الـ Modules |

ويحتوي كل ملف Function واحدة:

```python
def migrate(cr, version):
    ...
```

حيث `cr` الـ Cursor، و`version` النسخة المثبتة قبل التحديث. ويُنفذ الملف فقط إذا كانت النسخة المثبتة أقدم من اسم المجلد، وهذا هو الأثر العملي لرقم الإصدار في الـ Manifest الذي ذكره الفصل 07.

**مثال:** إعادة تسمية `doctor_note` إلى `clinical_note` في الموعد، مع الحفاظ على الملاحظات القائمة. يُغيَّر اسم الـ Field في `models/hospital_appointment.py` وفي كل View يستخدمه، ويُرفع `version` في الـ Manifest إلى `20.0.1.5.0`، ثم يُضاف الـ Script:

**`hospital/migrations/20.0.1.5.0/pre-migrate.py`**

```python
def migrate(cr, version):
    cr.execute("ALTER TABLE hospital_appointment RENAME COLUMN doctor_note TO clinical_note")
```

يُنفذ في مرحلة `pre`، قبل أن يُنشئ الـ ORM Column جديدًا فارغًا باسم `clinical_note`. فلو تُرك للـ ORM، لأنشأ الـ Column الجديد فارغًا، وبقي القديم بالبيانات دون استخدام، كما شرح الفصل 09. وتُكتب Migration Scripts بـ SQL مباشر لأنها تعمل على بنية قديمة لا يعرفها الـ ORM الحالي، مع مراعاة قواعد الفصل 15 في بناء الـ Queries.

ويُختبر كل Migration Script على نسخة Staging من Production قبل تطبيقه.

---

## Major Version Upgrades

الانتقال من إصدار رئيسي لـ Odoo إلى آخر، كمن Odoo 20 إلى 21، مشروع لا مجرد تحديث، لأنه يمس ثلاثة أشياء:

| ما يُرقّى | المسؤول |
|---|---|
| بيانات الـ Modules القياسية وبنيتها | خدمة الـ Upgrade من Odoo S.A. لعملاء Enterprise، أو مشروع OpenUpgrade من OCA لـ Community |
| كود الـ Custom Modules | فريق التطوير |
| بيانات الـ Custom Modules | فريق التطوير، بـ Migration Scripts |

### Upgrade الكود

يتغير بين الإصدارات بعض الـ APIs، وصيغ الـ Views، وطريقة الـ Permissions، كما ظهر في ملاحظات الفصول السابقة. ويوفر Odoo 20 الأمر `upgrade_code`، الذي يطبق على الـ Source Code Scripts تعيد كتابة الصيغ القديمة بالجديدة، ومنها Script تحويل `ir.model.access.csv` و`ir.rule` إلى `ir.access` الذي ذكره الفصل 10. ويصف توثيق الأمر نفسه هذه الـ Scripts بأنها تؤدي الجزء الأكبر من العمل، لكنها ليست حلًا كاملًا، فيُراجع الكود الناتج ويُختبر.

### خطوات الـ Upgrade

1. **التحضير:** قراءة الـ Changelog الخاص بالإصدار الجديد، وجرد الـ Custom Modules والـ Third-party Modules، والتأكد من توفر نسخها للإصدار الجديد.
2. **Upgrade الكود:** في Branch جديد، بالأمر `upgrade_code` ثم المراجعة اليدوية، مع تحديث رقم الإصدار في كل Manifest.
3. **الـ Tests:** تشغيل Tests الفصل 30 على الإصدار الجديد، وهي هنا أهم ما يكشف ما كسرته الـ Upgrade.
4. **Upgrade البيانات:** على نسخة من Production بعد تطبيق `neutralize`، بخدمة الـ Upgrade أو OpenUpgrade، ثم تحديث الـ Custom Modules بـ Migration Scripts.
5. **قبول المستخدمين:** يختبر مستخدمون من كل دور سيناريوهات عملهم اليومية على النسخة المرقّاة.
6. **التنفيذ:** في نافذة زمنية متفق عليها، بعد Backup جديد، وبخطة للعودة إلى النسخة القديمة إن فشلت الـ Upgrade.

ويعود هنا ما قرره الفصل 01 عن الإفراط في الـ Customization: كل Custom Module، وكل `replace` في XPath، وكل Override لا يستدعي `super()`، يضيف عملًا إلى كل Upgrade.

---

## تطبيق على المستشفى

1. **الترجمة:** ولّد `hospital/i18n/ar.po`، وترجم نصوص الـ Fields والقوائم والرسائل، ثم فعّل العربية وتحقق من الواجهة.
2. **‏Migration Script:** أعد تسمية `doctor_note` إلى `clinical_note` بالمثال السابق، مع تغيير اسم الـ Field في الـ Model والـ Views ورفع إصدار الـ Module إلى `20.0.1.5.0`، ثم حدّث الـ Module بـ `-u hospital`، وتحقق على Database فيها ملاحظات قائمة من بقائها بعد التحديث.

---

## Summary

- تُولد ملفات الترجمة بـ `i18n export`، وتُترجم في ملفات PO داخل مجلد `i18n/`.
- تكفي `-u` لتحديث الـ Module ما دامت التغييرات إضافات، وتحتاج تغييرات بنية البيانات إلى Migration Scripts.
- تُنفذ الـ Migration Scripts بحسب رقم الإصدار، في مراحل `pre` و`post` و`end`.
- Upgrade الإصدار الرئيسي مشروع يشمل الكود والبيانات، ويعتمد على `upgrade_code` والـ Tests وStaging.
- كل Customization يضيف عملًا إلى كل Upgrade.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Staging | نسخة من Production لاختبار التحديثات قبل تطبيقها |
| PO File | ملف ترجمة يربط كل نص أصلي بترجمته |
| Migration Script | Script ينقل البيانات عند تحديث الـ Module إلى نسخة جديدة |
| Major Version Upgrade | الانتقال بين إصدارين رئيسيين من Odoo |
| OpenUpgrade | مشروع OCA لـ Upgrade بيانات Odoo Community بين الإصدارات |
| `i18n export` | الأمر الذي يولد ملفات الترجمة للـ Module |
| Migration Stage | مرحلة تنفيذ الـ Migration Script: `pre` أو `post` أو `end` |
| `upgrade_code` | أمر يعيد كتابة الصيغ القديمة في الـ Source Code بالجديدة |

---

## Review Questions

**1.** لماذا يُكتب Migration Script إعادة تسمية Field في مرحلة `pre` لا `post`؟

> [!success]- الإجابة
> لأن الـ ORM في مرحلة تحميل الـ Module يرى الـ Field الجديد، فيُنشئ له Column فارغًا، ويبقى الـ Column القديم بالبيانات. أما في `pre` فيُعاد تسمية الـ Column قبل تحميل الـ Module، فيجد الـ ORM الـ Column بالاسم الجديد وبياناته فيه.

**2.** ما الذي يجعل Upgrade نظام فيه عشرون Custom Module، كل منها يستبدل Elements في الـ Views القياسية بـ `replace`، مكلفة؟

> [!success]- الإجابة
> كل `replace` يعتمد على بنية View قياسية قد تتغير في الإصدار الجديد، فيفشل التحميل أو يُلغي Elements جديدة أضافها الإصدار. ويحتاج كل منها إلى مراجعة يدوية في كل Upgrade. وهذا تطبيق مباشر لتحذير الفصل 01 من الإفراط في الـ Customization، وتحذير الفصل 22 من `replace`.

**3.** أضاف مطور رسالة خطأ جديدة بـ `self.env._()`، لكنها تظهر بالإنجليزية للمستخدمين العرب. ما الخطوات اللازمة لترجمتها؟

> [!success]- الإجابة
> يُعاد توليد ملف الترجمة بـ `i18n export` بالخيار `-l ar`، فتُضاف الرسالة الجديدة إلى `hospital/i18n/ar.po`، ثم تُكتب ترجمتها في `msgstr`، ويُحدَّث الـ Module لتُحمَّل الترجمة. فالنص لا يُترجم بمجرد كتابته في `self.env._()`، بل يصبح قابلًا للترجمة.

**4.** تقع Migration Scripts في المجلدات `20.0.1.4.0` و`20.0.1.5.0` و`20.0.1.6.0`، والنسخة المثبتة على Production هي `20.0.1.4.0`، والنسخة الجديدة `20.0.1.6.0`. أي المجلدات يُنفَّذ عند التحديث؟

> [!success]- الإجابة
> `20.0.1.5.0` و`20.0.1.6.0`، بالترتيب. يُنفذ Odoo Scripts كل نسخة أحدث من النسخة المثبتة وحتى النسخة الجديدة، ولا يُنفذ Scripts النسخة المثبتة نفسها لأنها طُبقت عند تثبيتها.

**5.** ما الذي يؤديه الأمر `upgrade_code` عند Upgrade Custom Module من Odoo 18 إلى 20، وما الذي لا يؤديه؟

> [!success]- الإجابة
> يعيد كتابة الصيغ القديمة المعروفة في الـ Source Code بالصيغ الجديدة، كتحويل `ir.model.access.csv` إلى `ir.access.csv`. ولا يضمن أن الكود الناتج صحيح أو كامل، ولا يرقّي البيانات. فيُراجع الكود يدويًا، وتُشغَّل الـ Tests، وتُكتب Migration Scripts للبيانات.

---

## Sources

- [Odoo 20 — Command-line Interface: db, i18n, neutralize](https://www.odoo.com/documentation/20.0/developer/reference/cli.html)
- [Odoo 20 — Upgrade Scripts](https://www.odoo.com/documentation/20.0/developer/reference/upgrades/upgrade_scripts.html)
- [Odoo 20 — Upgrade a Customized Database](https://www.odoo.com/documentation/20.0/developer/howtos/upgrade_custom_db.html)
- [Odoo 20 — Translating Modules](https://www.odoo.com/documentation/20.0/developer/howtos/translations.html)
- [Odoo 20 — `odoo/modules/migration.py`](https://github.com/odoo/odoo/blob/20.0/odoo/modules/migration.py)
- [Odoo 20 — `odoo/cli/upgrade_code.py`](https://github.com/odoo/odoo/blob/20.0/odoo/cli/upgrade_code.py)
- [OCA — OpenUpgrade](https://github.com/OCA/OpenUpgrade)

---

**Previous:** [32 Deployment and Backup](32%20Deployment%20and%20Backup.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 8 - Production Readiness](Project%208%20-%20Production%20Readiness.md)
