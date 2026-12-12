---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 7
kind: chapter
status: complete
---
# 27 HTTP Controllers and Portal

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Controllers|Controllers]]
- [[#Routes|Routes]]
- [[#Request|Request]]
- [[#Responses|Responses]]
- [[#Portal|Portal]]
- ‏[[#‏Portal Users وصلاحياتهم|Portal Users وصلاحياتهم]]
- [[#أمن الـ Controllers|أمن الـ Controllers]]
- [[#الـ Module المسمى hospital_portal|الـ Module المسمى hospital_portal]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

كل ما بُني حتى الآن يستخدمه موظفو المستشفى عبر الواجهة الخلفية. لكن Project 1 حدد Requirement لمستخدمين من خارج المؤسسة: أن يرى المرضى مواعيدهم ويحجزوا مواعيد جديدة من موقع المستشفى.

يعرض هذا الفصل طبقة الـ HTTP في Odoo: الـ **Controllers** التي تستقبل طلبات المتصفح على عناوين محددة وتُرجع صفحات أو بيانات. ثم يعرض الـ **Portal**، وهو الواجهة التي يوفرها Odoo للعملاء والمستخدمين الخارجيين، ويبني عليه بوابة المرضى. ويحتاج هذا الفصل إلى أساسيات HTTP وHTML، وهما من المتطلبات المرحلية في الفصل 00.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب Controller بـ Routes تستقبل طلبات `GET` و`POST` وتُرجع صفحات أو JSON.
2. يختار طريقة الـ Authentication المناسبة لكل Route.
3. يضيف صفحات إلى الـ Portal، ويعرض فيها سجلات المستخدم وحده.
4. يمنح Portal Users صلاحيات مقيدة بسجلاتهم.
5. يراجع Controller لاكتشاف الثغرات الشائعة في معالجة مدخلات المستخدم.

---

## Controllers

الـ **Controller** Class يرث من `odoo.http.Controller`، وتُعلَّم Methods الخاصة به بالـ Decorator المسمى `route`، الذي يربط كل Method بعنوان URL:

```python
from odoo import http
from odoo.http import request


class HospitalController(http.Controller):

    @http.route("/hospital/doctors", type="http", auth="public", website=False)
    def doctors(self):
        doctors = request.env["hospital.doctor"].sudo().search([])
        names = ", ".join(doctors.mapped("name"))
        return f"Our doctors: {names}"
```

تُوضع الـ Controllers في مجلد `controllers/` في الـ Module، وتُستورد في `__init__.py` كما تُستورد الـ Models. ويُحمّلها الـ Server عند التشغيل، فيحتاج تعديلها إلى إعادة التشغيل كأي كود Python.

---

## Routes

| المعامل | القيم | الوظيفة |
|---|---|---|
| المعامل الأول | نص أو قائمة نصوص | عنوان أو عناوين الـ Route، ويقبل متغيرات مثل `/my/appointments/<int:appointment_id>` |
| `type` | ‏`http` أو `jsonrpc` | ‏`http` لصفحات ونماذج HTML، و`jsonrpc` لطلبات JSON-RPC من JavaScript |
| `auth` | ‏`user` أو `public` أو `bearer` أو `none` | من يستطيع الوصول وبأي هوية |
| `methods` | قائمة مثل `["GET", "POST"]` | طرق HTTP المقبولة، والافتراضي كلها |
| `csrf` | ‏`True` أو `False` | التحقق من CSRF Token، ومفعّل افتراضيًا لطلبات `http` |
| `website` | ‏`True` أو `False` | تشغيل الطلب في سياق الموقع، ويحتاجه عرض قوالب الـ Portal |

### `auth`

| القيمة | المعنى |
|---|---|
| `user` | يجب أن يكون المستخدم مسجل الدخول، ويُنفذ الطلب بصلاحياته، ويُحوَّل غير المسجل إلى صفحة الدخول |
| `public` | يُنفذ الطلب بصلاحيات المستخدم المسجل إن وُجد، وإلا بصلاحيات المستخدم العام `Public User` |
| `bearer` | يُعرف المستخدم من API Key في الترويسة `Authorization`، ويُستخدم للتكامل مع أنظمة خارجية (الفصل 28) |
| `none` | لا مستخدم ولا Database، ويُستخدم داخل الـ Framework نفسه |

> [!NOTE]
> كان الـ Type `jsonrpc` يُكتب `json` قبل الإصدار `saas-18.1`. ويقبل Odoo 20 الصيغة القديمة مع تسجيل تحذير بأنها مهملة.

---

## Request

يتيح الكائن `request` من `odoo.http` بيانات الطلب الحالي داخل الـ Controller:

| الخاصية | المحتوى |
|---|---|
| `request.env` | الـ Environment الخاص بالمستخدم الحالي، ويُستخدم كما يُستخدم `self.env` في الـ Models |
| `request.params` | معاملات الطلب من الـ URL والنموذج |
| `request.httprequest` | الطلب الأصلي، بترويساته وطريقته |
| `request.session` | الجلسة |
| `request.csrf_token()` | توليد CSRF Token للنماذج |

وتُمرَّر معاملات الطلب أيضًا إلى الـ Method معاملات مسماة، فالنموذج الذي يرسل `doctor_id` يصل في معامل بالاسم نفسه، مثل `doctor_id=None`، أو ضمن `**kw` إن لم يُعرَّف له معامل.

> [!IMPORTANT]
> الكائن `request` متاح في الـ Controllers فقط. وقد أُزيل الاعتماد عليه من كود الـ Models في الإصدار `saas-19.4`، فلا يُستورد في `models/`، وتُمرر البيانات التي يحتاجها الـ Model من الـ Controller معاملات صريحة.

---

## Responses

| ما تُرجعه الـ Method | النتيجة |
|---|---|
| نص | صفحة HTML بالنص |
| `request.render("module.template", values)` | صفحة من قالب QWeb |
| `request.redirect("/path")` | إعادة توجيه |
| ‏`dict` أو `list` في Route من نوع `jsonrpc` | استجابة JSON |
| `request.not_found()` | صفحة 404 |

وتُكتب قوالب صفحات الـ Portal بـ QWeb الذي عرضه الفصل 21، وتستخدم Classes من Bootstrap.

---

## Portal

الـ **Portal** واجهة يوفرها الـ Module المسمى `portal` للمستخدمين الخارجيين: العملاء والموردين والمرضى. يصلون إليها على `/my` بحسابات من نوع Portal، فيرون سجلاتهم الخاصة: فواتيرهم، وطلباتهم، ومواعيدهم، دون الوصول إلى الواجهة الخلفية.

ويوفر الـ Module المسمى `portal` مكونات تبني عليها الـ Modules الأخرى صفحاتها:

| المكون | الوظيفة |
|---|---|
| `CustomerPortal` | ‏Controller الـ Portal، ويُوسَّع بالـ Inheritance لإضافة صفحات وعدادات |
| `portal.portal_layout` | القالب العام لصفحات الـ Portal |
| `portal.portal_searchbar` | شريط العنوان والبحث في صفحات القوائم |
| `portal.portal_table` | جدول بتنسيق الـ Portal |
| `portal.entry` | بطاقات الصفحة الرئيسية `/my`، وتُعرَّف سجلاتٍ في ملفات البيانات |

### بطاقة الصفحة الرئيسية

تُضاف بطاقة إلى `/my` في Odoo 20 بسجل من الـ Model المسمى `portal.entry`:

```xml
<record id="portal_entry_appointments" model="portal.entry">
    <field name="name">Appointments</field>
    <field name="description">View and book your appointments</field>
    <field name="url">/my/appointments</field>
    <field name="placeholder_count">appointment_count</field>
    <field name="sequence" eval="40"/>
</record>
```

ويُحسب العدد الذي يظهر على البطاقة بتوسيع `_prepare_portal_counter_values` في الـ Controller:

```python
from odoo.addons.portal.controllers.portal import CustomerPortal


class HospitalPortal(CustomerPortal):

    def _prepare_portal_counter_values(self, counter):
        if counter == "appointment_count":
            return "hospital.appointment", self._appointments_domain(), "read"
        return super()._prepare_portal_counter_values(counter)
```

تُرجع الـ Method الـ Model، والـ Domain، ومستوى الصلاحية المطلوب. ويستدعي الـ Portal العداد بصلاحيات المستخدم، فلا يُحتسب إلا ما يستطيع قراءته.

> [!NOTE]
> كانت بطاقات الصفحة الرئيسية في الإصدارات السابقة تُضاف بتوسيع القالب `portal.portal_my_home` بـ XPath. وأصبحت في Odoo 20 سجلات `portal.entry`، فيستطيع المستخدم إخفاءها أو ترتيبها من الواجهة.

---

## ‏Portal Users وصلاحياتهم

الـ **Portal User** مستخدم في الـ Group المسمى `base.group_portal`، المتنافي مع `base.group_user` كما ذكر الفصل 10. ويُمنح الحساب من الـ Contact، بالإجراء **Grant portal access** في قائمة Actions، فيُرسل إليه بريد دعوة لتعيين كلمة المرور.

ويرتبط الـ Portal User بـ Contact، هو `user.partner_id`. ولأن كل مريض مرتبط بـ Contact منذ الفصل 18، يُعرف المريض المقابل للمستخدم بالـ Contact نفسه. وتُبنى صلاحياته على ذلك:

```csv
access_hospital_appointment_portal,hospital.appointment portal,hospital.appointment,base.group_portal,r,"[('patient_id.partner_id', '=', user.partner_id.id)]"
access_hospital_patient_portal,hospital.patient portal,hospital.patient,base.group_portal,r,"[('partner_id', '=', user.partner_id.id)]"
```

يقرأ الـ Portal User مواعيده وملفه فقط، ولا يملك صلاحية إنشاء أو تعديل أي سجل. وإنشاء الحجز من البوابة يتم في الـ Controller، كما يأتي.

---

## أمن الـ Controllers

الـ Controller هو الحد الفاصل بين النظام والإنترنت، وكل ما يصله من المتصفح مدخلات يتحكم فيها المستخدم بالكامل: المعاملات، ومعرفات السجلات في الـ URL، وحتى الـ Fields المخفية في النماذج. ويترتب على ذلك قواعد:

- **لا يُوثق بأي معرف يرسله المستخدم.** الـ URL `/my/appointments/42` قد يُعدَّل إلى `/my/appointments/43`. ولذلك يُقرأ السجل بـ `request.env` دون `sudo`، فتطبق الصلاحيات، ويُعالج الرفض.
- **لا تُؤخذ الهوية من المدخلات.** المريض الذي يُحجز له يُحدَّد من `request.env.user.partner_id`، لا من Field في النموذج يمكن تغييره.
- **‏`sudo` بعد التحقق فقط.** إذا احتاج الـ Controller إلى `sudo` لإنشاء سجل لا يملك المستخدم صلاحية إنشائه، يُتحقق قبله من كل مدخل، ويُحصر في العملية نفسها، كما شرح الفصل 15.
- **‏CSRF Token في كل نموذج `POST`.** يحمي من مواقع خارجية تُرسل طلبات باسم مستخدم مسجل الدخول. ويُفعَّل التحقق افتراضيًا في Routes من نوع `http`.
- **التحويل بالمعاملات لا بالنصوص.** تُحوَّل المعاملات إلى أنواعها، كـ `int()` للمعرفات، وتُعالج أخطاء التحويل.

---

## الـ Module المسمى hospital_portal

تُبنى البوابة في Integration Module مستقل، بالنمط الذي عرضه الفصل 24، فيبقى `hospital` قابلًا للتثبيت دون `portal`.

**`custom-addons/hospital_portal/__manifest__.py`**

```python
{
    "name": "Hospital Patient Portal",
    "summary": "Patients view and book appointments from the portal",
    "version": "20.0.1.0.0",
    "category": "Services",
    "author": "Your Name",
    "website": "https://github.com/your-account/odoo-hospital",
    "license": "LGPL-3",
    "depends": ["hospital", "portal"],
    "data": [
        "security/ir.access.csv",
        "data/portal_entry_data.xml",
        "views/hospital_portal_templates.xml",
    ],
    "auto_install": True,
}
```

ويُستورد الـ Controller من ملفي `__init__.py`:

**`custom-addons/hospital_portal/__init__.py`**

```python
from . import controllers
```

**`custom-addons/hospital_portal/controllers/__init__.py`**

```python
from . import portal
```

### الـ Controller

**`custom-addons/hospital_portal/controllers/portal.py`**

```python
from datetime import datetime

from odoo import http
from odoo.exceptions import AccessError, MissingError, ValidationError
from odoo.fields import Domain
from odoo.http import request

from odoo.addons.portal.controllers.portal import CustomerPortal


class HospitalPortal(CustomerPortal):

    def _appointments_domain(self):
        return Domain("patient_id.partner_id", "=", request.env.user.partner_id.id)

    def _prepare_portal_counter_values(self, counter):
        if counter == "appointment_count":
            return "hospital.appointment", self._appointments_domain(), "read"
        return super()._prepare_portal_counter_values(counter)

    @http.route("/my/appointments", type="http", auth="user", website=True)
    def portal_my_appointments(self, **kw):
        appointments = request.env["hospital.appointment"].search(
            self._appointments_domain(), order="start desc",
        )
        values = self._prepare_portal_layout_values()
        values.update({"appointments": appointments, "page_name": "appointments"})
        return request.render("hospital_portal.portal_my_appointments", values)

    @http.route("/my/appointments/<int:appointment_id>", type="http", auth="user", website=True)
    def portal_appointment_detail(self, appointment_id, **kw):
        try:
            appointment = request.env["hospital.appointment"].browse(appointment_id)
            appointment.check_access("read")
        except (AccessError, MissingError):
            return request.redirect("/my")
        values = self._prepare_portal_layout_values()
        values.update({"appointment": appointment, "page_name": "appointment"})
        return request.render("hospital_portal.portal_appointment_detail", values)

    @http.route("/my/appointments/new", type="http", auth="user", website=True, methods=["GET"])
    def portal_appointment_new(self, **kw):
        doctors = request.env["hospital.doctor"].sudo().search(
            [("company_id", "=", request.env.company.id)],
        )
        values = self._prepare_portal_layout_values()
        values.update({
            "doctors": [{"id": d.id, "name": d.name} for d in doctors],
            "error": kw.get("error"),
            "page_name": "appointment_new",
        })
        return request.render("hospital_portal.portal_appointment_new", values)

    @http.route("/my/appointments/new", type="http", auth="user", website=True, methods=["POST"])
    def portal_appointment_create(self, doctor_id=None, start=None, **kw):
        patient = request.env["hospital.patient"].search(
            [("partner_id", "=", request.env.user.partner_id.id)], limit=1,
        )
        if not patient:
            return request.redirect("/my/appointments/new?error=no_patient")
        try:
            doctor = request.env["hospital.doctor"].sudo().browse(int(doctor_id)).exists()
            start_dt = datetime.strptime(start, "%Y-%m-%dT%H:%M")
        except (TypeError, ValueError):
            return request.redirect("/my/appointments/new?error=invalid")
        if not doctor or doctor.company_id != request.env.company or start_dt <= datetime.now():
            return request.redirect("/my/appointments/new?error=invalid")

        try:
            appointment = request.env["hospital.appointment"].sudo().create({
                "patient_id": patient.id,
                "doctor_id": doctor.id,
                "start": start_dt,
            })
        except ValidationError:
            return request.redirect("/my/appointments/new?error=unavailable")
        return request.redirect(f"/my/appointments/{appointment.id}")
```

قرارات التصميم في الـ Controller:

- **الهوية من الجلسة:** يُحدد المريض بالبحث عن `request.env.user.partner_id` بصلاحيات المستخدم، فلا يستطيع حجز موعد لمريض آخر بأي تعديل في النموذج.
- **قائمة الأطباء بـ `sudo` محصورة:** لا يملك الـ Portal User صلاحية قراءة الأطباء، فيُقرأون بـ `sudo`، ولا يُمرر إلى القالب إلا الاسم والمعرف، تطبيقًا لقواعد الفصل 15. ولأن `sudo` يتجاوز أيضًا Restriction الشركات التي بناها الفصل 25، يُضاف شرط الشركة إلى البحث صراحةً، ويُتحقق منه مرة أخرى عند الحجز.
- **التحقق قبل `sudo` في الإنشاء:** يُحول المعرف والتاريخ إلى نوعيهما ويُتحقق من وجود الطبيب ومن أن الموعد في المستقبل، ثم يُنشأ الموعد بـ `sudo` لأن الـ Portal User لا يملك صلاحية الإنشاء.
- **قيد التعارض يعمل:** الإنشاء بـ `sudo` يتجاوز الصلاحيات لا القيود، فيرفض قيد الفصل 17 الحجز في وقت محجوز، ويُحوَّل المستخدم برسالة.
- **الموعد مسودة:** يُنشأ بالحالة الافتراضية، ويؤكده موظف الاستقبال، فيصل المريض بريد التأكيد الذي بناه الفصل 23.
- **قراءة التفاصيل بصلاحيات المستخدم:** تُقرأ صفحة الموعد دون `sudo`، فإذا عدّل المستخدم المعرف في الـ URL إلى موعد ليس له، يرفض الـ ORM ويُحوَّل.

> [!NOTE]
> يُفسَّر الوقت المدخل في النموذج هنا بتوقيت UTC تبسيطًا. أما في نظام فعلي فيُحوَّل من المنطقة الزمنية للمريض إلى UTC قبل الإنشاء، كما شرح الفصل 15.

### القوالب

**`custom-addons/hospital_portal/views/hospital_portal_templates.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="portal_my_appointments" name="My Appointments">
        <t t-call="portal.portal_layout">
            <t t-call="portal.portal_searchbar" title.translate="Appointments"/>
            <a href="/my/appointments/new" class="btn btn-primary my-3">Book an appointment</a>
            <t t-if="appointments" t-call="portal.portal_table">
                <thead>
                    <tr>
                        <th>Reference</th>
                        <th>Date</th>
                        <th>Doctor</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    <tr t-foreach="appointments" t-as="appointment">
                        <td><a t-attf-href="/my/appointments/{{ appointment.id }}" t-out="appointment.name"/></td>
                        <td><span t-field="appointment.start"/></td>
                        <td><span t-field="appointment.doctor_id"/></td>
                        <td><span t-field="appointment.state"/></td>
                    </tr>
                </tbody>
            </t>
            <p t-else="" class="mt-3">You have no appointments yet.</p>
        </t>
    </template>

    <template id="portal_appointment_detail" name="Appointment">
        <t t-call="portal.portal_layout">
            <h3 class="mt-3"><span t-field="appointment.name"/></h3>
            <p>
                <strong>Doctor:</strong> <span t-field="appointment.doctor_id"/><br/>
                <strong>Date:</strong> <span t-field="appointment.start"/><br/>
                <strong>Status:</strong> <span t-field="appointment.state"/>
            </p>
        </t>
    </template>

    <template id="portal_appointment_new" name="Book an Appointment">
        <t t-call="portal.portal_layout">
            <h3 class="mt-3">Book an appointment</h3>
            <div t-if="error == 'unavailable'" class="alert alert-warning">
                The doctor is not available at this time. Please choose another time.
            </div>
            <div t-elif="error" class="alert alert-danger">
                Please check the information you entered.
            </div>
            <form action="/my/appointments/new" method="post" class="mt-3">
                <input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>
                <div class="mb-3">
                    <label class="form-label" for="doctor_id">Doctor</label>
                    <select name="doctor_id" id="doctor_id" class="form-select" required="required">
                        <option t-foreach="doctors" t-as="doctor" t-att-value="doctor['id']" t-out="doctor['name']"/>
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label" for="start">Date and time</label>
                    <input type="datetime-local" name="start" id="start" class="form-control" required="required"/>
                </div>
                <button type="submit" class="btn btn-primary">Book</button>
            </form>
        </t>
    </template>
</odoo>
```

وتكتمل الـ Module بملفين ذكرهما الـ Manifest:

- **‏`custom-addons/hospital_portal/data/portal_entry_data.xml`:** سجل `portal.entry` المعروض في قسم Portal، داخل وسم `<odoo noupdate="1">`، فلا تُلغى تعديلات المستخدم على البطاقة عند تحديث الـ Module.
- **‏`custom-addons/hospital_portal/security/ir.access.csv`:** السطران المعروضان في قسم Portal Users، يسبقهما سطر العناوين `id,name,model_id,group_id/id,operation,domain`.

ثم تُثبَّت الـ Module بالأمر `-i hospital_portal` كما في الفصل 07، ويُنشأ مريض مرتبط بـ Contact يُمنح Portal Access لتجربة الصفحات.

![Portal Appointments](../assets/screenshots/27-http-controllers-and-portal-1.png)

*الشكل 27.1: صفحة `/my/appointments` في البوابة.*

![Portal Booking Form](../assets/screenshots/27-http-controllers-and-portal-2.png)

*الشكل 27.2: نموذج حجز موعد من البوابة.*

---

## Summary

- الـ Controller يربط عناوين URL بـ Methods بالـ Decorator المسمى `route`، ويُحمَّل عند تشغيل الـ Server.
- ‏`type` يحدد طبيعة الطلب: `http` للصفحات و`jsonrpc` لطلبات JSON-RPC، و`auth` يحدد الهوية: `user` أو `public` أو `bearer`.
- ‏`request.env` هو Environment المستخدم الحالي، و`request` لا يُستخدم في كود الـ Models منذ `saas-19.4`.
- الـ Portal واجهة المستخدمين الخارجيين على `/my`، وتُضاف بطاقاتها في Odoo 20 بسجلات `portal.entry`.
- يرتبط الـ Portal User بـ Contact، وتُبنى صلاحياته بـ Domains على `user.partner_id`.
- كل مدخلات الـ Controller غير موثوقة: تُطبق الصلاحيات على المعرفات، وتُؤخذ الهوية من الجلسة، ويُتحقق قبل `sudo`، ويُستخدم CSRF Token.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Controller | ‏Class يستقبل طلبات HTTP على Routes محددة |
| Route | عنوان URL مرتبط بـ Method في Controller |
| `auth` | طريقة تحديد هوية المستخدم في الـ Route |
| `request` | كائن الطلب الحالي في الـ Controller |
| Portal | واجهة المستخدمين الخارجيين على `/my` |
| Portal User | مستخدم في الـ Group المسمى `base.group_portal` |
| `portal.entry` | بطاقة في الصفحة الرئيسية للـ Portal |
| Portal Counter | عدد يظهر على بطاقة الـ Portal |
| CSRF | هجوم يرسل طلبات باسم مستخدم مسجل الدخول من موقع آخر |
| CSRF Token | قيمة سرية في النموذج تثبت أن الطلب صادر من الموقع نفسه |

---

## Review Questions

**1.** ما الفرق بين `auth="user"` و`auth="public"` عند فتح الـ Route من متصفح غير مسجل الدخول؟

> [!success]- الإجابة
> مع `user` يُحوَّل المتصفح إلى صفحة تسجيل الدخول ولا تُنفذ الـ Method. ومع `public` تُنفذ الـ Method بصلاحيات المستخدم العام `Public User`.

**2.** لماذا لا يحتوي نموذج الحجز Field مخفيًا بمعرف المريض، مع أنه يسهّل على الـ Controller معرفة المريض؟

> [!success]- الإجابة
> لأن كل ما في النموذج يتحكم فيه المستخدم، فيستطيع تغيير المعرف وحجز موعد باسم مريض آخر. يُحدد المريض من الجلسة عبر `request.env.user.partner_id`.

**3.** عدّل مريض الـ URL من `/my/appointments/42` إلى `/my/appointments/43`، وهو موعد مريض آخر. ما الذي يمنعه من رؤيته؟

> [!success]- الإجابة
> يُقرأ الموعد بـ `request.env` دون `sudo`، فيطبق الـ ORM صلاحيات الـ Portal التي تقصر القراءة على مواعيد المستخدم. فيرفع `check_access` استثناء `AccessError`، ويُحوَّل المستخدم إلى `/my`.

**4.** يُنشأ الموعد في الـ Controller بـ `sudo`. لماذا لا يتيح ذلك للمريض حجز موعد في وقت محجوز للطبيب؟

> [!success]- الإجابة
> لأن `sudo` يتجاوز الصلاحيات، لا القيود. وقيد التعارض في الـ Model يُفحص عند كل إنشاء، فيرفع `ValidationError`، ويعالجه الـ Controller بإعادة المستخدم برسالة.

**5.** ما الثغرة إذا أُضيف إلى الـ Route الخاص بالحجز `csrf=False`؟

> [!success]- الإجابة
> يستطيع موقع خارجي أن يتضمن نموذجًا يرسل طلبًا إلى `/my/appointments/new`، فإذا زاره مريض مسجل الدخول في المستشفى، يُحجز باسمه موعد دون علمه. الـ CSRF Token يمنع ذلك بإثبات أن الطلب صادر من صفحات الموقع نفسه.

**6.** نقل مطور مثالًا يستخدم `@http.route(..., type="json")` إلى Odoo 20. هل يعمل؟

> [!success]- الإجابة
> يعمل، لأن Odoo 20 يقبل `json` اسمًا مهملًا للـ Type `jsonrpc`، لكنه يسجل تحذيرًا. والأصح تحديثه إلى `type="jsonrpc"`.

---

## Sources

- [Odoo 20 — Web Controllers](https://www.odoo.com/documentation/20.0/developer/reference/backend/http.html)
- [Odoo 20 — `odoo/http/routing_map.py`](https://github.com/odoo/odoo/blob/20.0/odoo/http/routing_map.py)
- [Odoo 20 — `addons/portal/controllers/portal.py`](https://github.com/odoo/odoo/blob/20.0/addons/portal/controllers/portal.py)
- [Odoo 20 — `addons/sale/controllers/portal.py`](https://github.com/odoo/odoo/blob/20.0/addons/sale/controllers/portal.py)
- [OWASP — Cross Site Request Forgery](https://owasp.org/www-community/attacks/csrf)

---

**Previous:** [Project 6 - Billing and Access Control](../06%20-%20Extension%20Integration%20and%20Security/Project%206%20-%20Billing%20and%20Access%20Control.md) · [Syllabus](../SYLLABUS.md) · **Next:** [28 External APIs](28%20External%20APIs.md)
