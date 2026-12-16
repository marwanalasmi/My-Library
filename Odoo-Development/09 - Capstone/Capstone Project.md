---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 9
kind: project
status: complete
---
# Capstone Project

## Table of Contents

- [[#Overview|Overview]]
- [[#Part A — Integrating the System|Part A — Integrating the System]]
- [[#Part B — Independent Module|Part B — Independent Module]]
- [[#Part C — Documentation and Presentation|Part C — Documentation and Presentation]]
- [[#Assessment Rubric|Assessment Rubric]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]

---

## Overview

المشروع الختامي هو الدليل على مخرجات التعلم السبعة التي حددها الفصل 00. ويتكون من ثلاثة أجزاء:

| الجزء | المحتوى |
|---|---|
| A | دمج مشاريع الأبواب في نظام واحد متكامل يُنشر ويُختبر |
| B | ‏Module جديد يصممه الطالب ويبنيه دون حل مرجعي |
| C | توثيق النظام وعرضه |

وعلى خلاف المشاريع السابقة، لا يحتوي هذا المشروع حلًا مرجعيًا. فالهدف أن يتخذ الطالب قرارات التصميم بنفسه ويبررها، كما يفعل مطور Odoo في مشروع حقيقي.

---

## Part A — Integrating the System

يُجمع ما بُني في Projects 1 إلى 8 في Repository واحد، ويُتحقق من أن الـ Requirements العشرة التي حللها Project 1 كلها متحققة:

| # | Requirement | يتحقق في |
|---|---|---|
| 1 | تسجيل المرضى | `hospital` |
| 2 | الأطباء والتخصصات | `hospital` |
| 3 | المواعيد ومنع التعارض | `hospital` |
| 4 | الطبيب يرى مواعيده فقط | `hospital` |
| 5 | الأدوية الموصوفة | `hospital` |
| 6 | الفاتورة والدفع | `hospital_account` |
| 7 | التذكير بالبريد | `hospital` |
| 8 | الحجز من الموقع | `hospital_portal` |
| 9 | التقرير الشهري | `hospital` |
| 10 | ضريبة القيمة المضافة | ‏Configuration في Accounting |

ويُنشر النظام على Server، بإعدادات Production وHTTPS، بـ Database واحدة لمستشفى بفرعين، كل فرع منهما Company مستقلة (Multi-Company كما في الفصل 25)، وBackup يومي.

---

## Part B — Independent Module

يختار الطالب أحد الـ Modules التالية، أو Module آخر بموافقة مسبقة، ويبنيه بكل طبقاته:

### الخيار 1: `hospital_lab` — المختبر

- يطلب الطبيب تحاليل للمريض من الموعد.
- لكل تحليل نوع من قائمة يديرها المدير، بسعر ونطاق طبيعي للنتيجة.
- يسجل فني المختبر النتائج، ويُميَّز ما يخرج عن النطاق الطبيعي.
- تُضاف التحاليل إلى فاتورة الموعد إذا ثُبّت `hospital_account`، عبر Integration Module منفصل.
- يرى المريض نتائجه في البوابة بعد اعتمادها.

### الخيار 2: `hospital_inpatient` — التنويم

- أقسام وغرف وأسرّة، ولكل سرير حالة.
- تنويم المريض في سرير شاغر، ومنع تنويم مريضين في سرير واحد.
- نقل المريض بين الأسرّة، وتسجيل الخروج، مع سجل كامل في الـ Chatter.
- لوحة إشغال الأسرّة بـ OWL.
- فوترة أيام التنويم عند الخروج.

### الخيار 3: `hospital_pharmacy` — الصيدلية

- كتالوج أدوية مربوط بمنتجات Odoo.
- تتحول الوصفة إلى طلب صرف في الصيدلية.
- يصرف الصيدلي الدواء ويعلّم الطلب مصروفًا، أو يرفضه مع تسجيل سبب الرفض.
- تنبيه عند وصف دواء لمريض لديه حساسية مسجلة منه.

### متطلبات مشتركة للخيارات كلها

- **التصميم أولًا:** وثيقة Fit-Gap وData Model وUser Groups بأسلوب Project 1، قبل كتابة أي كود.
- **الـ Dependencies:** Module مستقل يعتمد على `hospital`، وIntegration Modules منفصلة لأي تكامل مع Module قياسي.
- **الـ Permissions:** User Group جديدة على الأقل، وRecord Rules.
- **منطق العمل:** Constraint واحد على الأقل، وسير عمل بحالات وأزرار.
- **الواجهة:** List وForm وSearch، وView متقدمة واحدة على الأقل.
- **مخرج واحد على الأقل من:** تقرير PDF، أو Wizard، أو Cron، أو صفحة في البوابة.
- **الـ Tests:** تغطي الـ Constraints وسير العمل والـ Permissions.
- **الترجمة:** ملف `ar.po` كامل.

---

## Part C — Documentation and Presentation

- **‏`README.md`** في جذر الـ Repository: وصف النظام، والـ Modules والـ Dependencies الخاصة بها، وخطوات التثبيت والتشغيل.
- **‏`docs/architecture.md`:** مخطط الـ Modules والـ Dependencies الخاصة بها، والـ Data Model، وجدول الـ Permissions.
- **‏`docs/decisions.md`:** أهم عشرة قرارات تصميم في المشروع، ولكل منها البدائل التي استُبعدت وسبب استبعادها.
- **عرض مسجل** لا يتجاوز خمس عشرة دقيقة: سيناريو يوم عمل في المستشفى بكل الأدوار، ثم شرح الـ Module المستقل.

---

## Assessment Rubric

| المعيار | الوزن | المستوى الممتاز |
|---|---|---|
| التصميم | 20% | قرارات مبررة، وتقديم الـ Configuration على الـ Customization، وModules مستقلة بـ Dependencies صحيحة |
| صحة منطق العمل | 20% | القواعد مفروضة في الـ Model لا في الواجهة، وتعمل من كل الـ Paths |
| الأمان | 15% | ‏Deny by Default، وPermissions بأقل ما يلزم، و`sudo` محصور وموثق، ومدخلات الـ Controllers متحقق منها |
| جودة الكود | 15% | أعراف Odoo في التسمية والتنظيم، ودون N+1، وOverrides تستدعي `super()` |
| الـ Tests | 15% | تغطي القبول والرفض والـ Permissions، وتنجح على Database جديدة |
| التشغيل | 10% | نشر بإعدادات Production، وBackup مختبر الاستعادة |
| التوثيق والعرض | 5% | يستطيع مطور آخر تشغيل النظام وفهم قراراته من التوثيق وحده |

---

## Deliverables

- ‏Git Repository عام أو خاص يحتوي الـ Modules والتوثيق والـ Tests وملفات الـ Deployment.
- رابط للنظام المنشور، بحسابات تجريبية لكل دور.
- العرض المسجل.

---

## Success Criteria

- [ ] تتحقق الـ Requirements العشرة في النظام المنشور.
- [ ] يُثبَّت كل Module على Database جديدة وحده مع الـ Dependencies الخاصة به، دون أخطاء.
- [ ] تنجح كل الـ Tests.
- [ ] لا يحتوي الـ Repository أي سر.
- [ ] يحقق الـ Module المستقل كل المتطلبات المشتركة.
- [ ] يستطيع مطور لم يشارك في المشروع تشغيله باتباع `README.md` وحده.

> [!TIP]
> إذا نُشر المشروع للعموم بوصفه جزءًا من معرض الأعمال، فلا تُستخدم فيه بيانات مرضى حقيقية بأي حال. وتُولد بيانات العرض بالـ Demo Data أو بالـ Module المسمى `populate`.

---

**Previous:** [Project 8 - Production Readiness](../08%20-%20Quality%20and%20Operations/Project%208%20-%20Production%20Readiness.md) · [Syllabus](../SYLLABUS.md) · **Next:** [A Glossary](../Appendices/A%20Glossary.md)
