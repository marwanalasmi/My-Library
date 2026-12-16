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
- [[#الـ Variables في الـ Domain|الـ Variables في الـ Domain]]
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

منح الفصل 10 الـ Permissions على مستوى الـ Model: من يقرأ المواعيد، ومن يعدّلها. لكن Project 1 حدد Requirement لا تحققه هذه الـ Permissions: **أن يرى كل طبيب مواعيده فقط**. فالطبيب يملك Permission قراءة المواعيد، والمطلوب قصرها على Records معينة.

يعرض هذا الفصل المستوى الثاني والثالث من الـ Security Model الذي وصفه الفصل 10: تقييد الوصول إلى Records محددة بشرط، وتقييد الوصول إلى Fields محددة. ثم يعرض تعدد الشركات (Multi-Company)، وهو أكثر تطبيقات تقييد الـ Records شيوعًا في Odoo، ويختم بمراجعة أمنية لكود المشروع.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يقيد Permissions Group بـ Records محددة بإضافة Domain إلى الـ Access Record.
2. يميز بين Permission بـ Domain وRestriction، ويتنبأ بنتيجة اجتماعهما.
3. يربط الـ Permission على Record بالـ Permission على Record آخر بالـ Operator المسمى `access`.
4. يقيد Field بـ Groups على مستوى الـ ORM.
5. يجعل Model متوافقًا مع تعدد الشركات، ويضمن اتساق الشركات بين الـ Records المرتبطة.
6. يراجع كود Module لاكتشاف الثغرات الشائعة في الـ Permissions.

---

## Record-level Access

في Odoo 20 تُعرَّف Permissions مستوى الـ Record بالأداة نفسها التي عُرّفت بها Permissions مستوى الـ Model: الـ Access Record، مع ملء الـ Column `domain`. فالـ Domain يحدد الـ Records التي يسري عليها الـ Access Record.

> [!NOTE]
> كانت Permissions مستوى الـ Record في Odoo 18 وما قبله تُعرَّف بـ Model مستقل اسمه `ir.rule`، يُسمى الـ Record الخاص به Record Rule، ويُكتب في ملفات XML. ودُمج في `ir.access` في Odoo 20، كما ذكر الفصل 10. ويبقى المصطلح Record Rules مستخدمًا للدلالة على هذا المفهوم.

---

## ‏Permissions مع Domain

الـ Access Record المرتبط بـ Group، إذا احتوى Domain، يمنح العمليات المحددة على الـ Records التي تحقق الـ Domain فقط:

```csv
id,name,model_id,group_id/id,operation,domain
access_hospital_appointment_doctor,hospital.appointment doctor,hospital.appointment,hospital.group_hospital_doctor,ru,"[('doctor_id.user_id', '=', user.id)]"
```

يستطيع الطبيب بهذا السطر قراءة المواعيد التي هو طبيبها وتعديلها فقط.

وتُدمج الـ Permissions بـ OR كما شرح الفصل 10، وهذا يحدد أثر الـ Domain عند تعدد الـ Groups:

| المستخدم | الـ Permissions | الـ Records التي يقرؤها |
|---|---|---|
| طبيب | ‏`ru` على مواعيده | مواعيده فقط |
| موظف استقبال | ‏`cru` دون Domain | كل المواعيد |
| مدير، يتضمن Group الطبيب وGroup الاستقبال | الاثنتان، مدمجتين بـ OR | كل المواعيد |

فالـ Domain في Permission لا يقيد المستخدم إذا منحه Group آخر الـ Permission نفسها دون قيد. وهذا ما يجعل الـ Groups المتدرجة تعمل: المدير يكتسب Permissions الطبيب المقيدة، لكن Permissions الاستقبال تتجاوزها.

---

## Restrictions

الـ Access Record دون Group، كما عرّفه الفصل 10، **Restriction** يسري على كل المستخدمين. وتُدمج الـ Restrictions بـ AND فيما بينها ومع نتيجة الـ Permissions: يجب أن يحقق الـ Record كل الـ Restrictions، مهما كانت Groups المستخدم.

```csv
access_hospital_appointment_company,hospital.appointment company,hospital.appointment,,crud,"[('company_id', 'in', company_ids)]"
```

يمنع هذا السطر كل المستخدمين، بمن فيهم المدير، من الوصول إلى مواعيد شركة غير مفعلة في الـ Session الخاصة بهم. ولأنه Restriction، لا يستطيع أي Group تجاوزه.

| النوع | يرتبط بـ Group | الدمج | الاستخدام |
|---|---|---|---|
| Permission | نعم | ‏OR بين الـ Permissions | منح Permission، مقيدة بـ Records أو مطلقة |
| Restriction | لا | ‏AND مع كل شيء | قيد عام لا يتجاوزه أحد، كعزل الشركات |

> [!WARNING]
> لا تُتجاوز هذه القواعد إلا في العمليات التي تُنفَّذ بـ `sudo`، أي في وضع الـ Superuser. ولهذا يحذّر الفصل 15 من الـ Recordset الذي يحمل `sudo`: فهو يتجاوز الـ Restrictions أيضًا، ومنها عزل الشركات.

---

## الـ Variables في الـ Domain

يُقيَّم الـ Domain في الـ Access Record لكل مستخدم، وتتاح فيه الـ Variables التالية:

| الـ Variable | المحتوى |
|---|---|
| `user` | المستخدم الحالي، ويُستخدم بمساراته مثل `user.id` و`user.partner_id.id` |
| `company_ids` | IDs الشركات المفعلة في Session المستخدم |
| `company_id` | ID الشركة الحالية |
| `time` | الـ Module المسمى `time` من Python، للشروط الزمنية |

ويُكتب الـ Domain بالصيغة التي عرضها الفصل 14، ويقبل الـ Paths عبر العلاقات و`any`.

---

## الـ Operator المسمى access

بعض الـ Records لا معنى للـ Permission عليها إلا من خلال الـ Permission على Record آخر: سطر الوصفة يُقرأ إذا أمكن قراءة الموعد الذي ينتمي إليه. وتكرار شرط الموعد في سطر الوصفة يجعل القاعدتين عرضة للاختلاف عند تعديل إحداهما. ويحل Odoo 20 ذلك بالـ Operator المسمى `access`:

```csv
access_hospital_prescription_line_doctor,hospital.prescription.line doctor,hospital.prescription.line,hospital.group_hospital_doctor,crud,"[('appointment_id', 'access', 'write')]"
```

يعني الشرط: السطور التي يستطيع المستخدم **تعديل** الموعد الذي تنتمي إليه. فإذا تغيرت الـ Access Rule الخاصة بالمواعيد، تتغير Permission الأسطر معها تلقائيًا. ويقبل الـ Operator القيم `read` و`write` و`create` و`unlink`، ويعمل على Fields من نوع Many2one وعلى `id`.

وتستخدم الـ Modules القياسية هذا الـ Operator بالطريقة نفسها، فالـ Module المسمى `sale` مثلًا يمنح مندوبي المبيعات قراءة أسطر القيود المحاسبية التي يستطيعون قراءة قيدها: `[('move_id', 'access', 'read')]`.

---

## Field-level Access

تقيد الـ Attribute `groups` في تعريف الـ Field في Python الوصول إلى الـ Field نفسه:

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

يتيح Odoo إدارة عدة شركات في Database واحدة، كفروع المستشفى، بحيث يعمل كل موظف في شركته أو شركاته المسموحة، ويختار من الشريط العلوي الشركات المفعلة في الـ Session الخاصة به.

### إضافة الشركة إلى الـ Model

```python
company_id = fields.Many2one(
    "res.company",
    required=True,
    default=lambda self: self.env.company,
    index=True,
)
```

يُضاف هذا الـ Field إلى كل Model تُعزل بياناته بين الشركات. ويحمل كل Record الشركة التي أُنشئ فيها، وهي الشركة الحالية افتراضيًا كما عرّفها الفصل 15.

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

| الـ Attribute | الأثر |
|---|---|
| ‏`_check_company_auto = True` على الـ Model | يفحص Odoo عند الإنشاء والتعديل اتساق شركات الـ Fields المعلّمة |
| ‏`check_company=True` على الـ Field | يُفحص الـ Field، ويُقيَّد الاختيار في الواجهة بـ Records الشركة نفسها أو المشتركة بين الشركات |

ويُعدّ الـ Record الذي `company_id` فيه فارغ مشتركًا بين كل الشركات. فالتخصصات مثلًا قد تبقى مشتركة دون `company_id`، بينما يكون لكل مريض وطبيب وموعد شركة.

---

## المراجعة الأمنية

تكشف المراجعة الأمنية لـ Module في Odoo أكثر الثغرات شيوعًا عبر أسئلة محددة:

| السؤال | الثغرة إذا كان الجواب نعم |
|---|---|
| هل يوجد Model دون Access Record لكل Group يحتاجه؟ | وصول مرفوض للمستخدمين أو Permissions زائدة لتعويضه |
| هل يستخدم الكود `sudo` ويُرجع نتيجته إلى المستخدم؟ | كشف بيانات لا يحق للمستخدم رؤيتها (الفصل 15) |
| هل يُكتب بـ `sudo` بناءً على مدخلات المستخدم دون تحقق؟ | تعديل Records لا يحق له تعديلها |
| هل يُبنى SQL بتنسيق النصوص؟ | ‏SQL Injection (الفصل 15) |
| هل تعتمد قاعدة على إخفاء زر أو Menu فقط؟ | العملية ممكنة عبر الـ API (الفصل 18) |
| هل توجد Method داخلية لا يبدأ اسمها بـ `_` ولا تحمل `@api.private`؟ | يمكن استدعاؤها عبر الـ API |
| هل يُدرج HTML في رسائل أو Templates دون Escaping؟ | إدراج محتوى ضار (الفصل 23) |

ومراجعة كود المستشفى بهذه الأسئلة تقف عند موضع واحد يستخدم `sudo`: Constraint التعارض في الفصل 17. وهو سليم، لأنه لا يُرجع إلى المستخدم إلا وجود التعارض. وتطبيق قاعدة "الطبيب يرى مواعيده فقط" لا يؤثر فيه، لأن البحث بـ `sudo` يرى كل المواعيد كما يجب ليتحقق من التعارض.

---

## تطبيق على المستشفى

### Permissions الأطباء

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
> إضافة `company_id` بـ `required=True` إلى Model فيه بيانات قائمة تحتاج إلى قيمة لهذه الـ Records. ويملأ Odoo الـ Column عند التحديث بالقيمة الافتراضية، وهي الشركة الحالية لمستخدم التحديث. أما في Database Production بعدة فروع، فيحتاج تحديد شركة كل Record قائم إلى Migration Script، كما سيعرض الفصل 33.

---

## Summary

- Permissions مستوى الـ Record في Odoo 20 Access Records بـ Column `domain`، وحلت محل `ir.rule`.
- الـ Permission بـ Domain تمنح العمليات على الـ Records المطابقة، وتُدمج مع بقية الـ Permissions بـ OR.
- الـ Restriction دون Group تُدمج بـ AND مع كل شيء، ولا يتجاوزها أي Group.
- يتاح في الـ Domain `user` و`company_ids` و`company_id`.
- الـ Operator المسمى `access` يربط الـ Permission على Record بالـ Permission على Record مرتبط به.
- ‏`groups` على الـ Field في Python تقيد الـ Field في الواجهة والـ API معًا.
- تعدد الشركات يُبنى بـ `company_id`، وRestriction بـ `company_ids`، و`_check_company_auto` مع `check_company`.
- تكشف المراجعة الأمنية الثغرات الشائعة: `sudo` المكشوف، وSQL المنسق، والقواعد المعتمدة على الواجهة.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Record Rule | قاعدة تقيد الوصول إلى Records محددة بشرط |
| Record-level Access | الـ Permission على Records بعينها لا على الـ Model كله |
| Permission | ‏Access Record مرتبط بـ Group، يمنح Permission |
| Restriction | ‏Access Record دون Group، يقيد الجميع |
| `access` Operator | شرط يتحقق من Permission المستخدم على Record مرتبط |
| Field-level Access | تقييد Field بـ Groups عبر الـ Attribute `groups` |
| Multi-Company | إدارة عدة شركات في Database واحدة |
| `company_ids` | الشركات المفعلة في Session المستخدم |
| `check_company` | Attribute تفحص اتساق شركة الـ Record المرتبط |
| Security Review | مراجعة الكود لاكتشاف ثغرات الـ Permissions |

---

## Review Questions

**1.** بعد إضافة Domain إلى Permission الأطباء، ما زال المدير يرى كل المواعيد مع أنه يتضمن Group الأطباء. لماذا؟

> [!success]- الإجابة
> لأن المدير يتضمن أيضًا Group الاستقبال، الذي يملك Permission على المواعيد دون Domain. والـ Permissions تُدمج بـ OR، فتمنحه Permission الاستقبال المطلقة الوصول إلى كل المواعيد.

**2.** كتب مطور قاعدة عزل الشركات مرتبطة بـ Group المستخدمين الداخليين `base.group_user`. ما المشكلة؟

> [!success]- الإجابة
> تصبح Permission تُدمج بـ OR مع بقية الـ Permissions، فلا تمنع أي مستخدم يملك Permission أخرى دون Domain من الوصول إلى Records كل الشركات، ولا تقيد مستخدمي الـ Portal. العزل يجب أن يكون Restriction دون Group، ليُدمج بـ AND مع كل شيء.

**3.** لماذا يُستخدم `[('appointment_id', 'access', 'write')]` لأسطر الوصفة بدل `[('appointment_id.doctor_id.user_id', '=', user.id)]`؟

> [!success]- الإجابة
> لأن الأول يربط Permission السطر بـ Permission الموعد نفسها، فإذا تغيرت الـ Access Rule الخاصة بالمواعيد، تتغير Permission الأسطر تلقائيًا. أما الثاني فيكرر الشرط، فقد يختلف عن قاعدة المواعيد عند تعديل إحداهما.

**4.** ما الفرق بين `groups` في تعريف `doctor_note` في Python، و`groups` على `<field name="doctor_note">` في الـ View؟

> [!success]- الإجابة
> الأولى تقيد الـ Field في الـ ORM: يُحذف من كل الـ Views، وترفض قراءته وكتابته عبر الـ API لمن ليس في الـ Group. والثانية تخفيه من تلك الـ View فقط، ويبقى قابلًا للقراءة عبر الـ API وفي أي View أخرى.

**5.** حاول موظف استقبال يعمل في الفرعين حجز موعد لمريض من الفرع الأول مع طبيب من الفرع الثاني. ما الذي يمنعه؟

> [!success]- الإجابة
> ‏`_check_company_auto = True` على الموعد مع `check_company=True` على `patient_id` و`doctor_id`. فيفحص Odoo عند الإنشاء أن شركة كل Record مرتبط هي شركة الموعد أو فارغة، ويرفع خطأ عند الاختلاف. وتقيد الـ Attribute نفسها قائمة الاختيار في الواجهة.

**‏6.** Method عامة في الموعد تُرجع `self.sudo().patient_id.read()` لتعرض بيانات المريض في نافذة. ما الثغرة وفق أسئلة المراجعة الأمنية؟

> [!success]- الإجابة
> تُرجع نتيجة قراءة بـ `sudo` إلى المستخدم، فتتجاوز الـ Restrictions وPermissions الـ Fields، ومنها عزل الشركات وتقييد `groups`. ولأنها عامة، يمكن استدعاؤها عبر الـ API على أي موعد يستطيع المستخدم الوصول إليه. يجب القراءة دون `sudo`، أو قصر القيم المرجعة على Fields يحق للمستخدم رؤيتها.

---

## Sources

- [Odoo 20 — Security in Odoo](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html)
- [Odoo 20 — Restrict Access to Data (Tutorial)](https://www.odoo.com/documentation/20.0/developer/tutorials/restrict_data_access.html)
- [Odoo 20 — Multi-company Guidelines](https://www.odoo.com/documentation/20.0/developer/howtos/company.html)
- [Odoo 20 — `odoo/addons/base/models/ir_access.py`](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_access.py)
- [Odoo 20 — `odoo/orm/domains.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/domains.py)

---

**Previous:** [24 Integration with Accounting](24%20Integration%20with%20Accounting.md) · [Syllabus](../SYLLABUS.md) · **Next:** [26 Scheduled and Automated Actions](26%20Scheduled%20and%20Automated%20Actions.md)
