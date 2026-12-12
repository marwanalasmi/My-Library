---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: chapter
status: complete
---
# 10 Access Rights

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- ‏[[#‏Security Model في Odoo|Security Model في Odoo]]
- [[#Groups|Groups]]
- [[#Privileges|Privileges]]
- [[#Access Records|Access Records]]
- [[#كيف يقرر Odoo السماح أو الرفض|كيف يقرر Odoo السماح أو الرفض]]
- ‏[[#‏Superuser وAdministrator|Superuser وAdministrator]]
- [[#صلاحيات نظام المستشفى|صلاحيات نظام المستشفى]]
- [[#ملاحظة للانتقال من الإصدارات السابقة|ملاحظة للانتقال من الإصدارات السابقة]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

انتهى الفصل السابق بـ Model لا يصل إليه أي مستخدم. وهذا ليس خللًا، بل مبدأ في تصميم Odoo: **لا يملك المستخدم أي صلاحية على أي Model ما لم تُمنح له صراحةً**. ويسمى هذا المبدأ في أمن المعلومات **Deny by Default**، وهو يضمن أن نسيان تعريف صلاحية يؤدي إلى منع الوصول، لا إلى كشف البيانات.

يعرض هذا الفصل طريقة منح الصلاحيات في Odoo 20: تعريف Groups للمستخدمين، وتنظيمها في Privileges، ثم ربطها بالـ Models عبر Access Records. ويقتصر على الصلاحيات على مستوى الـ Model، أي من يستطيع قراءة المرضى أو إنشاءهم أو تعديلهم أو حذفهم. أما تقييد الوصول إلى سجلات معينة، كأن يرى الطبيب مرضاه فقط، فيبنى على المفاهيم نفسها في الفصل 25.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يشرح مبدأ Deny by Default وأثره عند إضافة Model جديد.
2. يعرّف Groups وPrivileges في XML، ويربط بينها بالـ Implied Groups.
3. يكتب Access Records في الملف `ir.access.csv` بالعمليات المناسبة لكل Group.
4. يتنبأ بنتيجة محاولة وصول مستخدم إلى Model بناءً على الـ Groups التي ينتمي إليها.
5. يميز بين الـ Superuser والمستخدم `admin`.

---

## ‏Security Model في Odoo

يقوم نظام الصلاحيات في Odoo على ثلاثة مستويات، يبني كل منها على ما قبله:

| المستوى | السؤال | الأداة في Odoo 20 |
|---|---|---|
| الـ Model | هل يستطيع المستخدم قراءة هذا النوع من السجلات أو إنشاءه أو تعديله أو حذفه؟ | ‏Access Records دون Domain (هذا الفصل) |
| الـ Record | أي السجلات من هذا النوع يستطيع الوصول إليها؟ | ‏Access Records مع Domain (الفصل 25) |
| الـ Field | هل يرى هذا الـ Field أصلًا؟ | الخاصية `groups` على الـ Field (الفصل 25) |

وكل هذه المستويات تُطبَّق في الـ ORM، فتسري على كل طلب مهما كان مصدره، كما وضّح الفصل 03. أما إخفاء قائمة أو زر في الواجهة فليس صلاحية بالمعنى الأمني، بل تحسين لتجربة المستخدم، لأن العملية نفسها تبقى ممكنة عبر الـ API إذا سمحت بها الصلاحيات.

---

## Groups

الـ **Group** (`res.groups`) مجموعة من المستخدمين تُمنح صلاحيات مشتركة. ولا تُمنح الصلاحيات في Odoo لمستخدم مباشرة أبدًا، بل لـ Groups، ثم يُضاف المستخدم إلى الـ Groups المناسبة لدوره. وهذا يجعل إدارة الصلاحيات قائمة على الأدوار (Role-based)، فيكفي عند تعيين موظف استقبال جديد أن يُضاف إلى Group موظفي الاستقبال.

### Base Groups

يعرّف الـ Module المسمى `base` مجموعة Groups أساسية تعتمد عليها كل الـ Modules:

| الـ Group | الـ External ID | المعنى |
|---|---|---|
| Internal User | `base.group_user` | موظف يستخدم واجهة Odoo الخلفية |
| Portal | `base.group_portal` | مستخدم من خارج المؤسسة يصل إلى الـ Portal فقط، كالعميل أو المريض |
| Public | `base.group_public` | زائر الموقع دون تسجيل دخول |
| Settings | `base.group_system` | من يملك الوصول إلى إعدادات النظام |

الـ Groups الثلاثة الأولى متنافية: ينتمي كل مستخدم إلى واحد منها فقط، وهذا الانتماء هو ما يحدد نوع المستخدم.

### Implied Groups

يمكن أن يتضمن Group آخر، عبر الـ Field المسمى `implied_ids`. فإذا كان Group المدير يتضمن Group موظف الاستقبال، فإن كل مستخدم يُضاف إلى المدير يكتسب تلقائيًا كل صلاحيات موظف الاستقبال. وبهذا تُبنى هرمية للأدوار دون تكرار الصلاحيات في كل مستوى.

---

## Privileges

قد يعرّف التطبيق الواحد عدة Groups متدرجة، مثل User وAdministrator. وفي Odoo 20 تُجمع هذه الـ Groups تحت **Privilege** (`res.groups.privilege`)، ويُربط الـ Privilege بـ Category من تصنيفات الـ Modules.

ويظهر أثر هذا التنظيم في شاشة المستخدم: يُعرض كل Privilege صفًا واحدًا، يختار فيه المسؤول مستوى واحدًا من الـ Groups التابعة له، بدل قائمة طويلة من المربعات.

![Hospital Access Rights](../assets/screenshots/10-access-rights-1.png)

*الشكل 10.1: اختيار دور المستخدم في تطبيق Hospital.*

---

## Access Records

يربط الـ **Access Record** (`ir.access`) بين Model وGroup ومجموعة عمليات. ويُعرَّف عادةً في الملف `security/ir.access.csv`:

```csv
id,name,model_id,group_id/id,operation,domain
access_hospital_patient_receptionist,hospital.patient receptionist,hospital.patient,hospital.group_hospital_receptionist,cru,
```

| العمود | المحتوى |
|---|---|
| `id` | الـ External ID الخاص بالسجل، ويكون فريدًا داخل الـ Module |
| `name` | وصف مقروء |
| `model_id` | الاسم التقني للـ Model |
| `group_id/id` | الـ External ID الخاص بالـ Group |
| `operation` | العمليات المسموح بها |
| `domain` | شرط يقيد السجلات، ويُترك فارغًا في صلاحيات مستوى الـ Model |

### `operation`

تُكتب العمليات حروفًا متتالية من `crud`، بهذا الترتيب:

| الحرف | العملية | الـ Method في الـ ORM |
|---|---|---|
| `c` | Create | `create` |
| `r` | Read | ‏`read` و`search` |
| `u` | Update | `write` |
| `d` | Delete | `unlink` |

فالقيمة `cru` تعني الإنشاء والقراءة والتعديل دون الحذف، و`r` تعني القراءة فقط، و`crud` تعني كل العمليات.

### الـ Group الفارغ

إذا تُرك العمود `group_id/id` فارغًا، يصبح الـ Access Record **Restriction** يسري على كل المستخدمين، بدل أن يكون **Permission** يمنح صلاحية لـ Group. ولا معنى لهذا النوع إلا مع Domain، ويُستخدم مثلًا لعزل بيانات الشركات عن بعضها، وهو ما يعرضه الفصل 25.

---

## كيف يقرر Odoo السماح أو الرفض

عندما يحاول مستخدم تنفيذ عملية على Model، يبحث الـ ORM عن الـ Access Records الخاصة بهذا الـ Model:

1. تُجمع الـ **Permissions** التابعة لكل Groups المستخدم، بما فيها الـ Implied Groups، وتُدمج بـ OR: يكفي أن يسمح Group واحد بالعملية.
2. إذا لم يسمح أي Group بالعملية، تُرفض.
3. إذا وُجدت **Restrictions**، يجب أن تتحقق كلها، فتُدمج بـ AND.

وعند الرفض يرفع الـ ORM استثناء `AccessError` برسالة مثل:

```text
You are not allowed to access 'Patient' (hospital.patient) records.

This operation is allowed for the following groups:
	- Hospital / Manager
	- Hospital / Receptionist

Contact your administrator to request access if necessary.
```

وتسرد الرسالة الـ Groups التي تملك الصلاحية، فتساعد المسؤول على معرفة ما ينقص المستخدم.

---

## ‏Superuser وAdministrator

يوجد في كل Database حسابان يختلط أمرهما كثيرًا:

**الـ Superuser** هو المستخدم الداخلي `__system__` (`base.user_root`). تتجاوز العمليات التي تُنفَّذ بصلاحياته كل قواعد الصلاحيات. ولا يُستخدم لتسجيل الدخول، بل تعمل به عمليات داخلية مثل تثبيت الـ Modules والـ Odoo Shell.

**الـ Administrator** هو المستخدم `admin` (`base.user_admin`). مستخدم عادي من حيث آلية الصلاحيات، لكنه ينتمي إلى Groups الإدارة في كل التطبيقات. ويخضع لقواعد الصلاحيات كأي مستخدم، ولذلك لم يستطع الوصول إلى `hospital.patient` قبل تعريف صلاحياته.

ويترتب على هذا الفرق أن اختبار الصلاحيات بالدخول بحساب `admin` وحده لا يكفي. فالمسؤول يملك صلاحيات واسعة تخفي الأخطاء التي سيواجهها المستخدم العادي، ولذلك يُختبر كل دور بحساب ينتمي إليه فعلًا.

---

## صلاحيات نظام المستشفى

حدد Project 1 ثلاثة أدوار داخلية: موظف الاستقبال، والطبيب، والمدير. ويُعرَّف لها Privilege باسم Hospital، وثلاثة Groups متدرجة.

### الـ Groups

**`custom-addons/hospital/security/hospital_security.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="res_groups_privilege_hospital" model="res.groups.privilege">
        <field name="name">Hospital</field>
        <field name="sequence">20</field>
        <field name="category_id" ref="base.module_category_services"/>
    </record>

    <record id="group_hospital_receptionist" model="res.groups">
        <field name="name">Receptionist</field>
        <field name="sequence">10</field>
        <field name="privilege_id" ref="res_groups_privilege_hospital"/>
        <field name="implied_ids" eval="[(4, ref('base.group_user')), (4, ref('base.group_partner_manager'))]"/>
    </record>

    <record id="group_hospital_doctor" model="res.groups">
        <field name="name">Doctor</field>
        <field name="sequence">20</field>
        <field name="privilege_id" ref="res_groups_privilege_hospital"/>
        <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
    </record>

    <record id="group_hospital_manager" model="res.groups">
        <field name="name">Manager</field>
        <field name="sequence">30</field>
        <field name="privilege_id" ref="res_groups_privilege_hospital"/>
        <field name="implied_ids" eval="[(4, ref('group_hospital_receptionist')), (4, ref('group_hospital_doctor'))]"/>
        <field name="user_ids" eval="[(4, ref('base.user_admin'))]"/>
    </record>
</odoo>
```

يستخدم الملف عناصر شرحها الفصل 08، وتذكيرًا بأهمها:

- ‏`ref="..."` يشير إلى سجل آخر بالـ External ID الخاص به. والإشارة دون اسم Module، مثل `ref('group_hospital_receptionist')`، تعني سجلًا في الـ Module نفسه.
- ‏`eval="[(4, ref(...))]"` يضيف سجلًا إلى Field من نوع Many2many دون حذف ما فيه. وستُعرض أوامر هذا النوع من الـ Fields في الفصل 12.
- يتضمن Group موظف الاستقبال الـ Group المسمى `base.group_partner_manager`، وهو ما يظهر في الواجهة باسم Contact Creation. فالمستخدم الداخلي في Odoo 20 يملك قراءة الـ Contacts فقط، وموظف الاستقبال يحتاج إلى إنشاء Contacts المرضى وتعديل بيانات اتصالهم، كما سيظهر في الفصلين 16 و18.
- يتضمن Group المدير الـ Groups الأخرى، فيكتسب صلاحياتهما. ويضيف الـ Field المسمى `user_ids` المستخدم `admin` إلى هذا الـ Group ليتمكن المطور من استخدام النظام مباشرة بعد التثبيت.

### الـ Access Records

**`custom-addons/hospital/security/ir.access.csv`**

```csv
id,name,model_id,group_id/id,operation,domain
access_hospital_patient_receptionist,hospital.patient receptionist,hospital.patient,hospital.group_hospital_receptionist,cru,
access_hospital_patient_doctor,hospital.patient doctor,hospital.patient,hospital.group_hospital_doctor,r,
access_hospital_patient_manager,hospital.patient manager,hospital.patient,hospital.group_hospital_manager,crud,
```

| الـ Group | الصلاحية على المرضى | المبرر |
|---|---|---|
| Receptionist | `cru` | يسجل المرضى ويحدّث بياناتهم، ولا يحذفهم |
| Doctor | `r` | يطّلع على بيانات المريض، ولا يعدّل بيانات التسجيل |
| Manager | `crud` | كل العمليات |

لا يملك أي Group سوى المدير صلاحية الحذف. فحذف ملف مريض قرار إداري، والمسار المعتاد له هو الأرشفة عبر الـ Field المسمى `active`، وهي عملية تعديل لا حذف.

### الـ Manifest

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
    "data": [
        "security/hospital_security.xml",
        "security/ir.access.csv",
    ],
    "demo": [
        "demo/hospital_demo.xml",
    ],
    "application": True,
}
```

يأتي ملف الـ Groups قبل ملف الـ Access Records، لأن كل سطر في الثاني يشير إلى Group معرّف في الأول.

بعد تحديث الـ Module، يمكن التحقق من الـ Groups وصلاحياتها في **Settings ‣ Users & Companies ‣ Groups**، ومن الـ Access Records في **Settings ‣ Technical ‣ Security ‣ Access** بعد تفعيل الـ Developer Mode.

---

## ملاحظة للانتقال من الإصدارات السابقة

يختلف نظام الصلاحيات في Odoo 20 جوهريًا عما سبقه، ويحتاج المطور الذي يعمل على إصدارات سابقة، أو يرقّي Module منها، إلى معرفة الفرق:

| | ‏Odoo 18 وما قبله | Odoo 20 |
|---|---|---|
| صلاحيات مستوى الـ Model | ‏`ir.model.access` في الملف `ir.model.access.csv` بأعمدة `perm_read` و`perm_write` و`perm_create` و`perm_unlink` | ‏`ir.access` في الملف `ir.access.csv` بالعمود `operation` |
| صلاحيات مستوى السجل | ‏`ir.rule` في ملفات XML | ‏`ir.access` نفسه مع `domain` |
| تجميع الـ Groups | ‏`category_id` على الـ Group | ‏`privilege_id` على الـ Group، والـ Category على الـ Privilege |
| ‏Groups المستخدم | `groups_id` | `group_ids` |

ظهر هذا التغيير في الإصدار الوسيط `saas-19.4`، وأصبح جزءًا من Odoo 20. ويتضمن الـ Source Code سكربت ترقية آليًا يحوّل الصيغة القديمة إلى الجديدة عند ترقية الـ Modules، وسيتناوله الفصل 33. لكن أي توثيق أو مثال منشور قبل Odoo 20 يستخدم الصيغة القديمة، وهو ما يجب الانتباه إليه عند الرجوع إلى المصادر.

---

## Summary

- يتبع Odoo مبدأ Deny by Default: لا صلاحية لأي مستخدم على أي Model إلا بمنح صريح.
- تُمنح الصلاحيات لـ Groups، ويُضاف المستخدمون إلى الـ Groups بحسب أدوارهم.
- الـ Implied Groups تبني هرمية الأدوار، والـ Privilege يجمع الـ Groups المتدرجة لتطبيق واحد.
- الـ Access Record يربط Model وGroup وعمليات من `crud`، ويُكتب في `ir.access.csv`.
- الـ Permissions تُدمج بـ OR والـ Restrictions بـ AND، والرفض يرفع `AccessError`.
- الـ Superuser يتجاوز الصلاحيات، أما `admin` فمستخدم يخضع لها.
- يختلف نظام الصلاحيات في Odoo 20 عن الإصدارات السابقة، فيجب الانتباه إلى إصدار أي مصدر يُرجع إليه.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Deny by Default | مبدأ يمنع الوصول ما لم تُمنح صلاحية صريحة |
| Group | مجموعة مستخدمين تُمنح صلاحيات مشتركة (`res.groups`) |
| Implied Group | ‏Group يكتسبه المستخدم تلقائيًا من Group آخر ينتمي إليه |
| Privilege | تجميع لـ Groups متدرجة تخص تطبيقًا واحدًا (`res.groups.privilege`) |
| Access Record | سجل يربط Model وGroup وعمليات مسموحة (`ir.access`) |
| Permission | ‏Access Record مرتبط بـ Group، يمنح صلاحية |
| Restriction | ‏Access Record دون Group، يقيد الوصول لكل المستخدمين |
| CRUD | العمليات الأربع: Create وRead وUpdate وDelete |
| `AccessError` | الاستثناء الذي يُرفع عند رفض عملية لنقص الصلاحية |
| Superuser | المستخدم الداخلي الذي يتجاوز كل قواعد الصلاحيات |

---

## Review Questions

**1.** لماذا كان المستخدم `admin` يُرفض عند محاولة قراءة المرضى في نهاية الفصل 09، مع أنه مدير النظام؟

> [!success]- الإجابة
> لأن `admin` مستخدم عادي من حيث آلية الصلاحيات، ولم يكن هناك أي Access Record يمنح أي Group صلاحية على `hospital.patient`. وفق مبدأ Deny by Default، يُرفض الوصول لكل من لم تُمنح له صلاحية.

**2.** مستخدم ينتمي إلى Group موظف الاستقبال وGroup الطبيب معًا. ما العمليات المتاحة له على المرضى وفق صلاحيات هذا الفصل؟

> [!success]- الإجابة
> الإنشاء والقراءة والتعديل. الـ Permissions تُدمج بـ OR، فيكفي أن يسمح أحد الـ Groups بالعملية. والحذف غير متاح لأن أيًا منهما لا يمنحه.

**3.** ما الذي يحدث إذا وُضع السطر الخاص بالـ Manager في `ir.access.csv` مع ترك العمود `group_id/id` فارغًا؟

> [!success]- الإجابة
> يصبح السجل Restriction يسري على كل المستخدمين بدل Permission تخص المدير. ولأنه دون Domain فلا يقيد أي سجلات، والمدير يفقد الصلاحية التي كان يُفترض أن يمنحها له السطر.

**4.** أُخفيت قائمة المرضى عن موظفي المختبر، لكن أحدهم استطاع قراءة بيانات المرضى عبر الـ API. ما الخطأ في التصميم؟

> [!success]- الإجابة
> الاعتماد على إخفاء القائمة بوصفه صلاحية. إخفاء عناصر الواجهة لا يمنع العملية، والصلاحية الفعلية تُطبَّق في الـ ORM عبر الـ Access Records. يجب ألا يملك Group موظفي المختبر أي Access Record يسمح بالقراءة.

**5.** لماذا يُختبر نظام الصلاحيات بحسابات تنتمي إلى كل دور، بدل الاكتفاء بحساب `admin`؟

> [!success]- الإجابة
> لأن `admin` ينتمي إلى Groups الإدارة في كل التطبيقات، فيملك صلاحيات تخفي النقص الذي سيواجهه المستخدمون العاديون. الاختبار بحساب الدور نفسه هو ما يكشف الصلاحيات الناقصة أو الزائدة.

**6.** وجدت مثالًا في مدونة يحتوي ملف `ir.model.access.csv` بالأعمدة `perm_read,perm_write,perm_create,perm_unlink`. ما الذي تستنتجه؟ وكيف تكتب السطر `1,1,1,0` بصيغة Odoo 20؟

> [!success]- الإجابة
> المثال مكتوب لإصدار سابق لـ Odoo 20. والقيم `1,1,1,0` تعني القراءة والتعديل والإنشاء دون الحذف، وتُكتب في Odoo 20 في العمود `operation` بالقيمة `cru`.

---

## Sources

- [Odoo 20 — Security in Odoo](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html)
- [Odoo 20 — Server Framework 101: Security, A Brief Introduction](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/04_securityintro.html)
- [Odoo 20 — ORM Changelog](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm/changelog.html)
- [Odoo 20 — `odoo/addons/base/models/ir_access.py`](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_access.py)
- [Odoo 20 — `addons/event/security`](https://github.com/odoo/odoo/tree/20.0/addons/event/security)

---

**Previous:** [09 Models and Fields](09%20Models%20and%20Fields.md) · [Syllabus](../SYLLABUS.md) · **Next:** [11 Actions Menus and Basic Views](11%20Actions%20Menus%20and%20Basic%20Views.md)
