---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 1
kind: chapter
status: active
---
# 00 Course Overview

## Table of Contents

- [[#Course Description|Course Description]]
- [[#Prerequisites|Prerequisites]]
- [[#Learning Outcomes|Learning Outcomes]]
- [[#Course Structure|Course Structure]]
- [[#The Applied Project|The Applied Project]]
- [[#How Each Chapter Is Organized|How Each Chapter Is Organized]]
- [[#Environment and Versions|Environment and Versions]]
- [[#Readiness Check|Readiness Check]]
- [[#Sources|Sources]]

---

## Course Description

يتناول هذا المقرر تطوير التطبيقات على منصة **Odoo 20 Community**. يبدأ من المفاهيم التي تقوم عليها أنظمة ERP، ثم ينتقل إلى الـ Architecture الخاصة بـ Odoo والـ Framework الذي يعمل عليه، وينتهي ببناء Modules متكاملة واختبارها ونشرها في بيئة Production.

لا يفترض المقرر معرفة سابقة بـ Odoo أو بأنظمة ERP، لكنه يفترض أن القارئ يمتلك أساسًا برمجيًا ويستطيع قراءة كود Python وكتابته. التفاصيل في قسم Prerequisites أدناه.

يعتمد المقرر على التطبيق المستمر: يبني الطالب عبر الفصول نظامًا لإدارة مستشفى، تتوسع وظائفه مع كل فصل حتى يكتمل في المشروع الختامي.

---

## Prerequisites

تنقسم الـ Prerequisites إلى نوعين: متطلبات أساسية يحتاجها الطالب من الفصل الأول، ومتطلبات مرحلية لا يحتاجها إلا عند الوصول إلى أبواب معينة. يمكن البدء بالمقرر بعد استيفاء الأساسية، واستكمال المرحلية بالتوازي.

### Core Prerequisites

**1. Python**

هو المتطلب الأهم، لأن الـ Backend في Odoo مكتوب بالكامل بـ Python. يُتوقع من الطالب أن يتقن:

- الـ Data Types الأساسية: `str` و`int` و`float` و`list` و`dict` و`set` و`tuple`.
- الـ Control Flow: الشروط والـ Loops والـ List Comprehensions.
- الـ Functions، بما فيها الـ Default Arguments و`*args` و`**kwargs`.
- الـ Object-Oriented Programming: تعريف الـ Class، والـ Attributes والـ Methods، و`self`، والـ Inheritance، واستدعاء `super()`.
- الـ Decorators: فهم ما يعنيه وضع `@something` فوق Function، دون الحاجة لكتابة Decorators معقدة.
- الـ Modules والـ Packages: `import` وملف `__init__.py`.
- الـ Exception Handling: `try` و`except` و`raise`.

> [!IMPORTANT]
> الـ Inheritance و`super()` تحديدًا شرط لا غنى عنه. آلية التوسيع في Odoo كلها مبنية عليهما، ومن لا يفهمهما في Python سيجد الباب 6 من المقرر غامضًا.

**2. Relational Databases**

يتعامل Odoo مع PostgreSQL عبر طبقة ORM، فلن يكتب الطالب SQL إلا نادرًا. لكنه يحتاج أن يفهم المفاهيم التي يُبنى عليها الـ ORM: الـ Table والـ Column والـ Row، والـ Primary Key، والـ Foreign Key، وأنواع الـ Relationships (One-to-Many وMany-to-Many)، وجمل `SELECT` البسيطة مع `WHERE` و`JOIN`.

**3. XML**

تُكتب الـ Views والـ Data Files في Odoo بـ XML. يكفي فهم بنية الوثيقة: الـ Elements والـ Attributes والتداخل بينها، وقواعد الـ Well-formed XML مثل إغلاق كل Element.

**4. Command Line**

التنقل بين الـ Directories، وتنفيذ الـ Commands، وفهم الـ Environment Variable المسمى `PATH`، على Linux أو Windows.

**5. Git**

إنشاء Repository، و`add` و`commit` و`push`، و`clone`. يستخدم المقرر Git لإدارة كود المشروع منذ الباب 2.

### Staged Prerequisites

| المتطلب | المستوى المطلوب | الباب الذي يحتاجه |
|---|---|---|
| ‏HTML وCSS | بنية الصفحة، الـ Tags الشائعة، الـ Selectors الأساسية | الباب 5 (Reports) والباب 7 (Portal) |
| HTTP | الـ Request والـ Response، الـ Methods `GET` و`POST`، الـ Status Codes، صيغة JSON | الباب 7 (Controllers وAPIs) |
| JavaScript (ES6+) | ‏`let` و`const`، الـ Arrow Functions، الـ Classes، الـ Modules (`import`/`export`)، الـ Promises و`async`/`await` | الباب 7 (OWL) |
| Linux | إدارة الـ Services، الـ Permissions، تحرير الملفات على Server | الباب 8 (Deployment) |

### Suggested Resources

- ‏Python: [The Python Tutorial — Official Documentation](https://docs.python.org/3/tutorial/)، وتحديدًا الفصل التاسع عن الـ Classes.
- ‏Relational Databases: [PostgreSQL Tutorial — Official Documentation](https://www.postgresql.org/docs/current/tutorial.html)، الجزء الأول والثاني.
- ‏XML وHTML وCSS وJavaScript وHTTP: [MDN Web Docs](https://developer.mozilla.org/).
- ‏Git: [Pro Git](https://git-scm.com/book)، الفصلان الأول والثاني.

---

## Learning Outcomes

بعد إتمام المقرر يكون الطالب قادرًا على أن:

1. يحلل الـ Business Requirements لمؤسسة، ويحدد ما يُلبّى منها بالـ Configuration وما يحتاج إلى Customization.
2. يهيئ Development Environment لـ Odoo 20 من الـ Source Code، ويشخص أخطاء التشغيل من الـ Logs.
3. يصمم Data Model ويبنيه في Module، بما في ذلك الـ Relational Fields والـ Computed Fields والـ Constraints والـ Business Logic.
4. يبني الـ Views والـ Reports والـ Wizards.
5. يطبق الـ Security Model في Odoo على مستوى الـ Model والـ Record والـ Company.
6. يوسع الـ Standard Modules بالـ Inheritance، ويكاملها مع Modules خاصة به ومع أنظمة خارجية.
7. يختبر الـ Modules ويحسن أداءها، وينشرها في Production ويرقيها بين الإصدارات.

---

## Course Structure

| الباب | الفصول | الموضوع |
|---|---|---|
| 1. Introduction to ERP and Odoo | 00–03 | مفهوم ERP، منصة Odoo، الـ Architecture |
| 2. Development Environment | 04–06 | إعداد البيئة، تشغيل Odoo، أدوات التطوير |
| 3. Module Structure and Data Model | 07–12 | الـ Modules، الـ Data Files، الـ Models والـ Fields، الـ Access Rights، الـ Views الأولى، الـ Relational Fields |
| 4. ORM and Business Logic | 13–18 | الـ ORM، الـ Domains، الـ Environment، الـ Computed Fields، الـ Constraints، الـ Workflows |
| 5. User Interface | 19–21 | الـ Advanced Views، الـ Wizards، الـ Reports |
| 6. Extension, Integration and Security | 22–26 | الـ Inheritance، الـ Mail، التكامل مع Accounting، الـ Record Rules وتعدد الشركات، الـ Automation |
| 7. Web Layer and Frontend | 27–29 | الـ Controllers والـ Portal، الـ APIs، الـ OWL Framework |
| 8. Quality and Operations | 30–33 | الـ Testing، الـ Debugging والـ Performance، الـ Deployment والـ Backup، الترجمة والـ Upgrades |
| Capstone | — | نظام إدارة المستشفى المتكامل |

التوزيع التفصيلي للفصول في [SYLLABUS.md](../SYLLABUS.md).

الأبواب متتابعة؛ كل باب يفترض استيعاب ما قبله. يُستثنى من ذلك الفصل 06 (Development Tools)، إذ يُنصح بالرجوع إليه كلما احتاج الطالب إلى تتبع خطأ في أي فصل لاحق.

---

## The Applied Project

يبني الطالب على امتداد المقرر **نظامًا لإدارة مستشفى**، يشمل تسجيل المرضى والأطباء والتخصصات، وجدولة المواعيد ومنع تعارضها، والوصفات الطبية، والفوترة عبر Accounting، والتقارير المطبوعة، وPortal للمرضى.

اختير هذا المجال لأنه يغطي معظم ما يواجهه مطور Odoo في المشاريع الفعلية: Models خاصة بالمجال تُبنى من الصفر، وتكامل مع Standard Modules، وPermissions متعددة المستويات، ومستخدمون من خارج المؤسسة.

يُنفَّذ المشروع على مراحل: في نهاية كل باب ملف مستقل باسم `Project N`، يحدد ما يُضاف إلى النظام في تلك المرحلة، مع الـ Requirements ومعايير النجاح وحل مرجعي. ولأن المشروع تراكمي، فإن تجاوز مرحلة يترك ثغرة في المراحل التالية.

ويوجد الكود الكامل للمشروع، بالحالة التي يصل إليها في نهاية المقرر، في مجلد `code` في جذر المقرر. وهو مختبر على Odoo 20، ويُرجع إليه للمقارنة بعد محاولة حل كل مشروع، لا قبلها.

---

## How Each Chapter Is Organized

يتكون كل فصل من:

- **المحتوى:** شرح المفاهيم مع أمثلة من المشروع التطبيقي.
- **‏Summary:** خلاصة الفصل في نقاط.
- **‏Review Questions:** أسئلة تقيس الفهم، وإجاباتها مخفية. يُنصح بالإجابة كتابيًا قبل الاطلاع عليها.
- **‏Sources:** المراجع التي اعتمد عليها الفصل.

تتضمن بعض الفصول تمارين قصيرة داخل الشرح عندما يحتاج المفهوم إلى تطبيق مباشر. أما المشروع التطبيقي فله ملف مستقل في نهاية كل باب، كما سبق في قسم The Applied Project.


---

## Environment and Versions

| الـ Component | الإصدار |
|---|---|
| Odoo | ‏20.0 Community (صدر في سبتمبر 2026) |
| Python | 3.12 إلى 3.14 |
| PostgreSQL | 16 أو أحدث |
| أنظمة التشغيل المشروحة | ‏Fedora، Ubuntu 24.04 LTS، Windows 10/11 |
| المحرر | Visual Studio Code |

هذه الحدود مأخوذة من متطلبات Odoo 20 الرسمية ومن الـ Source Code للإصدار. يغطي المقرر نسخة Community فقط، وتنطبق المفاهيم نفسها على Enterprise لأنها مبنية على الـ Framework ذاته.

---

## Readiness Check

الأسئلة التالية تقيس الـ Core Prerequisites. إذا تعذّرت الإجابة عن أكثر من سؤالين، فالأفضل مراجعة المصادر المقترحة قبل البدء.

**1.** ما ناتج تنفيذ الكود التالي؟

```python
class Record:
    def describe(self):
        return "record"


class Patient(Record):
    def describe(self):
        return "patient " + super().describe()


print(Patient().describe())
```

> [!success]- الإجابة
> ```text
> patient record
> ```
>
> الـ Method `Patient.describe` تستدعي نظيرتها في الـ Parent Class عبر `super()`، ثم تضيف إلى نتيجتها. هذا النمط تحديدًا هو أساس التوسيع في Odoo.

**2.** ما قيمة `result`؟

```python
records = [{"name": "Fahad", "age": 31}, {"name": "Omar", "age": 17}]
result = [r["name"] for r in records if r["age"] >= 18]
```

> [!success]- الإجابة
> `["Fahad"]`

**‏3.** Function معرّفة بالشكل `def create(self, vals_list, **kwargs)`. ما نوع `kwargs` داخلها؟

> [!success]- الإجابة
> ‏`dict` يحتوي أي Keyword Arguments إضافية مُرّرت للـ Function.

**4.** لديك Tables اثنان: `patient` و`appointment`، وكل موعد يخص مريضًا واحدًا. في أي الـ Tables الاثنين يوضع الـ Foreign Key؟ ولماذا؟

> [!success]- الإجابة
> في `appointment`، بـ Column مثل `patient_id` يشير إلى الـ Primary Key في `patient`.
>
> العلاقة One-to-Many: المريض الواحد له مواعيد كثيرة، والموعد يخص مريضًا واحدًا. لو وُضع الـ Foreign Key في `patient` لاتسع كل Row لموعد واحد فقط، ولاضطررنا لتكرار بيانات المريض مع كل موعد جديد. القاعدة: في علاقة One-to-Many يوضع الـ Foreign Key في جانب الـ Many.

**5.** ما الخطأ في هذا الجزء من XML؟

```xml
<record id="patient_view_form" model="ir.ui.view">
    <field name="name">hospital.patient.form</field>
    <field name="model">hospital.patient
</record>
```

> [!success]- الإجابة
> الـ Element `<field name="model">` لم يُغلق. الصحيح: `<field name="model">hospital.patient</field>`. ملف XML بهذا الخطأ يرفضه Odoo عند تحميل الـ Module.

**6.** ما الفرق بين `git add` و`git commit`؟

> [!success]- الإجابة
> ‏`git add` يضيف التغييرات إلى الـ Staging Area، و`git commit` يسجل ما في الـ Staging Area كنقطة دائمة في الـ History الخاص بالـ Repository.

---

## Sources

- [Odoo 20 — Developer Documentation](https://www.odoo.com/documentation/20.0/developer.html)
- [Odoo 20 — Source Install](https://www.odoo.com/documentation/20.0/administration/on_premise/source.html)
- [Odoo 20 — Source Code](https://github.com/odoo/odoo/tree/20.0)

---

[Syllabus](../SYLLABUS.md) · **Next:** [01 Enterprise Resource Planning](01%20Enterprise%20Resource%20Planning.md)
