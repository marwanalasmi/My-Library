---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 5
kind: chapter
status: complete
---
# 21 QWeb and PDF Reports

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#QWeb|QWeb]]
- [[#QWeb Directives|QWeb Directives]]
- [[#مكونات التقرير|مكونات التقرير]]
- [[#Report Action|Report Action]]
- [[#Report Template|Report Template]]
- [[#wkhtmltopdf|wkhtmltopdf]]
- [[#Custom Report Values|Custom Report Values]]
- [[#التقارير باللغة العربية|التقارير باللغة العربية]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

تحتاج المؤسسات إلى مستندات مطبوعة تخرج من النظام إلى العالم الخارجي: الفواتير، وعروض الأسعار، وأوامر الشراء، وفي المستشفى الوصفة الطبية التي يحملها المريض إلى الصيدلية. وتُبنى هذه المستندات في Odoo على شكل تقارير PDF تُولَّد من قوالب HTML.

يعرض هذا الفصل محرك القوالب **QWeb** الذي تُكتب به التقارير وصفحات الموقع، ومكونات التقرير في Odoo، وطريقة تحويله إلى PDF. ويحتاج هذا الفصل إلى معرفة أساسيات HTML وCSS، وهي من المتطلبات المرحلية التي حددها الفصل 00.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب قوالب QWeb بالـ Directives الأساسية للعرض والشروط والتكرار.
2. يعرّف Report Action ويربطه بـ Model ليظهر في قائمة Print.
3. يبني قالب تقرير يستخدم الـ Layout الخاص بالشركة.
4. يثبت `wkhtmltopdf` ويشخص مشكلاتها الشائعة.
5. يمرر بيانات إضافية إلى القالب عبر Model خاص بالتقرير.

---

## QWeb

**‏QWeb** محرك القوالب في Odoo، ويُستخدم في التقارير، وصفحات الموقع والـ Portal، وبطاقات الـ Kanban التي عرضها الفصل 19، ومكونات الواجهة الأمامية. والقالب مستند XML يحتوي HTML، تُضاف إليه خصائص تبدأ بـ `t-` تسمى **Directives**، تتحكم في توليد المحتوى.

ويُعرَّف قالب QWeb في ملفات البيانات بالعنصر `<template>`، وهو اختصار لإنشاء View من نوع QWeb كما ذكر الفصل 08:

```xml
<template id="report_prescription_document">
    <div class="page">
        <h2 t-field="doc.name"/>
    </div>
</template>
```

---

## QWeb Directives

### العرض

| الـ Directive | الأثر |
|---|---|
| `t-out="expr"` | عرض قيمة تعبير، مع ترميز HTML لحماية الصفحة من المحتوى الضار |
| `t-field="record.field"` | عرض Field بتنسيقه في Odoo: التواريخ بلغة المستخدم ومنطقته الزمنية، والمبالغ بعملتها، والـ Many2one باسم السجل |
| `t-options='{"widget": "date"}'` | تخصيص طريقة عرض `t-field` |

```xml
<span t-field="doc.start"/>                                  <!-- formatted datetime -->
<span t-field="doc.start" t-options='{"widget": "date"}'/>   <!-- date only -->
<span t-out="doc.patient_id.age"/>                           <!-- raw value -->
```

يُفضَّل `t-field` لعرض الـ Fields لأنه يطبق التنسيق المناسب للنوع واللغة. ويُستخدم `t-out` للقيم المحسوبة في القالب نفسه.

> [!IMPORTANT]
> لا يقبل Odoo 20 الـ Directive المسمى `t-field` مباشرة على عناصر الجداول مثل `<td>` و`<th>`، ويرفض توليد التقرير برسالة `QWeb widgets do not work correctly on 'td' elements`. يوضع `t-field` على عنصر داخل الخلية:
>
> ```xml
> <td><span t-field="line.medicine"/></td>
> ```

> [!NOTE]
> كان الـ Directive المسمى `t-esc` يُستخدم للعرض في الإصدارات السابقة، و`t-raw` لعرض HTML دون ترميز. والـ Directive المعتمد منذ Odoo 15 هو `t-out`، ويعرض HTML دون ترميز فقط إذا كانت القيمة معلّمة بأنها آمنة، كقيم الـ Fields من نوع Html.

### الشروط

```xml
<p t-if="doc.state == 'done'">Completed</p>
<p t-elif="doc.state == 'cancelled'">Cancelled</p>
<p t-else="">Scheduled</p>
```

### التكرار

```xml
<tr t-foreach="doc.prescription_line_ids" t-as="line">
    <td><span t-field="line.medicine"/></td>
    <td t-out="line_index + 1"/>
</tr>
```

يُنشئ `t-as="line"` متغيرًا لكل عنصر، ومعه متغيرات مساعدة مثل `line_index` للترتيب من الصفر، و`line_first` و`line_last` لأول عنصر وآخره.

### المتغيرات والخصائص

| الـ Directive | الأثر |
|---|---|
| `t-set="name" t-value="expr"` | تعريف متغير |
| `t-att-class="expr"` | خاصية HTML قيمتها تعبير |
| `t-attf-class="text-{{ expr }}"` | خاصية HTML بنص يتضمن تعبيرات |
| `t-call="template_id"` | تضمين قالب آخر، ويُمرر إليه محتوى العنصر متغيرًا اسمه `0` |

```xml
<span t-attf-class="badge text-bg-{{ 'success' if doc.state == 'done' else 'secondary' }}"
      t-field="doc.state"/>
```

---

## مكونات التقرير

يتكون التقرير في Odoo من عنصرين:

```mermaid
graph LR
    A["Report Action<br/>(ir.actions.report)"] -->|report_name| T["QWeb Template"]
    T -->|t-call| L["web.external_layout<br/>(company header/footer)"]
    A -->|binding_model_id| M["Print menu of the model"]
```

*الشكل 21.1: مكونات التقرير في Odoo.*

- **‏Report Action:** يحدد الـ Model، ونوع المخرج، والقالب، واسم الملف، ويضيف التقرير إلى قائمة **Print** في شاشات الـ Model.
- **‏Report Template:** قالب QWeb يحدد محتوى المستند.

---

## Report Action

```xml
<record id="action_report_prescription" model="ir.actions.report">
    <field name="name">Prescription</field>
    <field name="model">hospital.appointment</field>
    <field name="report_type">qweb-pdf</field>
    <field name="report_name">hospital.report_prescription</field>
    <field name="print_report_name">'Prescription - %s' % object.name</field>
    <field name="binding_model_id" ref="model_hospital_appointment"/>
    <field name="binding_type">report</field>
</record>
```

| الـ Field | الوظيفة |
|---|---|
| `model` | الـ Model الذي يُطبع منه التقرير |
| `report_type` | ‏`qweb-pdf` لملف PDF، أو `qweb-html` لعرضه صفحة HTML، أو `qweb-text` لملف نصي |
| `report_name` | الـ External ID الكامل للقالب الرئيسي |
| `print_report_name` | تعبير Python لاسم الملف، ويتاح فيه السجل باسم `object` |
| ‏`binding_model_id` و`binding_type` | إضافة التقرير إلى قائمة Print في شاشات الـ Model |
| `paperformat_id` | حجم الورق والهوامش، والافتراضي ما حددته الشركة |

ولمعاينة التقرير أثناء التطوير دون توليد PDF، يمكن فتح نسخته HTML مباشرة في المتصفح بالرابط:

```text
http://127.0.0.1:8069/report/html/hospital.report_prescription/<appointment_id>
```

وهي أسرع في التجريب، وتتيح فحص العناصر بأدوات المطور في المتصفح.

---

## Report Template

يتبع القالب الرئيسي بنية ثابتة تستخدمها كل التقارير القياسية:

```xml
<template id="report_prescription">
    <t t-call="web.html_container">
        <t t-foreach="docs" t-as="doc">
            <t t-call="web.external_layout">
                <div class="page">
                    <!-- document content -->
                </div>
            </t>
        </t>
    </t>
</template>
```

| العنصر | الوظيفة |
|---|---|
| `web.html_container` | الإطار العام للمستند: HTML والـ CSS الخاصة بالتقارير |
| `docs` | السجلات المطبوعة، ويمررها Odoo تلقائيًا |
| `web.external_layout` | ترويسة الشركة وتذييلها: الشعار والعنوان وأرقام الصفحات، بحسب الـ Layout المختار في الإعدادات |
| `<div class="page">` | محتوى الصفحة، ويُفصل كل سجل في صفحة مستقلة |

ويحدد `web.external_layout` الشركة من الـ Field المسمى `company_id` في السجل إن وُجد، وإلا يستخدم الشركة الحالية. ويستطيع المستخدم تغيير شكل الترويسة والتذييل من **Settings ‣ Document Layout** دون أي تعديل في القالب.

وتُكتب تنسيقات المحتوى بـ Classes من Bootstrap، كما في بطاقات الـ Kanban، مثل `table` و`table-sm` و`text-end` و`mt-4`.

---

## wkhtmltopdf

يحوّل Odoo صفحة HTML الناتجة من القالب إلى PDF بأداة خارجية اسمها **wkhtmltopdf**. وهي لا تُثبَّت مع الـ Python Dependencies، ويحددها التوثيق الرسمي بالإصدار **0.12.6**.

وتتوفر حزم هذا الإصدار لأنظمة التشغيل المختلفة في صفحة الإصدارات الخاصة بالمشروع على GitHub (`wkhtmltopdf/packaging`). ويُختار منها الإصدار المبني بـ **patched Qt**، لأن الإصدارات غير المعدلة لا تدعم الترويسات والتذييلات المنفصلة التي تستخدمها تقارير Odoo.

```bash
wkhtmltopdf --version
```

الناتج المتوقع:

```text
wkhtmltopdf 0.12.6 (with patched qt)
```

| العَرَض | السبب |
|---|---|
| يُنزَّل التقرير HTML بدل PDF مع رسالة تفيد بعدم توفر wkhtmltopdf | الأداة غير مثبتة أو غير موجودة في الـ `PATH` |
| ‏PDF دون ترويسة أو تذييل | إصدار دون patched Qt |
| ‏PDF دون تنسيقات أو بصور مفقودة | لا تستطيع الأداة الوصول إلى الـ Server عبر الرابط المحدد في الإعداد `web.base.url` |

والسبب الأخير شائع خلف الـ Proxies وفي الـ Containers: تطلب الأداة ملفات الـ CSS والصور من الـ Server عبر HTTP، فإذا كان الرابط المسجل في النظام غير قابل للوصول من داخل الـ Server نفسه، يخرج التقرير دون تنسيق. وسيعود الفصل 32 إلى هذا الإعداد في بيئة Production.

---

## Custom Report Values

يمرر Odoo إلى القالب `docs` وبعض المتغيرات العامة. وإذا احتاج التقرير إلى بيانات محسوبة لا توجد في الـ Fields، كإحصاءات أو بيانات من Models أخرى، يُعرَّف `AbstractModel` خاص بالتقرير، اسمه `report.` متبوعًا باسم القالب:

```python
from odoo import api, models


class ReportPrescription(models.AbstractModel):
    _name = "report.hospital.report_prescription"
    _description = "Prescription Report"

    @api.model
    def _get_report_values(self, docids, data=None):
        appointments = self.env["hospital.appointment"].browse(docids)
        visit_counts = appointments.patient_id._get_visit_counts()
        return {
            "doc_ids": docids,
            "doc_model": "hospital.appointment",
            "docs": appointments,
            "visit_counts": visit_counts,
        }
```

يستدعي Odoo الـ Method المسماة `_get_report_values` عند توليد التقرير، ويمرر ما تُرجعه متغيراتٍ إلى القالب. ويُستخدم في المثال الـ Method المسماة `_get_visit_counts` التي بناها الفصل 13، وهي تحسب عدد زيارات كل مريض في استعلام واحد وتُرجع Dictionary مفتاحه سجل المريض وقيمته العدد، ولذلك يقرؤه القالب بـ `visit_counts.get(doc.patient_id, 0)`.

---

## التقارير باللغة العربية

يُولَّد التقرير بلغة المستخدم الذي يطبعه افتراضيًا. ويمكن توليده بلغة المريض، أو أي لغة أخرى، بالخاصية `t-lang` على استدعاء القالب الداخلي:

```xml
<t t-foreach="docs" t-as="doc">
    <t t-call="hospital.report_prescription_document" t-lang="doc.patient_id.partner_id.lang"/>
</t>
```

ومع اللغة العربية يُعرض التقرير من اليمين إلى اليسار تلقائيًا، إذا كانت أداة `rtlcss` مثبتة كما شرح الفصل 04. ويعتمد ظهور النص العربي في PDF أيضًا على وجود خط يدعم العربية على الـ Server الذي يولّد التقرير.

---

## تطبيق على المستشفى

يبني هذا القسم تقرير الوصفة الطبية، يُطبع من الموعد ويحمله المريض إلى الصيدلية.

**`custom-addons/hospital/report/hospital_prescription_report.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="action_report_prescription" model="ir.actions.report">
        <field name="name">Prescription</field>
        <field name="model">hospital.appointment</field>
        <field name="report_type">qweb-pdf</field>
        <field name="report_name">hospital.report_prescription</field>
        <field name="print_report_name">'Prescription - %s' % object.name</field>
        <field name="binding_model_id" ref="model_hospital_appointment"/>
        <field name="binding_type">report</field>
    </record>

    <template id="report_prescription_document">
        <t t-call="web.external_layout">
            <div class="page">
                <h2>Prescription <span t-field="doc.name"/></h2>

                <div class="row mt-4">
                    <div class="col-6">
                        <strong>Patient:</strong> <span t-field="doc.patient_id"/><br/>
                        <strong>Age:</strong> <span t-out="doc.patient_id.age"/><br/>
                        <strong>Visits:</strong> <span t-out="visit_counts.get(doc.patient_id, 0)"/>
                    </div>
                    <div class="col-6 text-end">
                        <strong>Doctor:</strong> <span t-field="doc.doctor_id"/><br/>
                        <strong>Date:</strong> <span t-field="doc.start" t-options='{"widget": "date"}'/>
                    </div>
                </div>

                <table class="table table-sm mt-4" t-if="doc.prescription_line_ids">
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Medicine</th>
                            <th>Dosage</th>
                            <th class="text-end">Duration (days)</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr t-foreach="doc.prescription_line_ids" t-as="line">
                            <td t-out="line_index + 1"/>
                            <td><span t-field="line.medicine"/></td>
                            <td><span t-field="line.dosage"/></td>
                            <td class="text-end"><span t-field="line.duration_days"/></td>
                        </tr>
                    </tbody>
                </table>
                <p t-else="" class="mt-4 text-muted">No medicine prescribed.</p>

                <div t-if="doc.doctor_note" class="mt-4" groups="hospital.group_hospital_doctor">
                    <strong>Notes:</strong>
                    <p t-field="doc.doctor_note"/>
                </div>
            </div>
        </t>
    </template>

    <template id="report_prescription">
        <t t-call="web.html_container">
            <t t-foreach="docs" t-as="doc">
                <t t-call="hospital.report_prescription_document" t-lang="doc.patient_id.partner_id.lang"/>
            </t>
        </t>
    </template>
</odoo>
```

ينقسم الملف إلى قالبين: القالب الرئيسي `report_prescription` الذي يذكره `report_name`، ويكرر على `docs`؛ والقالب الداخلي `report_prescription_document` الذي يبني صفحة سجل واحد. ويرى القالب الداخلي المتغيرين `doc` و`visit_counts` لأن `t-call` يمرر إلى القالب المستدعى المتغيرات المعرّفة في موضع الاستدعاء. وهذا الفصل بين القالبين هو ما يسمح بتطبيق `t-lang` على كل سجل بلغته.

تظهر ملاحظات الطبيب في التقرير للأطباء وحدهم، بالخاصية `groups` على العنصر، وهي تعمل في قوالب QWeb كما تعمل في الـ Views. فإذا طبع موظف الاستقبال الوصفة ليعطيها للمريض، خرجت دون الملاحظات الداخلية. وتصبح هذه الخاصية ضرورية في الفصل 25، حين يُقيَّد الـ Field نفسه بالأطباء، فلا يستطيع غيرهم قراءته أصلًا.

**`custom-addons/hospital/report/hospital_prescription_report.py`**

يحتوي هذا الملف الـ `AbstractModel` المسمى `report.hospital.report_prescription` كما ورد في قسم Custom Report Values. ولكي يحمّله Odoo، يُنشأ في مجلد `report` ملف `__init__.py` يستورده، ثم يُستورد المجلد نفسه من `hospital/__init__.py`:

**`custom-addons/hospital/report/__init__.py`**

```python
from . import hospital_prescription_report
```

**`custom-addons/hospital/__init__.py`**

```python
from . import models
from . import report
from . import wizard
```

ويُضاف ملف القالب إلى قائمة `data` في الـ Manifest بعد ملفات الـ Views:

```python
"report/hospital_prescription_report.xml",
```

يظهر التقرير بعد التحديث في قائمة **Print** في Form الموعد وفي الـ List عند تحديد مواعيد، فيُطبع لكل موعد صفحة مستقلة.

![Prescription PDF](../assets/screenshots/21-qweb-and-pdf-reports-1.png)

*الشكل 21.2: الوصفة الطبية بصيغة PDF.*

---

## Summary

- ‏QWeb محرك القوالب في Odoo، والقالب HTML تتحكم فيه Directives تبدأ بـ `t-`.
- ‏`t-field` يعرض الـ Fields بتنسيقها، و`t-out` يعرض قيمة تعبير مع ترميز HTML.
- ‏`t-if` و`t-foreach` و`t-set` و`t-call` للشروط والتكرار والمتغيرات والتضمين.
- يتكون التقرير من Report Action يحدد الـ Model والقالب، وقالب يستدعي `web.html_container` و`web.external_layout`.
- يحول `wkhtmltopdf` بإصداره 0.12.6 المبني بـ patched Qt القالب إلى PDF، ويحتاج إلى الوصول إلى الـ Server عبر `web.base.url`.
- يُمرَّر إلى القالب بيانات إضافية بـ `AbstractModel` اسمه `report.<template_id>`.
- تُطبع التقارير بلغة محددة بـ `t-lang`، وتُعرض العربية من اليمين إلى اليسار بوجود `rtlcss`.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| QWeb | محرك القوالب في Odoo |
| Directive | خاصية تبدأ بـ `t-` تتحكم في توليد القالب |
| Template | قالب QWeb يُعرَّف بالعنصر `<template>` |
| Report Action | سجل `ir.actions.report` يعرّف التقرير |
| External Layout | الترويسة والتذييل الخاصان بالشركة في التقارير |
| `docs` | السجلات التي يُطبع لها التقرير |
| wkhtmltopdf | أداة تحول HTML إلى PDF |
| Paper Format | حجم الورق والهوامش (`report.paperformat`) |
| Report Model | ‏`AbstractModel` يحسب بيانات إضافية للتقرير |

---

## Review Questions

**1.** ما الفرق بين `<span t-field="doc.start"/>` و`<span t-out="doc.start"/>`؟

> [!success]- الإجابة
> ‏`t-field` يعرض التاريخ بالتنسيق المناسب للغة المستخدم ومنطقته الزمنية، كما يظهر في الواجهة. أما `t-out` فيعرض قيمة Python الخام للـ Datetime بتوقيت UTC، دون تنسيق.

**2.** طُبع التقرير، فنُزّل ملف HTML بدل PDF. ما الذي تتحقق منه أولًا؟

> [!success]- الإجابة
> أن `wkhtmltopdf` مثبتة على الـ Server، وموجودة في الـ `PATH` الخاص بالعملية التي تشغّل Odoo، وأن إصدارها 0.12.6. يُتحقق بـ `wkhtmltopdf --version` من الـ Terminal نفسه.

**3.** خرج التقرير PDF دون أي تنسيق، وبجدول بلا حدود، مع أن نسخة HTML على الرابط `/report/html/...` تظهر سليمة. ما السبب المحتمل؟

> [!success]- الإجابة
> لا تستطيع `wkhtmltopdf` تحميل ملفات الـ CSS من الـ Server، لأن الرابط المسجل في `web.base.url` غير قابل للوصول من داخل الـ Server، كأن يكون رابطًا عامًا خلف Proxy. المتصفح يصل إلى الملفات فتظهر نسخة HTML سليمة، بينما تفشل الأداة.

**4.** يريد مطور أن يعرض التقرير عدد الأدوية الموصوفة للمريض في كل مواعيده السابقة. أين يحسب هذا الرقم؟

> [!success]- الإجابة
> في الـ `AbstractModel` المسمى `report.hospital.report_prescription`، داخل `_get_report_values`، بتجميع واحد لكل المرضى المطبوعين، ثم يُمرر إلى القالب متغيرًا. حسابه داخل القالب بحلقة وبحث لكل موعد يسبب مشكلة N+1.

**5.** ماذا تعني `line_index` في `<tr t-foreach="doc.prescription_line_ids" t-as="line">`؟ ولماذا يُضاف إليها `1` عند العرض؟

> [!success]- الإجابة
> ترتيب العنصر الحالي في التكرار، ويبدأ من الصفر. ويُضاف `1` ليبدأ الترقيم المعروض للمستخدم من واحد.

**6.** طبع موظف استقبال يستخدم الواجهة بالإنجليزية وصفة لمريض لغته العربية. بأي لغة يخرج التقرير؟ ولماذا؟

> [!success]- الإجابة
> بالعربية، لأن القالب الداخلي يُستدعى بـ `t-lang="doc.patient_id.partner_id.lang"`، فيُولَّد بلغة الـ Contact المرتبط بالمريض، لا بلغة المستخدم.

---

## Sources

- [Odoo 20 — QWeb Templates](https://www.odoo.com/documentation/20.0/developer/reference/frontend/qweb.html)
- [Odoo 20 — QWeb Reports](https://www.odoo.com/documentation/20.0/developer/reference/backend/reports.html)
- [Odoo 20 — Build PDF Reports (Tutorial)](https://www.odoo.com/documentation/20.0/developer/tutorials/pdf_reports.html)
- [Odoo 20 — Source Install: wkhtmltopdf](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html)
- [wkhtmltopdf — Packaging Releases](https://github.com/wkhtmltopdf/packaging/releases)
- [Odoo 20 — `addons/sale/report`](https://github.com/odoo/odoo/tree/20.0/addons/sale/report)

---

**Previous:** [20 Wizards](20%20Wizards.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 5 - Scheduling and Reports](Project%205%20-%20Scheduling%20and%20Reports.md)
