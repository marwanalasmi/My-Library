---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 1
kind: chapter
status: complete
---
# 01 Enterprise Resource Planning

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#تعريف ERP|تعريف ERP]]
- [[#النشأة والتطور|النشأة والتطور]]
- [[#الخصائص الأساسية لأنظمة ERP|الخصائص الأساسية لأنظمة ERP]]
- [[#Functional Modules|Functional Modules]]
- [[#Cross-Module Processes|Cross-Module Processes]]
- [[#Deployment Models|Deployment Models]]
- ‏[[#‏Configuration وCustomization|Configuration وCustomization]]
- [[#تحديات تطبيق ERP|تحديات تطبيق ERP]]
- [[#أنظمة ERP في السوق|أنظمة ERP في السوق]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

مطور Odoo لا يكتب برامج مستقلة، بل يعمل داخل نظام ERP قائم، ويضيف إليه أو يعدّل سلوكه بما يخدم عمليات مؤسسة محددة. لذلك فإن فهم ما هو ERP، وما المشكلة التي يحلها، وكيف يُطبَّق في المؤسسات، هو الأساس الذي يُبنى عليه كل قرار تقني لاحق في هذا المقرر.

يعرض هذا الفصل مفهوم ERP وتطوره التاريخي وخصائصه والـ Modules التي يتكون منها، ثم ينتقل إلى قضيتين تمسان عمل المطور مباشرة: الفرق بين الـ Configuration والـ Customization، والتحديات التي تواجه مشاريع تطبيق ERP.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يعرّف ERP ويميّزه عن مجموعة أنظمة منفصلة تخدم الأقسام نفسها.
2. يشرح مراحل تطور المفهوم من MRP إلى ERP.
3. يحدد الـ Modules المشاركة في عملية مثل Order to Cash، وأثر كل خطوة فيها على الـ Modules الأخرى.
4. يصنّف Business Requirement إلى Configuration أو Customization، ويبرر تصنيفه.

---

## تعريف ERP

**‏Enterprise Resource Planning (ERP)** فئة من الأنظمة البرمجية تدير العمليات الأساسية للمؤسسة، كالمالية والمبيعات والمشتريات والمخزون والتصنيع والموارد البشرية، ضمن نظام واحد متكامل يعتمد على Database مشتركة.

العنصر الجوهري في هذا التعريف هو **الـ Integration**. فالمؤسسة التي تستخدم برنامجًا للمحاسبة، وآخر للمخزون، وجداول Excel للمبيعات، تمتلك أنظمة لإدارة مواردها، لكنها لا تمتلك نظام ERP. السبب أن كل نظام من هذه الأنظمة يحتفظ بنسخته الخاصة من البيانات، فيتكرر إدخال البيان الواحد في أكثر من مكان، وتتباين القيم بين الأقسام، ويحتاج إعداد أي تقرير شامل إلى تجميع يدوي من مصادر متعددة.

يوضح الشكل 1.1 الفرق بين الحالتين.

```mermaid
graph LR
    subgraph S1["أنظمة منفصلة"]
        A1[Sales] --- D1[(Data)]
        A2[Inventory] --- D2[(Data)]
        A3[Accounting] --- D3[(Data)]
    end
    subgraph S2["ERP"]
        B1[Sales] --- DB[(Unified Database)]
        B2[Inventory] --- DB
        B3[Accounting] --- DB
    end
```

*الشكل 1.1: في الأنظمة المنفصلة يملك كل قسم نسخته من البيانات، وفي ERP تشترك الـ Modules في Database واحدة.*

أما في نظام ERP فيُسجَّل البيان مرة واحدة عند مصدره، وتعتمد عليه بقية الـ Modules مباشرة. بيانات العميل التي تُدخل في Sales هي نفسها التي تستخدمها Accounting عند إصدار الفاتورة، والـ Sales Order المؤكَّد يعدّل الكميات المتوقعة في Inventory دون تدخل من موظف المستودع. يسمى هذا المبدأ **Single Source of Truth**.

---

## النشأة والتطور

لم يظهر مفهوم ERP دفعة واحدة، بل تطور عبر عدة مراحل ارتبطت أولاها بقطاع التصنيع (الشكل 1.2):

```mermaid
timeline
    1960s–1970s : MRP
    1980s : MRP II
    1990s : ERP
    2000s–Present : Web, Portals and Cloud ERP
```

*الشكل 1.2: المراحل الرئيسية في تطور أنظمة ERP.*

**‏Material Requirements Planning (MRP)، الستينيات والسبعينيات.** أنظمة تحسب كميات المواد الخام التي يحتاجها المصنع ومواعيد طلبها، انطلاقًا من خطة الإنتاج والـ Bill of Materials ومستويات المخزون. كان نطاقها محصورًا في المواد.

**‏Manufacturing Resource Planning (MRP II)، الثمانينيات.** وسّعت النطاق ليشمل موارد التصنيع الأخرى، كالطاقة الإنتاجية للآلات وساعات العمل، وبدأت تربط الإنتاج بالجوانب المالية.

**‏Enterprise Resource Planning (ERP)، التسعينيات.** يُنسب استخدام المصطلح إلى مؤسسة الأبحاث Gartner في مطلع التسعينيات، للدلالة على أنظمة تجاوزت التصنيع لتشمل المؤسسة بأكملها: المالية والموارد البشرية والمبيعات والمشتريات والـ Supply Chain. وأسهم في انتشارها حينئذ انتقال الشركات من الـ Mainframes إلى الـ Client-Server Architecture.

**ما بعد ذلك.** مع انتشار الإنترنت امتدت هذه الأنظمة خارج حدود المؤسسة لتربطها بالعملاء والموردين عبر الـ Portals والـ E-commerce. ثم جاءت الـ Cloud Computing بـ Model الـ Software as a Service (SaaS)، فأصبح بإمكان المؤسسات الصغيرة والمتوسطة استخدام أنظمة ERP دون امتلاك Servers أو فرق تشغيل.

ينتمي Odoo إلى هذه المرحلة الأخيرة: نظام يعمل عبر المتصفح، ويُقدَّم على الـ Cloud أو على Servers المؤسسة، ويتكامل مع موقعها الإلكتروني والـ Portal الخاص بعملائها.

---

## الخصائص الأساسية لأنظمة ERP

تشترك أنظمة ERP، على اختلاف مورديها، في مجموعة من الخصائص:

**‏Unified Database.** كل الـ Modules تقرأ وتكتب في Database واحدة، وهو ما يحقق مبدأ الـ Single Source of Truth.

**‏Modularity.** يتكون النظام من Modules وظيفية مستقلة نسبيًا، تثبّت المؤسسة منها ما تحتاجه، وتضيف غيرها لاحقًا دون إعادة بناء النظام.

**‏Integration.** الـ Modules ليست برامج متجاورة، بل تتبادل البيانات وتطلق إجراءات في بعضها. تأكيد الـ Purchase Order في Purchase يُنشئ عملية استلام في Inventory، واستلام البضاعة يُمكِّن Accounting من مطابقة فاتورة المورد.

**‏Real-time Processing.** أثر العملية يظهر في كل الـ Modules لحظة تسجيلها، لا في نهاية اليوم أو الشهر.

**‏Standardized Processes.** تأتي أنظمة ERP بتصميم جاهز للعمليات الشائعة، يعكس ممارسات متعارف عليها في مجالات مثل المحاسبة وإدارة المخزون. وهذا يعني أن المؤسسة لا تشتري برنامجًا فحسب، بل تتبنى طريقة عمل أيضًا، وهي نقطة سنعود إليها في الحديث عن الـ Customization.

**‏Access Control وAudit Trail.** يتحكم النظام في ما يراه كل مستخدم ويعدّله، ويحتفظ بـ Record لمن أنشأ كل بيان أو عدّله ومتى. هذه الخاصية ضرورية للرقابة الداخلية والمراجعة المالية.

---

## Functional Modules

تختلف تسميات الـ Modules بين الموردين، لكن معظم أنظمة ERP تغطي المجالات التالية:

| الـ Module | الوظائف الرئيسية |
|---|---|
| Accounting / Finance | الـ General Ledger، الـ Accounts Receivable والـ Accounts Payable، الضرائب، الأصول، التقارير المالية |
| Sales / CRM | الـ Opportunities، الـ Quotations، الـ Sales Orders، التسعير |
| Purchase | الـ Purchase Requests، الـ Purchase Orders، إدارة الموردين |
| Inventory / Supply Chain | المستودعات، حركة المنتجات، الجرد، التتبع بالـ Serial Numbers والـ Lots |
| Manufacturing | الـ Bill of Materials، الـ Manufacturing Orders، تخطيط الإنتاج |
| Human Resources | بيانات الموظفين، الحضور، الإجازات، الرواتب |
| Project / Services | المهام، الـ Timesheets، فوترة الخدمات |

قد تتعامل مؤسسة ما مع جزء صغير من هذه الـ Modules فقط. فالمستشفى الذي يبني المقرر نظامه يحتاج Accounting وContacts، لكنه يحتاج أيضًا وظائف خاصة بالمجال الطبي، كالمواعيد والوصفات، لا توجد في الـ Standard Modules. هذه الفجوة هي ما يملؤه التطوير.

---

## Cross-Module Processes

تظهر قيمة الـ Integration بوضوح في العمليات التي تمر عبر أكثر من Module. أشهر عمليتين في أدبيات ERP:

**‏Order to Cash.** تبدأ بـ Quotation للعميل، ثم Sales Order، ثم تسليم البضاعة من المستودع، ثم إصدار الـ Invoice، وتنتهي بتسجيل الـ Payment.

```mermaid
graph LR
    A[Quotation] --> B[Sales Order] --> C[Delivery] --> D[Invoice] --> E[Payment]
```

*الشكل 1.3: مراحل عملية Order to Cash.*

تشارك في هذه العملية ثلاث Modules على الأقل: Sales وInventory وAccounting. ولكل خطوة أثر في الـ Modules الأخرى: الـ Delivery يخفّض رصيد المخزون ويؤثر في قيمته المحاسبية، والـ Invoice ينشئ Journal Entry في الـ General Ledger ومستحقًا على العميل.

**‏Procure to Pay.** تبدأ بـ Purchase Request داخلي، ثم Purchase Order للمورد، ثم استلام البضاعة، ثم مطابقة الـ Vendor Bill، وتنتهي بسداد قيمتها.

من منظور المطور، تعني هذه العمليات أن أي تعديل على خطوة واحدة قد يؤثر في خطوات أخرى داخل Modules لا يعمل عليها مباشرة. إضافة شرط موافقة على الـ Sales Orders، مثلًا، تؤخر الـ Delivery والـ Invoicing، وقد تؤثر في تقارير المبيعات. لذلك يبدأ التحليل السليم لأي Requirement بتحديد موقعه من هذه العمليات.

---

## Deployment Models

تُقدَّم أنظمة ERP بثلاثة Deployment Models رئيسية:

**‏On-premise.** يُثبَّت النظام على Servers تملكها المؤسسة أو تستأجرها، ويتولى فريقها التقني تشغيله وتحديثه وعمل الـ Backups. يمنح أكبر قدر من التحكم وقابلية الـ Customization، مقابل تكلفة تشغيل ومسؤولية أعلى.

**‏Cloud / SaaS.** يستضيف المورد النظام ويديره، وتصل إليه المؤسسة عبر المتصفح باشتراك دوري. تكلفة البدء منخفضة ولا حاجة لفريق تشغيل، لكن قدرة المؤسسة على الـ Customization محدودة بما يسمح به المورد.

**‏Hybrid.** يجمع بين الاثنين، كأن تعمل بعض الـ Modules على الـ Cloud وتبقى أخرى على Servers المؤسسة لأسباب تنظيمية أو أمنية.

يتيح Odoo الـ Models الثلاثة بصيغ مختلفة، وسيفصّل الفصل التالي الفروق بينها وأثرها على ما يمكن للمطور فعله.

---

## ‏Configuration وCustomization

هذا القسم هو الأوثق صلة بعمل المطور في هذا المقرر.

عندما تتبنى مؤسسة نظام ERP، تُطابق الـ Business Requirements الخاصة بها مع ما يقدمه النظام. ويُعرف هذا التحليل بـ **Fit-Gap Analysis**: لكل Requirement يُحدَّد هل يلبيه النظام كما هو (Fit)، أم توجد فجوة (Gap) تحتاج إلى معالجة. ويُجرى هذا التحليل في بداية المشروع، قبل أي Configuration أو Development، لأن نتائجه تحدد نطاق العمل وتكلفته. وتُعالج الفجوات بأحد طريقين:

**‏Configuration.** ضبط سلوك النظام من خلال الإعدادات التي يتيحها دون كتابة كود: تفعيل ميزة، أو تعريف ضريبة، أو تحديد مراحل الـ Workflow، أو إنشاء Field بسيط من الواجهة. الـ Configuration لا تمس الكود، فتبقى سليمة عند تحديث النظام.

**‏Customization.** كتابة كود يضيف وظائف جديدة أو يغير سلوك الوظائف القائمة، وهو ما يسمى في سياق Odoo **Development**. الـ Customization تغطي ما لا تصل إليه الـ Configuration، لكنها تحمّل المؤسسة تكلفة مستمرة: كل سطر مخصص يجب أن يُختبر ويُصان ويُنقل مع كل Upgrade للنظام.

القاعدة التي يعمل بها المطورون ذوو الخبرة: **لا يُلجأ إلى الـ Customization إلا بعد التأكد من أن الـ Configuration لا تكفي**. وفي حالات كثيرة يكون الحل الأفضل أن تعدّل المؤسسة إجراءها الداخلي ليتوافق مع العملية المعيارية في النظام، بدل أن يُعدَّل النظام ليوافق إجراءً قديمًا لا مبرر له.

في نظام المستشفى، يتضح الفرق في المثالين التاليين:

- **"نريد إصدار Invoice بقيمة الكشف للمريض."** Accounting تصدر الفواتير، والمريض يمكن تسجيله كـ Contact. هذا Requirement يُلبّى بالـ Configuration إلى حد كبير.
- **"نريد منع حجز موعدين للطبيب نفسه في وقت واحد."** لا يوجد في Odoo Module لمواعيد طبية تفرض هذا الشرط. هذه فجوة تستدعي الـ Development.

---

## تحديات تطبيق ERP

مشروع تطبيق ERP لا يقتصر على تثبيت برنامج، بل يغير طريقة عمل المؤسسة كلها، ولذلك يتعرض لمخاطر تتجاوز الجانب التقني. ومن أبرز ما يؤدي إلى تجاوز الميزانية أو الجدول الزمني، أو إلى نظام لا يحقق الفائدة المتوقعة منه:

**الإفراط في الـ Customization.** حين تُخصَّص كل عملية لتطابق الإجراءات القائمة، يتحول النظام المعياري إلى نظام فريد يصعب تحديثه وصيانته. وكثيرًا ما تعجز المؤسسة لاحقًا عن الـ Upgrade إلى إصدار أحدث لأن تكلفة نقل التخصيصات تفوق فائدتها.

**جودة الـ Data Migration.** نقل البيانات من الأنظمة القديمة يكشف عادة عن تكرار وتناقض ونقص. وأي خلل في البيانات المنقولة ينتقل مباشرة إلى كل الـ Modules بحكم الـ Integration.

**مقاومة التغيير.** النظام الجديد يغير طريقة عمل الموظفين، وقد يعيد توزيع المسؤوليات بين الأقسام. دون تدريب ومشاركة من المستخدمين في التصميم، يلجأ الموظفون إلى العمل خارج النظام، فتضيع فائدة الـ Integration.

**ضعف تحليل الـ Requirements.** الـ Requirements غير الواضحة أو غير المكتملة في البداية تتحول إلى تعديلات متتالية أثناء التطوير، وهي أعلى مراحل المشروع تكلفة في التغيير.

للمطور دور مباشر في التحدي الأول والأخير على الأقل: باقتراح الـ Configuration قبل الـ Customization، وبطرح الأسئلة التي تكشف غموض الـ Requirements قبل البدء في الكتابة.

---

## أنظمة ERP في السوق

ينقسم السوق إلى أنظمة تجارية Closed-source وأخرى Open-source. من أشهر الأنظمة التجارية SAP S/4HANA، وOracle NetSuite وOracle Fusion Cloud ERP، وMicrosoft Dynamics 365. ومن الأنظمة الـ Open-source نسخة Odoo Community وERPNext.

تتميز الأنظمة الـ Open-source بإتاحة الـ Source Code للاطلاع والتعديل، وبانخفاض تكلفة الترخيص، ووجود مجتمعات مطورين نشطة. في المقابل، تقع مسؤولية الصيانة والدعم في الغالب على المؤسسة أو على شريك تنفيذ تتعاقد معه.

ويحتل Odoo موقعًا خاصًا بين هذه الأنظمة، إذ يجمع نسخة Open-source وأخرى تجارية مبنيتين على Framework واحد، ويغطي إلى جانب Modules الـ ERP التقليدية تطبيقات مثل Website وE-commerce وMarketing. وهذا موضوع الفصل التالي.

---

## Summary

- ‏ERP نظام متكامل يدير عمليات المؤسسة الأساسية بالاعتماد على Database مشتركة، وجوهره مبدأ الـ Single Source of Truth.
- تطور المفهوم من MRP إلى MRP II ثم ERP، ثم امتد إلى خارج المؤسسة وإلى الـ Cloud.
- من خصائصه: Unified Database، وModularity، وIntegration، وReal-time Processing، وStandardized Processes، وAccess Control وAudit Trail.
- العمليات مثل Order to Cash وProcure to Pay تعبر عدة Modules، وأي تعديل في خطوة منها قد يؤثر في غيرها.
- تُعالج الفجوات بين الـ Requirements والنظام بالـ Configuration أولًا، ثم بالـ Customization عند الضرورة فقط.
- الإفراط في الـ Customization من أهم أسباب تعثر مشاريع ERP.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| ERP | نظام متكامل يدير العمليات الأساسية للمؤسسة بالاعتماد على Database مشتركة |
| Single Source of Truth | مبدأ تسجيل البيان مرة واحدة عند مصدره واعتماد كل الأطراف عليه |
| MRP / MRP II | أنظمة تخطيط المواد ثم موارد التصنيع، وهي المراحل التي سبقت ERP |
| Module | وحدة وظيفية في نظام ERP تغطي مجالًا محددًا كالمبيعات أو المحاسبة |
| Order to Cash | العملية الممتدة من عرض السعر إلى تحصيل قيمة البيع |
| Procure to Pay | العملية الممتدة من طلب الشراء إلى سداد قيمة فاتورة المورد |
| On-premise / Cloud / Hybrid | ‏Deployment Models تضع النظام على Servers المؤسسة أو لدى المورد أو بالجمع بينهما |
| Fit-Gap Analysis | مقارنة الـ Requirements بإمكانات النظام لتحديد ما يُلبّى وما يمثل فجوة |
| Configuration | ضبط سلوك النظام من إعداداته دون كتابة كود |
| Customization | تعديل سلوك النظام أو إضافة وظائف إليه بكتابة كود |
| Data Migration | نقل البيانات من الأنظمة القديمة إلى النظام الجديد |

---

## Review Questions

**1.** مؤسسة تستخدم برنامجًا محاسبيًا وبرنامجًا مستقلًا للمخزون، ويُصدِّر موظف ملفًا من الثاني إلى الأول نهاية كل يوم. هل يمكن وصف هذا الترتيب بأنه نظام ERP؟ علّل إجابتك.

> [!success]- الإجابة
> لا. البرنامجان يحتفظ كل منهما ببياناته الخاصة، والنقل بينهما يدوي ودوري. يغيب الـ Real-time Integration والـ Unified Database، فتبقى البيانات متباينة بين البرنامجين طوال اليوم، ويتعرض النقل اليدوي للخطأ.

**2.** ما الفرق في النطاق بين MRP وMRP II وERP؟

> [!success]- الإجابة
> يقتصر MRP على تخطيط المواد اللازمة للإنتاج. ويضيف MRP II موارد التصنيع الأخرى كالآلات والعمالة ويربطها بالمالية. أما ERP فيشمل المؤسسة كلها، من المالية والموارد البشرية إلى المبيعات والمشتريات والـ Supply Chain.

**3.** اذكر الـ Modules التي تشارك في عملية Order to Cash، وأثر خطوة الـ Delivery في كل منها.

> [!success]- الإجابة
> ‏Sales وInventory وAccounting. الـ Delivery يُتم جزءًا من الـ Sales Order في Sales، ويخفض الرصيد في Inventory، ويؤثر في قيمة المخزون والتكلفة في Accounting، ويمهّد لإصدار الـ Invoice.

**4.** صنّف كل Requirement مما يلي إلى Configuration أو Customization، مع التعليل:

- أ) إضافة ضريبة قيمة مضافة بنسبة 15% على خدمات الكشف.
- ب) حساب عمر المريض تلقائيًا من تاريخ ميلاده وعرضه في شاشته.
- ج) منع إلغاء الموعد إذا بقي على وقته أقل من ساعتين.

> [!success]- الإجابة
> - أ) Configuration: تعريف الضرائب متاح من إعدادات Accounting.
> - ب) Customization: الـ Model الخاص بالمريض غير موجود في Odoo أصلًا، وحساب قيمة Field تلقائيًا من Field آخر (ما يسمى لاحقًا Computed Field) يتطلب كودًا.
> - ج) Customization: قاعدة عمل خاصة بالمجال تتطلب كودًا يتحقق من الشرط عند الإلغاء.

**5.** لماذا يُعدّ الإفراط في الـ Customization خطرًا على المؤسسة على المدى البعيد، حتى لو كانت التخصيصات تعمل بشكل صحيح اليوم؟

> [!success]- الإجابة
> لأن كل تخصيص يجب أن يُصان ويُختبر ويُنقل عند كل Upgrade. ومع تراكم التخصيصات ترتفع تكلفة الـ Upgrade حتى تعجز المؤسسة عنه، فتبقى على إصدار قديم يفتقد التحسينات والإصلاحات الأمنية والدعم.

**6.** ما المقصود بالـ Fit-Gap Analysis؟ وفي أي مرحلة من المشروع يُجرى؟

> [!success]- الإجابة
> مقارنة كل Requirement بما يقدمه النظام، وتحديد ما يُلبّى كما هو وما يمثل فجوة، ثم تحديد طريقة معالجة كل فجوة. ويُجرى في بداية المشروع، قبل الـ Configuration والـ Development، لأن نتائجه تحدد نطاق العمل وتكلفته.

---

## Sources

- [Gartner — Enterprise Resource Planning (ERP)](https://www.gartner.com/en/information-technology/glossary/enterprise-resource-planning-erp)
- [Wikipedia — Enterprise resource planning](https://en.wikipedia.org/wiki/Enterprise_resource_planning)
- [Wikipedia — Material requirements planning](https://en.wikipedia.org/wiki/Material_requirements_planning)
- [Odoo 20 — User Documentation](https://www.odoo.com/documentation/20.0/applications.html)

---

**Previous:** [00 Course Overview](00%20Course%20Overview.md) · [Syllabus](../SYLLABUS.md) · **Next:** [02 Odoo as an ERP Platform](02%20Odoo%20as%20an%20ERP%20Platform.md)
