# Hospital Management — Reference Implementation

الكود الكامل لمشروع المقرر، بالحالة التي يصل إليها في نهاية الفصول. يُستخدم مرجعًا للمقارنة عند حل المشاريع، لا بديلًا عن بنائها خطوة بخطوة.

| الـ Module | المحتوى | الفصول |
|---|---|---|
| `hospital` | المرضى والأطباء والتخصصات والمواعيد والوصفات، والـ Permissions، والواجهات، والتقارير، والـ Wizard، والـ Crons، ولوحة المعلومات | 07–23، 25، 26، 29–31 |
| `hospital_account` | الفوترة من المواعيد عبر Accounting | 24 |
| `hospital_portal` | بوابة المرضى: عرض المواعيد وحجزها وإلغاؤها | 27 |

## Requirements

‏Odoo 20.0 Community، وPython من 3.12 إلى 3.14، وPostgreSQL 16 أو أحدث، كما يشرح الفصل 04.

## Installation

أضف Path هذا المجلد إلى `addons_path` في ملف الإعدادات، ثم:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev \
    -i hospital,hospital_account,hospital_portal --stop-after-init
```

يُثبَّت `hospital_account` و`hospital_portal` تلقائيًا عند تثبيت `hospital` إذا كان `account` و`portal` مثبتين، لأنهما معلَّمان بـ `auto_install`.

ولتحميل البيانات التجريبية، يُضاف الخيار `--with-demo` عند التثبيت على Database جديدة.

## Tests

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_test \
    -i hospital,hospital_account,hospital_portal \
    --test-tags /hospital,/hospital_account,/hospital_portal --stop-after-init
```

اختُبر هذا الكود على Odoo 20.0 Community بـ Python 3.12 وPostgreSQL 18، وتنجح كل الـ Tests الخاصة به.

## License

‏LGPL-3، كما في [LICENSE.md](../LICENSE.md).
