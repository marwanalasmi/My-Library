---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 7
kind: chapter
status: complete
---
# 28 External APIs

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#الـ APIs الخارجية في Odoo|الـ APIs الخارجية في Odoo]]
- [[#External JSON-2 API|External JSON-2 API]]
- [[#API Keys|API Keys]]
- [[#الـ Request والـ Response|الـ Request والـ Response]]
- [[#ما يمكن استدعاؤه|ما يمكن استدعاؤه]]
- [[#Transactions|Transactions]]
- ‏[[#‏Client بلغة Python|Client بلغة Python]]
- [[#تصميم الـ Model لخدمة التكامل|تصميم الـ Model لخدمة التكامل]]
- ‏[[#‏XML-RPC وJSON-RPC|XML-RPC وJSON-RPC]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

لا يعمل نظام ERP معزولًا. فالمستشفى قد يملك تطبيقًا للهاتف يحجز منه المرضى، أو مركز اتصال يحجز المواعيد هاتفيًا من نظامه الخاص، أو نظام مختبر يحتاج إلى معرفة مواعيد اليوم. وكلها تحتاج إلى قراءة بيانات Odoo وكتابتها من خارجه.

يعرض هذا الفصل الـ **External API** في Odoo 20، وهو الواجهة التي تتيح لأي نظام خارجي استدعاء Methods الـ Models عبر HTTP. ويعرض طريقة الـ Authentication بـ API Keys، وما يمكن استدعاؤه وما لا يمكن، ثم يبني Client بلغة Python يتكامل مع نظام المستشفى.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يميز بين الـ External API في Odoo 20 والواجهات السابقة التي أُعلن إيقافها.
2. ينشئ API Key لمستخدم مخصص للتكامل، ويحدد الـ Permissions الخاصة به.
3. يستدعي Methods الـ Models عبر الـ JSON-2 API، ويعالج أخطاءه.
4. يصمم Methods في الـ Model تخدم التكامل في Transaction واحدة.
5. يكتب Client خارجيًا بلغة Python للقراءة والإنشاء وتنفيذ الإجراءات.

---

## الـ APIs الخارجية في Odoo

| الواجهة | العناوين | الحالة في Odoo 20 |
|---|---|---|
| External JSON-2 API | `/json/2/<model>/<method>` | الواجهة المعتمدة |
| ‏XML-RPC وJSON-RPC | ‏`/xmlrpc` و`/xmlrpc/2` و`/jsonrpc` | مهملة، ومقرر إزالتها |
| Custom Controllers | ‏Routes يعرّفها المطور (الفصل 27) | لأي حاجة خاصة |

ويعتمد هذا الفصل الـ JSON-2 API، ويعرض الواجهات القديمة في قسم مستقل، لأن المطور سيصادفها في الأنظمة والـ Libraries القائمة.

> [!NOTE]
> ينص التوثيق الرسمي على أن الوصول إلى البيانات عبر الـ External API غير متاح في خطط Odoo Online من نوع One App Free وStandard. ولا يمس ذلك الـ On-premise الذي يعمل عليه المقرر.

---

## External JSON-2 API

يتيح الـ **JSON-2 API** استدعاء أي Method عامة في أي Model بـ Request HTTP واحد:

```text
POST /json/2/<model>/<method>
```

ويوفره الـ Module المسمى `rpc`، الذي يُثبَّت تلقائيًا. ويعرض الـ Module المسمى `api_doc`، المثبت تلقائيًا أيضًا، لمن سجّل دخوله إلى الـ Database من المتصفح، توثيقًا لما فيها من Models وMethods على الصفحة `/doc`، لأن الـ Models والـ Fields تختلف بحسب الـ Modules المثبتة، كما شرح الفصل 03.

---

## API Keys

يُصادَق على Requests الـ JSON-2 API بـ **API Key** يمثل مستخدمًا في Odoo، فتُنفذ الـ Requests بـ Permissions هذا المستخدم.

**إنشاء الـ Key:** من قائمة المستخدم، **Preferences ‣ Account Security ‣ New API Key**، مع وصف ومدة صلاحية. ويُنشئ المستخدم الـ Key لحسابه هو، بعد إعادة إدخال كلمة مروره. ويُعرض الـ Key مرة واحدة عند إنشائه، ولا يمكن استعادته بعدها. وتُحدد أقصى مدة للـ Key بالـ Field المسمى **API Keys maximum duration days** في الـ Groups، وقيمته الافتراضية 90 يومًا للمستخدمين العاديين، ولا يُستثنى منه إلا مديرو النظام. فيجب تجديد Keys الأنظمة المتكاملة دوريًا.

**مستخدم التكامل:** لا يُنشأ Key النظام الخارجي على حساب شخص، بل على مستخدم مخصص للتكامل، يُمنح من الـ Groups ما يحتاجه التكامل فقط. فمستخدم مركز الاتصال يحتاج Permissions موظف الاستقبال، لا Permissions المدير. وبذلك:

- يُطبق الـ ORM على النظام الخارجي القواعد نفسها التي تطبق على المستخدمين، كما شرح الفصل 03.
- يُعرف في الـ Chatter والـ Audit Trail ما أنشأه النظام الخارجي.
- لا يتأثر التكامل بمغادرة موظف أو تغيير كلمة مروره.

> [!CAUTION]
> الـ API Key يمنح Permissions المستخدم كاملة. فلا يُكتب في كود الـ Client أو يُرفع إلى Git، بل يُقرأ من Environment Variable أو من مخزن أسرار، كما يُعامل `odoo.conf` في الفصل 05.

---

## الـ Request والـ Response

### الـ Headers

| الـ Header | القيمة |
|---|---|
| `Authorization` | ‏`bearer` متبوعًا بالـ API Key |
| `Content-Type` | `application/json` |
| `X-Odoo-Database` | اسم الـ Database، عندما يخدم الـ Server عدة Databases |
| `User-Agent` | اسم النظام المتكامل، ليُعرف في الـ Logs |

### جسم الـ Request

JSON Object يحتوي Parameters الـ Method **بأسمائها**، وKeys محجوزين:

| الـ Key | المحتوى |
|---|---|
| `ids` | IDs الـ Records التي تُستدعى عليها الـ Method، ويُترك فارغًا للـ Methods المعلَّمة بـ `@api.model` |
| `context` | الـ Context، كاللغة |
| بقية الـ Keys | Parameters الـ Method بأسمائها |

```json
{
  "domain": [["state", "=", "confirmed"]],
  "fields": ["name", "start", "patient_id"],
  "context": {"lang": "ar_001"}
}
```

لا يدعم الـ JSON-2 API الـ Parameters الموضعية؛ كل Parameter يُمرر باسمه كما في تعريف الـ Method في Python.

### الـ Response

| الحالة | المحتوى |
|---|---|
| `200` | القيمة التي أرجعتها الـ Method بصيغة JSON. والـ Recordsets تُحول إلى Lists من الـ IDs |
| `401` | ‏API Key غير صالح |
| `403` | نقص Permission (`AccessError`)، ومنه محاولة استدعاء Method خاصة |
| `404` | الـ Model أو الـ Method غير موجود، أو الـ Record المحدد في `ids` غير موجود (`MissingError`) |
| `422` | Parameters لا تطابق تعريف الـ Method، أو كسر Constraint أو قاعدة عمل (`ValidationError` و`UserError`) |
| `500` | خطأ غير متوقع في الكود |

وفي حالة الخطأ يحتوي الجسم Object يتضمن اسم الـ Exception في `name`، ورسالته في `message`. فكسر Constraint التعارض يُرجع `odoo.exceptions.ValidationError` برسالة الـ Constraint نفسها التي يراها المستخدم في الواجهة.

---

## ما يمكن استدعاؤه

يرفض الـ JSON-2 API، بالحالة `403`، استدعاء أي Method **غير عامة**: الـ Methods التي يبدأ اسمها بشرطة سفلية، أو المعلَّمة بـ `@api.private`. وهذا ما قصده الفصل 13 بفصل الـ Methods الداخلية عن العامة.

| المتاح | أمثلة |
|---|---|
| ‏Methods الـ ORM العامة | ‏`search` و`search_read` و`read` و`create` و`write` و`unlink` و`search_count` |
| ‏Methods العمل العامة | ‏`action_confirm` و`action_cancel` في الموعد |
| ‏Methods الـ Model المعلَّمة بـ `@api.model` | تُستدعى دون `ids` |

| غير المتاح | السبب |
|---|---|
| `_cron_send_reminders` | تبدأ بشرطة سفلية |
| `_check_doctor_availability` | تبدأ بشرطة سفلية |
| `_prepare_invoice_values` | تبدأ بشرطة سفلية |

وتخضع كل استدعاءات الـ Methods العامة للـ Permissions وللـ Constraints ولقواعد الانتقال، لأنها تمر بالكود نفسه الذي يمر به الضغط على زر في الواجهة.

---

## Transactions

يُنفذ كل Request إلى الـ JSON-2 API في **Transaction مستقلة**، ولا يمكن جمع عدة Requests في Transaction واحدة. ويترتب على ذلك أن تسلسل الـ Requests التالي:

1. ‏`create` لموعد جديد.
2. ‏`action_confirm` على الموعد.

قد ينجح أوله ويفشل ثانيه، فيبقى الموعد مسودة. وفي العمليات التي يجب أن تتم كاملة أو لا تتم، يوصي التوثيق الرسمي بأحد حلين: استدعاء Method واحدة تنفذ العمل كله، أو إضافة Method بهذه الصفة في Custom Module.

---

## ‏Client بلغة Python

يستخدم هذا المثال الـ Library `requests` لاستدعاء الـ API من نظام خارجي:

**`integrations/hospital_api_client.py`**

```python
import os

import requests

BASE_URL = os.environ["ODOO_URL"].rstrip("/") + "/json/2"
API_KEY = os.environ["ODOO_API_KEY"]
DATABASE = os.environ.get("ODOO_DB")


class OdooError(Exception):
    pass


def call(model, method, **params):
    headers = {
        "Authorization": f"bearer {API_KEY}",
        "Content-Type": "application/json; charset=utf-8",
        "User-Agent": "hospital-call-center/1.0",
    }
    if DATABASE:
        headers["X-Odoo-Database"] = DATABASE
    response = requests.post(f"{BASE_URL}/{model}/{method}", headers=headers, json=params, timeout=30)
    if response.status_code != 200:
        error = response.json()
        raise OdooError(f"{error.get('name')}: {error.get('message')}")
    return response.json()


if __name__ == "__main__":
    tomorrow = call(
        "hospital.appointment", "search_read",
        domain=[["state", "=", "confirmed"], ["start", ">=", "today +1d"], ["start", "<", "today +2d"]],
        fields=["name", "start", "patient_id", "doctor_id"],
    )
    for appointment in tomorrow:
        print(appointment["name"], appointment["start"], appointment["patient_id"][1])
```

تُقرأ بيانات الاتصال من Environment Variables، فلا يحتوي الكود أي سر. ويُشغَّل الـ Client من جذر الـ Repository بعد تعيينها، والـ Library `requests` مثبتة في الـ `.venv` ضمن `odoo/requirements.txt`:

```bash
export ODOO_URL=http://localhost:8069
export ODOO_DB=hospital_dev
export ODOO_API_KEY=...   # the key shown once at creation
.venv/bin/python integrations/hospital_api_client.py
```

 وتُرجع `search_read` قيمة الـ Many2one زوجًا من الـ ID والاسم، كما يظهر في `patient_id[1]`.

---

## تصميم الـ Model لخدمة التكامل

يحتاج مركز الاتصال إلى حجز موعد مؤكد لمريض يُعرف برقم هويته. وتنفيذ ذلك بالـ Methods القائمة يحتاج أربعة Requests: البحث عن المريض، والبحث عن الطبيب، وإنشاء الموعد، وتأكيده. وهي أربع Transactions مستقلة، قد يتوقف التسلسل بينها.

والحل Method عامة واحدة في الـ Model تنفذ العملية كلها:

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافة)

```python
    @api.model
    def book_for_national_id(self, national_id, doctor_id, start):
        """Book and confirm an appointment for an existing patient.

        Intended for external integrations: runs in a single transaction.
        ``start`` is expected in UTC. Returns the reference of the appointment.
        """
        patient = self.env["hospital.patient"].search([("national_id", "=", national_id)], limit=1)
        if not patient:
            raise UserError(self.env._("No patient with National ID %s.", national_id))
        appointment = self.create({
            "patient_id": patient.id,
            "doctor_id": doctor_id,
            "start": start,
        })
        appointment.action_confirm()
        return appointment.name
```

وتستخدم `UserError` المستوردة في الملف منذ الفصل 18. ويستدعيها الـ Client بـ Request واحد، مثلًا داخل الـ Block `if __name__ == "__main__":` (والقيمتان `national_id` و`doctor_id` من بيانات الـ Database المحلية):

```python
reference = call(
    "hospital.appointment", "book_for_national_id",
    national_id="1012345678", doctor_id=3, start="2026-12-10 07:00:00",
)
```

قرارات التصميم:

- **‏`@api.model`:** لا تتعلق الـ Method بـ Records قائمة، فتُستدعى دون `ids`.
- **دون `sudo`:** تعمل بـ Permissions مستخدم التكامل، فإذا لم يملك Permission إنشاء المواعيد تُرفض.
- **تمر بالـ Constraints:** Constraint التعارض وقواعد الانتقال تُطبق كما في الواجهة، فإذا كان الطبيب محجوزًا يُرجع الـ API خطأ `ValidationError` ولا يُنشأ شيء.
- **تُرجع قيمة بسيطة:** الرقم المرجعي، بدل Recordset يتحول إلى ID لا يفيد النظام الخارجي كثيرًا.
- **‏`start` بتوقيت UTC:** يُمرر كما يُخزن، والمسؤولية على الـ Client في التحويل، ويُوثق ذلك في تعليق الـ Method.

---

## ‏XML-RPC وJSON-RPC

قبل Odoo 19 كانت الواجهة الخارجية الأساسية هي XML-RPC على `/xmlrpc/2`، وما يقابلها بـ JSON-RPC على `/jsonrpc`. ويُستخدم فيها نمط مختلف: يُستدعى `execute_kw` بالـ Parameters بالترتيب: اسم الـ Database، وID المستخدم، وكلمة المرور أو الـ API Key، واسم الـ Model، واسم الـ Method، ثم List الـ Parameters الموضعية.

وينص التوثيق الرسمي لـ Odoo 20 على أن هذه الواجهات مهملة، وأن الخدمة المسماة `db` فيها أُزيلت في Odoo 20، وأن خدمتي `common` و`object` مقرر إزالتهما في Odoo 22. فلا تُستخدم في أي تكامل جديد، وتُرحَّل التكاملات القائمة إلى الـ JSON-2 API.

---

## تطبيق على المستشفى

1. **مستخدم التكامل:** أنشئ مستخدمًا باسم `Call Center Integration` في الـ Group المسمى `hospital.group_hospital_receptionist`، وعيّن له كلمة مرور، ثم سجّل الدخول به وأنشئ API Key من Preferences بمدة لا تتجاوز الحد الذي تسمح به Groups هذا المستخدم.
2. **الـ Method:** أضف `book_for_national_id` إلى الموعد.
3. **الـ Client:** أنشئ `integrations/hospital_api_client.py` في الـ Repository، خارج `custom-addons`، لأنه ليس جزءًا من أي Module، بل برنامج خارجي يمثل النظام المتكامل.
4. **التحقق:** نفّذ من الـ Client حجزًا ناجحًا، ثم حجزًا في وقت محجوز، وتحقق من أن الثاني يُرجع خطأ `ValidationError` دون إنشاء موعد، ومن أن الأول يظهر في الـ Chatter منشأً من مستخدم التكامل.

---

## Summary

- الـ JSON-2 API هو الواجهة الخارجية المعتمدة في Odoo 20، على `POST /json/2/<model>/<method>`.
- يُصادق على الـ Request بـ API Key يمثل مستخدمًا، ويُنشأ لمستخدم تكامل مخصص بأقل الـ Permissions اللازمة، ويُجدد قبل انتهاء مدته (90 يومًا على الأكثر افتراضيًا).
- تُمرر الـ Parameters بأسمائها في جسم JSON، مع `ids` و`context`، وتُرجع الـ Recordsets Lists من الـ IDs.
- لا يمكن استدعاء الـ Methods الخاصة، وتخضع العامة للـ Permissions والـ Constraints كالواجهة.
- كل Request Transaction مستقلة، فتُجمع العمليات المترابطة في Method واحدة في الـ Model.
- ‏XML-RPC وJSON-RPC مهملتان ومقرر إزالتهما، ولا تُستخدمان في التكاملات الجديدة.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| External API | واجهة تتيح للأنظمة الخارجية استدعاء Methods الـ Models |
| JSON-2 API | الـ External API المعتمد في Odoo 20 |
| API Key | Key يمثل مستخدمًا في Requests الـ API |
| Bearer Authentication | الـ Authentication بـ Key في الـ Header `Authorization` |
| Integration User | مستخدم مخصص لنظام خارجي بـ Permissions محددة |
| Public Method | ‏Method يمكن استدعاؤها من خارج الـ Server |
| XML-RPC | الواجهة الخارجية السابقة، المهملة في Odoo 20 |
| Client | البرنامج الخارجي الذي يستدعي الـ API |

---

## Review Questions

**1.** لماذا يُنشأ API Key مركز الاتصال على مستخدم مخصص للتكامل بدل حساب مدير النظام؟

> [!success]- الإجابة
> لأن الـ Key يمنح Permissions المستخدم كاملة. حساب المدير يمنح النظام الخارجي Permissions تزيد كثيرًا على حاجته، ويجعل تسريب الـ Key كارثيًا، ويخلط ما يفعله النظام بما يفعله المدير في الـ Audit Trail. أما المستخدم المخصص فيملك ما يحتاجه التكامل فقط، ويُعرف أثره بوضوح.

**2.** استدعى نظام خارجي `/json/2/hospital.appointment/_cron_send_reminders`. ما النتيجة؟ ولماذا؟

> [!success]- الإجابة
> يُرفض الـ Request بحالة `403` وخطأ `AccessError`، لأن الـ Method تبدأ بشرطة سفلية، والـ JSON-2 API لا يتيح إلا الـ Methods العامة.

**3.** أرسل Client الـ Request `create` لموعد ثم `action_confirm` عليه في Requests اثنين، فنجح الأول وفشل الثاني لانقطاع الشبكة. ما حالة البيانات؟ وكيف يُمنع ذلك؟

> [!success]- الإجابة
> يبقى الموعد مسودة، لأن كل Request Transaction مستقلة. ويُمنع ذلك بـ Method واحدة في الـ Model تُنشئ الموعد وتؤكده في Transaction واحدة، كـ `book_for_national_id`.

**4.** ما الذي يُرجعه الـ API لاستدعاء `search` على المواعيد؟

> [!success]- الإجابة
> List بـ IDs المواعيد، لأن `search` تُرجع Recordset، والـ JSON-2 API يحول الـ Recordsets إلى Lists من الـ IDs.

**5.** وجدت Library تكامل قائمة تستخدم `/xmlrpc/2/object` و`execute_kw`. هل تُبنى عليها تكاملات جديدة مع Odoo 20؟

> [!success]- الإجابة
> لا. هذه الواجهة مهملة في Odoo 20، ومقرر إزالة خدمة `object` في Odoo 22. تُبنى التكاملات الجديدة على الـ JSON-2 API، وتُرحَّل القائمة إليه.

**6.** لماذا لا تستخدم `book_for_national_id` الـ `sudo`؟

> [!success]- الإجابة
> لأنها تُستدعى من نظام خارجي بـ Permissions مستخدم التكامل، ويجب أن تخضع لها. استخدام `sudo` يجعل أي مستخدم يملك API Key، مهما كانت الـ Permissions الخاصة به، قادرًا على إنشاء مواعيد وتأكيدها.

---

## Sources

- [Odoo 20 — External JSON-2 API](https://www.odoo.com/documentation/20.0/developer/reference/external_api.html)
- [Odoo 20 — External RPC API (Deprecated)](https://www.odoo.com/documentation/20.0/developer/reference/external_rpc_api.html)
- [Odoo 20 — `addons/rpc/controllers/json2.py`](https://github.com/odoo/odoo/blob/20.0/addons/rpc/controllers/json2.py)
- [Requests — Python HTTP Library](https://requests.readthedocs.io/)

---

**Previous:** [27 HTTP Controllers and Portal](27%20HTTP%20Controllers%20and%20Portal.md) · [Syllabus](../SYLLABUS.md) · **Next:** [29 OWL and the Web Framework](29%20OWL%20and%20the%20Web%20Framework.md)
