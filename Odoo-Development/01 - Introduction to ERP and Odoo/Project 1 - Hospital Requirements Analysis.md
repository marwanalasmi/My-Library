---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 1
kind: project
status: complete
---
# Project 1 — Hospital Requirements Analysis

## Table of Contents

- [[#Overview|Overview]]
- [[#The Requirements|The Requirements]]
- [[#Part A — Fit-Gap Analysis|Part A — Fit-Gap Analysis]]
- [[#Part B — Mapping to Odoo Modules|Part B — Mapping to Odoo Modules]]
- [[#Part C — Data Model Draft|Part C — Data Model Draft]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

هذا أول مشروع في المقرر، ويُنجز بعد إتمام فصول الباب 1. لا يتضمن كتابة كود؛ هدفه تحويل Business Requirements مكتوبة بلغة الإدارة إلى تصميم قابل للتنفيذ في Odoo. هذا التصميم هو المرجع الذي ستبني عليه كل مشاريع الأبواب التالية.

| الجزء | يعتمد على |
|---|---|
| Part A — Fit-Gap Analysis | الفصل 01 |
| Part B — Mapping to Odoo Modules | الفصل 02 |
| Part C — Data Model Draft | الفصل 03 |

---

## The Requirements

وصلتك من إدارة المستشفى قائمة الـ Requirements التالية:

1. تسجيل المرضى ببياناتهم الأساسية: الاسم، ورقم الهوية، وتاريخ الميلاد، والجنس، وفصيلة الدم، والجوال، والبريد الإلكتروني.
2. تسجيل الأطباء وتخصصاتهم، مع إمكانية أن يكون للطبيب أكثر من تخصص.
3. حجز المواعيد، ومنع حجز موعدين للطبيب نفسه في وقتين متداخلين.
4. أن يرى كل طبيب مواعيده فقط.
5. تسجيل الأدوية الموصوفة في كل موعد: اسم الدواء والجرعة والمدة.
6. إصدار Invoice للمريض بعد انتهاء الموعد، وتسجيل الـ Payment.
7. إرسال بريد للمريض يذكّره بموعده قبل يوم.
8. أن يحجز المرضى مواعيدهم من موقع المستشفى.
9. تقرير شهري بعدد المواعيد في كل تخصص.
10. تعريف ضريبة القيمة المضافة على خدمات الكشف.

---

## Part A — Fit-Gap Analysis

صنّف كل Requirement في جدول بالـ Columns التالية:

| # | Requirement | التصنيف (Fit / Configuration / Customization) | التبرير |
|---|---|---|---|

ثم أجب عن سؤالين:

1. ما الـ Requirements التي تحتاج معلومات إضافية من الإدارة قبل تصنيفها نهائيًا؟ وما السؤال الذي ستطرحه بشأن كل منها؟
2. أي الـ Requirements يمكن أن يعتمد تنفيذه على Standard Module حتى لو احتاج إلى Development؟

---

## Part B — Mapping to Odoo Modules

بعد التعرف على تطبيقات Odoo في الفصل 02:

1. حدد الـ Standard Modules التي سيعتمد عليها النظام، وما الذي يقدمه كل منها للمستشفى.
2. حدد الـ Deployment Model المناسب للمستشفى (Odoo Online أو Odoo.sh أو On-premise)، وعلّل اختيارك في ضوء نتائج Part A.

---

## Part C — Data Model Draft

بعد دراسة الـ Architecture في الفصل 03:

1. حدد الـ Models التي ستُبنى من الصفر، واقترح لكل منها اسمًا تقنيًا بصيغة Odoo (مثل `hospital.patient`)، مع قائمة الـ Fields والنوع العام لكل Field (نص، تاريخ، اختيار من قائمة، علاقة بـ Model آخر).
2. ارسم الـ Relationships بين الـ Models، وحدد نوع كل علاقة (One-to-Many أو Many-to-Many).
3. حدد مجموعات المستخدمين (User Groups)، وما يستطيع كل منها قراءته وإنشاؤه وتعديله وحذفه في كل Model.

---

## Deliverables

ملف واحد باسم `docs/design.md` في الـ Repository الخاص بمشروعك، يحتوي الأجزاء الثلاثة. سيُنشأ الـ Repository في الباب 2، وحتى ذلك الحين يمكن حفظ الملف في أي مكان ونقله لاحقًا.

---

## Success Criteria

- [ ] كل Requirement من العشرة مصنف ومبرر.
- [ ] ثلاثة أسئلة إيضاح على الأقل موجهة للإدارة.
- [ ] لا يعيد التصميم بناء شيء موجود في Standard Modules، كالمستخدمين وجهات الاتصال والفواتير.
- [ ] كل Relationship محدد النوع، وموضع الـ Foreign Key فيه واضح.
- [ ] كل User Group له Permissions محددة على كل Model.

---

## Reference Solution

حاول بجدية قبل الاطلاع على الحل. لا يُشترط أن يطابقه حلك حرفيًا، المهم أن تكون قراراتك مبررة.

> [!success]- Part A
> | # | Requirement | التصنيف | التبرير |
> |---|---|---|---|
> | 1 | تسجيل المرضى | Customization | لا يوجد Model للمرضى. بيانات الاتصال (الجوال والبريد) يمكن الاعتماد فيها على Contacts، أما رقم الهوية وفصيلة الدم فخاصة بالمجال |
> | 2 | الأطباء والتخصصات | Customization | لا يوجد Model للأطباء أو التخصصات الطبية. يمكن ربط الطبيب بـ User في النظام |
> | 3 | المواعيد ومنع التعارض | Customization | الـ Model الخاص بالمواعيد وقاعدة منع التعارض كلاهما خاص بالمجال |
> | 4 | الطبيب يرى مواعيده فقط | Customization | يحتاج Permissions على مستوى الـ Record (لا الـ Model كله) على Model مخصص، وتُشرح في الفصلين 10 و25 |
> | 5 | الأدوية الموصوفة | Customization | ‏Model جديد مرتبط بالموعد |
> | 6 | الـ Invoice والـ Payment | ‏Configuration مع Customization محدود | الـ Invoicing والـ Payments من وظائف Accounting القياسية. الجزء المخصص هو إنشاء الـ Invoice من الموعد |
> | 7 | تذكير بالبريد | ‏Customization على أساس Standard | الـ Scheduled Actions (مهام دورية ينفذها النظام آليًا) والـ Email Templates متاحة في النظام، لكن ربطها بالمواعيد يحتاج Development |
> | 8 | الحجز من الموقع | ‏Customization على أساس Standard | الـ Website والـ Portal متاحان، وصفحة الحجز تحتاج Development |
> | 9 | التقرير الشهري | ‏Customization محدود | بعد بناء الـ Model الخاص بالمواعيد، تُبنى التقارير بالـ Pivot View والـ Graph View القياسيتين (واجهات جاهزة لتجميع البيانات وعرضها جداول ورسومًا بيانية) مع قليل من الكود |
> | 10 | ضريبة القيمة المضافة | Configuration | من إعدادات Accounting |
>
> **أسئلة الإيضاح:**
>
> - رقم 3: ما مدة الموعد؟ وهل هي ثابتة أم تختلف حسب الطبيب أو التخصص؟
> - رقم 6: ما سعر الكشف؟ وهل يختلف حسب الطبيب أو التخصص؟ ومن يُصدر الـ Invoice؟
> - رقم 8: هل يحتاج المريض حسابًا لتسجيل الدخول، أم يكفي Form حجز؟ وهل يُؤكَّد الحجز تلقائيًا؟
>
> **‏Requirements تعتمد على Standard Modules:** رقم 1 (Contacts)، و6 (Accounting)، و7 (Mail والـ Scheduled Actions)، و8 (Website والـ Portal)، و9 (الـ Pivot والـ Graph Views).

> [!success]- Part B
> | الـ Module | Technical Name | ما يقدمه للمستشفى |
> |---|---|---|
> | Contacts | ‏`contacts` (مبني على `base`) | بيانات الاتصال للمرضى والأطباء عبر `res.partner` |
> | Discuss / Mail | `mail` | الـ Chatter (سجل الرسائل والتعديلات أسفل كل Record) والبريد والأنشطة |
> | Invoicing | `account` | الفواتير والضرائب والمدفوعات |
> | Website | `website` | موقع المستشفى وصفحة الحجز |
> | Portal | `portal` | دخول المرضى لرؤية مواعيدهم |
>
> **الـ Deployment Model:** Odoo.sh أو On-premise. يُستبعد Odoo Online لأن معظم الـ Requirements تحتاج Customization، وOdoo Online لا يقبل Custom Modules. والاختيار بين الاثنين يعتمد على رغبة المستشفى في إدارة الـ Servers بنفسه، وعلى أي اشتراطات تنظيمية لحفظ البيانات الطبية داخل البلد.

> [!success]- Part C
> **الـ Models:**
>
> | الـ Model | الـ Fields |
> |---|---|
> | `hospital.patient` | الاسم (نص)، رقم الهوية (نص، فريد)، تاريخ الميلاد (تاريخ)، الجنس (اختيار)، فصيلة الدم (اختيار)، جهة الاتصال (علاقة بـ `res.partner`) |
> | `hospital.specialty` | الاسم (نص) |
> | `hospital.doctor` | المستخدم (علاقة بـ `res.users`)، التخصصات (علاقة بـ `hospital.specialty`) |
> | `hospital.appointment` | المريض، الطبيب، وقت البداية (تاريخ ووقت)، المدة (رقم)، الحالة (اختيار)، ملاحظات الطبيب (نص طويل)، الفاتورة (علاقة بـ `account.move`، الـ Model الذي يخزن الفواتير في Accounting) |
> | `hospital.prescription.line` | الموعد، اسم الدواء، الجرعة، المدة |
>
> الجوال والبريد غير موجودين في `hospital.patient` لأنهما في `res.partner`.
>
> **الـ Relationships:**
>
> ```mermaid
> erDiagram
>     HOSPITAL_PATIENT ||--o{ HOSPITAL_APPOINTMENT : "patient_id"
>     HOSPITAL_DOCTOR ||--o{ HOSPITAL_APPOINTMENT : "doctor_id"
>     HOSPITAL_DOCTOR }o--o{ HOSPITAL_SPECIALTY : "specialty_ids"
>     HOSPITAL_APPOINTMENT ||--o{ HOSPITAL_PRESCRIPTION_LINE : "appointment_id"
> ```
>
> - ‏Patient ← Appointment: One-to-Many، والـ Foreign Key `patient_id` في `hospital.appointment`.
> - ‏Doctor ← Appointment: One-to-Many، والـ Foreign Key `doctor_id` في `hospital.appointment`.
> - ‏Doctor ↔ Specialty: Many-to-Many، عبر Table وسيط.
> - ‏Appointment ← Prescription Line: One-to-Many، والـ Foreign Key `appointment_id` في `hospital.prescription.line`.
>
> **الـ User Groups:**
>
> | الـ Group | Patient | Appointment | Prescription Line | Doctor / Specialty |
> |---|---|---|---|---|
> | Receptionist | Read, Create, Write | Read, Create, Write | Read | Read |
> | Doctor | ‏Read (مرضاه فقط) | ‏Read, Write (مواعيده فقط) | ‏Full (في مواعيده فقط) | Read |
> | Manager | Full | Full | Full | Full |
> | ‏Portal (المريض) | ‏Read (الـ Record الخاص به فقط) | مواعيده فقط، والحجز عبر صفحة في البوابة تتحقق من البيانات ثم تُنشئ الموعد نيابةً عنه (الفصل 27) | — | Read |

---

**Previous:** [03 Odoo Architecture](03%20Odoo%20Architecture.md) · [Syllabus](../SYLLABUS.md) · **Next:** [04 Development Environment](../02%20-%20Development%20Environment/04%20Development%20Environment.md)
