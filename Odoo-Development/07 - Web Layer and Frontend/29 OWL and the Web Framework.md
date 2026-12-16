---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 7
kind: chapter
status: complete
---
# 29 OWL and the Web Framework

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#متى يحتاج المطور إلى JavaScript|متى يحتاج المطور إلى JavaScript]]
- [[#OWL|OWL]]
- [[#Components|Components]]
- [[#Reactive State|Reactive State]]
- [[#Lifecycle Hooks|Lifecycle Hooks]]
- [[#Templates|Templates]]
- [[#Assets|Assets]]
- [[#Services|Services]]
- [[#Registries|Registries]]
- [[#Client Action|Client Action]]
- [[#Field Widget|Field Widget]]
- ‏[[#‏Debugging الـ Frontend|Debugging الـ Frontend]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

ذكر الفصل 03 أن الواجهات في Odoo معرّفة كبيانات في XML، يحولها الـ Web Client إلى شاشات تفاعلية، وأن مطور Odoo يبني معظم الواجهات دون JavaScript. وقد بنت الفصول السابقة كل واجهات المستشفى بهذه الطريقة.

يعرض هذا الفصل الحالات القليلة التي تحتاج JavaScript، وأدواتها: الـ Framework المسمى **OWL** الذي بُني به الـ Web Client، وطريقة إضافة Components جديدة إليه عبر الـ **Registries** واستخدام الـ **Services**. ويحتاج هذا الفصل إلى JavaScript الحديثة (ES6+)، وهي من المتطلبات المرحلية في الفصل 00.

> [!IMPORTANT]
> يستخدم Odoo 20 الإصدار الثالث من OWL، ويختلف في واجهاته الأساسية عن الإصدار الثاني الذي استخدمته Odoo من الإصدار 14 إلى 19. فإدارة الحالة تتم بـ `proxy` بدل `useState`، وتُعلَن الـ Props بـ `useProps`، وتُكتب الـ Expressions في الـ Templates بـ `this.` صراحة. وأغلب الأمثلة المنشورة حتى الآن مكتوبة بالإصدار الثاني، فيُراعى ذلك عند الرجوع إليها.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يحدد الحالات التي تحتاج Component بـ JavaScript، ويميزها عما تكفيه الـ Views.
2. يكتب OWL Component بـ Template وحالة تفاعلية وLifecycle Hooks.
3. يضيف ملفات الـ Frontend إلى الـ Assets في الـ Manifest.
4. يستخدم الـ Services، ومنها ORM، لجلب البيانات من الـ Server.
5. يسجل Client Action وField Widget في الـ Registries ويستخدمهما من XML.

---

## متى يحتاج المطور إلى JavaScript

| الحاجة | الحل |
|---|---|
| شاشة بيانات بأي ترتيب للـ Fields | ‏Views في XML |
| تحليل البيانات | ‏Pivot وGraph |
| تغيير عرض Field بطريقة لا يوفرها أي Widget قائم | ‏Field Widget بـ OWL |
| شاشة كاملة لا تتبع بنية الـ Views، كلوحة معلومات | ‏Client Action بـ OWL |
| تعديل سلوك Component قائم في الـ Web Client | ‏Patching (يُذكر في نهاية الفصل) |

والقاعدة أن JavaScript يُكتب عندما لا يكفي ما سبق، لأن كل Component مخصص كود يحتاج إلى صيانة واختبار مع كل Upgrade، كما يحتاج أي Customization، وفق ما قرره الفصل 01.

---

## OWL

**‏OWL** (Odoo Web Library) Framework لبناء واجهات المستخدم بـ Components، طورته Odoo S.A. وبنت به الـ Web Client كله. ويتبع أفكارًا مشتركة مع أطر عمل مثل React وVue: الواجهة شجرة من الـ Components، ولكل Component حالة وTemplate، وتُعاد رسمه تلقائيًا عندما تتغير حالته.

وتُكتب ملفات JavaScript في Odoo بصيغة **ES Modules**: يستورد كل ملف ما يحتاجه بـ `import`، ويصدّر ما يقدمه بـ `export`. وتُستورد أجزاء الـ Framework بـ Paths تبدأ بـ `@odoo/owl` للـ Library و`@web/...` لملفات الـ Module المسمى `web`.

---

## Components

الـ **Component** Class يرث من `Component`، ويحدد الـ Template الخاص به في الـ Attribute الثابتة `template`:

```javascript
import { Component, proxy } from "@odoo/owl";

export class Counter extends Component {
    static template = "hospital.Counter";

    setup() {
        this.state = proxy({ value: 0 });
    }

    increment() {
        this.state.value++;
    }
}
```

تُنفذ الـ Method المسماة `setup` عند إنشاء الـ Component، وفيها تُعرَّف الحالة وتُستدعى الـ Hooks. ولا يُستخدم `constructor` في OWL Components.

### Props

الـ **Props** قيم يمررها الـ Component الأب إلى الابن، وتُعلَن في OWL 3 بالـ Hook المسمى `useProps` مع وصف لأنواعها:

```javascript
import { Component, t, useProps } from "@odoo/owl";

export class PatientCard extends Component {
    static template = "hospital.PatientCard";
    props = useProps({
        name: t.string(),
        age: t.number().optional(),
    });
}
```

ويتحقق OWL في وضع الـ Debug من أن القيم الممررة تطابق الأنواع المعلنة، فيكشف أخطاء التمرير مبكرًا.

---

## Reactive State

تجعل الـ Function `proxy` الـ Object **تفاعليًا**: أي تعديل على خصائصه يعيد رسم الـ Components التي قرأتها. ففي مثال العداد، يعيد تعديل `this.state.value` رسم الـ Template تلقائيًا دون أي استدعاء إضافي.

وتوفر OWL 3 أيضًا `signal` لقيمة تفاعلية منفردة، و`computed` لقيمة مشتقة من قيم تفاعلية أخرى، بمعنى قريب من الـ Computed Fields في Python. ويكفي `proxy` لمعظم Components هذا الفصل.

---

## Lifecycle Hooks

| الـ Hook | وقت التنفيذ | الاستخدام |
|---|---|---|
| `onWillStart` | قبل الرسم الأول، ويقبل Function `async` | جلب البيانات الأولية من الـ Server |
| `onMounted` | بعد إضافة الـ Component إلى الصفحة | التعامل مع Elements الصفحة مباشرة |
| `onWillUnmount` | قبل إزالة الـ Component | تنظيف المؤقتات والمستمعين |
| `useEffect` | عند تغير القيم التفاعلية التي يقرؤها | مزامنة قيمة مع أخرى |

```javascript
// imports: onWillStart from "@odoo/owl", useService from "@web/core/utils/hooks"
setup() {
    this.orm = useService("orm");
    onWillStart(async () => {
        this.doctors = await this.orm.searchRead("hospital.doctor", [], ["name"]);
    });
}
```

ينتظر OWL انتهاء `onWillStart` قبل أن يرسم الـ Component، فتكون البيانات متاحة في الـ Template من أول رسم.

---

## Templates

تُكتب Templates الـ Components بـ QWeb الذي عرضه الفصل 21، في ملفات XML داخل `static/src/`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="hospital.Counter">
        <div class="p-3">
            <span class="fs-4" t-out="this.state.value"/>
            <button class="btn btn-primary ms-2" t-on-click="() => this.increment()">+1</button>
        </div>
    </t>
</templates>
```

| الصيغة | الوظيفة |
|---|---|
| `t-name` | اسم الـ Template، ويطابق `static template` في الـ Component |
| `this.` | الإشارة إلى Attributes الـ Component وMethods الخاصة به في الـ Expressions |
| `t-on-click` | ربط Event بـ Function |
| `<OtherComponent prop="..."/>` | استخدام Component آخر، بعد إعلانه في `static components` |

ويُعرف الـ Template بالاسم، لذلك يبدأ اسمه عرفًا باسم الـ Module متبوعًا باسم الـ Component.

---

## Assets

لا تُحمَّل ملفات JavaScript وXML وSCSS من الـ Module في المتصفح إلا إذا أُضيفت إلى **Asset Bundle** في الـ Manifest:

**‏`custom-addons/hospital/__manifest__.py`** (الإضافة)

```python
"assets": {
    "web.assets_backend": [
        "hospital/static/src/**/*.js",
        "hospital/static/src/**/*.xml",
    ],
},
```

يختار النمط `**/*.js` كل ملفات JavaScript داخل `static/src/` ومجلداتها الفرعية. ولا يُكتب نمط لا يطابق أي ملف، كـ `**/*.scss` في Module لا يحتوي SCSS، لأن Odoo يسجل تحذيرًا في الـ Logs عن كل نمط لا يطابق شيئًا.

| الـ Bundle | يُحمَّل في |
|---|---|
| `web.assets_backend` | الـ Backend |
| `web.assets_frontend` | صفحات الموقع والـ Portal |
| `web.assets_unit_tests` | Tests الـ Frontend (الفصل 30) |

وتُجمع ملفات الـ Bundle وتُضغط وتُخزن مؤقتًا. ولذلك يُفعَّل وضع `?debug=assets` الذي ذكره الفصل 06 أثناء تطوير الـ Frontend، فتُحمَّل الملفات منفصلة دون ضغط. ويحتاج إضافة ملف جديد إلى الـ Bundle إلى تحديث الـ Module، أما تعديل ملف قائم فيكفيه إعادة تحميل الصفحة في وضع `debug=assets`.

---

## Services

الـ **Service** Object مشترك يوفر وظيفة للـ Components كلها، ويُحصل عليه في `setup` بالـ Hook المسمى `useService`:

| الـ Service | الوظيفة |
|---|---|
| `orm` | استدعاء Methods الـ Models على الـ Server |
| `action` | تنفيذ Actions، كفتح شاشة |
| `notification` | إظهار إشعار للمستخدم |
| `dialog` | فتح نافذة منبثقة |
| `user` | بيانات المستخدم الحالي |

ويوفر الـ Service المسمى `orm` Methods تقابل Methods الـ ORM في Python:

```javascript
await this.orm.searchRead("hospital.appointment", [["state", "=", "confirmed"]], ["name", "start"]);
await this.orm.searchCount("hospital.patient", []);
await this.orm.write("hospital.appointment", [5], { priority: "1" });
await this.orm.call("hospital.appointment", "get_dashboard_data", [], {});
```

وكل استدعاء منها Request JSON-RPC إلى الـ Route المسمى `/web/dataset/call_kw` الذي عرضه الفصل 03، فيخضع للـ Permissions والـ Constraints كأي عملية أخرى. وتُستخدم `call` لاستدعاء Method عامة في الـ Model، وهو الأسلوب المفضل عندما تحتاج الواجهة بيانات مجمعة، فيحسبها الـ Server في Request واحد.

---

## Registries

الـ **Registry** قائمة مفتوحة يضيف إليها كل Module ما يقدمه، ويقرأ منها الـ Web Client. وبها يضيف المطور Components جديدة دون تعديل كود الـ Web Client:

| الفئة | المحتوى |
|---|---|
| `actions` | الـ Client Actions، بأسمائها |
| `fields` | الـ Field Widgets، بأسمائها التي تُكتب في `widget="..."` |
| `views` | أنواع الـ Views |
| `services` | الـ Services |

```javascript
import { registry } from "@web/core/registry";

registry.category("actions").add("hospital.dashboard", HospitalDashboard);
```

---

## Client Action

الـ **Client Action** شاشة كاملة يرسمها OWL Component بدل View. ويُعرّف بـ Record `ir.actions.client` يحدد اسم الـ Component في الـ Registry بالـ Field المسمى `tag`.

يبني هذا القسم لوحة معلومات لمدير المستشفى، تعرض مواعيد اليوم بحسب الحالة، وعدد مواعيد كل طبيب.

### البيانات من الـ Server

تحسب الأرقام Method واحدة في الـ Model، فتُرسل إلى المتصفح النتيجة المجمعة فقط:

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافة)

```python
    @api.model
    @api.readonly
    def get_dashboard_data(self):
        today = [("start", ">=", "today"), ("start", "<", "today +1d")]
        by_state = self._read_group(today, ["state"], ["__count"])
        by_doctor = self._read_group(today + [("state", "!=", "cancelled")], ["doctor_id"], ["__count"])
        state_labels = dict(self._fields["state"]._description_selection(self.env))
        return {
            "states": [{"label": state_labels[state], "count": count} for state, count in by_state],
            "doctors": [{"name": doctor.name, "count": count} for doctor, count in by_doctor],
        }
```

يُعلَّم الـ Method بـ `@api.readonly`، فيمكن تنفيذه على Database Replica للقراءة فقط عند توفرها، لأنه لا يعدل البيانات. وتُرجع الأسماء المقروءة للحالات بلغة المستخدم من تعريف الـ Selection.

### الـ Component

**`custom-addons/hospital/static/src/dashboard/hospital_dashboard.js`**

```javascript
import { Component, onWillStart, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export class HospitalDashboard extends Component {
    static template = "hospital.Dashboard";
    props = useProps(standardActionServiceProps);

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = proxy({ states: [], doctors: [] });
        onWillStart(() => this.load());
    }

    async load() {
        const data = await this.orm.call("hospital.appointment", "get_dashboard_data", [], {});
        Object.assign(this.state, data);
    }

    openTodayAppointments() {
        this.action.doAction("hospital.hospital_appointment_action", {
            additionalContext: { search_default_filter_today: 1 },
        });
    }
}

registry.category("actions").add("hospital.dashboard", HospitalDashboard);
```

**`custom-addons/hospital/static/src/dashboard/hospital_dashboard.xml`**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="hospital.Dashboard">
        <div class="o_hospital_dashboard container py-4">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h2>Today</h2>
                <button class="btn btn-secondary" t-on-click="() => this.load()">Refresh</button>
            </div>
            <div class="row g-3 mb-4">
                <div class="col" t-foreach="this.state.states" t-as="item" t-key="item.label">
                    <div class="card text-center p-3" role="button" t-on-click="() => this.openTodayAppointments()">
                        <div class="fs-2 fw-bold" t-out="item.count"/>
                        <div class="text-muted" t-out="item.label"/>
                    </div>
                </div>
            </div>
            <h4>Appointments per doctor</h4>
            <table class="table">
                <tbody>
                    <tr t-foreach="this.state.doctors" t-as="doctor" t-key="doctor.name">
                        <td t-out="doctor.name"/>
                        <td class="text-end" t-out="doctor.count"/>
                    </tr>
                </tbody>
            </table>
        </div>
    </t>
</templates>
```

يُطلب `t-key` في `t-foreach` داخل OWL Templates، ليتعرف الـ Framework على كل Element عند إعادة الرسم.

ويعلن الـ Component Props بـ `standardActionServiceProps`، وهي الـ Props التي يمررها الـ Action Service إلى كل Client Action، ومنها `action` الذي يحمل Record الـ Action نفسه. ولا يستخدمها هذا الـ Component، لكن إعلانها مطلوب لأن OWL يتحقق من الـ Props الممررة. ويفتح `openTodayAppointments` الـ Action الخاص بالمواعيد مع تفعيل الـ Filter المسمى `filter_today` في الـ Search View، عبر الـ Key `search_default_filter_today` في الـ Context.

### الـ Action والـ Menu

يُضاف الـ Action إلى ملف Views المواعيد، والـ Menu إلى ملف الـ Menus، ويُحمَّل الأول قبل الثاني في قائمة `data` في الـ Manifest، لأن الـ Menu يشير إلى الـ Action بمعرفه:

**‏`custom-addons/hospital/views/hospital_appointment_views.xml`** (الإضافة)

```xml
<record id="hospital_dashboard_action" model="ir.actions.client">
    <field name="name">Dashboard</field>
    <field name="tag">hospital.dashboard</field>
</record>
```

**‏`custom-addons/hospital/views/hospital_menus.xml`** (الإضافة)

```xml
<menuitem id="hospital_menu_dashboard"
          name="Dashboard"
          parent="hospital_menu_root"
          action="hospital_dashboard_action"
          sequence="1"
          groups="group_hospital_manager"/>
```

![Hospital Dashboard](../assets/screenshots/29-owl-and-the-web-framework-1.png)

*الشكل 29.1: لوحة المعلومات في تطبيق Hospital.*

---

## Field Widget

الـ **Field Widget** Component يعرض قيمة Field داخل الـ Views. ويتلقى من الـ View الـ Props القياسية: الـ Record `record`، واسم الـ Field `name`، و`readonly`. وتُقرأ قيمته من `this.props.record.data[this.props.name]`.

يبني هذا القسم Widget يعرض فصيلة الدم Tag ملونًا، فتظهر الفصائل السالبة، وهي الأندر، بلون مميز:

**`custom-addons/hospital/static/src/blood_type/blood_type_field.js`**

```javascript
import { Component, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class BloodTypeField extends Component {
    static template = "hospital.BloodTypeField";
    props = useProps(standardFieldProps);

    get value() {
        return this.props.record.data[this.props.name];
    }

    get isNegative() {
        return Boolean(this.value) && this.value.endsWith("-");
    }
}

registry.category("fields").add("hospital_blood_type", {
    component: BloodTypeField,
    supportedTypes: ["selection"],
});
```

**`custom-addons/hospital/static/src/blood_type/blood_type_field.xml`**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="hospital.BloodTypeField">
        <span t-if="this.value"
              t-attf-class="badge rounded-pill {{ this.isNegative ? 'text-bg-danger' : 'text-bg-secondary' }}"
              t-out="this.value.toUpperCase()"/>
    </t>
</templates>
```

ويُستخدم في الـ Views باسمه في الـ Registry. ففي الـ List View الخاص بالمرضى، يُستبدل سطر `blood_type` الذي أضافه الفصل 11 بالسطر التالي:

**‏`custom-addons/hospital/views/hospital_patient_views.xml`** (داخل `<list>`، بدل السطر الموجود)

```xml
<field name="blood_type" widget="hospital_blood_type" optional="hide"/>
```

وفي Form المريض، داخل الـ Group `medical`، يُضاف الـ Widget إلى سطر `blood_type` الموجود:

```xml
<field name="blood_type" widget="hospital_blood_type"/>
```

يعرض هذا الـ Widget القيمة للقراءة فقط. ولتحريرها يحتاج الـ Component إلى استدعاء `this.props.record.update({ [this.props.name]: newValue })`، كما تفعل الـ Widgets القياسية.

### Patching

يتيح Odoo تعديل سلوك Component قائم في الـ Web Client دون استبداله، بالـ Function `patch` من `@web/core/utils/patch`، وهو ما يقابل الـ Inheritance في Python. ويُستخدم بحذر، لأنه يعتمد على البنية الداخلية للـ Component، فيتأثر بتغييرها بين الإصدارات أكثر من أي أداة أخرى.

---

## ‏Debugging الـ Frontend

- **وضع `?debug=assets`:** يحمّل الملفات غير مضغوطة بأسمائها الأصلية، فتظهر في Developer Tools في المتصفح، ويمكن وضع Breakpoints فيها.
- **‏Console المتصفح:** تظهر فيه أخطاء JavaScript وأخطاء الـ Templates، ومنها أخطاء الـ Props التي لا تطابق المعلن.
- **تبويب Network:** يعرض Requests `call_kw` بالـ Parameters والـ Responses الخاصة بها، فيتضح ما أرسله الـ Component وما أرجعه الـ Server.
- **الـ Logs:** أخطاء الـ Methods المستدعاة من الـ Component تظهر في الـ Logs على الـ Server، كما شرح الفصل 05.

---

## Summary

- يُكتب JavaScript في Odoo عندما لا تكفي الـ Views والـ Widgets القائمة، لأن كل Component مخصص كود يُصان مع الـ Upgrades.
- يستخدم Odoo 20 الإصدار الثالث من OWL: `proxy` للحالة، و`useProps` للـ Props، و`this.` في الـ Templates.
- يُعرَّف الـ Component بـ `setup` وTemplate QWeb، ويجلب بياناته في `onWillStart`.
- تُضاف ملفات الواجهة إلى `web.assets_backend` في الـ Key `assets` في الـ Manifest.
- الـ Services توفر وظائف مشتركة، و`orm` يستدعي Methods الـ Models ويخضع للـ Permissions.
- الـ Registries تتيح إضافة Client Actions وField Widgets دون تعديل الـ Web Client.
- تُحسب البيانات المجمعة في Method على الـ Server، ويعرضها الـ Component.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| OWL | الـ Framework الذي بُني به الـ Web Client في Odoo |
| Component | وحدة واجهة بحالة وTemplate |
| Props | قيم يمررها الـ Component الأب إلى الابن |
| Reactive State | حالة تعيد رسم الـ Component عند تغيرها، وتُنشأ بـ `proxy` |
| Lifecycle Hook | Function تُنفذ في مرحلة محددة من حياة الـ Component |
| Asset Bundle | مجموعة ملفات واجهة تُحمَّل معًا في المتصفح |
| Service | Object مشترك يوفر وظيفة للـ Components |
| Registry | قائمة مفتوحة يضيف إليها كل Module الـ Components الخاصة به |
| Client Action | شاشة يرسمها OWL Component (`ir.actions.client`) |
| Field Widget | Component يعرض قيمة Field في الـ Views |
| Patch | تعديل سلوك Component قائم دون استبداله |

---

## Review Questions

**1.** طلبت الإدارة عرض عمر المريض في القائمة بلون أحمر لمن تجاوز 65 عامًا. هل يحتاج ذلك Field Widget بـ OWL؟

> [!success]- الإجابة
> لا. يكفي `decoration-danger="age >= 65"` على الـ Column في الـ List View، كما عرض الفصل 19. الـ Widget المخصص يُكتب عندما لا يوفر Odoo طريقة عرض مناسبة.

**2.** نقل مطور Component من مثال لـ Odoo 17 يستخدم `this.state = useState({...})`، فلم يعمل في Odoo 20. ما السبب؟

> [!success]- الإجابة
> ‏Odoo 20 يستخدم OWL 3، والحالة التفاعلية فيه تُنشأ بـ `proxy`. والمثال مكتوب بواجهة OWL 2. يُستبدل `useState` بـ `proxy`، وتُراجع بقية الفروق، كإعلان الـ Props بـ `useProps` واستخدام `this.` في الـ Templates.

**3.** أضاف مطور ملف `blood_type_field.js` إلى `static/src/` وأعاد تحميل الصفحة، فلم يتعرف الـ View على `widget="hospital_blood_type"`. ما الذي ينقص؟

> [!success]- الإجابة
> إضافة الملف إلى Asset Bundle في الـ Manifest، كـ `web.assets_backend`، ثم تحديث الـ Module. فالملفات خارج الـ Bundle لا تُحمَّل في المتصفح، فلا يُسجَّل الـ Widget في الـ Registry.

**4.** لماذا تحسب لوحة المعلومات أرقامها في Method على الـ Server، بدل جلب المواعيد بـ `searchRead` وعدّها في JavaScript؟

> [!success]- الإجابة
> لأن التجميع في الـ Database بـ `_read_group` يُرسل إلى المتصفح أرقامًا قليلة بدل كل الـ Records، فيكون أسرع ويخفف الحمل على الشبكة. ويبقى منطق الحساب في Python، حيث يُختبر ويُعاد استخدامه.

**5.** يستطيع موظف الاستقبال رؤية لوحة المعلومات إذا فتح الـ Action برابطه المباشر، مع أن الـ Menu مقيد بالمدير. هل تُكشف له بيانات لا يحق له رؤيتها؟

> [!success]- الإجابة
> لا. تستدعي اللوحة `get_dashboard_data` بـ Permissions المستخدم، دون `sudo`، فلا تحسب إلا المواعيد التي يحق له قراءتها. وإذا كانت الأرقام نفسها مما لا يحق له رؤيته، يُضاف فحص Group في الـ Method.

**6.** ما وظيفة `t-key` في `t-foreach` داخل OWL Templates؟

> [!success]- الإجابة
> تحدد ID فريدًا لكل Element في الـ List، فيتعرف OWL على الـ Elements عند إعادة الرسم، ويحدّث الـ Variable منها فقط بدل إعادة بناء الـ List كلها.

---

## Sources

- [Odoo 20 — Web Framework Overview](https://www.odoo.com/documentation/20.0/developer/reference/frontend/framework_overview.html)
- [Odoo 20 — Owl Components](https://www.odoo.com/documentation/20.0/developer/reference/frontend/owl_components.html)
- [Odoo 20 — Registries](https://www.odoo.com/documentation/20.0/developer/reference/frontend/registries.html)
- [Odoo 20 — Services](https://www.odoo.com/documentation/20.0/developer/reference/frontend/services.html)
- [Odoo 20 — Assets](https://www.odoo.com/documentation/20.0/developer/reference/frontend/assets.html)
- [Odoo 20 — `addons/web/static/src/views/fields`](https://github.com/odoo/odoo/tree/20.0/addons/web/static/src/views/fields)
- [OWL — GitHub Repository](https://github.com/odoo/owl)

---

**Previous:** [28 External APIs](28%20External%20APIs.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 7 - Patient Portal and Dashboard](Project%207%20-%20Patient%20Portal%20and%20Dashboard.md)
