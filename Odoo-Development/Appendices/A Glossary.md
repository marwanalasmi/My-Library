---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 0
kind: appendix
status: complete
---
# A Glossary

قاموس المصطلحات التقنية في المقرر، مجمّعًا من أقسام Key Terms في الفصول. يحدد الـ Column الأخير الفصل الذي عرّف المصطلح، والفصول التي عادت إليه.

## Table of Contents

- [[##|#]]
- [[#A|A]]
- [[#B|B]]
- [[#C|C]]
- [[#D|D]]
- [[#E|E]]
- [[#F|F]]
- [[#G|G]]
- [[#H|H]]
- [[#I|I]]
- [[#J|J]]
- [[#K|K]]
- [[#L|L]]
- [[#M|M]]
- [[#N|N]]
- [[#O|O]]
- [[#P|P]]
- [[#Q|Q]]
- [[#R|R]]
- [[#S|S]]
- [[#T|T]]
- [[#U|U]]
- [[#V|V]]
- [[#W|W]]
- [[#X|X]]

---

## #

| المصطلح | التعريف | الفصل |
|---|---|---|
| `@api.model` | ‏Decorator لـ Method لا تتعلق بـ Records معينة | 13 |
| `@api.ondelete` | ‏Decorator لـ Method تمنع الحذف بحسب شروط | 17 |
| `_commit_progress` | ‏Method تحفظ تقدم الـ Cron وتسجل المتبقي | 26 |
| `_name` | الاسم التقني للـ Model | 09 |
| `_origin` | الـ Record الأصلي في الـ Database عند العمل على Record مؤقت في الـ Onchange | 16 |
| `_read_group` | تجميع الـ Records وحساب Aggregates داخل الـ Database | 13 |
| `_rec_name` | الـ Field الذي يُعرض اسمًا للـ Record | 09 |


## A

| المصطلح | التعريف | الفصل |
|---|---|---|
| AbstractModel | ‏Model بلا Table يُستخدم لمشاركة الـ Fields والـ Methods | 09 |
| Access Record | Record يربط Model وGroup وعمليات مسموحة (`ir.access`) | 10 |
| `access` Operator | شرط يتحقق من Permission المستخدم على Record مرتبط | 25 |
| `AccessError` | الـ Exception الذي يُرفع عند رفض عملية لنقص الـ Permission | 10 |
| `account.move` | الـ Model الذي يخزن الفواتير والقيود المحاسبية | 24 |
| Action | Record يحدد ما يحدث عند تنفيذه، كفتح شاشة | 11 |
| Action Button | زر ينفذ Action (`type="action"`) | 18 |
| `active_ids` | IDs الـ Records التي فُتح منها الـ Action | 20 |
| `active_test` | Key Context يحدد استبعاد الـ Records المؤرشفة من البحث | 15 |
| Activity | مهمة مجدولة على Record لمستخدم محدد | 23 |
| Addons Path | قائمة المجلدات التي يبحث فيها Odoo عن الـ Modules | 05 |
| Aggregator | طريقة تجميع الـ Field الرقمي، مثل `sum` و`avg` | 19 |
| `any` | ‏Operator يتحقق من وجود Record مرتبط يحقق Domain فرعيًا | 14 |
| API Key | Key يمثل مستخدمًا في Requests الـ API | 28 |
| App | ‏Module أو مجموعة Modules تقدم وظيفة متكاملة وتظهر في قائمة التطبيقات | 02 |
| Application | ‏Module بقيمة `application: True` يظهر تطبيقًا مستقلًا | 07 |
| `arch` | الـ Field الذي يحتوي تعريف XML للـ View | 11 |
| Archive | إخفاء الـ Record بجعل `active` بقيمة `False` بدل حذفه | 09 |
| Assertion | فحص في الـ Test يفشل إذا لم يتحقق | 30 |
| Asset Bundle | مجموعة ملفات واجهة تُحمَّل معًا في المتصفح | 29 |
| `auth` | طريقة تحديد هوية المستخدم في الـ Route | 27 |
| Auto Install | تثبيت الـ Module تلقائيًا عند تثبيت كل الـ Dependencies الخاصة به | 07 |
| Automated Test | كود يتحقق من سلوك كود آخر ويُنفذ آليًا | 30 |
| Automatic Fields | ‏Fields يضيفها Odoo لكل Model، مثل `id` و`create_date` | 09 |
| Automation Rule | قاعدة تُعرَّف من الواجهة وتنفذ إجراءً عند Event | 26 |
| Automation Rules | إجراءات تلقائية تُعرّف من الواجهة وتُنفَّذ عند Events محددة | 02 |


## B

| المصطلح | التعريف | الفصل |
|---|---|---|
| Backup | Backup من الـ Database والـ Filestore | 32 |
| Batch Processing | معالجة الـ Records على دفعات بدل دفعة واحدة | 26 |
| Bearer Authentication | الـ Authentication بـ Key في الـ Header `Authorization` | 28 |
| Binding | ربط Action بـ Model ليظهر في قائمة Actions الخاصة به | 20 |
| Blueprint | وصف للبيانات التي يولدها الـ Module المسمى `populate` | 31 |
| Bootstrap | CSS Library يعتمد عليها الـ Web Client | 19 |
| Breakpoint | علامة على سطر يتوقف عنده التنفيذ | 06 |
| `browse` | الحصول على Recordset من IDs معروفة | 13 |
| Build Tools | أدوات بناء الـ Packages التي تحتوي كودًا بلغة C أو C++ | 04 |


## C

| المصطلح | التعريف | الفصل |
|---|---|---|
| Cache | ذاكرة الـ ORM التي تحفظ قيم الـ Fields المحملة | 13 |
| Calendar View | عرض الـ Records الزمنية على تقويم | 19 |
| Card Template | Template البطاقة في الـ Kanban، ويُكتب بـ QWeb | 19 |
| Chatter | سجل الرسائل والتعديلات والأنشطة على الـ Record | 23 |
| `CHECK` | Constraint يشترط تحقق Expression على القيم | 17 |
| `check_company` | Attribute تفحص اتساق شركة الـ Record المرتبط | 25 |
| Client | البرنامج الخارجي الذي يستدعي الـ API | 28 |
| Client Action | شاشة يرسمها OWL Component (`ir.actions.client`) | 29 |
| Command | تعليمة تحدد العملية المطلوبة على Relational Field عند الكتابة فيه | 12 |
| Commit / Rollback | حفظ الـ Transaction أو إلغاؤها | 06 |
| Comodel | الـ Model الذي يشير إليه الـ Relational Field | 12 |
| `company_ids` | الشركات المفعلة في Session المستخدم | 25 |
| Component | وحدة واجهة بحالة وTemplate | 29 |
| Composite Index | ‏Index على أكثر من Column | 31 |
| Compute Method | الـ Method التي تحسب قيمة الـ Computed Field | 16 |
| Computed Field | ‏Field تُحسب قيمته بـ Method | 16 |
| Condition | شرط واحد بصيغة `(field, operator, value)` | 14 |
| Configuration | ضبط سلوك النظام من إعداداته دون كتابة كود | 01 |
| Configuration File | ملف INI يقرأ منه Odoo إعداداته، ويُمرَّر بالخيار `-c` | 05 |
| Constraint | قاعدة تُفحص عند كل كتابة في البيانات | 17 |
| Context | ‏`dict` يحمل قيمًا تؤثر في سلوك العمليات | 15 |
| `context_timestamp` | تحويل Datetime من UTC إلى توقيت المستخدم | 15 |
| Controller | كود يستقبل Requests HTTP على Route محدد | 03, 27 |
| Cron Worker | العملية التي تنفذ الـ Crons في الخلفية | 26 |
| CRUD | العمليات الأربع: Create وRead وUpdate وDelete | 10 |
| CRUD Methods | ‏`create` و`read` و`write` و`unlink` | 13 |
| CSRF | هجوم يرسل Requests باسم مستخدم مسجل الدخول من موقع آخر | 27 |
| CSRF Token | قيمة سرية في الـ Form تثبت أن الـ Request صادر من الموقع نفسه | 27 |
| Cursor | الاتصال بالـ Database الذي تُنفَّذ عبره الـ Queries | 15 |
| Customization | تعديل سلوك النظام أو إضافة وظائف إليه بكتابة كود | 01 |


## D

| المصطلح | التعريف | الفصل |
|---|---|---|
| Data Directory | المجلد الذي يحفظ فيه Odoo الـ Filestore والـ Sessions | 05 |
| Data File | ملف XML أو CSV يُكتب محتواه في الـ Database عند التثبيت والتحديث | 07, 08 |
| Data Migration | نقل البيانات من الأنظمة القديمة إلى النظام الجديد | 01 |
| Database Manager | صفحة في Odoo لإنشاء الـ Databases وحذفها ونسخها، تحميها الـ Master Password | 05 |
| `dbfilter` | Expression يحدد الـ Databases التي يخدمها الـ Server | 32 |
| Debugger | أداة توقف تنفيذ البرنامج وتعرض حالته | 06 |
| Decoration | تلوين الـ Row أو الـ Element بحسب شرط | 19 |
| Default Value | قيمة تُعيَّن للـ Field عند إنشاء الـ Record | 09 |
| Delegation Inheritance | ربط كل Record بـ Record في Model آخر وعرض Fields الخاصة به (`_inherits`) | 22 |
| Demo Data | بيانات تجريبية تأتي مع الـ Modules وتُحمَّل عند الطلب | 05, 07, 08 |
| Deny by Default | مبدأ يمنع الوصول ما لم تُمنح Permission صريحة | 10 |
| Dependency | ‏Module يعتمد عليه Module آخر ويُذكر في `depends` | 07, 16 |
| Developer Mode | وضع في واجهة Odoo يعرض المعلومات والأدوات التقنية | 06 |
| Dimension | ‏Field تُجمع الـ Records بحسبه في التحليل | 19 |
| Directive | Attribute تبدأ بـ `t-` تتحكم في توليد الـ Template | 21 |
| `docs` | الـ Records التي يُطبع لها التقرير | 21 |
| Domain | List شروط تحدد مجموعة من الـ Records | 14 |
| `Domain` API | الـ Class الذي يبني الـ Domains ويدمجها في Python | 14 |


## E

| المصطلح | التعريف | الفصل |
|---|---|---|
| Email Template | Template بريد يتضمن بيانات الـ Record (`mail.template`) | 23 |
| `env` | الـ Environment الذي يُستخدم للوصول إلى الـ Models وبيانات الـ Session | 06 |
| `env.ref` | الوصول إلى Record بالـ External ID الخاص به | 15 |
| Environment | Object يحمل الـ Cursor والمستخدم والـ Context ومؤشر الـ Permissions | 15 |
| ERP | نظام متكامل يدير العمليات الأساسية للمؤسسة بالاعتماد على Database مشتركة | 01 |
| `eval` | Python Expression يُقيَّم عند تحميل الملف | 08 |
| `EXPLAIN ANALYZE` | أمر يعرض خطة تنفيذ Query وزمنه الفعلي | 31 |
| Extension | إضافة Fields وMethods إلى Model قائم بـ `_inherit` | 22 |
| External API | واجهة تتيح للأنظمة الخارجية استدعاء Methods الـ Models | 28 |
| External ID | اسم ثابت للـ Record بالصيغة `module.name` | 08 |
| External Layout | الـ Header والتذييل الخاصان بالشركة في التقارير | 21 |


## F

| المصطلح | التعريف | الفصل |
|---|---|---|
| Field | Element بيانات في الـ Model يقابله Column في الـ Table | 09 |
| Field Path | Path يتبع الـ Relational Fields بنقاط في الشرط | 14 |
| Field Widget | Component يعرض قيمة Field في الـ Views | 29 |
| Field-level Access | تقييد Field بـ Groups عبر الـ Attribute `groups` | 25 |
| Filestore | مجلد على الـ Server تُحفظ فيه الملفات المرفقة | 03 |
| Filter | شرط جاهز في الـ Search View يفعّله المستخدم | 11 |
| Fit-Gap Analysis | مقارنة الـ Requirements بإمكانات النظام لتحديد ما يُلبّى وما يمثل فجوة | 01 |
| Follower | ‏Contact تصله رسائل الـ Record وإشعاراته | 23 |
| Footer | منطقة الأزرار أسفل النافذة المنبثقة | 20 |
| `Form` | أداة تحاكي إدخال المستخدم في الـ Form View | 30 |
| Form View | عرض Record واحد وتعديله | 11 |


## G

| المصطلح | التعريف | الفصل |
|---|---|---|
| Graph View | رسم بياني للبيانات المجمعة | 19 |
| Group | مجموعة مستخدمين تُمنح Permissions مشتركة (`res.groups`) | 10 |
| Group By | تجميع الـ Records بحسب قيمة Field | 11 |


## H

| المصطلح | التعريف | الفصل |
|---|---|---|
| HOOT | الـ Framework الخاص بـ Odoo لـ JavaScript Tests | 30 |
| `HttpCase` | ‏Class لـ Tests HTTP والمتصفح | 30 |


## I

| المصطلح | التعريف | الفصل |
|---|---|---|
| `i18n export` | الأمر الذي يولد ملفات الترجمة للـ Module | 33 |
| Idempotent | عملية لا يتكرر أثرها إذا نُفذت أكثر من مرة | 26 |
| Implied Group | ‏Group يكتسبه المستخدم تلقائيًا من Group آخر ينتمي إليه | 10 |
| Import | تحميل بيانات من ملف عبر الواجهة | 08 |
| Index | بنية في الـ Database تسرّع البحث في Column | 09, 31 |
| Inheritance | تعديل Model أو View قائم من Module آخر | 22 |
| Integration Module | ‏Module يربط بين Modules مستقلة ويعتمد عليهما | 24 |
| Integration User | مستخدم مخصص لنظام خارجي بـ Permissions محددة | 28 |
| Inverse Field | الـ Many2one الذي يعتمد عليه الـ One2many | 12 |
| Inverse Method | ‏Method تكتب تعديل الـ Computed Field في مصادره | 16 |
| Invoice Line | سطر منتج أو خدمة في الفاتورة | 24 |
| `ir.model.data` | الـ Model الذي يربط الـ External IDs بالـ Records | 08 |


## J

| المصطلح | التعريف | الفصل |
|---|---|---|
| JSON-2 API | الـ External API المعتمد في Odoo 20 | 28 |
| JSON-RPC | بروتوكول تستخدمه الواجهة لاستدعاء Methods على الـ Server عبر HTTP | 03 |
| `justMyCode` | إعداد يحدد هل يتوقف الـ Debugger داخل كود الـ Libraries أم لا | 06 |


## K

| المصطلح | التعريف | الفصل |
|---|---|---|
| Kanban View | عرض الـ Records بطاقات مجمعة في Columns | 19 |


## L

| المصطلح | التعريف | الفصل |
|---|---|---|
| `launch.json` | ملف إعدادات التشغيل والـ Debugging في VS Code | 06 |
| Lifecycle Hook | Function تُنفذ في مرحلة محددة من حياة الـ Component | 29 |
| List View | عرض الـ Records على شكل Rows في Table | 11 |
| Log Handler | إعداد يحدد مستوى Logger معين | 31 |
| Log Level | مستوى خطورة رسالة الـ Log | 05 |
| Log Note | ملاحظة داخلية لا تُرسل خارج المؤسسة | 23 |
| Logger | اسم الجزء من الكود الذي كتب رسالة الـ Log | 05, 31 |


## M

| المصطلح | التعريف | الفصل |
|---|---|---|
| Mail Queue | طابور الرسائل الصادرة قبل إرسالها | 23 |
| `mail.activity.mixin` | ‏Mixin يضيف الأنشطة المجدولة | 23 |
| `mail.thread` | ‏Mixin يضيف الرسائل والتتبع والمتابعين | 23 |
| Major Version | إصدار رئيسي سنوي، مثل Odoo 20 | 02 |
| Major Version Upgrade | الانتقال بين إصدارين رئيسيين من Odoo | 33 |
| Manifest | الملف `__manifest__.py` الذي يصف الـ Module وDependencies الخاصة به | 03, 07 |
| Many2many | ربط عدة Records بعدة Records عبر Table وسيط | 12 |
| Many2one | ربط كل Record بـ Record واحد، ويُخزَّن Column Foreign Key | 12 |
| `Markup` | Object يمثل HTML آمنًا ويرمّز القيم المدرجة فيه | 23 |
| Master Password | الـ Password التي تحمي عمليات إدارة الـ Databases من الواجهة | 05 |
| Measure | قيمة رقمية تُحسب لكل مجموعة | 19 |
| Menu Item | Element لـ Menu يفتح Action أو يحتوي Menus فرعية (`ir.ui.menu`) | 11 |
| Metadata | بيانات تصف النظام نفسه، كتعريفات الـ Models والـ Views | 03 |
| Migration Script | Script ينقل البيانات عند تحديث الـ Module إلى نسخة جديدة | 33 |
| Migration Stage | مرحلة تنفيذ الـ Migration Script: `pre` أو `post` أو `end` | 33 |
| Mixin | ‏`AbstractModel` يعرف سلوكًا مشتركًا ترثه Models أخرى | 22 |
| Model | ‏Python Class يمثل نوعًا من الـ Records ويقابله Table في الـ Database | 09 |
| Module | وحدة وظيفية في نظام ERP تغطي مجالًا محددًا كالمبيعات أو المحاسبة | 01, 07 |
| Module State | حالة الـ Module في الـ Database، مثل `installed` و`uninstalled` | 07 |
| Module Update | إعادة تحميل ملفات بيانات الـ Module وتعديل الـ Tables الخاصة به في الـ Database | 05 |
| `move_type` | نوع الـ Record في `account.move` | 24 |
| MRP / MRP II | أنظمة تخطيط المواد ثم موارد التصنيع، وهي المراحل التي سبقت ERP | 01 |
| Multi-Company | إدارة عدة شركات في Database واحدة | 25 |


## N

| المصطلح | التعريف | الفصل |
|---|---|---|
| N+1 Queries | تنفيذ Query لكل Element في Loop بدل Query واحد للجميع | 13, 31 |
| Neutralize | تعطيل ما يتصل بالعالم الخارجي في نسخة من Production | 32 |
| `nextcall` | موعد التنفيذ التالي للـ Cron | 26 |
| `noupdate` | Attribute تجعل الـ Records تُنشأ عند التثبيت فقط | 08 |


## O

| المصطلح | التعريف | الفصل |
|---|---|---|
| Object Button | زر يستدعي Method في الـ Model (`type="object"`) | 18 |
| OCA | ‏Odoo Community Association، منظمة تدير Modules مفتوحة يطورها المجتمع | 02 |
| Odoo Community | النسخة الـ Open-source من Odoo، بترخيص LGPL-3 | 02 |
| Odoo Enterprise | النسخة التجارية، وتضيف Modules وميزات فوق Community | 02 |
| Odoo Online | استضافة SaaS لا تقبل Custom Modules | 02 |
| Odoo Server | برنامج Python يشغّل الـ Framework والـ Modules، ويُشغَّل بـ `odoo-bin` | 03 |
| Odoo Shell | Python Session تفاعلية متصلة بـ Odoo Database | 06 |
| `odoo-bin` | الملف الذي يُشغَّل به الـ Odoo Server | 04 |
| Odoo.sh | منصة PaaS مرتبطة بـ GitHub وتقبل Custom Modules | 02 |
| On-premise | تشغيل Odoo على Servers تديرها المؤسسة | 02 |
| On-premise / Cloud / Hybrid | ‏Deployment Models تضع النظام على Servers المؤسسة أو لدى المورد أو بالجمع بينهما | 01 |
| Onchange | ‏Method تُنفذ في الـ Form عند تغيير Field قبل الحفظ | 16 |
| `ondelete` | سياسة التعامل مع الـ Records المرتبطة عند حذف الـ Record الذي تشير إليه | 12 |
| One2many | الجانب العكسي لـ Many2one، ولا يُخزَّن | 12 |
| OpenUpgrade | مشروع OCA لـ Upgrade بيانات Odoo Community بين الإصدارات | 33 |
| Operator | نوع المقارنة في الشرط، مثل `=` و`ilike` و`in` | 14 |
| Order to Cash | العملية الممتدة من عرض السعر إلى تحصيل قيمة البيع | 01 |
| ORM | طبقة تحول التعامل مع الـ Tables إلى Python Objects، وتطبق الـ Permissions ومنطق العمل | 03 |
| Overlap | تداخل فترتين زمنيتين | 17 |
| Override | إعادة تعريف Method موروثة مع استدعاء الأصلية بـ `super()` | 18, 22 |
| OWL | الـ JavaScript Framework الذي بُني به الـ Web Client | 03, 29 |


## P

| المصطلح | التعريف | الفصل |
|---|---|---|
| Paper Format | حجم الورق والهوامش (`report.paperformat`) | 21 |
| Patch | تعديل سلوك Component قائم دون استبداله | 29 |
| Payment State | حالة دفع الفاتورة | 24 |
| Peer Authentication | إثبات هوية الاتصال المحلي بالاعتماد على مستخدم نظام التشغيل | 04 |
| Permission | ‏Access Record مرتبط بـ Group، يمنح Permission | 10, 25 |
| Pivot View | Table تحليلي بأبعاد ومقاييس | 19 |
| PO File | ملف ترجمة يربط كل نص أصلي بترجمته | 33 |
| Portal | واجهة المستخدمين الخارجيين على `/my` | 27 |
| Portal Counter | عدد يظهر على بطاقة الـ Portal | 27 |
| Portal User | مستخدم في الـ Group المسمى `base.group_portal` | 27 |
| `portal.entry` | بطاقة في الصفحة الرئيسية للـ Portal | 27 |
| `position` | نوع التعديل في الموضع المحدد | 22 |
| Post | ترحيل الفاتورة واعتمادها محاسبيًا | 24 |
| `post_install` | تنفيذ الـ Test بعد تثبيت كل الـ Modules | 30 |
| PostgreSQL Role | حساب داخل PostgreSQL يتصل به Odoo | 04 |
| Precompute | حساب القيمة قبل إدراج الـ Record في الـ Database | 16 |
| Prefetching | تحميل Field لكل Records الـ Recordset في Query واحد | 13 |
| Prefix Notation | كتابة الـ Operator المنطقي قبل الشروط التي يعمل عليها | 14 |
| Prepare Method | ‏Method تبني قيم Record قبل إنشائه، وتُصمم لتكون قابلة للتوسيع | 24 |
| Primary View | ‏View مبني على آخر بالـ Inheritance دون تعديل الأصل | 22 |
| Private Method | ‏Method يبدأ اسمها بـ `_` ولا يمكن استدعاؤها عبر الـ API | 13 |
| Privilege | تجميع لـ Groups متدرجة تخص تطبيقًا واحدًا (`res.groups.privilege`) | 10 |
| Procure to Pay | العملية الممتدة من طلب الشراء إلى سداد قيمة فاتورة المورد | 01 |
| Production | البيئة التي يعمل عليها النظام فعليًا مع مستخدميه | 32 |
| Profiler | أداة تسجل زمن الـ Functions والـ Queries أثناء عملية | 31 |
| Project Root | المجلد الرئيسي للمشروع، وتُنفَّذ منه كل الأوامر | 04 |
| Props | قيم يمررها الـ Component الأب إلى الابن | 29 |
| Prototype Inheritance | إنشاء Model جديد يرث تعريف Model آخر | 22 |
| `proxy_mode` | إعداد يجعل Odoo يقرأ بيانات الـ Request الأصلية من Headers الـ Proxy | 32 |
| Public Method | ‏Method يمكن استدعاؤها من خارج الـ Server | 28 |
| Python Constraint | ‏Method بـ `@api.constrains` تفحص القيم بعد الكتابة | 17 |


## Q

| المصطلح | التعريف | الفصل |
|---|---|---|
| QWeb | محرك الـ Templates المستخدم في صفحات الموقع والتقارير | 03, 21 |


## R

| المصطلح | التعريف | الفصل |
|---|---|---|
| Reactive State | حالة تعيد رسم الـ Component عند تغيرها، وتُنشأ بـ `proxy` | 29 |
| Record Rule | قاعدة تقيد الوصول إلى Records محددة بشرط | 25 |
| Record-level Access | الـ Permission على Records بعينها لا على الـ Model كله | 25 |
| Recordset | مجموعة مرتبة من Records Model واحد | 13 |
| `ref` | الإشارة إلى Record بالـ External ID | 08 |
| Reference Data | بيانات أساسية يحتاجها الـ Module ويعدلها المستخدم | 08 |
| Registry | Record في الذاكرة يحتوي الـ Models الفعلية لـ Database معينة | 03, 29 |
| Regression | عودة خطأ سبق إصلاحه بسبب تعديل لاحق | 30 |
| Regression Test | Test يُضاف بعد إصلاح خطأ ليمنع عودته | 31 |
| Related Field | ‏Field يعرض قيمة من Record مرتبط | 16 |
| Relation Table | الـ Table الوسيط الذي يخزن علاقة Many2many | 12 |
| Relational Field | ‏Field يربط Record بـ Records من Model آخر | 12 |
| Relative Date | قيمة تاريخ نصية تُحسب عند التنفيذ، مثل `"today +1d"` | 14 |
| Report Action | Record `ir.actions.report` يعرّف التقرير | 21 |
| Report Model | ‏`AbstractModel` يحسب بيانات إضافية للتقرير | 21 |
| `request` | Object الـ Request الحالي في الـ Controller | 27 |
| `requirements.txt` | ملف يحدد الـ Python Packages التي يحتاجها Odoo وإصداراتها | 04 |
| `res.config.settings` | الـ Model الذي توسّعه الـ Modules لإضافة إعداداتها إلى صفحة Settings | 22 |
| Reserved Fields | أسماء Fields لها سلوك خاص، مثل `active` و`state` | 09 |
| Restriction | ‏Access Record دون Group، يقيد الوصول لكل المستخدمين | 10, 25 |
| Reverse Proxy | ‏Server يستقبل الـ Requests من الإنترنت ويمررها إلى Odoo | 32 |
| Route | عنوان URL مرتبط بـ Method في Controller | 27 |
| `rtlcss` | أداة تحول الـ CSS إلى اتجاه اليمين لليسار | 04 |


## S

| المصطلح | التعريف | الفصل |
|---|---|---|
| Scaffold | أمر يُنشئ هيكلًا مبدئيًا لـ Module جديد | 07 |
| Scheduled Action / Cron | ‏Server Action يُنفذ دوريًا بحسب جدول (`ir.cron`) | 26 |
| `search` | البحث عن Records بـ Domain وإرجاعها Recordset | 13 |
| Search Method | ‏Method تحول شرطًا على Computed Field غير مخزن إلى Domain | 16 |
| Search View | تعريف البحث والـ Filters والتجميع | 11 |
| Security Review | مراجعة الكود لاكتشاف ثغرات الـ Permissions | 25 |
| Selection | ‏Field تُختار قيمته من قائمة محددة | 09 |
| Sequence | مولد أرقام متسلسلة بصيغة محددة (`ir.sequence`) | 18 |
| Server Action | ‏Action ينفذ عملية على الـ Server (`ir.actions.server`) | 26 |
| Service | Object مشترك يوفر وظيفة للـ Components | 29 |
| Service Product | منتج من نوع خدمة يُستخدم في الفوترة | 24 |
| `setUpClass` | ‏Method تُنشئ البيانات المشتركة لـ Tests الـ Class مرة واحدة | 30 |
| Single Source of Truth | مبدأ تسجيل البيان مرة واحدة عند مصدره واعتماد كل الأطراف عليه | 01 |
| Singleton | ‏Recordset يحتوي Record واحدًا | 13 |
| Smart Button | زر يعرض رقمًا ملخصًا ويفتح الـ Records المرتبطة | 18 |
| Source Installation | تشغيل Odoo من الـ Source Code مباشرة بدل Package جاهزة | 04 |
| `special="cancel"` | زر يغلق النافذة دون تنفيذ | 20 |
| SQL Constraint | Constraint تفرضه PostgreSQL على الـ Table | 17 |
| SQL Injection | ثغرة تنتج عن دمج مدخلات المستخدم في نص SQL Query | 15 |
| Staging | نسخة من Production لاختبار التحديثات قبل تطبيقها | 32, 33 |
| State Machine | ‏Model من حالات محدودة وانتقالات مسموحة بينها | 18 |
| Status Bar | ‏Widget يعرض حالة الـ Record شريطًا في الـ Header | 18 |
| Stored Computed Field | ‏Computed Field تُحفظ قيمته في Column | 16 |
| Subtype | نوع الرسالة الذي يحدد من تصله | 23 |
| `sudo` | تنفيذ العمليات متجاوزة الـ Permissions | 15 |
| Superuser | ‏Role يملك كل الـ Permissions على PostgreSQL Server | 04, 10 |
| System Parameter | Record فيه Key وقيمة في `ir.config_parameter` يحفظ إعدادًا عامًا | 22 |


## T

| المصطلح | التعريف | الفصل |
|---|---|---|
| `target="new"` | فتح الـ Action في نافذة منبثقة | 20 |
| Technical Menu | ‏Menu في Settings تعرض الـ Metadata الخاصة بالنظام | 06 |
| Technical Name | الاسم الذي يُعرف به الـ Module في الكود، مثل `account` | 02, 07 |
| Template | QWeb Template يُعرَّف بالـ Element `<template>` | 21 |
| Test Tag | Tag يُستخدم لاختيار الـ Tests عند التشغيل | 30 |
| Three-tier Architecture | نمط يقسم النظام إلى طبقة عرض وطبقة منطق وطبقة بيانات | 03 |
| Tour | سيناريو خطوات على الواجهة ينفذه متصفح آلي | 30 |
| Traceback | تسلسل الاستدعاءات الذي أدى إلى Exception في Python | 05 |
| Tracking | تسجيل تغييرات Field في الـ Chatter | 23 |
| Transaction | مجموعة عمليات على الـ Database تُحفظ معًا أو تُلغى معًا | 06 |
| `TransactionCase` | ‏Class لـ Tests الـ Models، يعزل كل Test في Savepoint | 30 |
| TransientModel | ‏Model لبيانات مؤقتة تُحذف تلقائيًا | 09, 20 |
| Transition Method | ‏Method تنقل الـ Record من حالة إلى أخرى وفق شرط | 18 |


## U

| المصطلح | التعريف | الفصل |
|---|---|---|
| `UNIQUE` | Constraint يمنع تكرار القيمة | 17 |
| `upgrade_code` | أمر يعيد كتابة الصيغ القديمة في الـ Source Code بالجديدة | 33 |
| `UserError` | Exception يُرفع عندما لا يمكن تنفيذ العملية في الحالة الحالية | 17 |


## V

| المصطلح | التعريف | الفصل |
|---|---|---|
| `ValidationError` | Exception يُرفع عند مخالفة البيانات لـ Constraint | 17 |
| View | تعريف XML لطريقة عرض Model (`ir.ui.view`) | 11 |
| View Inheritance | تعديل View قائم بـ View يحدد الأصل في `inherit_id` | 22 |
| `view_mode` | أنواع الـ Views المتاحة في الـ Action وترتيبها | 11 |
| Virtual Environment | بيئة Python مستقلة بـ Packages خاصة بمشروع واحد | 04 |


## W

| المصطلح | التعريف | الفصل |
|---|---|---|
| Web Client | تطبيق JavaScript في المتصفح يعرض واجهات Odoo ويتواصل مع الـ Server | 03 |
| Widget | Component يحدد طريقة عرض الـ Field وتحريره | 11 |
| Window Action | ‏Action يفتح Model في Views محددة (`ir.actions.act_window`) | 11 |
| `with_context` | إنشاء Recordset بـ Context معدل | 15 |
| Wizard | نافذة منبثقة تجمع مدخلات وتنفذ عملية | 20 |
| wkhtmltopdf | أداة تحول HTML إلى PDF | 21 |
| Worker | عملية تخدم Requests HTTP في وضع Multi-processing | 32 |
| Workflow | تسلسل المراحل التي يمر بها الـ Record | 18 |


## X

| المصطلح | التعريف | الفصل |
|---|---|---|
| XML-RPC | الواجهة الخارجية السابقة، المهملة في Odoo 20 | 28 |
| XPath | لغة لتحديد الـ Elements في مستندات XML | 22 |

---

**Previous:** [Capstone Project](../09%20-%20Capstone/Capstone%20Project.md) · [Syllabus](../SYLLABUS.md)
