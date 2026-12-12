# Odoo 20 Development

مقرر عربي مجاني في تطوير التطبيقات على منصة **Odoo 20 Community**، يبدأ من مفهوم ERP وينتهي ببناء نظام متكامل ونشره في بيئة Production.

الشرح بالعربية، والمصطلحات التقنية والكود بالإنجليزية لتسهيل الرجوع إلى التوثيق الرسمي.

## Who Is This For?

المقرر موجه لمن يمتلك أساسًا برمجيًا في Python ويريد التخصص في تطوير Odoo. لا يفترض معرفة سابقة بـ Odoo أو بأنظمة ERP.

قبل البدء، راجع [Prerequisites وReadiness Check](01%20-%20Introduction%20to%20ERP%20and%20Odoo/00%20Course%20Overview.md#Prerequisites).

## Course Structure

| الباب | الموضوع |
|---|---|
| 1 | Introduction to ERP and Odoo |
| 2 | Development Environment |
| 3 | Module Structure and Data Model |
| 4 | ORM and Business Logic |
| 5 | User Interface |
| 6 | Extension, Integration and Security |
| 7 | Web Layer and Frontend |
| 8 | Quality and Operations |

يتكون المقرر من 34 فصلًا في ثمانية أبواب، وثمانية مشاريع تطبيقية، ومشروع ختامي، وملحق لقاموس المصطلحات. والخطة التفصيلية بروابط كل الفصول في [SYLLABUS.md](SYLLABUS.md).

## The Applied Project

يبني الطالب عبر الفصول نظامًا لإدارة مستشفى: المرضى والأطباء والمواعيد والوصفات الطبية والفوترة والتقارير وبوابة المرضى. ينتهي كل فصل بـ Review Questions، وينتهي كل باب بـ Project يضيف مرحلة جديدة إلى النظام.

## Reference Code

الكود الكامل للمشروع في مجلد [code](code/README.md): ثلاثة Modules مختبرة على Odoo 20، تُستخدم للمقارنة عند حل المشاريع.

## How to Read

يُفضَّل قراءة المقرر في [Obsidian](https://obsidian.md)، فقد كُتب له. ويمكن قراءته على GitHub مباشرة، لكن بعض الأشياء لا تعمل فيه:

- **إجابات Review Questions** مخفية في Obsidian حتى تضغط عليها، وتظهر مكشوفة على GitHub.
- **فهرس أول كل فصل** يعمل في Obsidian فقط.
- **الصناديق الملونة** (الملاحظات والتنبيهات) تظهر على GitHub كنص عادي.

للقراءة في Obsidian:

1. حمّل الريبو (Code ← Download ZIP)، ثم افتح مجلد `Odoo-Development` في Obsidian بخيار Open folder as vault.
2. فعّل اتجاه النص من اليمين لليسار من Settings ← Editor ← Right-to-left (RTL).
3. ثبّت Community Plugin اسمه **RTL Support**: من Settings ← Community plugins، اضغط Turn on community plugins ثم Browse، وبعد التثبيت فعّله، واجعل Default direction فيه **RTL**. هذا يعرض الشرح العربي من اليمين لليسار.

## Start Here

[00 Course Overview](01%20-%20Introduction%20to%20ERP%20and%20Odoo/00%20Course%20Overview.md)

## License

الشرح بترخيص **CC BY-NC-SA 4.0**، فلا يُسمح باستخدامه تجاريًا، والكود بترخيص **LGPL-3**، وهو ترخيص Odoo Community نفسه. التفاصيل في [LICENSE.md](LICENSE.md).

هذا المقرر مستقل وغير تابع لشركة Odoo S.A.
