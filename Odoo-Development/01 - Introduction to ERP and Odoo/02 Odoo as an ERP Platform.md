---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 1
kind: chapter
status: complete
---
# 02 Odoo as an ERP Platform

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#نشأة Odoo|نشأة Odoo]]
- [[#Apps|Apps]]
- ‏[[#‏Community وEnterprise|Community وEnterprise]]
- [[#Release Cycle|Release Cycle]]
- [[#Hosting Options|Hosting Options]]
- [[#Third-party Modules|Third-party Modules]]
- [[#ما يمكن إنجازه دون كود|ما يمكن إنجازه دون كود]]
- [[#قرارات المشروع الأولى|قرارات المشروع الأولى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

عرض الفصل السابق مفهوم ERP بصورة عامة. ينتقل هذا الفصل إلى Odoo تحديدًا: ما الذي يقدمه، وكيف تختلف نسخه، وكيف يُستضاف، وما الذي يمكن تحقيقه فيه بالإعدادات وحدها.

هذه المعلومات ليست وصفًا تسويقيًا للمنتج، بل أساس لثلاثة قرارات يتخذها المطور في بداية أي مشروع: أي Edition سيُستخدم، وأي إصدار، وأين سيعمل النظام. فكل قرار منها يحدد ما يستطيع المطور فعله، وما لا يستطيعه.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يصف تطبيقات Odoo الرئيسية ويحدد ما يحتاجه منها مشروع معين.
2. يقارن بين Community وEnterprise من حيث الترخيص والمحتوى.
3. يشرح الـ Release Cycle في Odoo وأثره على اختيار الإصدار.
4. يختار بين Odoo Online وOdoo.sh والـ On-premise لمشروع يحتاج Custom Modules، ويبرر اختياره.
5. يميز ما يمكن تحقيقه بالـ Configuration في Odoo مما يحتاج Development.

---

## نشأة Odoo

بدأ Odoo في بلجيكا عام 2005 باسم **TinyERP**، على يد Fabien Pinckaers، ثم تغير اسمه إلى **OpenERP**، ثم إلى **Odoo** عام 2014. ولم يكن تغيير الاسم الأخير شكليًا: فقد عكس توسع المنتج من نظام ERP تقليدي إلى منصة تطبيقات أعمال تشمل إنشاء المواقع والتجارة الإلكترونية والتسويق، إلى جانب الـ Modules المالية والتشغيلية.

تتولى شركة Odoo S.A. تطوير Odoo، ويجري التطوير بشكل مفتوح على GitHub، ويسهم فيه مجتمع واسع من المطورين والشركاء حول العالم.

---

## Apps

يتكون Odoo من تطبيقات (Apps) يثبّت منها المستخدم ما يحتاجه. التطبيق في Odoo هو Module أو مجموعة Modules تقدم وظيفة متكاملة لمجال معين، ويظهر للمستخدم في قائمة التطبيقات الرئيسية.

| المجال | أمثلة على التطبيقات |
|---|---|
| Finance | ‏Invoicing، Accounting، Expenses |
| Sales | ‏CRM، Sales، Point of Sale |
| Websites | ‏Website، eCommerce، eLearning، Forum |
| Supply Chain | ‏Inventory، Purchase، Manufacturing |
| Human Resources | ‏Employees، Recruitment، Time Off، Attendances |
| Marketing | ‏Email Marketing، Events، Surveys |
| Services | ‏Project، Timesheets |
| Productivity | ‏Discuss، Calendar، Contacts |

ما يجعل هذه التطبيقات نظام ERP وليس مجموعة برامج متجاورة هو أنها مبنية على Framework واحد وDatabase واحدة. فجهة الاتصال في Contacts هي نفسها العميل في Sales، والمورد في Purchase، والطرف في الـ Invoice. وتثبيت تطبيق جديد لا يُنشئ نسخة جديدة من هذه البيانات، بل يضيف إليها Fields ووظائف جديدة.

> [!NOTE]
> اسم التطبيق في الواجهة يختلف غالبًا عن الاسم التقني للـ Module في الكود. تطبيق Invoicing مثلًا اسمه التقني `account`، وتطبيق Employees اسمه `hr`. ستحتاج الاسم التقني في كل ما يتعلق بالتطوير، وسيعرض الفصل 06 طريقة كشفه من الواجهة.

---

## ‏Community وEnterprise

يُقدَّم Odoo بنسختين (Editions):

**‏Odoo Community.** نسخة Open-source مرخصة بـ LGPL-3، وهو ترخيص يسمح باستخدام الكود وتعديله، ويسمح ببناء Modules عليه بأي ترخيص يختاره المطور، بشرط أن تبقى تعديلات كود Odoo نفسه بالترخيص ذاته. والـ Source Code الخاص بها متاح للجميع على GitHub. تتضمن الـ Framework كاملًا ومعظم التطبيقات الأساسية. يحتوي الـ Repository الخاص بـ Odoo 20 Community على أكثر من 600 Module.

**‏Odoo Enterprise.** نسخة تجارية بترخيص مدفوع، تتضمن كل ما في Community، مضافًا إليه Modules وميزات إضافية، مثل أدوات المحاسبة المتقدمة، وتطبيقات مثل Helpdesk وAppointments، وأداة Studio لتخصيص الواجهات دون كود.

النقطة الجوهرية للمطور أن **Enterprise ليست نظامًا مختلفًا**. هي مجموعة Modules إضافية تعمل فوق Community بالـ Framework ذاته. لذلك فإن كل ما يتعلمه الطالب في هذا المقرر ينطبق على النسختين، والفرق العملي الوحيد أن مطور Enterprise يضيف مجلد Modules الـ Enterprise إلى قائمة المجلدات التي يبحث فيها Odoo عن الـ Modules، وهي الخيار `addons_path` الذي يشرحه الفصل 05. وكود Enterprise ليس منشورًا للعموم، بل يحصل عليه مشتركو Enterprise وشركاء Odoo.

ومن الأمثلة التي تمس مشروع المقرر مباشرة أن تطبيق **Appointments** متاح في Enterprise فقط. ولهذا يبني المقرر نظام المواعيد الخاص بالمستشفى من الصفر على Community، وهو قرار يخدم الغرض التعليمي أيضًا لأنه يغطي معظم مفاهيم الـ Framework.

---

## Release Cycle

تصدر Odoo إصدارًا رئيسيًا (Major Version) كل عام تقريبًا، ويُعلن عادة في مؤتمر Odoo Experience في الخريف. فقد صدر Odoo 19 عام 2025، وOdoo 20 في سبتمبر 2026.

وبين الإصدارات الرئيسية تصدر إصدارات وسيطة لعملاء Odoo Online فقط، تحمل أسماء مثل `saas-19.1` و`saas-19.2`. هذه الإصدارات لا تُقدَّم للـ On-premise، لكنها مهمة للمطور لسبب واحد: التغييرات التي تحملها تتجمع في الإصدار الرئيسي التالي. فالتغيير الذي ظهر في `saas-19.4` يصبح جزءًا من Odoo 20.

وتلتزم Odoo بدعم آخر ثلاثة إصدارات رئيسية بإصلاح الأخطاء والتحديثات الأمنية. وينتج عن ذلك أمران:

- المؤسسة التي تبقى على إصدار قديم تخرج من نطاق الدعم بعد ثلاث سنوات تقريبًا، فتحتاج إلى Upgrade.
- المطور يعمل في الواقع على أكثر من إصدار في الوقت نفسه، لأن عملاءه لا يرقّون أنظمتهم في وقت واحد.

> [!IMPORTANT]
> الكود المكتوب لإصدار لا يعمل بالضرورة على إصدار آخر. تتغير بين الإصدارات أسماء بعض الـ APIs وصيغة بعض الـ Views وطريقة تعريف الـ Permissions. ومن أمثلة ذلك أن Odoo 20 يستخدم نظام Permissions جديدًا يختلف عما كان في Odoo 19 وما قبله، وسيعرضه الفصل 10. لذلك يجب أن يُحدَّد الإصدار في بداية كل مشروع، وأن يُراجع الـ Changelog الرسمي عند الانتقال بين إصدارين.

---

## Hosting Options

يُشغَّل Odoo بإحدى ثلاث طرق، تختلف في من يدير الـ Servers، وفي ما يُسمح للمطور بفعله.

**‏Odoo Online.** خدمة SaaS (Software as a Service، أي برنامج جاهز يُستخدم عبر المتصفح دون تثبيت أو إدارة Servers) تستضيفها Odoo S.A. وتديرها بالكامل. لا يحتاج العميل إلى Servers أو فريق تشغيل، وتُرقّى الـ Database الخاصة به تلقائيًا. لكن التوثيق الرسمي ينص على أن Odoo Online **لا تقبل Custom Modules ولا Modules من Odoo Apps Store** (المتجر الرسمي لـ Modules يطورها آخرون، ويأتي في قسم Third-party Modules). التخصيص فيها مقصور على ما تتيحه الواجهة، ومنه Studio، وهو أداة في Enterprise تتيح إنشاء Fields وData Models بسيطة وتعديل الشاشات بالسحب والإفلات دون كود.

**‏Odoo.sh.** منصة سحابية من نوع PaaS (Platform as a Service، أي منصة يرفع إليها المطور كوده وتتولى هي التشغيل والبنية التحتية) تقدمها Odoo S.A. للمشاريع التي تحتاج Development. ترتبط مباشرة بـ GitHub Repository، وتوفر بيئات منفصلة للـ Development والـ Staging (نسخة تجريبية مطابقة للإنتاج تُختبر عليها التغييرات قبل نشرها) والـ Production، وتشغّل الـ Tests تلقائيًا مع كل Commit، وتتولى الـ Backups والمراقبة. تتطلب اشتراك Enterprise.

**‏On-premise.** يُثبَّت Odoo على Servers تملكها المؤسسة أو تستأجرها من أي مزود سحابي، ويتولى فريقها أو شريكها التقني تشغيله. تعمل بالنسختين Community وEnterprise، وتمنح تحكمًا كاملًا في كل شيء، من الـ Modules المثبتة إلى إعدادات الـ Database.

| | Odoo Online | Odoo.sh | On-premise |
|---|---|---|---|
| من يدير الـ Servers | Odoo S.A. | Odoo S.A. | المؤسسة أو شريكها |
| Custom Modules | ❌ | ✅ | ✅ |
| Edition | Enterprise | Enterprise | ‏Community أو Enterprise |
| الـ Upgrades | تلقائية | يطلقها المطور بعد اختبارها على Staging | مسؤولية المؤسسة |

تعمل Odoo Online وOdoo.sh بنسخة Enterprise وحدها، فالـ Community متاحة في الـ On-premise فقط.

يوضح الشكل 2.1 طريقة الاختيار بين الثلاث.

```mermaid
graph TD
    Q1{"هل يحتاج المشروع<br/>Custom Modules؟"}
    Q1 -- لا --> ON[Odoo Online]
    Q1 -- نعم --> Q2{"هل تريد المؤسسة<br/>إدارة الـ Servers بنفسها؟"}
    Q2 -- لا --> SH[Odoo.sh]
    Q2 -- نعم --> OP[On-premise]
```

*الشكل 2.1: اختيار طريقة الاستضافة بحسب حاجة المشروع إلى Development.*

وقد يُضاف إلى ذلك اعتبار تنظيمي: بعض القطاعات، كالقطاع الصحي والحكومي، تُلزم بحفظ البيانات داخل البلد أو على Servers خاضعة لرقابة المؤسسة، مما قد يرجح الـ On-premise بغض النظر عن الاعتبارات التقنية.

---

## Third-party Modules

لا يقتصر ما يُثبَّت على Odoo من Modules على ما تطوره Odoo S.A. فهناك مصدران رئيسيان لـ Modules يطورها آخرون:

**‏Odoo Apps Store.** متجر رسمي يعرض فيه المطورون والشركات Modules مجانية ومدفوعة لكل إصدار.

**‏Odoo Community Association (OCA).** منظمة غير ربحية تدير عشرات الـ Repositories المفتوحة على GitHub، تحتوي Modules مطورة ومراجعة من المجتمع، في مجالات مثل المحاسبة المحلية والتقارير والمخزون.

قبل الاعتماد على Third-party Module في مشروع، يتحقق المطور من أربعة أمور: توافقه مع الإصدار المستخدم، وترخيصه وتوافقه مع ترخيص المشروع، وجودة الكود واستمرار صيانته، والـ Modules القياسية التي يعدّل سلوكها. فالـ Module الخارجي يصبح جزءًا من النظام، وأي خلل فيه يصبح مسؤولية من أدخله.

---

## ما يمكن إنجازه دون كود

ذكر الفصل السابق أن الـ Configuration تُقدَّم على الـ Customization. ولتطبيق هذه القاعدة يحتاج المطور أن يعرف حدود ما يتيحه Odoo دون كود، وهي أوسع مما يتوقعه كثيرون:

- **إعدادات التطبيقات:** لكل تطبيق صفحة Settings تفعّل ميزات وتعطّل أخرى، كتفعيل التعامل بعدة عملات (Multi-currency)، أو بيع المنتج بوحدات قياس مختلفة (Units of Measure) كالقطعة والكرتون.
- **البيانات المرجعية:** الضرائب، وقوائم الأسعار، وشروط الدفع، ومراحل الـ Pipeline (المراحل التي تمر بها فرص البيع في تطبيق CRM)، وأنواع الأنشطة.
- **المستخدمون والـ Groups:** إسناد المستخدمين إلى Groups تحدد الـ Permissions الخاصة بهم.
- **‏Automation Rules:** تنفيذ إجراء تلقائي عند Event معين، وبشرط اختياري على قيم الـ Record، كإرسال بريد عند تغير حالة Record قيمته تتجاوز حدًا معينًا. يوفرها الـ Module `base_automation` الموجود في Community.
- **‏Email Templates:** Templates البريد المرسلة من النظام.
- **التعديل من وضع المطور:** يتيح Developer Mode إضافة Fields وتعديل Views من الواجهة. لكن هذه التعديلات تُحفظ في الـ Database وحدها، لا في كود قابل للمراجعة والنقل، ولذلك لا تُستخدم في مشاريع يديرها فريق تطوير إلا لأغراض الاستكشاف.

القاعدة العملية: إذا كان المتطلب يغير **بيانات** النظام أو **إعداداته**، فغالبًا تكفيه الـ Configuration. وإذا كان يضيف **بنية بيانات جديدة** أو **قاعدة عمل** لا يعرفها النظام، فهو يحتاج Development. وإضافة Field من Developer Mode ممكنة تقنيًا كما سبق، لكنها تبقى خارج الكود، فتُعامل المتطلبات التي تضيف بنية بيانات على أنها Development في أي مشروع يديره فريق تطوير.

---

## قرارات المشروع الأولى

بتطبيق ما سبق على نظام المستشفى:

- **الـ Edition:** Community. يحقق المقرر كل الـ Requirements دون الاعتماد على ميزات Enterprise، وهذا يجعل المشروع متاحًا لكل طالب دون ترخيص.
- **الإصدار:** Odoo 20، الإصدار الرئيسي الأحدث، والذي سيبقى ضمن الدعم أطول فترة.
- **الاستضافة:** On-premise. يحتاج المشروع Custom Modules، فتُستبعد Odoo Online، ولا يتوفر Odoo.sh مع Community. ويتوافق هذا الاختيار أيضًا مع احتمال وجود اشتراطات لحفظ البيانات الطبية محليًا.

أثناء التعلم يعمل الطالب على نسخة On-premise على جهازه، وتُنشر على Server في الفصل 32.

---

## Summary

- ‏Odoo منصة تطبيقات أعمال نشأت باسم TinyERP ثم OpenERP، وتعمل تطبيقاتها على Framework وDatabase مشتركين.
- ‏Community نسخة Open-source بترخيص LGPL-3، وEnterprise تضيف إليها Modules تجارية فوق الـ Framework ذاته.
- يصدر إصدار رئيسي كل عام تقريبًا، وتُدعم آخر ثلاثة إصدارات، والكود لا ينتقل بين الإصدارات تلقائيًا.
- ‏Odoo Online لا تقبل Custom Modules، بخلاف Odoo.sh والـ On-premise.
- الـ Third-party Modules من Apps Store وOCA تُقيَّم قبل اعتمادها من حيث التوافق والترخيص والجودة.
- كثير من الـ Requirements يُلبّى بالإعدادات وAutomation Rules والـ Templates قبل الحاجة إلى كود.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| App | ‏Module أو مجموعة Modules تقدم وظيفة متكاملة وتظهر في قائمة التطبيقات |
| Technical Name | الاسم الذي يُعرف به الـ Module في الكود، مثل `account` |
| Odoo Community | النسخة الـ Open-source من Odoo، بترخيص LGPL-3 |
| Odoo Enterprise | النسخة التجارية، وتضيف Modules وميزات فوق Community |
| Major Version | إصدار رئيسي سنوي، مثل Odoo 20 |
| Odoo Online | استضافة SaaS لا تقبل Custom Modules |
| Odoo.sh | منصة PaaS مرتبطة بـ GitHub وتقبل Custom Modules |
| On-premise | تشغيل Odoo على Servers تديرها المؤسسة |
| OCA | ‏Odoo Community Association، منظمة تدير Modules مفتوحة يطورها المجتمع |
| Automation Rules | إجراءات تلقائية تُعرّف من الواجهة وتُنفَّذ عند Events محددة |

---

## Review Questions

**1.** ما الذي يجعل تطبيقات Odoo نظام ERP وليس مجموعة برامج منفصلة؟

> [!success]- الإجابة
> أنها مبنية على Framework واحد وتشترك في Database واحدة، فالـ Record الواحد، كجهة الاتصال، يُستخدم في كل التطبيقات دون تكرار، وتثبيت تطبيق جديد يضيف إلى البيانات القائمة ولا يُنشئ نسخة منها.

**2.** مطور يعرف بناء Modules على Community. ما الذي يحتاج إلى تعلمه ليطور على Enterprise؟

> [!success]- الإجابة
> لا شيء من حيث المفاهيم والأدوات، لأن Enterprise مجموعة Modules إضافية فوق الـ Framework ذاته. يحتاج فقط إلى الوصول إلى الـ Source Code الخاص بـ Enterprise، المتاح للمشتركين والشركاء، وإضافة مجلده إلى `addons_path`، والتعرف على الـ Modules الإضافية إن كان سيوسّعها.

**3.** عميل على Odoo Online يطلب نوع بيانات جديدًا لتسجيل الأصول الطبية، بالـ Fields والشاشات الخاصة به. ما الخيارات المتاحة له؟

> [!success]- الإجابة
> لا يمكن تثبيت Custom Module على Odoo Online. الخياران: تحقيق المتطلب من الواجهة إن أمكن (بـ Studio، إذا كان المتطلب بسيطًا يكفيه ما تتيحه)، أو الانتقال إلى Odoo.sh أو الـ On-premise لتطوير Module مخصص.

**4.** لماذا يهتم المطور الذي يعمل على On-premise بالتغييرات التي تظهر في إصدارات `saas-X.Y` مع أنها لا تصدر للـ On-premise؟

> [!success]- الإجابة
> لأن هذه التغييرات تتجمع في الإصدار الرئيسي التالي، فما يظهر في `saas-19.x` يصبح جزءًا من Odoo 20. متابعتها تساعد على توقع ما سيتغير في الكود عند الـ Upgrade.

**5.** صنّف ما يلي إلى Configuration أو Development في Odoo، مع التعليل:

- أ) إرسال بريد للمدير عند تأكيد أي أمر بيع (Sales Order) تتجاوز قيمته مئة ألف.
- ب) إضافة Model يسجل نتائج التحاليل المخبرية لكل مريض.
- ج) إضافة شرط دفع جديد "صافي 45 يومًا".

> [!success]- الإجابة
> - أ) Configuration: يمكن تحقيقه بـ Automation Rule بشرط على المبلغ وإجراء إرسال بريد.
> - ب) Development: بنية بيانات جديدة لا يعرفها النظام.
> - ج) Configuration: شروط الدفع بيانات مرجعية تُضاف من إعدادات Accounting.

**6.** اذكر أربعة أمور يتحقق منها المطور قبل اعتماد Module من OCA في مشروع.

> [!success]- الإجابة
> توافقه مع إصدار Odoo المستخدم، وترخيصه وتوافقه مع ترخيص المشروع، وجودة الكود واستمرار صيانته، والـ Modules القياسية التي يعدّل سلوكها.

---

## Sources

- [Odoo 20 — User Documentation](https://www.odoo.com/documentation/20.0/applications.html)
- [Odoo 20 — Odoo Online](https://www.odoo.com/documentation/20.0/administration/odoo_online.html)
- [Odoo 20 — Odoo.sh](https://www.odoo.com/documentation/20.0/administration/odoo_sh.html)
- [Odoo 20 — Supported Versions](https://www.odoo.com/documentation/20.0/administration/supported_versions.html)
- [Odoo 20 — Community Source Code](https://github.com/odoo/odoo/tree/20.0)
- [Odoo Community Association (OCA)](https://odoo-community.org/)
- [Wikipedia — Odoo](https://en.wikipedia.org/wiki/Odoo)

---

**Previous:** [01 Enterprise Resource Planning](01%20Enterprise%20Resource%20Planning.md) · [Syllabus](../SYLLABUS.md) · **Next:** [03 Odoo Architecture](03%20Odoo%20Architecture.md)
