# Syllabus — Odoo 20 Development

## Course Information

| | |
|---|---|
| المقرر | تطوير التطبيقات على منصة Odoo 20 Community |
| Prerequisites | ‏Python، Relational Databases، XML، Command Line، Git (التفاصيل في [الفصل 00](01%20-%20Introduction%20to%20ERP%20and%20Odoo/00%20Course%20Overview.md#Prerequisites)) |
| المشروع التطبيقي | نظام إدارة مستشفى يُبنى تراكميًا عبر الفصول |
| Assessment | ‏Review Questions في نهاية كل فصل، وProject في نهاية كل باب، ومشروع ختامي |

---

## Learning Outcomes

بعد إتمام المقرر يكون الطالب قادرًا على أن:

1. يحلل متطلبات مؤسسة ويحدد ما يُلبّى منها بالإعدادات القياسية وما يحتاج إلى تطوير مخصص.
2. يهيئ Development Environment لـ Odoo 20 من الـ Source Code، ويشخص أخطاء التشغيل من الـ Logs.
3. يصمم Data Model ويبنيه في Module لـ Odoo، بما في ذلك العلاقات والـ Computed Fields والـ Constraints ومنطق العمل.
4. يبني واجهات المستخدم والتقارير والنوافذ التفاعلية.
5. يطبق الـ Permissions Model في Odoo على مستوى الـ Model والـ Record والشركة.
6. يوسع الـ Standard Modules بالـ Inheritance ويكاملها مع وحداته وأنظمة خارجية.
7. يختبر الوحدات ويحسن أداءها وينشرها ويرقيها في Production Environment.

---

## Chapters

### الباب 1 — Introduction to ERP and Odoo

| # | الملف | المحتوى |
|---|---|---|
| 00 | [00 Course Overview](01%20-%20Introduction%20to%20ERP%20and%20Odoo/00%20Course%20Overview.md) | وصف المقرر، المتطلبات، المخرجات، اختبار الجاهزية |
| 01 | [01 Enterprise Resource Planning](01%20-%20Introduction%20to%20ERP%20and%20Odoo/01%20Enterprise%20Resource%20Planning.md) | تعريف ERP، تطوره، خصائصه، وحداته، التهيئة والتخصيص |
| 02 | [02 Odoo as an ERP Platform](01%20-%20Introduction%20to%20ERP%20and%20Odoo/02%20Odoo%20as%20an%20ERP%20Platform.md) | التطبيقات، Community وEnterprise، Odoo Online وOdoo.sh والـ Local Deployment |
| 03 | [03 Odoo Architecture](01%20-%20Introduction%20to%20ERP%20and%20Odoo/03%20Odoo%20Architecture.md) | الـ Three-tier Architecture، الـ Framework، الـ Modules، دورة الـ Request |
| P1 | [Project 1 - Hospital Requirements Analysis](01%20-%20Introduction%20to%20ERP%20and%20Odoo/Project%201%20-%20Hospital%20Requirements%20Analysis.md) | ‏Fit-Gap Analysis، اختيار الـ Modules، مسودة الـ Data Model |

### الباب 2 — Development Environment

| # | الملف | المحتوى |
|---|---|---|
| 04 | [04 Development Environment](02%20-%20Development%20Environment/04%20Development%20Environment.md) | تثبيت المتطلبات على Fedora وUbuntu وWindows، الـ Source Code، الـ virtualenv |
| 05 | [05 Running Odoo](02%20-%20Development%20Environment/05%20Running%20Odoo.md) | ‏`odoo-bin`، الـ Configuration File، الـ Databases، قراءة الـ Records |
| 06 | [06 Development Tools](02%20-%20Development%20Environment/06%20Development%20Tools.md) | ‏VS Code، الـ debugger، وضع المطور، `odoo shell` |
| P2 | [Project 2 - Hospital Development Setup](02%20-%20Development%20Environment/Project%202%20-%20Hospital%20Development%20Setup.md) | البيئة، الـ Database، الـ Repository، Script التشغيل |

### الباب 3 — Module Structure and Data Model

| # | الملف | المحتوى |
|---|---|---|
| 07 | [07 Modules and the Manifest](03%20-%20Module%20Structure%20and%20Data%20Model/07%20Modules%20and%20the%20Manifest.md) | بنية الوحدة، ملف `__manifest__.py`، التثبيت والتحديث |
| 08 | [08 Data Files and External IDs](03%20-%20Module%20Structure%20and%20Data%20Model/08%20Data%20Files%20and%20External%20IDs.md) | الـ External IDs، ملفات XML وCSV، الـ `noupdate`، البيانات الأولية والتجريبية |
| 09 | [09 Models and Fields](03%20-%20Module%20Structure%20and%20Data%20Model/09%20Models%20and%20Fields.md) | تعريف الـ Models، أنواع الـ Fields وخصائصها |
| 10 | [10 Access Rights](03%20-%20Module%20Structure%20and%20Data%20Model/10%20Access%20Rights.md) | الـ Groups، الـ Access Rights على الـ Models |
| 11 | [11 Actions Menus and Basic Views](03%20-%20Module%20Structure%20and%20Data%20Model/11%20Actions%20Menus%20and%20Basic%20Views.md) | الـ actions، الـ Menus، واجهات list وform وsearch |
| 12 | [12 Relational Fields](03%20-%20Module%20Structure%20and%20Data%20Model/12%20Relational%20Fields.md) | ‏`Many2one` و`One2many` و`Many2many` |
| P3 | [Project 3 - Hospital Core Models](03%20-%20Module%20Structure%20and%20Data%20Model/Project%203%20-%20Hospital%20Core%20Models.md) | الـ Models الخمسة وواجهاتها والـ Permissions الخاصة بها واختبار الأدوار |

### الباب 4 — ORM and Business Logic

| # | الملف | المحتوى |
|---|---|---|
| 13 | [13 The ORM and Recordsets](04%20-%20ORM%20and%20Business%20Logic/13%20The%20ORM%20and%20Recordsets.md) | الـ recordsets، عمليات CRUD |
| 14 | [14 Domains](04%20-%20ORM%20and%20Business%20Logic/14%20Domains.md) | صياغة شروط البحث، الـ `Domain` API |
| 15 | [15 Environment and Context](04%20-%20ORM%20and%20Business%20Logic/15%20Environment%20and%20Context.md) | ‏`env`، المستخدم والشركة، الـ context، `sudo` |
| 16 | [16 Computed and Related Fields](04%20-%20ORM%20and%20Business%20Logic/16%20Computed%20and%20Related%20Fields.md) | ‏`compute` و`depends` و`related` و`onchange` |
| 17 | [17 Constraints](04%20-%20ORM%20and%20Business%20Logic/17%20Constraints.md) | الـ Python Constraints والـ Database Constraints |
| 18 | [18 Business Workflows](04%20-%20ORM%20and%20Business%20Logic/18%20Business%20Workflows.md) | الحالات، الأزرار، التسلسلات، الأخطاء |
| P4 | [Project 4 - Appointment Lifecycle](04%20-%20ORM%20and%20Business%20Logic/Project%204%20-%20Appointment%20Lifecycle.md) | منطق المواعيد الكامل وScript التحقق |

### الباب 5 — User Interface

| # | الملف | المحتوى |
|---|---|---|
| 19 | [19 Advanced Views](05%20-%20User%20Interface/19%20Advanced%20Views.md) | ‏kanban وcalendar وpivot وgraph، الـ widgets، الـ Expressions الديناميكية |
| 20 | [20 Wizards](05%20-%20User%20Interface/20%20Wizards.md) | ‏`TransientModel`، تمرير السياق |
| 21 | [21 QWeb and PDF Reports](05%20-%20User%20Interface/21%20QWeb%20and%20PDF%20Reports.md) | QWeb Templates، التقارير المطبوعة |
| P5 | [Project 5 - Scheduling and Reports](05%20-%20User%20Interface/Project%205%20-%20Scheduling%20and%20Reports.md) | التقويم والتحليلات وإعادة الجدولة والتقارير |

### الباب 6 — Extension, Integration and Security

| # | الملف | المحتوى |
|---|---|---|
| 22 | [22 Inheritance](06%20-%20Extension%20Integration%20and%20Security/22%20Inheritance.md) | أنواع الـ Inheritance، Inheritance الواجهات بـ `xpath` |
| 23 | [23 Mail Chatter and Activities](06%20-%20Extension%20Integration%20and%20Security/23%20Mail%20Chatter%20and%20Activities.md) | ‏`mail.thread`، الأنشطة، Templates البريد |
| 24 | [24 Integration with Accounting](06%20-%20Extension%20Integration%20and%20Security/24%20Integration%20with%20Accounting.md) | إنشاء الفواتير من Custom Models |
| 25 | [25 Record Rules and Multi-Company](06%20-%20Extension%20Integration%20and%20Security/25%20Record%20Rules%20and%20Multi-Company.md) | Permissions مستوى الـ Record بـ `ir.access`، تعدد الشركات |
| 26 | [26 Scheduled and Automated Actions](06%20-%20Extension%20Integration%20and%20Security/26%20Scheduled%20and%20Automated%20Actions.md) | الإجراءات المجدولة والتلقائية |
| P6 | [Project 6 - Billing and Access Control](06%20-%20Extension%20Integration%20and%20Security/Project%206%20-%20Billing%20and%20Access%20Control.md) | الفوترة وPermissions الأطباء والفروع والأتمتة |

### الباب 7 — Web Layer and Frontend

| # | الملف | المحتوى |
|---|---|---|
| 27 | [27 HTTP Controllers and Portal](07%20-%20Web%20Layer%20and%20Frontend/27%20HTTP%20Controllers%20and%20Portal.md) | الـ routes، بوابة العملاء |
| 28 | [28 External APIs](07%20-%20Web%20Layer%20and%20Frontend/28%20External%20APIs.md) | ‏JSON-2 وRPC، التكامل مع أنظمة خارجية |
| 29 | [29 OWL and the Web Framework](07%20-%20Web%20Layer%20and%20Frontend/29%20OWL%20and%20the%20Web%20Framework.md) | الـ Components، الـ registries، الـ services، الـ client actions |
| P7 | [Project 7 - Patient Portal and Dashboard](07%20-%20Web%20Layer%20and%20Frontend/Project%207%20-%20Patient%20Portal%20and%20Dashboard.md) | بوابة المرضى وتكامل مركز الاتصال ولوحة المعلومات |

### الباب 8 — Quality and Operations

| # | الملف | المحتوى |
|---|---|---|
| 30 | [30 Testing](08%20-%20Quality%20and%20Operations/30%20Testing.md) | Python Tests، Tests الواجهة |
| 31 | [31 Debugging and Performance](08%20-%20Quality%20and%20Operations/31%20Debugging%20and%20Performance.md) | التشخيص المتقدم، الأداء، الـ Indexes |
| 32 | [32 Deployment and Backup](08%20-%20Quality%20and%20Operations/32%20Deployment%20and%20Backup.md) | إعدادات الإنتاج، الـ Reverse Proxy، التشغيل كخدمة، الـ Backup والـ Staging |
| 33 | [33 Translations and Upgrades](08%20-%20Quality%20and%20Operations/33%20Translations%20and%20Upgrades.md) | الترجمة، الـ Migration Scripts، الـ Upgrade بين الإصدارات |
| P8 | [Project 8 - Production Readiness](08%20-%20Quality%20and%20Operations/Project%208%20-%20Production%20Readiness.md) | الـ Tests والأداء والـ Deployment والترجمة والـ Backup |

### Capstone

| # | الملف | المحتوى |
|---|---|---|
| — | [Capstone Project](09%20-%20Capstone/Capstone%20Project.md) | دمج النظام، وModule مستقل يصممه الطالب، والتوثيق والعرض |

### Reference Code

| الملف | المحتوى |
|---|---|
| [code/README.md](code/README.md) | الـ Modules الثلاثة كاملة: `hospital` و`hospital_account` و`hospital_portal`، مع الـ Tests الخاصة بها |

### Appendices

| # | الملف | المحتوى |
|---|---|---|
| A | [A Glossary](Appendices/A%20Glossary.md) | قاموس المصطلحات من أقسام Key Terms في كل الفصول |

---

## Sources and Licensing

- كل الشرح والأمثلة والتمارين مكتوبة أصليًا لهذا المقرر.
- المرجع الأساسي هو [توثيق Odoo 20 الرسمي](https://www.odoo.com/documentation/20.0/developer.html) و[الـ Source Code](https://github.com/odoo/odoo/tree/20.0)، ويُذكر في قسم Sources لكل فصل دون نسخ نص أو صور منه.
- الترخيص: الشرح CC BY-NC-SA 4.0، فلا يُسمح باستخدامه تجاريًا، والكود LGPL-3، وهو ترخيص Odoo Community نفسه. التفاصيل في [LICENSE.md](LICENSE.md).
