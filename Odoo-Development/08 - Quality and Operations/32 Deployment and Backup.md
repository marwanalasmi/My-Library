---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 8
kind: chapter
status: complete
---
# 32 Deployment and Backup

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- ‏[[#‏Production وDevelopment|Production وDevelopment]]
- [[#Production Configuration|Production Configuration]]
- ‏[[#‏Reverse Proxy وHTTPS|Reverse Proxy وHTTPS]]
- [[#تشغيل Odoo كخدمة|تشغيل Odoo كخدمة]]
- [[#إعدادات ما بعد الـ Deployment|إعدادات ما بعد الـ Deployment]]
- ‏[[#‏Backup وRestore|Backup وRestore]]
- ‏[[#‏Staging وNeutralize|Staging وNeutralize]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

يعمل نظام المستشفى حتى الآن على جهاز المطور، بعملية واحدة، دون HTTPS، وبـ Database يمكن حذفها وإعادة إنشائها في أي وقت. ولا يصلح شيء من ذلك لنظام تعتمد عليه مؤسسة في عملها اليومي، ويحفظ بيانات طبية ومالية.

يعرض هذا الفصل ما يحتاجه النظام لينتقل إلى **Production**: إعدادات التشغيل لعدد كبير من المستخدمين، والاتصال الآمن، والتشغيل الدائم، والـ Backup واستعادته، وتحضير نسخ آمنة للاختبار. ويحتاج إلى أساسيات إدارة Linux، وهي من المتطلبات المرحلية في الفصل 00. أما إدارة النظام بعد نشره، من ترجمة وUpgrade، فموضوع الفصل التالي.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب ملف إعدادات لـ Production يحدد الـ Workers والحدود والأمان.
2. يشرح دور الـ Reverse Proxy، ويحدد الإعدادات التي يحتاجها Odoo خلفه.
3. يشغّل Odoo خدمةً دائمة بمستخدم نظام مخصص.
4. يأخذ Backup كاملًا لـ Odoo ويستعيده، ويحضّر نسخة Staging آمنة منه.

---

## ‏Production وDevelopment

| | Development | Production |
|---|---|---|
| العمليات | عملية واحدة بـ Threads | عدة Workers ومعالجة الـ Crons في عمليات مستقلة |
| الاتصال | ‏HTTP على `127.0.0.1` | ‏HTTPS عبر Reverse Proxy |
| الـ Databases | عدة Databases، وقائمتها ظاهرة | ‏Database واحدة أو أكثر، وقائمتها مخفية |
| الـ Demo Data | حسب الحاجة | لا |
| خيارات `--dev` | مفعّلة | معطلة |
| الـ Logs | في الـ Terminal | في ملفات تُدار وتُراقب |
| الـ Backup | غير ضروري | يومي ومختبر |

---

## Production Configuration

```ini
[options]
admin_passwd = <long random secret>

db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = <secret>
db_name = hospital_prod
dbfilter = ^hospital_prod$
list_db = False

addons_path = /opt/odoo/odoo/addons,/opt/odoo/custom-addons
data_dir = /var/lib/odoo

http_interface = 127.0.0.1
http_port = 8069
gevent_port = 8072
proxy_mode = True

workers = 5
max_cron_threads = 1
limit_memory_soft = 2147483648
limit_memory_hard = 2684354560
limit_time_cpu = 600
limit_time_real = 1200

logfile = /var/log/odoo/odoo.log
```

### الـ Workers

يعمل Odoo بالإعداد `workers` بقيمة أكبر من صفر في **Multi-processing Mode**: عملية رئيسية توزع الـ Requests على عدة عمليات (Workers)، تخدم كل منها Request واحدًا في كل لحظة، وتعمل معًا بالتوازي. ويُستخدم هذا الوضع في Production دائمًا، لأن العملية الواحدة، ولو استخدمت Threads، لا تستفيد إلا من نواة معالج واحدة في تنفيذ كود Python.

| الإعداد | الوظيفة |
|---|---|
| `workers` | عدد عمليات خدمة الـ Requests |
| `max_cron_threads` | عدد العمليات المخصصة للـ Crons |
| `gevent_port` | ‏Port العملية التي تخدم الاتصالات الدائمة، كإشعارات الـ Chatter الفورية |
| `limit_memory_soft` / `limit_memory_hard` | الذاكرة بالـ Bytes التي يُعاد بعدها تشغيل الـ Worker، أو يُوقف فورًا |
| `limit_time_cpu` / `limit_time_real` | أقصى زمن معالج وزمن فعلي بالثواني لـ Request واحد |

ويُقترح في التوثيق الرسمي تقدير الـ Workers بضعف عدد أنوية المعالج مضافًا إليه واحد، ثم تُعدَّل القيمة بقياس الحمل الفعلي والذاكرة المتاحة، لأن كل Worker يستهلك ذاكرة مستقلة.

وتحمي حدود الذاكرة والزمن الـ Server من Request واحد يستهلك كل موارده، كتقرير بعدد هائل من الـ Records. فيُوقف الـ Worker ويُعاد تشغيله، ويستمر النظام في خدمة بقية المستخدمين. ولهذا السبب أيضًا تُكتب الـ Crons على دفعات، كما شرح الفصل 26، لأن الـ Cron الذي يعالج كل شيء في تنفيذ واحد قد يتجاوز `limit_time_real`.

### الأمان

| الإعداد | الأثر |
|---|---|
| `admin_passwd` | كلمة سر طويلة عشوائية، لأنها تتيح نسخ الـ Databases وحذفها من الواجهة |
| `list_db = False` | إخفاء قائمة الـ Databases وتعطيل Database Manager من الواجهة |
| `dbfilter` | ‏Regular Expression يحدد الـ Databases التي يخدمها الـ Server |
| `http_interface = 127.0.0.1` | لا يُستقبل الاتصال إلا من الـ Reverse Proxy على الجهاز نفسه |

---

## ‏Reverse Proxy وHTTPS

لا يُعرض Odoo على الإنترنت مباشرة، بل خلف **Reverse Proxy**، كـ Nginx، يتولى:

- **‏HTTPS:** Encryption الاتصال بشهادة TLS، فلا تنتقل كلمات المرور والبيانات الطبية نصًا مقروءًا.
- **التوجيه:** Requests `/websocket` إلى `gevent_port`، وبقية الـ Requests إلى `http_port`.
- **الملفات الثابتة والضغط والحدود:** ضغط الـ Responses، وتحديد حجم الـ Requests.

```mermaid
graph LR
    U[Browser] -- HTTPS 443 --> N[Nginx]
    N -- "/ → 8069" --> W["Odoo Workers"]
    N -- "/websocket → 8072" --> G["Odoo Gevent"]
    W --> PG[(PostgreSQL)]
    G --> PG
```

*الشكل 32.1: Odoo خلف Reverse Proxy.*

ويحتاج Odoo خلف الـ Proxy إلى `proxy_mode = True`، فيقرأ عنوان المستخدم الحقيقي والبروتوكول من الـ Headers التي يضيفها الـ Proxy، كـ `X-Forwarded-For` و`X-Forwarded-Proto`. ودونه يظن Odoo أن كل الـ Requests تأتي من `127.0.0.1` عبر HTTP، فتُولَّد الروابط بـ `http` بدل `https`، وتفقد الـ Access Logs عناوين المستخدمين.

ويتضمن التوثيق الرسمي مثالًا كاملًا لإعداد Nginx، يُرجع إليه في Sources.

---

## تشغيل Odoo كخدمة

يُشغَّل Odoo في Production خدمةً يديرها نظام التشغيل، فتبدأ مع الـ Server وتُعاد تلقائيًا عند توقفها. وعلى Linux يُعرَّف لذلك ملف خدمة لـ `systemd`:

**`/etc/systemd/system/odoo.service`**

```ini
[Unit]
Description=Odoo
After=network.target postgresql.service

[Service]
Type=simple
User=odoo
Group=odoo
ExecStart=/opt/odoo/.venv/bin/python /opt/odoo/odoo/odoo-bin -c /etc/odoo/odoo.conf
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now odoo
sudo systemctl status odoo
```

ويعمل Odoo بمستخدم نظام مخصص اسمه `odoo`، لا بـ `root`، يملك Permission القراءة على الكود والإعدادات، والكتابة على `data_dir` والـ Logs فقط. فأي ثغرة في Module لا تمنح المهاجم أكثر من Permissions هذا المستخدم، وهو المبدأ نفسه الذي طبقه الفصل 04 على PostgreSQL Role.

> [!NOTE]
> يمكن أيضًا تشغيل Odoo في Containers بـ Docker، وتتوفر صورة رسمية لذلك. وتنطبق عليه الإعدادات نفسها، مع مراعاة أن `data_dir` يجب أن يكون في Volume دائم، وإلا ضاع الـ Filestore بإعادة إنشاء الـ Container.

---

## إعدادات ما بعد الـ Deployment

| الإعداد | المكان | السبب |
|---|---|---|
| `web.base.url` | **Settings ‣ Technical ‣ System Parameters** | الرابط العام للنظام، وتستخدمه الرسائل والتقارير، ومنه `wkhtmltopdf` (الفصل 21) |
| `web.base.url.freeze` | System Parameters | منع Odoo من تحديث `web.base.url` تلقائيًا عند دخول المدير من رابط آخر |
| Outgoing Mail Server | **Settings ‣ Technical ‣ Outgoing Mail Servers** | إرسال البريد فعليًا (الفصل 23) |
| مستخدم الـ Crons | Scheduled Actions | منطقة زمنية صحيحة لمستخدم الـ Crons (الفصل 26) |
| كلمة مرور `admin` | Preferences | تغييرها، أو تعطيل الحساب بعد إنشاء حسابات المسؤولين |

---

## ‏Backup وRestore

ذكر الفصل 03 أن الـ Backup الكامل لـ Odoo يشمل الـ Database والـ Filestore معًا. ويوفر Odoo 20 أمرًا يأخذ الاثنين في ملف واحد، ويُنفذ من المجلد `/opt/odoo` الذي يحتوي `.venv` و`odoo`:

```bash
.venv/bin/python odoo/odoo-bin db -c /etc/odoo/odoo.conf dump hospital_prod /backups/hospital_prod_2026-12-01.zip
```

ويُستعاد بالأمر:

```bash
.venv/bin/python odoo/odoo-bin db -c /etc/odoo/odoo.conf load hospital_restore /backups/hospital_prod_2026-12-01.zip
```

يحتوي ملف `zip` نسخة SQL من الـ Database ومجلد الـ Filestore. ويقبل `db dump` الخيار `--format dump`، فيُنتج نسخة بصيغة `pg_dump` الخاصة بـ PostgreSQL دون الـ Filestore. ويقبل `db load` الصيغتين.

### سياسة الـ Backup

- **التكرار:** يومي على الأقل، بـ Cron في نظام التشغيل لا في Odoo، فيعمل حتى لو تعطل Odoo.
- **الاحتفاظ:** عدد محدد من النسخ اليومية والأسبوعية والشهرية، تُحذف الأقدم منها آليًا.
- **المكان:** خارج الـ Server نفسه، فلا يضيع الـ Backup مع الـ Server.
- **الـ Encryption:** النسخة تحتوي البيانات الطبية كاملة، فتُعامل بسرية البيانات نفسها.
- **الاختبار:** تُستعاد نسخة دوريًا على Server آخر ويُتحقق منها. فالـ Backup الذي لم يُختبر استعادته قد لا يعمل عند الحاجة إليه.

---

## ‏Staging وNeutralize

قبل تطبيق أي تحديث على Production، يُختبر على **Staging**: نسخة من Production ببياناتها الحقيقية، على Server منفصل. لكن نسخة Production كما هي خطرة في Staging: ترسل رسائل البريد إلى المرضى الحقيقيين، وتنفذ الـ Crons، وقد تتصل بأنظمة خارجية حقيقية.

ويوفر Odoo الأمر `neutralize`، الذي يعطّل في Database كل ما قد يؤثر في العالم الخارجي، كـ Servers البريد الصادر والـ Crons:

```bash
.venv/bin/python odoo/odoo-bin neutralize -c /etc/odoo/odoo.conf -d hospital_staging
```

ويقبل أمر الاستعادة `db load` الخيار `--neutralize`، فيطبقه مباشرة بعد الاستعادة. ويُطبق على كل نسخة من Production تُستعاد لغير غرض الاستعادة الفعلية: Staging، والتدريب، وتشخيص خطأ على جهاز المطور.

> [!CAUTION]
> البيانات في Staging بيانات مرضى حقيقية. فيُقيد الوصول إلى Staging بما يُقيد به الوصول إلى Production، ولا تُنقل نسخها إلى أجهزة المطورين دون حاجة وإذن.

---

## تطبيق على المستشفى

1. **الإعدادات:** أعد `config/odoo.conf.production.example` بإعدادات Production كما في هذا الفصل، بقيم وهمية للأسرار.
2. **‏Backup وRestore:** خذ Backup لـ `hospital_dev` بالأمر `db dump`، واستعده باسم جديد، كـ `hospital_staging`، وطبق عليه `neutralize`، مستخدمًا ملف إعدادات التطوير `config/odoo.conf` بدل `/etc/odoo/odoo.conf`. ثم شغّل Odoo على الـ Database المستعادة، وتحقق في **Settings ‣ Technical ‣ Scheduled Actions** من أن الـ Crons معطلة فيها.

---

## Summary

- يختلف Production عن التطوير في العمليات والاتصال والأمان والـ Logs والـ Backup.
- يعمل Odoo في Production بعدة Workers وحدود للذاكرة والزمن، وتُخفى قائمة الـ Databases ويُحدد `dbfilter`.
- يُوضع Odoo خلف Reverse Proxy للـ HTTPS وتوجيه `/websocket`، مع `proxy_mode = True`.
- يُشغَّل خدمةً بمستخدم نظام مخصص، وتُضبط `web.base.url` وServer البريد بعد الـ Deployment.
- الـ Backup يشمل الـ Database والـ Filestore، ويؤخذ بـ `db dump`، ويُختبر باستعادته دوريًا.
- تُحضّر نسخ Staging بـ `neutralize`، وتُعامل بسرية بيانات Production.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Production | البيئة التي يعمل عليها النظام فعليًا مع مستخدميه |
| Staging | نسخة من Production لاختبار التحديثات قبل تطبيقها |
| Worker | عملية تخدم Requests HTTP في وضع Multi-processing |
| Reverse Proxy | ‏Server يستقبل الـ Requests من الإنترنت ويمررها إلى Odoo |
| `proxy_mode` | إعداد يجعل Odoo يقرأ بيانات الـ Request الأصلية من Headers الـ Proxy |
| `dbfilter` | Expression يحدد الـ Databases التي يخدمها الـ Server |
| Backup | Backup من الـ Database والـ Filestore |
| Neutralize | تعطيل ما يتصل بالعالم الخارجي في نسخة من Production |

---

## Review Questions

**1.** لماذا يُشغَّل Odoo في Production بعدة Workers؟ وما الذي يحدث لـ Request يتجاوز `limit_time_real`؟

> [!success]- الإجابة
> لأن العملية الواحدة، ولو استخدمت Threads، لا تستفيد إلا من نواة معالج واحدة، فيتأخر كل المستخدمين حين يزداد الحمل. أما الـ Workers فعمليات مستقلة تعمل بالتوازي على كل الأنوية. وعند تجاوز `limit_time_real` يُوقف الـ Worker الذي يعالج الـ Request ويُعاد تشغيله، فيفشل هذا الـ Request وحده، ويستمر النظام في خدمة غيره.

**2.** نُشر Odoo خلف Nginx بـ HTTPS، لكن روابط الرسائل المرسلة للمرضى تبدأ بـ `http://127.0.0.1:8069`. ما الإعدادان اللذان يُراجعان؟

> [!success]- الإجابة
> ‏`proxy_mode = True` في ملف الإعدادات، ليقرأ Odoo البروتوكول والعنوان الأصليين من Headers الـ Proxy، و`web.base.url` في System Parameters، ليحمل الرابط العام بـ `https`، مع `web.base.url.freeze` لمنع تغييره تلقائيًا.

**3.** يأخذ المسؤول Backup يوميًا بـ `pg_dump` للـ Database وحدها. ما الذي يضيع عند الاستعادة؟

> [!success]- الإجابة
> الملفات المرفقة: صور المرضى، والمستندات، وملفات PDF المرفقة بالـ Records، لأنها في الـ Filestore لا في الـ Database. وتبقى الـ Records تشير إلى ملفات غير موجودة. الـ Backup الكامل يشمل الـ Filestore، كما يفعل `db dump` بصيغة `zip`.

**4.** استُعيدت نسخة من Production على جهاز مطور لتشخيص خطأ، فوصل المرضى بريد تذكير مكرر. ما الخطوة التي أُغفلت؟

> [!success]- الإجابة
> تطبيق `neutralize` على النسخة المستعادة، فهو يعطل الـ Crons وServers البريد الصادر. دونه تعمل الـ Crons في النسخة كما في Production، وترسل الرسائل إلى المرضى الحقيقيين.

---

## Sources

- [Odoo 20 — System Configuration (Deploying Odoo)](https://www.odoo.com/documentation/20.0/administration/on_premise/deploy.html)
- [Odoo 20 — Command-line Interface: db, i18n, neutralize](https://www.odoo.com/documentation/20.0/developer/reference/cli.html)

---

**Previous:** [31 Debugging and Performance](31%20Debugging%20and%20Performance.md) · [Syllabus](../SYLLABUS.md) · **Next:** [33 Translations and Upgrades](33%20Translations%20and%20Upgrades.md)
