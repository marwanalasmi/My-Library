---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 2
kind: project
status: complete
---
# Project 2 — Hospital Development Setup

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يجهز هذا المشروع البنية التي سيُبنى عليها نظام المستشفى في بقية المقرر: Development Environment تعمل، وDatabase مخصصة للمشروع، وGit Repository منظم، وأدوات تشغيل وتتبع جاهزة. ويُنجز بعد إتمام الفصول 04 إلى 06.

| الجزء | يعتمد على |
|---|---|
| البيئة والـ Database | الفصلان 04 و05 |
| الـ Repository والإعدادات | الفصل 05 |
| أدوات التطوير | الفصل 06 |

---

## Requirements

### 1. البيئة

- ‏Project Root باسم `odoo20-dev` بالتنظيم الذي حدده الفصل 04.
- ‏Odoo 20 Community في `odoo/`، وVirtual Environment في `.venv/` اجتاز `pip check`.
- ‏`rtlcss` مثبتة ومتاحة من الـ Command Line.

### 2. الـ Database

- ‏Database باسم `hospital_dev` مهيأة بالـ Module المسمى `base`، دون Demo Data.
- تطبيقا **Contacts** و**Invoicing** مثبتان فيها، إذ سيعتمد عليهما المشروع لاحقًا.
- اللغة العربية مفعلة ومسندة إلى مستخدم ثانٍ باسم `Receptionist`، مع التحقق من سلامة عرض الواجهة من اليمين إلى اليسار.

### 3. الـ Repository

- ‏Git Repository في Project Root، يتتبع فقط: `.gitignore`، و`config/odoo.conf.example`، و`.vscode/launch.json`، و`README.md`، وScript التشغيل (`run.sh` أو `run.ps1`)، ومجلد `docs/`، ومجلد `custom-addons/`. ولا يتتبع Git المجلدات الفارغة، فلن يظهر `custom-addons/` في الـ Repository إلا بعد إنشاء أول Module فيه في الفصل 07.
- ملف `docs/design.md` الناتج عن Project 1.
- ملف `README.md` في Project Root يشرح لمطور جديد خطوات تجهيز البيئة وتشغيل المشروع، مع الإحالة إلى ملف المثال بدل الإعدادات الحقيقية.

### 4. Script التشغيل

Script يشغّل الـ Server على `hospital_dev` بأمر قصير، ويقبل اسم Module اختياريًا لتحديثه قبل التشغيل:

- ‏`run.sh` على Linux، أو `run.ps1` على Windows.
- ‏`./run.sh` يشغّل الـ Server فقط.
- ‏`./run.sh hospital` يشغّله مع تحديث الـ Module المسمى `hospital`.

### 5. التحقق بالأدوات

- ‏Breakpoint داخل الـ Method المسماة `write` في `res.partner` يتوقف عند تعديل Contact من الواجهة.
- من الـ Odoo Shell: عدد الـ Contacts في `hospital_dev`، ثم إنشاء Contact جديد وحفظه بالـ Commit، والتأكد من ظهوره في الواجهة.

---

## Deliverables

- الـ Repository بالملفات المذكورة، مع Commit واحد على الأقل لكل جزء.
- ملف `docs/setup-notes.md` يسجل أي مشكلة واجهها الطالب أثناء التجهيز، ورسالة الخطأ، والحل. هذا الملف مرجع شخصي يوفر الوقت عند تجهيز البيئة على جهاز آخر.

---

## Success Criteria

- ‏[ ] `git status` بعد تشغيل Odoo لا يُظهر `.venv/` أو `odoo/` أو `data/` أو `config/odoo.conf`.
- [ ] مطور آخر يستطيع تجهيز البيئة باتباع `README.md` وحده.
- [ ] لا يظهر في بداية الـ Logs تحذير عن `addons_path` إلا تحذير `custom-addons` الفارغ.
- [ ] الواجهة العربية تُعرض من اليمين إلى اليسار بتنسيق سليم.
- [ ] الـ Script يعمل بالصيغتين، مع اسم Module وبدونه.
- [ ] الـ Breakpoint يتوقف، والتعديل من الـ Shell يظهر في الواجهة.

---

## Reference Solution

> [!success]- `run.sh`
> ```bash
> #!/usr/bin/env bash
> # Usage: ./run.sh [module_to_update]
> set -euo pipefail
>
> cd "$(dirname "$0")"
>
> ARGS=(-c config/odoo.conf -d hospital_dev --dev=xml)
> if [[ $# -gt 0 ]]; then
>     ARGS+=(-u "$1")
> fi
>
> exec .venv/bin/python odoo/odoo-bin "${ARGS[@]}"
> ```
>
> يُمنح Permission التنفيذ مرة واحدة بالأمر `chmod +x run.sh`.

> [!success]- `run.ps1`
> ```powershell
> # Usage: .\run.ps1 [module_to_update]
> param([string]$Module)
>
> Set-Location $PSScriptRoot
>
> $arguments = @("odoo\odoo-bin", "-c", "config\odoo.conf", "-d", "hospital_dev", "--dev=xml")
> if ($Module) {
>     $arguments += @("-u", $Module)
> }
>
> & .\.venv\Scripts\python.exe @arguments
> ```
>
> قد تمنع الـ Execution Policy الافتراضية في Windows تشغيل ملفات `.ps1`. ويُسمح بتشغيل الـ Scripts المحلية للمستخدم الحالي مرة واحدة بالأمر `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

> [!success]- تفعيل العربية وإنشاء المستخدم
> 1. **‏Settings**، ثم قسم **Languages**، ثم **Add Languages**، واختيار **Arabic**.
> 2. **‏Settings ‣ Users & Companies ‣ Users**، ثم **New**، وإدخال الاسم `Receptionist`.
> 3. في تبويب **Preferences** للمستخدم الجديد، اختيار **Arabic** في الـ Field المسمى Language.
> 4. تسجيل الدخول بالمستخدم الجديد في نافذة خاصة في المتصفح، والتأكد من اتجاه الواجهة.
>
> إذا ظهرت الواجهة العربية بتنسيق غير سليم، فالسبب غالبًا أن `rtlcss` غير متاحة للـ Server. يُتحقق بالأمر `rtlcss --version` في الـ Terminal نفسه الذي يُشغَّل منه Odoo.

> [!success]- أوامر الـ Odoo Shell
> ```python
> >>> env["res.partner"].search_count([])
> 3
> >>> env["res.partner"].create({"name": "Shell Patient"})
> res.partner(8,)
> >>> env.cr.commit()
> ```

> [!success]- هيكل `README.md`
> ```markdown
> # Hospital Management — Odoo 20
>
> ## Requirements
> Python 3.12–3.14, PostgreSQL 16+, Git, Node.js with rtlcss.
>
> ## Setup
> 1. Clone this repository as `odoo20-dev`.
> 2. Clone Odoo 20 Community into `odoo/`.
> 3. Create `.venv` and install `odoo/requirements.txt`.
> 4. Copy `config/odoo.conf.example` to `config/odoo.conf` and edit paths and passwords.
> 5. Create and initialize the `hospital_dev` database.
>
> ## Run
> ./run.sh [module]
> ```

---

**Previous:** [06 Development Tools](06%20Development%20Tools.md) · [Syllabus](../SYLLABUS.md) · **Next:** [07 Modules and the Manifest](../03%20-%20Module%20Structure%20and%20Data%20Model/07%20Modules%20and%20the%20Manifest.md)
