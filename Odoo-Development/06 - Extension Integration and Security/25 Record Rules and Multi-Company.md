---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 6
kind: chapter
status: complete
---
# 25 Record Rules and Multi-Company

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Record-level Access|Record-level Access]]
- ‏[[#‏Permissions مع Domain|Permissions مع Domain]]
- [[#Restrictions|Restrictions]]
- [[#المتغيرات في الـ Domain|المتغيرات في الـ Domain]]
- [[#الـ Operator المسمى access|الـ Operator المسمى access]]
- [[#Field-level Access|Field-level Access]]
- [[#Multi-Company|Multi-Company]]
- [[#المراجعة الأمنية|المراجعة الأمنية]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

منح الفصل 10 الصلاحيات على مستوى الـ Model: من يقرأ المواعيد، ومن يعدّلها. لكن Project 1 حدد Requirement لا تحققه هذه الصلاحيات: **أن يرى كل طبيب مواعيده فقط**. فالطبيب يملك صلاحية قراءة المواعيد، والمطلوب قصرها على سجلات معينة.

يعرض هذا الفصل المستوى الثاني والثالث من الـ Security Model الذي وصفه الفصل 10: تقييد الوصول إلى سجلات محددة بشرط، وتقييد الوصول إلى Fields محددة. ثم يعرض تعدد الشركات (Multi-Company)، وهو أكثر تطبيقات تقييد السجلات شيوعًا في Odoo، ويختم بمراجعة أمنية لكود المشروع.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يقيد صلاحيات Group بسجلات محددة بإضافة Domain إلى الـ Access Record.
2. يميز بين Permission بـ Domain وRestriction، ويتنبأ بنتيجة اجتماعهما.
3. يربط صلاحية سجل بصلاحية سجل آخر بالـ Operator المسمى `access`.
4. يقيد Field بـ Groups على مستوى الـ ORM.
5. يجعل Model متوافقًا مع تعدد الشركات، ويضمن اتساق الشركات بين السجلات المرتبطة.
6. يراجع كود Module لاكتشاف الثغرات الشائعة في الصلاحيات.

---

## Record-level Access

في Odoo 20 تُعرَّف صلاحيات مستوى السجل بالأداة نفسها التي عُرّفت بها صلاحيات مستوى الـ Model: الـ Access Record، مع ملء العمود `domain`. فالـ Domain يحدد السجلات التي يسري عليها الـ Access Record.

> [!NOTE]
> كانت صلاحيات مستوى السجل في Odoo 18 وما قبله تُعرَّف بـ Model مستقل اسمه `ir.rule`، يُسمى سجله Record Rule، ويُكتب في ملفات XML. ودُمج في `ir.access` في Odoo 20، كما ذكر الفصل 10. ويبقى المصطلح Record Rules مستخدمًا للدلالة على هذا المفهوم.

---

## ‏Permissions مع Domain

الـ Access Record المرتبط بـ Group، إذا احتوى Domain، يمنح العمليات المحددة على السجلات التي تحقق الـ Domain فقط:

```csv
id,name,model_id,group_id/id,operation,domain
access_hospital_appointment_doctor,hospital.appointment doctor,hospital.appointment,hospital.group_hospital_doctor,ru,"[('doctor_id.user_id', '=', user.id)]"
```

يستطيع الطبيب بهذا السطر قراءة المواعيد التي هو طبيبها وتعديلها فقط.

وتُدمج الـ Permissions بـ OR كما شرح الفصل 10، وهذا يحدد أثر الـ Domain عند تعدد الـ Groups:

| المستخدم | الـ Permissions | السجلات التي يقرؤها |
|---|---|---|
| طبيب | ‏`ru` على مواعيده | مواعيده فقط |
| موظف استقبال | ‏`cru` دون Domain | كل المواعيد |
| مدير، يتضمن Group الطبيب وGroup الاستقبال | الاثنتان، مدمجتين بـ OR | كل المواعيد |

فالـ Domain في Permission لا يقيد المستخدم إذا منحه Group آخر الصلاحية نفسها دون قيد. وهذا ما يجعل الـ Groups المتدرجة تعمل: المدير يكتسب صلاحيات الطبيب المقيدة، لكن صلاحيات الاستقبال تتجاوزها.

---

## Restrictions

الـ Access Record دون Group، كما عرّفه الفصل 10، **Restriction** يسري على كل المستخدمين. وتُدمج الـ Restrictions بـ AND فيما بينها ومع نتيجة الـ Permissions: يجب أن يحقق السجل كل الـ Restrictions، مهما كانت Groups المستخدم.

```csv
access_hospital_appointment_company,hospital.appointment company,hospital.appointment,,crud,"[('company_id', 'in', company_ids)]"
```

يمنع هذا السطر كل المستخدمين، بمن فيهم المدير، من الوصول إلى مواعيد شركة غير مفعلة في جلستهم. ولأنه Restriction، لا يستطيع أي Group تجاوزه.

| النوع | يرتبط بـ Group | الدمج | الاستخدام |
|---|---|---|---|
| Permission | نعم | ‏OR بين الـ Permissions | منح صلاحية، مقيدة بسجلات أو مطلقة |
| Restriction | لا | ‏AND مع كل شيء | قيد عام لا يتجاوزه أحد، كعزل الشركات |

> [!WARNING]
> لا تُتجاوز هذه القواعد إلا في العمليات التي تُنفَّذ بـ `sudo`، أي في وضع الـ Superuser. ولهذا يحذّر الفصل 15 من الـ Recordset الذي يحمل `sudo`: فهو يتجاوز الـ Restrictions أيضًا، ومنها عزل الشركات.

---

## المتغيرات في الـ Domain

يُقيَّم الـ Domain في الـ Access Record لكل مستخدم، وتتاح فيه المتغيرات التالية:

| المتغير | المحتوى |
|---|---|
| `user` | المستخدم الحالي، ويُستخدم بمساراته مثل `user.id` و`user.partner_id.id` |
| `company_ids` | معرفات الشركات المفعلة في جلسة المستخدم |
| `company_id` | معرف الشركة الحالية |
| `time` | الـ Module المسمى `time` من Python، للشروط الزمنية |

ويُكتب الـ Domain بالصيغة التي عرضها الفصل 14، ويقبل المسارات عبر العلاقات و`any`.

---

## الـ Operator المسمى access

بعض السجلات لا معنى لصلاحيتها إلا بصلاحية سجل آخر: سطر الوصفة يُقرأ إذا أمكن قراءة الموعد الذي ينتمي إليه. وتكرار شرط الموعد في سطر الوصفة يجعل القاعدتين عرضة للاختلاف عند تعديل إحداهما. ويحل Odoo 20 ذلك بالـ Operator المسمى `access`:

```csv
access_hospital_prescription_line_doctor,hospital.prescription.line doctor,hospital.prescription.line,hospital.group_hospital_doctor,crud,"[('appointment_id', 'access', 'write')]"
```

يعني الشرط: السطور التي يستطيع المستخدم **تعديل** الموعد الذي تنتمي إليه. فإذا تغيرت قاعدة صلاحية المواعيد، تتغير صلاحية الأسطر معها تلقائيًا. ويقبل الـ Operator القيم `read` و`write` و`create` و`unlink`، ويعمل على Fields من نوع Many2one وعلى `id`.

وتستخدم الـ Modules القياسية هذا الـ Operator بالطريقة نفسها، فالـ Module المسمى `sale` مثلًا يمنح مندوبي المبيعات قراءة أسطر القيود المحاسبية التي يستطيعون قراءة قيدها: `[('move_id', 'access', 'read')]`.

---

## Field-level Access

تقيد الخاصية `groups` في تعريف الـ Field في Python الوصول إلى الـ Field نفسه:

```python
doctor_note = fields.Text(groups="hospital.group_hospital_doctor")
```

| الأثر | التفصيل |
|---|---|
| الواجهة | يُحذف الـ Field من كل الـ Views للمستخدمين خارج الـ Group تلقائيًا |
| الـ API | قراءة الـ Field أو كتابته من مستخدم خارج الـ Group ترفع `AccessError` |
| الكود | يعمل الكود الذي يعمل بـ `sudo` على الـ Field دون قيد |

وهذا هو التقييد الفعلي الذي أشار إليه الفصل 19، بخلاف `groups` على `<field>` في الـ View الذي يقيد الواجهة وحدها.

---

## Multi-Company

يتيح Odoo إدارة عدة شركات في Database واحدة، كفروع المستشفى، بحيث يعمل كل موظف في شركته أو شركاته المسموحة، ويختار من الشريط العلوي الشركات المفعلة في جلسته.

### إضافة الشركة إلى الـ Model

```python
company_id = fields.Many2one(
    "res.company",
    required=True,
    default=lambda self: self.env.company,
    index=True,
)
```

يُضاف هذا الـ Field إلى كل Model تُعزل بياناته بين الشركات. ويحمل كل سجل الشركة التي أُنشئ فيها، وهي الشركة الحالية افتراضيًا كما عرّفها الفصل 15.

### عزل البيانات

يُعزل كل فرع عن غيره بـ Restriction كما في قسم Restrictions:

```csv
access_hospital_patient_company,hospital.patient company,hospital.patient,,crud,"[('company_id', 'in', company_ids)]"
```

### اتساق الشركات

يجب ألا يُحجز لمريض في الفرع الأول موعد مع طبيب في الفرع الثاني. ويتحقق Odoo من ذلك تلقائيًا بخاصيتين:

```python
class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    _check_company_auto = True

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    patient_id = fields.Many2one("hospital.patient", required=True, check_company=True)
    doctor_id = fields.Many2one("hospital.doctor", required=True, check_company=True)
```

| الخاصية | الأثر |
|---|---|
| ‏`_check_company_auto = True` على الـ Model | يفحص Odoo عند الإنشاء والتعديل اتساق شركات الـ Fields المعلّمة |
| ‏`check_company=True` على الـ Field | يُفحص الـ Field، ويُقيَّد الاختيار في الواجهة بسجلات الشركة نفسها أو المشتركة بين الشركات |

ويُعدّ السجل الذي `company_id` فيه فارغ مشتركًا بين كل الشركات. فالتخصصات مثلًا قد تبقى مشتركة دون `company_id`، بينما يكون لكل مريض وطبيب وموعد شركة.

---

## المراجعة الأمنية

تكشف المراجعة الأمنية لـ Module في Odoo أكثر الثغرات شيوعًا عبر أسئلة محددة:

| السؤال | الثغرة إذا كان الجواب نعم |
|---|---|
| هل يوجد Model دون Access Record لكل Group يحتاجه؟ | وصول مرفوض للمستخدمين أو صلاحيات زائدة لتعويضه |
| هل يستخدم الكود `sudo` ويُرجع نتيجته إلى المستخدم؟ | كشف بيانات لا يحق للمستخدم رؤيتها (الفصل 15) |
| هل يُكتب بـ `sudo` بناءً على مدخلات المستخدم دون تحقق؟ | تعديل سجلات لا يحق له تعديلها |
| هل يُبنى SQL بتنسيق النصوص؟ | ‏SQL Injection (الفصل 15) |
| هل تعتمد قاعدة على إخفاء زر أو قائمة فقط؟ | العملية ممكنة عبر الـ API (الفصل 18) |
| هل توجد Method داخلية لا يبدأ اسمها بـ `_` ولا تحمل `@api.private`؟ | يمكن استدعاؤها عبر الـ API |
| هل يُدرج HTML في رسائل أو قوالب دون ترميز؟ | إدراج محتوى ضار (الفصل 23) |

ومراجعة كود المستشفى بهذه الأسئلة تقف عند موضع واحد يستخدم `sudo`: قيد التعارض في الفصل 17. وهو سليم، لأنه لا يُرجع إلى المستخدم إلا وجود التعارض. وتطبيق قاعدة "الطبيب يرى مواعيده فقط" لا يؤثر فيه، لأن البحث بـ `sudo` يرى كل المواعيد كما يجب ليتحقق من التعارض.

---

## تطبيق على المستشفى

### صلاحيات الأطباء

**‏`custom-addons/hospital/security/ir.access.csv`** (الأسطر المعدلة)

```csv
access_hospital_patient_doctor,hospital.patient doctor,hospital.patient,hospital.group_hospital_doctor,r,"[('appointment_ids.doctor_id.user_id', '=', user.id)]"
access_hospital_appointment_doctor,hospital.appointment doctor,hospital.appointment,hospital.group_hospital_doctor,ru,"[('doctor_id.user_id', '=', user.id)]"
access_hospital_prescription_line_doctor,hospital.prescription.line doctor,hospital.prescription.line,hospital.group_hospital_doctor,crud,"[('appointment_id', 'access', 'write')]"
```

| الـ Model | ما يصل إليه الطبيب |
|---|---|
| المرضى | المرضى الذين لهم موعد واحد على الأقل معه |
| المواعيد | المواعيد التي هو طبيبها |
| أسطر الوصفة | أسطر المواعيد التي يستطيع تعديلها |

### ملاحظات الطبيب

يُعدَّل تعريف `doctor_note` الذي أضافه Project 4 في Model الموعد:

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
doctor_note = fields.Text(groups="hospital.group_hospital_doctor")
```

لا يرى موظف الاستقبال ملاحظات الأطباء في أي شاشة، ولا يستطيع قراءتها عبر الـ API. ويراها المدير لأنه يتضمن Group الأطباء.

ويُخفي Odoo الـ Field من الـ Form تلقائيًا عمن لا يملك الـ Group، لكن التبويب الذي يحتويه يبقى ظاهرًا فارغًا. لذلك يُقيَّد التبويب نفسه بالـ Group في `custom-addons/hospital/views/hospital_appointment_views.xml`:

```xml
<page string="Doctor Notes" name="doctor_notes" groups="hospital.group_hospital_doctor">
```

### الفروع

يُضاف `company_id` إلى المريض والطبيب والموعد بالتعريف الذي عرضه قسم Multi-Company، في الملفات `models/hospital_patient.py` و`models/hospital_doctor.py` و`models/hospital_appointment.py`، مع `_check_company_auto = True` على الموعد، و`check_company=True` على `patient_id` و`doctor_id`. ويُضاف Restriction لكل منها:

**‏`custom-addons/hospital/security/ir.access.csv`** (أسطر جديدة)

```csv
access_hospital_patient_company,hospital.patient company,hospital.patient,,crud,"[('company_id', 'in', company_ids)]"
access_hospital_doctor_company,hospital.doctor company,hospital.doctor,,crud,"[('company_id', 'in', company_ids)]"
access_hospital_appointment_company,hospital.appointment company,hospital.appointment,,crud,"[('company_id', 'in', company_ids)]"
```

ويُعرض `company_id` في Forms المريض والطبيب والموعد للمستخدمين الذين يعملون في عدة شركات فقط:

```xml
<field name="company_id" groups="base.group_multi_company"/>
```

يتضمن الـ Group المسمى `base.group_multi_company` تلقائيًا كل مستخدم له أكثر من شركة، فلا يرى المستخدمون في مؤسسة ذات فرع واحد Field لا معنى له لهم.

> [!NOTE]
> إضافة `company_id` بـ `required=True` إلى Model فيه بيانات قائمة تحتاج إلى قيمة لهذه السجلات. ويملأ Odoo العمود عند التحديث بالقيمة الافتراضية، وهي الشركة الحالية لمستخدم التحديث. أما في Database Production بعدة فروع، فيحتاج تحديد شركة كل سجل قائم إلى Migration Script، كما سيعرض الفصل 33.

---

## Summary

- صلاحيات مستوى السجل في Odoo 20 Access Records بعمود `domain`، وحلت محل `ir.rule`.
- الـ Permission بـ Domain تمنح العمليات على السجلات المطابقة، وتُدمج مع بقية الـ Permissions بـ OR.
- الـ Restriction دون Group تُدمج بـ AND مع كل شيء، ولا يتجاوزها أي Group.
- يتاح في الـ Domain `user` و`company_ids` و`company_id`.
- الـ Operator المسمى `access` يربط صلاحية سجل بصلاحية سجل مرتبط به.
- ‏`groups` على الـ Field في Python تقيد الـ Field في الواجهة والـ API معًا.
- تعدد الشركات يُبنى بـ `company_id`، وRestriction بـ `company_ids`، و`_check_company_auto` مع `check_company`.
- تكشف المراجعة الأمنية الثغرات الشائعة: `sudo` المكشوف، وSQL المنسق، والقواعد المعتمدة على الواجهة.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Record Rule | قاعدة تقيد الوصول إلى سجلات محددة بشرط |
| Record-level Access | الصلاحية على سجلات بعينها لا على الـ Model كله |
| Permission | ‏Access Record مرتبط بـ Group، يمنح صلاحية |
| Restriction | ‏Access Record دون Group، يقيد الجميع |
| `access` Operator | شرط يتحقق من صلاحية المستخدم على سجل مرتبط |
| Field-level Access | تقييد Field بـ Groups عبر الخاصية `groups` |
| Multi-Company | إدارة عدة شركات في Database واحدة |
| `company_ids` | الشركات المفعلة في جلسة المستخدم |
| `check_company` | خاصية تفحص اتساق شركة السجل المرتبط |
| Security Review | مراجعة الكود لاكتشاف ثغرات الصلاحيات |

---

## Review Questions

**1.** بعد إضافة Domain إلى صلاحية الأطباء، ما زال المدير يرى كل المواعيد مع أنه يتضمن Group الأطباء. لماذا؟

> [!success]- الإجابة
> لأن المدير يتضمن أيضًا Group الاستقبال، الذي يملك Permission على المواعيد دون Domain. والـ Permissions تُدمج بـ OR، فتمنحه صلاحية الاستقبال المطلقة الوصول إلى كل المواعيد.

**2.** كتب مطور قاعدة عزل الشركات مرتبطة بـ Group المستخدمين الداخليين `base.group_user`. ما المشكلة؟

> [!success]- الإجابة
> تصبح Permission تُدمج بـ OR مع بقية الصلاحيات، فلا تمنع أي مستخدم يملك صلاحية أخرى دون Domain من الوصول إلى سجلات كل الشركات، ولا تقيد مستخدمي الـ Portal. العزل يجب أن يكون Restriction دون Group، ليُدمج بـ AND مع كل شيء.

**3.** لماذا يُستخدم `[('appointment_id', 'access', 'write')]` لأسطر الوصفة بدل `[('appointment_id.doctor_id.user_id', '=', user.id)]`؟

> [!success]- الإجابة
> لأن الأول يربط صلاحية السطر بصلاحية الموعد نفسها، فإذا تغيرت قاعدة صلاحية المواعيد، تتغير صلاحية الأسطر تلقائيًا. أما الثاني فيكرر الشرط، فقد يختلف عن قاعدة المواعيد عند تعديل إحداهما.

**4.** ما الفرق بين `groups` في تعريف `doctor_note` في Python، و`groups` على `<field name="doctor_note">` في الـ View؟

> [!success]- الإجابة
> الأولى تقيد الـ Field في الـ ORM: يُحذف من كل الـ Views، وترفض قراءته وكتابته عبر الـ API لمن ليس في الـ Group. والثانية تخفيه من تلك الـ View فقط، ويبقى قابلًا للقراءة عبر الـ API وفي أي View أخرى.

**5.** حاول موظف استقبال يعمل في الفرعين حجز موعد لمريض من الفرع الأول مع طبيب من الفرع الثاني. ما الذي يمنعه؟

> [!success]- الإجابة
> ‏`_check_company_auto = True` على الموعد مع `check_company=True` على `patient_id` و`doctor_id`. فيفحص Odoo عند الإنشاء أن شركة كل سجل مرتبط هي شركة الموعد أو فارغة، ويرفع خطأ عند الاختلاف. وتقيد الخاصية نفسها قائمة الاختيار في الواجهة.

**‏6.** Method عامة في الموعد تُرجع `self.sudo().patient_id.read()` لتعرض بيانات المريض في نافذة. ما الثغرة وفق أسئلة المراجعة الأمنية؟

> [!success]- الإجابة
> تُرجع نتيجة قراءة بـ `sudo` إلى المستخدم، فتتجاوز الـ Restrictions وصلاحيات الـ Fields، ومنها عزل الشركات وتقييد `groups`. ولأنها عامة، يمكن استدعاؤها عبر الـ API على أي موعد يستطيع المستخدم الوصول إليه. يجب القراءة دون `sudo`، أو قصر القيم المرجعة على Fields يحق للمستخدم رؤيتها.

---

## Sources

- [Odoo 20 — Security in Odoo](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html)
- [Odoo 20 — Restrict Access to Data (Tutorial)](https://www.odoo.com/documentation/20.0/developer/tutorials/restrict_data_access.html)
- [Odoo 20 — Multi-company Guidelines](https://www.odoo.com/documentation/20.0/developer/howtos/company.html)
- [Odoo 20 — `odoo/addons/base/models/ir_access.py`](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_access.py)
- [Odoo 20 — `odoo/orm/domains.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/domains.py)

---

**Previous:** [24 Integration with Accounting](24%20Integration%20with%20Accounting.md) · [Syllabus](../SYLLABUS.md) · **Next:** [26 Scheduled and Automated Actions](26%20Scheduled%20and%20Automated%20Actions.md)
