---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: chapter
status: complete
---
# 08 Data Files and External IDs

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#External IDs|External IDs]]
- [[#XML Data Files|XML Data Files]]
- [[#قيم الـ Fields في XML|قيم الـ Fields في XML]]
- [[#الـ Elements الأخرى في ملفات XML|الـ Elements الأخرى في ملفات XML]]
- [[#CSV Data Files|CSV Data Files]]
- [[#ماذا يحدث عند تحديث الـ Module|ماذا يحدث عند تحديث الـ Module]]
- [[#noupdate|noupdate]]
- ‏[[#‏Data وDemo|Data وDemo]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

ذكر الفصل السابق أن الـ Module يحمّل إلى الـ Database ملفات بيانات بصيغة XML وCSV، يذكرها في الـ Key `data` في الـ Manifest. وستستخدم كل الفصول التالية هذه الملفات: لتعريف الـ Groups والـ Permissions في الفصل 10، والـ Views والـ Menus في الفصل 11، والـ Sequences في الفصل 18، والتقارير وTemplates البريد والـ Crons بعد ذلك.

ولذلك يعرض هذا الفصل آلية هذه الملفات قبل أول استخدام لها: الـ External IDs التي تربط Records الـ Database بتعريفاتها في الملفات، وصيغ ملفات XML وCSV، وما يحدث لهذه الـ Records عند تحديث الـ Module، والفرق بين البيانات التي يحتاجها الـ Module ليعمل والبيانات التجريبية.

ولأن الـ Module المسمى `hospital` لا يحتوي Models بعد، تستخدم أمثلة هذا الفصل Models قياسية موجودة في الـ Module المسمى `base`: الـ Contacts (`res.partner`) ووسومها (`res.partner.category`). والآلية نفسها تنطبق على أي Model، ومنها Models المستشفى التي تبدأ في الفصل التالي.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يشرح وظيفة الـ External ID والفرق بينه وبين المعرّف الرقمي.
2. يكتب Records في XML بقيم من كل الأنواع، بما فيها الإشارة إلى Records أخرى.
3. يكتب ملفات بيانات بصيغة CSV للبيانات الجدولية.
4. يتنبأ بأثر تحديث الـ Module على الـ Records المعرفة في ملفاته، ويستخدم `noupdate` حيث يلزم.
5. يفصل بين Data وDemo Data في الـ Module.

---

## External IDs

لكل Record في Odoo **معرّف رقمي** (`id`) تولّده PostgreSQL عند الإنشاء. وهذا الـ ID يختلف من Database إلى أخرى: الـ Group نفسه قد يحمل الـ ID `42` في Database التطوير و`57` في Production. فلا يمكن لملف في الـ Module أن يشير إلى Record برقمه.

يحل Odoo ذلك بالـ **External ID** (ويسمى أيضًا XML ID): اسم ثابت يُعطى للـ Record في الملف، بالصيغة `module.name`، مثل `base.group_user`. ويُخزَّن الربط بين الـ External ID والـ ID الرقمي في الـ Model المسمى `ir.model.data`.

| الـ Column في `ir.model.data` | المحتوى |
|---|---|
| `module` | الـ Module الذي عرّف الـ Record |
| `name` | اسم الـ Record داخل الـ Module |
| `model` | الـ Model الذي ينتمي إليه الـ Record |
| `res_id` | الـ ID الرقمي للـ Record في هذه الـ Database |
| `noupdate` | هل يُستثنى الـ Record من التحديث |

ويُستخدم الـ External ID في:

- **ملفات البيانات:** للإشارة إلى Record بـ `ref`. وتُكتب الإشارة إلى Record في الـ Module نفسه دون اسم الـ Module.
- **الكود:** بـ `self.env.ref("base.group_user")`، كما سيعرض الفصل 15.
- **الـ Import والـ Export:** يتيح تحديث Records موجودة بدل تكرارها، كما في قسم CSV.

ويُعرض الـ External ID لأي Record في الواجهة من قائمة المطور، بالخيار Data / Metadata الذي عرضه الفصل 06.

---

## XML Data Files

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="partner_category_vip" model="res.partner.category">
        <field name="name">VIP</field>
    </record>
</odoo>
```

| الـ Element | الوظيفة |
|---|---|
| `<odoo>` | الـ Element الجذر |
| `<record>` | إنشاء Record أو تحديثه |
| `id` | اسم الـ External ID داخل الـ Module |
| `model` | الـ Model الذي ينتمي إليه الـ Record |
| `<field name="...">` | قيمة Field في الـ Record |

عند تحميل الملف من الـ Module المسمى `hospital`، يبحث Odoo في `ir.model.data` عن `hospital.partner_category_vip`. فإذا لم يجده، يُنشئ الـ Record ويسجل الـ External ID. وإذا وجده، يحدّث الـ Record الموجود بالقيم الواردة في الملف.

---

## قيم الـ Fields في XML

| الصيغة | الاستخدام | المثال |
|---|---|---|
| نص داخل الـ Element | النصوص والأرقام والتواريخ | `<field name="name">VIP</field>` |
| `ref="..."` | الإشارة إلى Record واحد بالـ External ID | `<field name="country_id" ref="base.sa"/>` |
| `eval="..."` | Python Expression يُقيَّم عند التحميل | `<field name="is_company" eval="True"/>` |
| `type="xml"` | محتوى XML، كتعريف واجهة | `<field name="arch" type="xml">...</field>` |
| `type="html"` | محتوى HTML | `<field name="comment" type="html">...</field>` |
| `search="..."` | الإشارة إلى Record بـ Domain | `<field name="country_id" search="[('code', '=', 'SA')]"/>` |

الـ **Domain** شرط بحث يُكتب List من الشروط، كل شرط فيها بالصيغة `(field, operator, value)`، ويعرضه الفصل 14 بالتفصيل. فالمثال الأخير يعني: الـ Record من `res.country` الذي قيمة الـ Field المسمى `code` فيه تساوي `SA`.

### `eval`

يقبل `eval` Python Expressions، وتتوفر فيه Functions وObjects مساعدة:

| الـ Expression | المعنى |
|---|---|
| `eval="True"` / `eval="False"` / `eval="5"` | قيم Python. والنص المجرد `False` دون `eval` يُخزَّن نصًا لا قيمة منطقية |
| `eval="ref('base.sa')"` | الـ ID الرقمي لـ Record |
| `eval="[Command.link(ref('partner_category_vip'))]"` | إضافة Record إلى Field يرتبط بعدة Records |
| `eval="[(4, ref('partner_category_vip'))]"` | الصيغة الرقمية المكافئة |
| `eval="(DateTime.today() + relativedelta(days=1)).strftime('%Y-%m-%d')"` | تاريخ نسبي |

في هذا الـ Table، `DateTime` هو الـ Class المسمى `datetime` من Python Library القياسية، و`relativedelta` من Library `dateutil`، و`ref()` تُرجع الـ ID الرقمي للـ Record الذي يحمل الـ External ID المعطى.

الصيغتان `Command.link` و`(4, ...)` تضيفان Record إلى Field يحتوي عدة Records، كـ Tags الـ Contact، دون حذف ما فيه. وستتكرر الصيغة الرقمية في الفصل 10 لإضافة الـ Groups بعضها إلى بعض، ويشرح الفصل 12 هذه الأوامر كاملة.

والتواريخ النسبية في `eval` تُحسب **عند تحميل الملف**، لا عند استخدام الـ Record. ولذلك تناسب الـ Demo Data التي يُراد أن تبدو حديثة عند التثبيت، ولا تناسب الشروط التي يجب أن تُحسب في كل استخدام، والتي تُكتب بقيم نسبية في الـ Domains كما سيعرض الفصل 14.

---

## الـ Elements الأخرى في ملفات XML

| الـ Element | الوظيفة |
|---|---|
| `<menuitem>` | اختصار لإنشاء Element لـ Menu (الفصل 11) |
| `<template>` | اختصار لإنشاء QWeb Template (الفصل 21) |
| `<function>` | استدعاء Method على Model عند التحميل |
| `<delete>` | حذف Record بالـ External ID أو بـ Domain |

```xml
<!-- Call a model method when the file is loaded -->
<function model="res.partner" name="_init_hospital_contacts"/>

<!-- Remove a record defined by a previous version -->
<delete model="res.partner.category" id="partner_category_old"/>
```

يُستخدم `<function>` لإعداد بيانات لا يمكن التعبير عنها بـ Records ثابتة. وإذا وُضع داخل جزء بـ `noupdate="1"` لا يُنفَّذ إلا عند التثبيت. ويُستخدم `<delete>` عادةً عند إزالة Record من نسخة سابقة للـ Module، مع أن التحديث يحذف الـ Records المحذوفة من الملفات تلقائيًا كما سيأتي.

---

## CSV Data Files

البيانات الجدولية المتشابهة تُكتب بصيغة CSV. واسم الملف هو اسم الـ Model، وأول سطر فيه أسماء الـ Fields:

**`data/res.partner.category.csv`**

```csv
id,name
partner_category_vip,VIP
partner_category_insurance,Insurance Company
partner_category_supplier,Medical Supplier
```

| صيغة الـ Column | المعنى |
|---|---|
| `id` | الـ External ID |
| `field_name` | قيمة الـ Field |
| `field_name/id` | الإشارة إلى Record بالـ External ID |
| ‏`field_name/id` مع قيم مفصولة بفاصلة | الإشارة إلى عدة Records |

```csv
id,name,is_company,category_id/id
partner_city_insurance,City Insurance,True,"partner_category_insurance,partner_category_vip"
```

وسيستخدم الفصل 10 هذه الصيغة في ملف الـ Permissions `ir.access.csv`.

وتعمل الصيغة نفسها في استيراد البيانات من الواجهة بالأمر **Import records**. فإذا تضمن الملف المستورد Column `id`، تُحدَّث الـ Records التي تحمل الـ External IDs نفسها بدل تكرارها. وهذا ما يجعل تصدير البيانات بـ External IDs ثم تعديلها وإعادة استيرادها طريقة آمنة للتحديث الجماعي.

---

## ماذا يحدث عند تحديث الـ Module

عند تحديث الـ Module بـ `-u`، يعيد Odoo تحميل كل ملفات البيانات المذكورة في الـ Manifest:

1. **الـ Record الموجود في الملف وفي الـ Database:** تُحدَّث قيم الـ Fields الواردة في الملف. وأي تعديل أجراه المستخدم على هذه الـ Fields يُستبدل بقيمة الملف.
2. **الـ Record الجديد في الملف:** يُنشأ.
3. **الـ Record الذي حُذف من الملف:** يُحذف من الـ Database في نهاية التحديث، إذا كان الـ Module قد أنشأه.

البند الثالث يعني أن حذف Record من ملف البيانات يحذفه من كل Database يُحدَّث فيها الـ Module.

والبند الأول يعني أن البيانات التي يُتوقع أن يعدّلها المستخدم لا يصح أن تُعاد كتابتها عند كل تحديث. فإذا غيّر المسؤول اسم الـ Tag VIP إلى Premium، ثم حُدّث الـ Module، يعود الاسم إلى ما في الملف. وهنا تأتي الحاجة إلى `noupdate`.

---

## noupdate

الـ Attribute `noupdate="1"` على الـ Element `<odoo>` أو على `<data>` داخله تجعل الـ Records تُنشأ عند التثبيت فقط، ولا تُعدَّل عند التحديث:

```xml
<odoo noupdate="1">
    <record id="partner_category_vip" model="res.partner.category">
        <field name="name">VIP</field>
    </record>
</odoo>
```

| نوع البيانات | `noupdate` | السبب |
|---|---|---|
| الواجهات والـ Menus | لا | تعريفات من الكود يجب أن تتحدث مع كل نسخة |
| الـ Groups والـ Permissions | لا | تعريفات أمنية يجب أن تطابق الكود |
| الـ Sequences | نعم | تحفظ الرقم التالي، وإعادة كتابتها تعيد الترقيم (الفصل 18) |
| البيانات المرجعية التي يعدلها المستخدم، كالـ Tags والتخصصات | نعم | يجب أن تبقى تعديلات المستخدم |
| Templates البريد والـ Scheduled Actions | نعم غالبًا | يعدّلها المسؤول بحسب حاجته |

ويمكن أن يحتوي الملف الواحد أجزاء بقيم مختلفة، بـ Elements `<data>` متعددة:

```xml
<odoo>
    <data noupdate="1">
        <!-- Created once -->
    </data>
    <data>
        <!-- Updated on every upgrade -->
    </data>
</odoo>
```

> [!WARNING]
> تُحفظ قيمة `noupdate` لكل Record في `ir.model.data` عند إنشائه، ولا تتغير بعد ذلك بتغيير الملف. فإذا أُزيلت `noupdate="1"` من ملف بعد تثبيت الـ Module، تبقى الـ Records القائمة مستثناة من التحديث لأن القيمة المحفوظة لها ما زالت `True`. وإذا أُضيفت إلى ملف بعد التثبيت، يتوقف تحديث الـ Records القائمة من هذا الملف، لكن القيمة المحفوظة لها تبقى `False`. وتغيير هذه القيمة لـ Records قائمة يحتاج Migration Script، وهو ما يعرضه الفصل 33.

---

## ‏Data وDemo

يميز الـ Manifest بين نوعين من الملفات:

| الـ Key | المحتوى | متى يُحمَّل |
|---|---|---|
| `data` | ما يحتاجه الـ Module ليعمل: الـ Permissions والواجهات والـ Sequences والبيانات المرجعية | دائمًا |
| `demo` | بيانات تجريبية لعرض الـ Module واختباره | عند طلب الـ Demo Data فقط |

وفي Odoo 20 لا تُحمَّل الـ Demo Data إلا بالخيار `--with-demo` عند إنشاء الـ Database أو التثبيت، أو بالأمر `odoo-bin module force-demo`. ولذلك لا يصح أن يعتمد عمل الـ Module على شيء في ملفات `demo`، فقد لا يُحمَّل أبدًا في Production.

ويحمّل Odoo ملفات `demo` بعد كل ملفات `data`، فتستطيع الإشارة إلى أي Record فيها.

---

## تطبيق على المستشفى

يحتوي الـ Module المسمى `hospital` الآن الـ Manifest وحده. ويضيف إليه هذا الفصل أول ملف بيانات: Demo Data لجهة اتصال تمثل المستشفى، تُستخدم في العرض والتجربة.

**`custom-addons/hospital/demo/hospital_demo.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="partner_city_hospital" model="res.partner">
        <field name="name">City Hospital</field>
        <field name="is_company" eval="True"/>
        <field name="country_id" ref="base.sa"/>
        <field name="email">info@cityhospital.example</field>
    </record>
</odoo>
```

**‏`custom-addons/hospital/__manifest__.py`** (الإضافة)

```python
"demo": [
    "demo/hospital_demo.xml",
],
```

ولرؤية أثر الملف، تُنشأ Database تجريبية بالـ Demo Data ويُثبَّت فيها الـ Module:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_demo -i hospital --with-demo --stop-after-init
```

ثم يُتحقق من الـ External ID من الـ Odoo Shell الذي عرضه الفصل 06، بعد فتحه على الـ Database الجديدة:

```bash
.venv/bin/python odoo/odoo-bin shell -c config/odoo.conf -d hospital_demo
```

```python
>>> env.ref("hospital.partner_city_hospital").name
'City Hospital'
>>> env["ir.model.data"].search([("module", "=", "hospital")]).mapped("name")
['partner_city_hospital', ...]
```

وتضيف الفصول التالية إلى الـ Module ملفاتها تطبيقًا لقواعد هذا الفصل: ملف الـ Groups وملف الـ Permissions في الفصل 10، وملفات الواجهات في الفصل 11، والتخصصات الأساسية في `data` بـ `noupdate` في الفصل 12، وبيانات تجريبية كاملة للمستشفى في Project 5.

---

## Summary

- الـ External ID اسم ثابت للـ Record بالصيغة `module.name`، يُخزَّن ربطه بالـ ID الرقمي في `ir.model.data`.
- يُنشئ الـ Element `<record>` الـ Record أو يحدّثه بحسب وجود الـ External ID.
- تُكتب قيم الـ Fields نصًا أو بـ `ref` أو `eval` أو `search`، و`eval` يُقيَّم عند تحميل الملف.
- اسم ملف CSV هو اسم الـ Model، والـ Column `field/id` يشير إلى Records بالـ External ID.
- التحديث يعيد كتابة الـ Records من الملفات، ويحذف ما حُذف منها، إلا الـ Records التي أُنشئت بـ `noupdate="1"`.
- الـ Demo Data لا تُحمَّل إلا عند الطلب، فلا يعتمد عليها عمل الـ Module.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| External ID | اسم ثابت للـ Record بالصيغة `module.name` |
| `ir.model.data` | الـ Model الذي يربط الـ External IDs بالـ Records |
| Data File | ملف XML أو CSV يحمّل Records إلى الـ Database |
| `ref` | الإشارة إلى Record بالـ External ID |
| `eval` | Python Expression يُقيَّم عند تحميل الملف |
| `noupdate` | Attribute تجعل الـ Records تُنشأ عند التثبيت فقط |
| Reference Data | بيانات أساسية يحتاجها الـ Module ويعدلها المستخدم |
| Demo Data | بيانات تجريبية تُحمَّل عند الطلب |
| Import | تحميل بيانات من ملف عبر الواجهة |

---

## Review Questions

**1.** لماذا لا يشير ملف البيانات إلى الـ Group بمعرفه الرقمي، مثل `eval="[(4, 42)]"`؟

> [!success]- الإجابة
> لأن الـ ID الرقمي يولَّد عند الإنشاء ويختلف من Database إلى أخرى. أما الـ External ID فثابت، ويُترجم إلى الـ ID الصحيح في كل Database عبر `ir.model.data`.

**2.** غيّر المسؤول اسم الـ Tag VIP إلى Premium، ثم حُدّث الـ Module. ما الاسم بعد التحديث في كل من الحالتين: الملف بـ `noupdate="1"`، والملف دونها؟

> [!success]- الإجابة
> مع `noupdate="1"` يبقى Premium، لأن الـ Record لا يُعدَّل عند التحديث. ودونها يعود إلى VIP، لأن التحديث يعيد كتابة القيم من الملف.

**3.** حذف مطور تعريف الـ Tag Medical Supplier من ملف بيانات دون `noupdate`. ماذا يحدث له عند التحديث؟ وماذا لو كان الملف بـ `noupdate="1"`؟

> [!success]- الإجابة
> دون `noupdate` يُحذف الـ Record من الـ Database في نهاية التحديث، لأن الـ Module أنشأه ولم يعد في ملفاته. ومع `noupdate` لا يمسه التحديث، فيبقى.

**4.** اعتمد Module على جهة اتصال معرّفة في ملف Demo Data ليعمل بشكل صحيح. ما المشكلة التي ستظهر في Production؟

> [!success]- الإجابة
> الـ Demo Data لا تُحمَّل إلا عند الطلب، فلن توجد جهة الاتصال في Production، ويفشل الجزء الذي يعتمد عليها. البيانات التي يحتاجها الـ Module توضع في `data`.

**5.** اكتب سطر CSV لجهة اتصال باسم "Al Noor Pharmacy"، بالـ External ID المسمى `partner_al_noor`، وبالوسمين Medical Supplier وVIP.

> [!success]- الإجابة
> ```csv
> id,name,category_id/id
> partner_al_noor,Al Noor Pharmacy,"partner_category_supplier,partner_category_vip"
> ```

**6.** استخدم مطور `eval="DateTime.today().strftime('%Y-%m-%d')"` في Filter داخل واجهة ليعرض Records اليوم. ما المشكلة؟

> [!success]- الإجابة
> الـ `eval` في ملفات البيانات يُقيَّم مرة واحدة عند تحميل الملف، فتصبح القيمة تاريخ تثبيت الـ Module أو تحديثه. الصحيح في Filters الواجهات استخدام القيم النسبية مثل `'today'` داخل الـ Domain، التي تُحسب عند كل بحث، كما سيعرض الفصل 14.

---

## Sources

- [Odoo 20 — Data Files](https://www.odoo.com/documentation/20.0/developer/reference/backend/data.html)
- [Odoo 20 — Define Module Data (Tutorial)](https://www.odoo.com/documentation/20.0/developer/tutorials/define_module_data.html)
- [Odoo 20 — `odoo/tools/convert.py`](https://github.com/odoo/odoo/blob/20.0/odoo/tools/convert.py)
- [Odoo 20 — Write Importable Modules](https://www.odoo.com/documentation/20.0/developer/tutorials/importable_modules.html)

---

**Previous:** [07 Modules and the Manifest](07%20Modules%20and%20the%20Manifest.md) · [Syllabus](../SYLLABUS.md) · **Next:** [09 Models and Fields](09%20Models%20and%20Fields.md)
