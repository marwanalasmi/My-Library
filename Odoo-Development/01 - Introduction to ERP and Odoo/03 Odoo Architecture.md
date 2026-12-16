---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 1
kind: chapter
status: complete
---
 # 03 Odoo Architecture

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Three-tier Architecture|Three-tier Architecture]]
- [[#Data Tier|Data Tier]]
- [[#Logic Tier|Logic Tier]]
- [[#Presentation Tier|Presentation Tier]]
- [[#Request Lifecycle|Request Lifecycle]]
- [[#Modules|Modules]]
- [[#Registry|Registry]]
- [[#Multi-database Server|Multi-database Server]]
- ‏[[#‏Architecture في مشروع المستشفى|Architecture في مشروع المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

قبل تثبيت Odoo وكتابة أول Module، يحتاج المطور إلى صورة واضحة عن Components النظام وطريقة تعاونها. فعندما يكتب Field في ملف Python، أو View في ملف XML، يجب أن يعرف أين سيُحفظ هذا التعريف، ومن سيقرؤه، ومتى يظهر أثره للمستخدم.

يعرض هذا الفصل الـ Architecture الخاصة بـ Odoo من ثلاث زوايا: الطبقات التي يتكون منها النظام، والمسار الذي يقطعه Request المستخدم عبر هذه الطبقات، والـ Module بوصفه الوحدة التي يُبنى بها كل شيء فوق الـ Framework.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يصف الطبقات الثلاث في Odoo ودور كل منها.
2. يتتبع المسار الذي يقطعه Request المستخدم من المتصفح إلى PostgreSQL ثم العودة.
3. يحدد الطبقة التي يعمل فيها كل جزء من أجزاء الـ Module.
4. يشرح دور الـ Registry وعلاقته بالـ Modules المثبتة في كل Database.

---

## Three-tier Architecture

يتبع Odoo نمط **Three-tier Architecture**، وهو نمط شائع في تطبيقات الويب يقسم النظام إلى ثلاث طبقات مستقلة، لكل منها مسؤولية محددة:

```mermaid
graph TB
    subgraph P["Presentation Tier — المتصفح"]
        WC["Web Client<br/>(JavaScript / OWL)"]
    end
    subgraph L["Logic Tier — Odoo Server"]
        HTTP["HTTP Layer<br/>(Controllers)"]
        ORM["ORM<br/>(Models / Business Logic)"]
        HTTP --> ORM
    end
    subgraph D["Data Tier"]
        PG[("PostgreSQL")]
        FS[("Filestore")]
    end
    WC -- "HTTP / JSON-RPC" --> HTTP
    ORM -- SQL --> PG
    ORM --> FS
```

*الشكل 3.1: الطبقات الثلاث في Odoo.*

الفصل بين الطبقات يجعل كل طبقة قابلة للتطوير والاستبدال دون الأخرى. فالـ Web Client لا يتصل بالـ Database مباشرة أبدًا، بل يطلب كل شيء من الـ Server، والـ Server وحده يقرر ما يُقرأ وما يُكتب وفق الـ Permissions ومنطق العمل.

---

## Data Tier

يعتمد Odoo على **PostgreSQL** حصرًا، ولا يدعم أي Database أخرى. ويخزن فيها نوعين من البيانات:

**بيانات الأعمال.** لكل Model في Odoo Table في PostgreSQL. الـ Model المسمى `res.partner` يُخزَّن في الـ Table `res_partner`، والـ Model المسمى `hospital.patient` سيُخزَّن في `hospital_patient`. ويُنشئ Odoo هذه الـ Tables ويعدّل أعمدتها تلقائيًا عند تثبيت الـ Module أو تحديثه، فلا يكتب المطور أوامر SQL لإنشائها.

**البيانات الوصفية (Metadata).** يحفظ Odoo في الـ Database نفسها وصفًا لكل ما هو مثبت: الـ Models والـ Fields التابعة لكل منها في الـ Tables `ir_model` و`ir_model_fields`، والـ Views في `ir_ui_view`، والـ Menus في `ir_ui_menu`، والـ Modules المثبتة في `ir_module_module`. أي أن تعريف الواجهة التي يراها المستخدم يُقرأ من الـ Database، لا من ملفات الـ Module مباشرة. وهذا يفسر لماذا يحتاج تعديل ملف XML إلى تحديث الـ Module قبل أن يظهر أثره، وهو ما سيتكرر في كل فصول المقرر.

أما الملفات المرفقة، كالصور ومستندات PDF، فلا تُخزَّن في الـ Tables، بل في مجلد على الـ Server يسمى **Filestore**، داخل الـ `data_dir` المحدد في إعدادات التشغيل، وتحتفظ الـ Database بمرجع لكل ملف. ولهذا فإن الـ Backup الكامل لنظام Odoo يشمل الـ Database والـ Filestore معًا.

---

## Logic Tier

هذه الطبقة هي **Odoo Server**: برنامج Python يُشغَّل بالأمر `odoo-bin`، ويحتوي على الـ Framework وكل الـ Modules. ويعمل فيها المطور معظم وقته. ومن أهم الـ Components فيها:

**‏HTTP Layer.** يستقبل Requests المتصفح والأنظمة الخارجية ويوجهها إلى الـ Controller المناسب حسب الـ URL. والـ **Controller** Python Function مرتبطة بـ Path URL محدد يسمى **Route**، وكل Route يحدد نوع الـ Request، وهل يحتاج المستخدم إلى تسجيل دخول.

**‏ORM (Object-Relational Mapping).** طبقة تتيح التعامل مع Tables الـ Database على هيئة Python Objects. فبدل كتابة SQL، يستدعي المطور Methods مثل `search` و`create` و`write`، ويترجمها الـ ORM إلى SQL. والأهم أن الـ ORM يطبق الـ Permissions وقواعد العمل في كل عملية، فلا يمكن تجاوزها من أي واجهة تستخدمه.

**‏Business Logic.** منطق العمل يُكتب داخل الـ Models نفسها، على هيئة Methods وComputed Fields وConstraints. فقاعدة منع تعارض المواعيد في مشروع المقرر ستعيش في الـ Model الخاص بالمواعيد، وتُطبَّق مهما كان مصدر الـ Request: الواجهة، أو الـ API، أو عملية مجدولة.

**‏Rendering.** يتضمن الـ Server محرك Templates اسمه **QWeb**، يُستخدم في توليد صفحات الموقع والتقارير المطبوعة.

---

## Presentation Tier

الطبقة الأمامية هي **Web Client**: تطبيق JavaScript يعمل في المتصفح، مبني على Framework داخلي طورته Odoo اسمه **OWL**. يُحمَّل الـ Web Client مرة واحدة عند تسجيل الدخول، ثم يتواصل مع الـ Server بـ Requests JSON-RPC لجلب البيانات وتعريفات الـ Views.

السمة الأهم في هذه الطبقة أن الواجهات **معرّفة كبيانات وليست مبرمجة يدويًا**. فالمطور لا يكتب HTML لشاشة المريض، بل يصف في ملف XML أي Fields تظهر وبأي ترتيب، ويتولى الـ Web Client تحويل هذا الوصف إلى واجهة تفاعلية. ولهذا يستطيع مطور Odoo بناء معظم الواجهات دون كتابة JavaScript، ولا يحتاجها إلا عند بناء Components خاصة، وهو موضوع الفصل 29.

إلى جانب الـ Web Client، تعرض الطبقة الأمامية صفحات الموقع الإلكتروني والـ Portal، وهي صفحات HTML يولدها الـ Server بـ QWeb Templates، ويصل إليها مستخدمون من خارج المؤسسة كالعملاء والمرضى.

---

## Request Lifecycle

لنتتبع ما يحدث عندما يفتح موظف الاستقبال قائمة المرضى في نظام المستشفى:

```mermaid
sequenceDiagram
    participant B as Web Client
    participant H as HTTP Layer
    participant O as ORM
    participant DB as PostgreSQL
    B->>H: POST /web/dataset/call_kw (model: hospital.patient, method: web_search_read)
    H->>H: التحقق من الـ Session
    H->>O: استدعاء الـ Method باسم المستخدم الحالي
    O->>O: التحقق من صلاحية القراءة
    O->>DB: SELECT ... FROM hospital_patient WHERE ...
    DB-->>O: الصفوف
    O-->>H: Records بعد تطبيق الصلاحيات
    H-->>B: JSON
    B->>B: عرض القائمة
```

*الشكل 3.2: مسار Request قراءة قائمة المرضى.*

1. يرسل الـ Web Client Request JSON-RPC إلى الـ Route المسمى `/web/dataset/call_kw`، ويحدد فيه اسم الـ Model والـ Method المطلوب استدعاؤه والـ Parameters الخاصة به.
2. يتحقق الـ HTTP Layer من الـ Session، أي من أن المستخدم مسجل الدخول، ويحدد هويته.
3. يُستدعى الـ Method على الـ Model في سياق هذا المستخدم.
4. يتحقق الـ ORM من أن المستخدم يملك Permission القراءة على `hospital.patient`، ويضيف إلى الـ Query أي قيود على الـ Records التي يحق له رؤيتها.
5. يولد الـ ORM SQL Query ويرسله إلى PostgreSQL.
6. تعود النتائج إلى الـ ORM، فيحولها إلى Records، ثم إلى JSON، ثم إلى الـ Web Client الذي يعرضها.

هذا المسار يوضح لماذا تُكتب الـ Permissions ومنطق العمل في الـ Server وليس في الواجهة: لأن كل Request، من أي مصدر، يمر حتمًا عبر الـ ORM.

---

## Modules

كل وظيفة في Odoo، بما فيها الوظائف الأساسية، مقدمة على هيئة **Module**. حتى إدارة المستخدمين والشركات مقدمة من Module اسمه `base`، وهو أول ما يُثبَّت في أي Database. والـ Custom Module الذي سيبنيه الطالب لا يختلف في بنيته عن الـ Modules الرسمية.

الـ Module مجلد يمثل Python Package، ويحتوي ملفًا يصف الـ Module اسمه `__manifest__.py`. ويتوزع محتواه على الطبقات الثلاث:

```text
hospital/
├── __init__.py
├── __manifest__.py
├── models/              ← Logic Tier: الـ Models ومنطق العمل
├── controllers/         ← Logic Tier: الـ HTTP Routes
├── security/            ← Logic Tier: تعريف الصلاحيات
├── views/               ← Presentation Tier: تعريف الواجهات (XML)
├── data/                ← Data Tier: بيانات أولية تُحمَّل في الـ Database
├── report/              ← Presentation Tier: قوالب التقارير
└── static/              ← Presentation Tier: ملفات JavaScript وCSS والصور
```

تُصنف ملفات الـ Module إلى نوعين بحسب طريقة تحميلها:

- **ملفات Python** في `models/` و`controllers/`: يحمّلها الـ Server في الذاكرة عند بدء التشغيل.
- **ملفات البيانات** (XML وCSV) في `views/` و`security/` و`data/`: تُقرأ مرة واحدة عند تثبيت الـ Module أو تحديثه، ويُكتب محتواها في الـ Database.

ويترتب على هذا التمييز قاعدة يحتاجها المطور يوميًا: **تعديل كود Python يتطلب إعادة تشغيل الـ Server، وتعديل ملفات XML أو CSV يتطلب تحديث الـ Module**. وسيعرض الفصل 05 طريقة كل منهما.

ويعلن كل Module في الـ Manifest الـ Modules التي يعتمد عليها (Dependencies)، فيضمن Odoo تثبيتها أولًا وتحميلها قبله. فإذا اعتمد `hospital` على `mail` و`account`، فإن Odoo يثبّتهما قبل `hospital` إن لم يكونا مثبتين.

---

## Registry

يمكن أن يحتوي الـ Source Code على مئات الـ Modules، لكن الـ Database الواحدة لا تستخدم إلا المثبت منها. فكيف يعرف الـ Server أي Models يستخدم لكل Database؟

يبني Odoo لكل Database **Registry**: Record في الذاكرة يحتوي الـ Models الفعلية لتلك الـ Database، مبنية من الـ Modules المثبتة فيها فقط، بترتيب الـ Dependencies. وعندما تمتد عدة Modules لـ Model واحد، كأن يضيف كل من `account` و`sale` و`hospital` Fields إلى `res.partner`، يجمع الـ Registry هذه الامتدادات كلها في Model واحد نهائي.

يترتب على ذلك أمران:

- الـ Model نفسه قد يختلف من Database إلى أخرى على الـ Server نفسه، بحسب الـ Modules المثبتة في كل منها.
- تثبيت Module أو إلغاء تثبيته يعيد بناء الـ Registry، ولذلك تُطبَّق هذه العمليات على مستوى الـ Database كلها.

وآلية جمع الامتدادات هذه هي أساس الـ Inheritance في Odoo، وسيعرضها الفصل 22 بالتفصيل.

---

## Multi-database Server

يستطيع Odoo Server واحد خدمة عدة Databases في الوقت نفسه، لكل منها Registry مستقل وModules مثبتة مختلفة وبيانات منفصلة تمامًا. ويُستخدم ذلك أثناء التطوير، حيث ينشئ المطور Database للتجارب وأخرى للاختبار، كما يُستخدم في الاستضافة لخدمة عدة عملاء من Server واحد.

وفي الـ Production Environment يُحدد الـ Server عادةً بـ Database واحدة، أو تُربط كل Database بـ Domain Name معين (اسم النطاق في عنوان الموقع، وهو غير الـ Domain الذي سيعرضه المقرر لاحقًا بمعنى شرط البحث)، لمنع المستخدم من رؤية قائمة الـ Databases أو الوصول إلى غير قاعدته. وهذا من إعدادات الـ Deployment التي يعرضها الفصل 32.

---

## ‏Architecture في مشروع المستشفى

بتطبيق ما سبق على نظام المستشفى:

| الطبقة | ما سيبنيه الطالب |
|---|---|
| Data Tier | Tables `hospital_patient` و`hospital_doctor` و`hospital_appointment` وغيرها، يُنشئها الـ ORM من تعريف الـ Models |
| Logic Tier | الـ Models والـ Fields ومنطق منع التعارض وإنشاء الفواتير، والـ Permissions، والـ Controllers الخاصة بالـ Portal |
| Presentation Tier | الـ Views بملفات XML، والتقارير بـ QWeb Templates، ولوحة معلومات بـ OWL |

ويعتمد المشروع على Modules قياسية تمتد عبر الطبقات الثلاث: `base` للمستخدمين وجهات الاتصال، و`mail` للمراسلات، و`account` للفواتير، و`portal` و`website` لبوابة المرضى.

---

## Summary

- يتكون Odoo من ثلاث طبقات: Web Client في المتصفح، وOdoo Server بلغة Python، وPostgreSQL مع Filestore للملفات.
- لكل Model Table في PostgreSQL، ويحفظ Odoo في الـ Database أيضًا وصف الـ Models والـ Views والـ Menus.
- الـ ORM يترجم العمليات إلى SQL ويطبق الـ Permissions ومنطق العمل في كل Request، مهما كان مصدره.
- الواجهات معرّفة كبيانات في XML، ويحولها الـ Web Client إلى شاشات تفاعلية.
- كل وظيفة في Odoo Module، وملفات Python تُحمَّل عند التشغيل، وملفات XML وCSV تُحمَّل عند التثبيت أو التحديث.
- لكل Database Registry يجمع الـ Models من الـ Modules المثبتة فيها، بما في ذلك امتداداتها.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Three-tier Architecture | نمط يقسم النظام إلى طبقة عرض وطبقة منطق وطبقة بيانات |
| Web Client | تطبيق JavaScript في المتصفح يعرض واجهات Odoo ويتواصل مع الـ Server |
| OWL | الـ JavaScript Framework الذي بُني به الـ Web Client |
| Odoo Server | برنامج Python يشغّل الـ Framework والـ Modules، ويُشغَّل بـ `odoo-bin` |
| ORM | طبقة تحول التعامل مع الـ Tables إلى Python Objects، وتطبق الـ Permissions ومنطق العمل |
| Controller | كود يستقبل Requests HTTP على Route محدد |
| QWeb | محرك الـ Templates المستخدم في صفحات الموقع والتقارير |
| Filestore | مجلد على الـ Server تُحفظ فيه الملفات المرفقة |
| Metadata | بيانات تصف النظام نفسه، كتعريفات الـ Models والـ Views |
| Manifest | الملف `__manifest__.py` الذي يصف الـ Module وDependencies الخاصة به |
| Registry | Record في الذاكرة يحتوي الـ Models الفعلية لـ Database معينة |
| JSON-RPC | بروتوكول تستخدمه الواجهة لاستدعاء Methods على الـ Server عبر HTTP |

---

## Review Questions

**1.** لماذا لا يتصل الـ Web Client بـ PostgreSQL مباشرة؟

> [!success]- الإجابة
> لأن الـ Permissions ومنطق العمل يُطبَّقان في الـ ORM على الـ Server. لو اتصل الـ Web Client بالـ Database مباشرة لأمكن تجاوز هذه القواعد كلها، ولأصبحت الـ Database مكشوفة لكل متصفح.

**2.** عدّل مطور ملف XML لـ View في Module مثبت، وأعاد تحميل الصفحة في المتصفح، فلم يظهر التعديل. فسّر السبب في ضوء الـ Architecture.

> [!success]- الإجابة
> تعريف الـ View يُقرأ من الـ Table `ir_ui_view` في الـ Database، لا من ملف XML. ويُكتب محتوى الملف في الـ Database عند تثبيت الـ Module أو تحديثه فقط، فيحتاج المطور إلى تحديث الـ Module ليظهر التعديل.

**3.** أُضيفت قاعدة منع تعارض المواعيد في الـ Model. هل تُطبَّق عندما يُنشئ نظام خارجي موعدًا عبر الـ API؟ ولماذا؟

> [!success]- الإجابة
> نعم. كل الـ Requests، من الواجهة أو الـ API أو العمليات المجدولة، تمر عبر الـ ORM، والقاعدة جزء من الـ Model، فتُطبَّق في كل الحالات.

**‏4.** Server واحد عليه Database أولى وثانية: في الأولى `hospital` مثبت، وفي الثانية غير مثبت. هل يحتوي الـ Model المسمى `res.partner` الـ Fields نفسها في القاعدتين؟

> [!success]- الإجابة
> ليس بالضرورة. لكل Database Registry مستقل يُبنى من الـ Modules المثبتة فيها. فإذا كان `hospital` يضيف Fields إلى `res.partner`، فستظهر في الأولى فقط.

**5.** ما الذي يجب أن يشمله الـ Backup الكامل لنظام Odoo؟ ولماذا لا يكفي الـ Database Dump؟

> [!success]- الإجابة
> الـ Database والـ Filestore معًا. الملفات المرفقة لا تُخزَّن في الـ Database، بل في الـ Filestore، والـ Database تحتفظ بمراجع لها فقط. استعادة الـ Database وحدها تُنتج Records تشير إلى ملفات غير موجودة.

**6.** حدد الطبقة التي ينتمي إليها كل مما يلي: (أ) قاعدة تمنع حذف مريض له مواعيد، (ب) ترتيب الـ Fields في شاشة المريض، (ج) صورة المريض المرفوعة.

> [!success]- الإجابة
> - أ) Logic Tier: قاعدة عمل في الـ Model.
> - ب) Presentation Tier: تعريف View بـ XML، وإن كان يُخزَّن في الـ Database.
> - ج) Data Tier: تُحفظ في الـ Filestore، ويُحفظ مرجعها في الـ Database.

---

## Sources

- [Odoo 20 — Server Framework 101: Architecture Overview](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/01_architecture.html)
- [Odoo 20 — Web Framework Overview](https://www.odoo.com/documentation/20.0/developer/reference/frontend/framework_overview.html)
- [Odoo 20 — ORM API](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — Module Manifests](https://www.odoo.com/documentation/20.0/developer/reference/backend/module.html)
- [Odoo 20 — Source Code: `odoo/orm`](https://github.com/odoo/odoo/tree/20.0/odoo/orm)

---

**Previous:** [02 Odoo as an ERP Platform](02%20Odoo%20as%20an%20ERP%20Platform.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 1 - Hospital Requirements Analysis](Project%201%20-%20Hospital%20Requirements%20Analysis.md)
