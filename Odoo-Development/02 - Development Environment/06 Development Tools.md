---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 2
kind: chapter
status: complete
---
# 06 Development Tools

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#إعداد VS Code|إعداد VS Code]]
- [[#Debugger|Debugger]]
- [[#Developer Mode|Developer Mode]]
- [[#Odoo Shell|Odoo Shell]]
- [[#اختيار الأداة المناسبة|اختيار الأداة المناسبة]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

يعمل مطور Odoo داخل Framework كبير لم يكتبه، ولذلك يقضي جزءًا كبيرًا من وقته في فهم ما يفعله الكود القائم: من أين تأتي هذه القيمة؟ ما اسم هذا الـ Field في الكود؟ لماذا رُفضت هذه العملية؟

يعرض هذا الفصل ثلاث أدوات تجيب عن هذه الأسئلة: الـ **Debugger** في VS Code لتتبع التنفيذ سطرًا سطرًا، والـ **Developer Mode** لربط ما يظهر في الواجهة بأسمائه التقنية، والـ **Odoo Shell** لاختبار الكود على بيانات حقيقية دون واجهة. وكما أشار الفصل 00، يُنصح بالرجوع إلى هذا الفصل كلما احتاج الطالب إلى تشخيص مشكلة في الفصول اللاحقة.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يهيئ VS Code لتشغيل Odoo وتتبعه بالـ Debugger.
2. يوقف التنفيذ داخل كود Odoo نفسه ويفحص قيم الـ Variables.
3. يكشف الاسم التقني لأي Model أو Field أو View يظهر في الواجهة.
4. ينفذ عمليات على الـ Database من Odoo Shell، ويميز بين الـ Commit والـ Rollback فيه.
5. يختار الأداة المناسبة لنوع المشكلة التي يشخصها.

---

## إعداد VS Code

### Python Extension

ثبّت من قائمة **Extensions** الـ Extension المسمى **Python** من Microsoft، ويُثبَّت معه **Python Debugger** تلقائيًا.

### Python Interpreter

افتح Project Root (`odoo20-dev`) في VS Code، ثم اختر من الـ Command Palette (`Ctrl+Shift+P`) الأمر **Python: Select Interpreter**، وحدد الـ Interpreter الموجود في `.venv`. يستخدم VS Code هذا الـ Interpreter في التشغيل والـ Debugging وفي اقتراحات الكود.

![Select Interpreter](../assets/screenshots/06-development-tools-1.png)

*الشكل 6.1: اختيار الـ Interpreter الموجود في `.venv`.*

### Launch Configuration

يُعرَّف أمر التشغيل في الملف `.vscode/launch.json` داخل Project Root:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Odoo: hospital_dev",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/odoo/odoo-bin",
            "args": [
                "-c", "${workspaceFolder}/config/odoo.conf",
                "-d", "hospital_dev",
                "--dev=xml"
            ],
            "console": "integratedTerminal",
            "justMyCode": false
        }
    ]
}
```

| الإعداد               | الغرض                                                           |
| --------------------- | --------------------------------------------------------------- |
| `"type": "debugpy"`   | استخدام الـ Python Debugger                                     |
| `"program"`           | الملف الذي يُشغَّل، وهو `odoo-bin`                              |
| `"args"`              | خيارات الـ Command Line نفسها، وكل خيار وقيمته عنصران منفصلان        |
| `"justMyCode": false` | السماح بالتوقف داخل كود Odoo والـ Libraries، لا داخل كود المشروع فقط |
| `${workspaceFolder}`  | Path Project Root، فيعمل الملف على أي جهاز دون تعديل            |

لا يحتوي هذا الملف أسرارًا ولا Paths خاصة بجهاز معين، ولذلك يُرفع إلى Git ليستخدمه كل أعضاء الفريق.

يُشغَّل Odoo بعد ذلك بالـ Key `F5`، أو من لوحة **Run and Debug**. ويجب أولًا إيقاف أي Server يعمل في Terminal آخر، لأن الاثنين يستخدمان الـ Port نفسه.

---

## Debugger

الـ **Breakpoint** علامة توضع على سطر في الكود، فيتوقف التنفيذ عنده ويعرض الـ Debugger قيم كل الـ Variables في تلك اللحظة. وقيمة هذه الأداة في Odoo أنها تعمل داخل كود الـ Framework والـ Modules القياسية، فتكشف كيف تعمل فعليًا، لا كيف يُفترض أن تعمل.

### مثال: تتبع إنشاء Contact

1. افتح الملف `odoo/odoo/addons/base/models/res_partner.py`، وابحث فيه عن الـ Method `create`:

```python
@api.model_create_multi
def create(self, vals_list):
```

2. ضع Breakpoint على أول سطر داخلها بالنقر على يسار رقم السطر.
3. شغّل Odoo بـ `F5`، وثبّت تطبيق **Contacts** من قائمة التطبيقات إن لم يكن مثبتًا.
4. أنشئ Contact جديدًا باسم `Test Patient` واحفظه.

يتوقف التنفيذ عند الـ Breakpoint، ويتوقف المتصفح عن الاستجابة إلى أن يستأنف المطور التنفيذ. وتعرض لوحة **Variables** الـ Variable `vals_list`، وهو `list` تحتوي `dict` بالقيم التي أرسلتها الواجهة. ويمكن تقييم أي Expression في لوحة **Debug Console**:

```python
vals_list[0]["name"]
```

```text
'Test Patient'
```

![Debugger Breakpoint](../assets/screenshots/06-development-tools-2.png)

*الشكل 6.2: التوقف عند الـ Breakpoint داخل `create`، وقيمة `vals_list` في Variables وDebug Console.*

وبالطريقة نفسها يمكن وضع Breakpoint داخل الـ Method المسماة `write` في الملف نفسه، ثم تعديل Contact موجود وحفظه. يتوقف التنفيذ عندها، ويظهر في لوحة **Variables** الـ Variable `vals`، وفيه الـ Fields التي عُدِّلت فقط.

### التحكم في التنفيذ

| الأمر | الاختصار | الوظيفة |
|---|---|---|
| Continue | `F5` | الاستئناف حتى الـ Breakpoint التالي |
| Step Over | `F10` | تنفيذ السطر الحالي والانتقال إلى التالي |
| Step Into | `F11` | الدخول إلى الـ Function المستدعاة في السطر الحالي |
| Step Out | `Shift+F11` | إكمال الـ Function الحالية والعودة إلى من استدعاها |
| Stop | `Shift+F5` | إيقاف الـ Server |

> [!WARNING]
> احذف الـ Breakpoint بعد الانتهاء من التتبع. فالـ Breakpoint المنسي في Method شائعة الاستخدام، مثل `create` في `res.partner`، يوقف الـ Server عند كل عملية مشابهة، فيبدو النظام معطلًا.

### حدود الـ Debugger

يعمل الـ Debugger لأن Odoo في الـ Development Environment يعمل بعملية واحدة، إذ لم يُحدَّد الإعداد `workers` في ملف الإعدادات. أما في الـ Production، حيث تعمل عدة Worker Processes ويخدم الـ Server مستخدمين حقيقيين، فلا يُستخدم الـ Debugger لأنه يوقف العملية بكاملها. ويُعتمد هناك على الـ Logs، وهو ما يعرضه الفصل 31.

---

## Developer Mode

الـ **Developer Mode** وضع في واجهة Odoo يعرض معلومات وأدوات تقنية مخفية عن المستخدم العادي. ولا يمنح المستخدم أي Permissions إضافية؛ فكل عملية تبقى خاضعة لـ Permissions حسابه.

### التفعيل

| الطريقة | الخطوات |
|---|---|
| Settings | فتح **Settings**، ثم النزول إلى قسم **Developer Tools**، ثم **Activate the developer mode** |
| URL | إضافة `?debug=1` إلى الرابط، مثل `http://127.0.0.1:8069/odoo?debug=1` |
| Command Palette | الضغط على `Ctrl+K`، وكتابة `debug`، واختيار الأمر |

![Developer Mode Settings](../assets/development-environment/developer-mode-settings.png)

*الشكل 6.3: تفعيل الـ Developer Mode من Settings.*

ويُلغى التفعيل بالرابط `?debug=0`. وتوجد قيمة أخرى هي `?debug=assets`، تحمّل ملفات JavaScript وCSS دون ضغط لتسهيل تتبعها، وتُستخدم عند تطوير الـ Frontend في الفصل 29، لكنها تبطئ الواجهة فلا تُستخدم في غير ذلك.

بعد التفعيل تظهر أيقونة الحشرة في الشريط العلوي:

![Developer Mode Icon](../assets/development-environment/developer-mode-bug-icon.png)

*الشكل 6.4: أيقونة الـ Developer Mode في الشريط العلوي.*

### كشف الأسماء التقنية

عند تمرير المؤشر فوق عنوان أي Field في الـ Developer Mode، يظهر مربع بمعلوماته التقنية، ومنها الاسم التقني للـ Field، والـ Model الذي ينتمي إليه، ونوعه. فعنوان Column **Email** في قائمة الـ Contacts يكشف أن الـ Field اسمه `email`، ونوعه `char`، وينتمي إلى `res.partner`.

![Field Tooltip](../assets/screenshots/06-development-tools-3.png)

*الشكل 6.5: المعلومات التقنية لـ Column Email في قائمة الـ Contacts.*

### قائمة أدوات المطور

تعرض أيقونة الحشرة قائمة تتغير بحسب الشاشة الحالية:

![Developer Tools Menu](../assets/development-environment/developer-mode-menu.png)

*الشكل 6.6: قائمة أدوات المطور.*

| الخيار | ما يعرضه |
|---|---|
| Fields | كل Fields الـ Model، بما فيها غير الظاهرة في الشاشة |
| Model: `<model>` | Record الـ Model نفسه في الـ Metadata |
| Metadata | الـ ID الخاص بالـ Record، والـ External ID إن وُجد، ومن أنشأه وعدّله ومتى |
| Data | قيم كل Fields الـ Record الحالي كما تُقرأ من الـ Database |
| ‏View: Form (أو List...) | Record الـ View المعروضة، وفيه تعريفها بـ XML |
| Computed Arch | الـ XML النهائي للـ View بعد دمج كل التعديلات عليها |
| Action | الـ Action الذي فتح الشاشة الحالية |

> [!WARNING]
> يتيح الخيار `View: Form` تعديل الـ View من الواجهة مباشرة، لكن التعديل يُحفظ في الـ Database وحدها. فلا يظهر في كود المشروع، ولا يصل إلى بقية الفريق، وقد يُستبدل عند تحديث الـ Module. لذلك يُستخدم هذا الخيار للقراءة فقط، وتُكتب التعديلات في الـ Module.

### الـ Technical Menu

في الـ Developer Mode يظهر Menu **Settings ‣ Technical**، وتعرض الـ Metadata التي وصفها الفصل 03: الـ Models والـ Fields التابعة لكل منها، والـ Views، والـ Actions، والـ Menu Items، والـ Scheduled Actions، والـ Sequences، وغيرها. وهي المرجع الأسرع لمعرفة ما يعرفه النظام عن أي Model مثبت.

![Models res.partner](../assets/screenshots/06-development-tools-4.png)

*الشكل 6.7: الـ Model المسمى `res.partner` وقائمة الـ Fields الخاصة به.*

---

## Odoo Shell

الـ **Odoo Shell** Python Session تفاعلية متصلة بـ Database معينة، ويتوفر فيها الـ Environment الخاص بـ Odoo جاهزًا. تُستخدم لتجربة Queries الـ ORM، وفحص البيانات، وإصلاحها، دون بناء واجهة أو كتابة Module.

```bash
# Linux
.venv/bin/python odoo/odoo-bin shell -c config/odoo.conf -d hospital_dev
```

```powershell
# Windows
.\.venv\Scripts\python.exe odoo\odoo-bin shell -c config\odoo.conf -d hospital_dev
```

يتوفر في الـ Session اثنان من الـ Variables الرئيسية: `env`، وهو الـ Environment الذي يُستخدم للوصول إلى الـ Models، و`self`، وهو Record المستخدم الذي تعمل به الـ Session (`env.user`)، أي الـ Superuser.

```python
>>> partners = env["res.partner"].search([("name", "ilike", "test")])
>>> partners
res.partner(7,)
>>> partners.name
'Test Patient'
>>> env["res.partner"].search_count([])
4
```

ستتضح هذه الـ Methods في الفصل 13. والمهم هنا سلوكان في الـ Shell:

**الـ Permissions.** تعمل الـ Session بحساب الـ Superuser، وهو حساب داخلي لا تنطبق عليه قيود الـ Permissions. وهذا يجعلها أداة مناسبة للفحص والإصلاح، لكنه يعني أيضًا أن نتائجها قد تختلف عما يراه مستخدم عادي.

**الـ Transaction.** التعديلات على البيانات داخل الـ Shell لا تُحفظ تلقائيًا. فعند الخروج من الـ Session يُلغى كل ما لم يُحفظ صراحةً (Rollback). ولحفظ التعديلات يجب استدعاء:

```python
>>> env.cr.commit()
```

وهذا السلوك يجعل الـ Shell آمنًا للتجربة: يمكن تعديل البيانات ومشاهدة النتيجة ثم الخروج دون أثر.

> [!TIP]
> إذا كانت الـ Package المسماة `ipython` مثبتة في الـ `.venv`، يستخدمها الـ Shell تلقائيًا، فتتوفر ميزات مثل الإكمال التلقائي بالمفتاح `Tab`. وتُثبَّت بالأمر `.venv/bin/python -m pip install ipython`.

---

## اختيار الأداة المناسبة

| السؤال | الأداة |
|---|---|
| ما الاسم التقني لهذا الـ Field أو الـ Model؟ | Developer Mode |
| أي View أو Action يعرض هذه الشاشة؟ | Developer Mode |
| ما القيم التي تصل إلى هذه الـ Method، وما مسار التنفيذ داخلها؟ | Debugger |
| لماذا رُفضت العملية أو ظهر الخطأ؟ | الـ Logs أولًا، ثم الـ Debugger عند موضع الخطأ |
| ما نتيجة هذا الـ Query على البيانات الحالية؟ | Odoo Shell |
| كيف أصلح بيانات خاطئة في Database التطوير؟ | ‏Odoo Shell مع `env.cr.commit()` |

---

## Summary

- يُشغَّل Odoo من VS Code بملف `launch.json`، مع `"justMyCode": false` للتوقف داخل كود Odoo.
- الـ Breakpoint يوقف التنفيذ ويعرض قيم الـ Variables، ويُستخدم لفهم كود الـ Framework نفسه.
- الـ Debugger مخصص للـ Development Environment ذات العملية الواحدة، ولا يُستخدم في الـ Production.
- الـ Developer Mode يكشف الأسماء التقنية للـ Fields والـ Models والـ Views، ولا يمنح Permissions إضافية.
- تعديل الـ Views من الواجهة يُحفظ في الـ Database فقط، ولا يُستخدم بديلًا عن الكود.
- الـ Odoo Shell Python Session متصلة بالـ Database بـ Permissions الـ Superuser، وتعديلاتها تُلغى ما لم تُحفظ بـ `env.cr.commit()`.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Debugger | أداة توقف تنفيذ البرنامج وتعرض حالته |
| Breakpoint | علامة على سطر يتوقف عنده التنفيذ |
| `launch.json` | ملف إعدادات التشغيل والـ Debugging في VS Code |
| `justMyCode` | إعداد يحدد هل يتوقف الـ Debugger داخل كود الـ Libraries أم لا |
| Developer Mode | وضع في واجهة Odoo يعرض المعلومات والأدوات التقنية |
| Technical Menu | ‏Menu في Settings تعرض الـ Metadata الخاصة بالنظام |
| Odoo Shell | Python Session تفاعلية متصلة بـ Odoo Database |
| `env` | الـ Environment الذي يُستخدم للوصول إلى الـ Models وبيانات الـ Session |
| Transaction | مجموعة عمليات على الـ Database تُحفظ معًا أو تُلغى معًا |
| Commit / Rollback | حفظ الـ Transaction أو إلغاؤها |

---

## Review Questions

**1.** وضع مطور Breakpoint داخل `res_partner.py` وأنشأ Contact، لكن التنفيذ لم يتوقف. اذكر سببين محتملين.

> [!success]- الإجابة
> - أن `justMyCode` غير معطل في `launch.json`، فيتجاهل الـ Debugger كود Odoo.
> - أن Odoo يعمل من Terminal عادي وليس من VS Code، فالـ Debugger غير متصل به.

**2.** ما الفرق بين الـ Variable `vals_list` في `create` والـ Variable `vals` في `write`؟ استخدم الـ Debugger للتحقق.

> [!success]- الإجابة
> ‏`vals_list` في `create` List من الـ `dict`، لأن `create` قد تُنشئ عدة Records بقيم مختلفة في استدعاء واحد. أما `vals` في `write` فهو `dict` واحد، لأن `write` تطبق القيم نفسها على كل الـ Records الموجودة في `self`.

**3.** طلب عميل إضافة شيء بجانب الـ Field المسمى Payment Terms في شاشة الـ Invoice. ما الخطوات لمعرفة ما يجب تعديله في الكود؟

> [!success]- الإجابة
> تفعيل الـ Developer Mode، ثم تمرير المؤشر فوق عنوان الـ Field لمعرفة اسمه التقني والـ Model الذي ينتمي إليه، ثم فتح الخيار `View: Form` من قائمة المطور لمعرفة الـ View التي تعرضه وموقعه في الـ XML. بعدها يُكتب التعديل في Custom Module يرث تلك الـ View، بالطريقة التي يعرضها الفصل 22.

**4.** لماذا لا تُعدَّل الـ View من الخيار `View: Form` في الـ Developer Mode في مشروع يديره فريق تطوير؟

> [!success]- الإجابة
> لأن التعديل يُحفظ في الـ Database فقط، فلا يوجد في الـ Repository ولا يصل إلى بقية الفريق أو إلى الـ Production، وقد يُستبدل عند تحديث الـ Module.

**5.** نفّذ مطور في الـ Odoo Shell أمرًا يغيّر أسماء عدد من الـ Contacts، ثم خرج من الـ Session. وعند فتح الواجهة وجد الأسماء دون تغيير. فسّر ذلك.

> [!success]- الإجابة
> الـ Shell لا يحفظ التعديلات تلقائيًا، ويُلغي الـ Transaction عند الخروج. كان يجب استدعاء `env.cr.commit()` قبل الخروج لحفظ التعديلات.

**6.** نتيجة `search_count` على Model معين في الـ Shell أكبر مما يراه مستخدم عادي في الواجهة. هل هذا خطأ؟

> [!success]- الإجابة
> ليس بالضرورة. الـ Shell يعمل بـ Permissions الـ Superuser فيرى كل الـ Records، بينما يخضع المستخدم العادي لقيود الـ Permissions التي قد تخفي بعضها.

---

## Sources

- [Odoo 20 — Developer Mode](https://www.odoo.com/documentation/20.0/applications/general/developer_mode.html)
- [Odoo 20 — Command-line Interface: Shell](https://www.odoo.com/documentation/20.0/developer/reference/cli.html)
- [Odoo 20 — `odoo/cli/shell.py`](https://github.com/odoo/odoo/blob/20.0/odoo/cli/shell.py)
- [VS Code — Python Debugging](https://code.visualstudio.com/docs/python/debugging)

---

**Previous:** [05 Running Odoo](05%20Running%20Odoo.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 2 - Hospital Development Setup](Project%202%20-%20Hospital%20Development%20Setup.md)
