# SIPS

نظام يفحص لوحات الدارات المطبوعة (PCB) بمقارنة صورة اللوحة المصنّعة بتصميمها الأصلي. هو تطبيق مكتبي يعمل محليًا، مكتوب بلغة Python.

## التشغيل أول مرة (Windows)

تحتاج إلى برنامجين: [Git](https://git-scm.com/downloads/win) و[Python 3.12](https://www.python.org/downloads/) أو أحدث. افتح PowerShell وتأكد منهما:

```powershell
git --version
py --version
```

ثم نفّذ هذه الأوامر بالترتيب:

```powershell
git clone https://github.com/flutterlyuser-blip/SIPS.git
cd SIPS
git config core.hooksPath .githooks
py -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
```

- السطر الثالث يفعّل فحصين على جهازك: أحدهما يمنع الدفع المباشر إلى `main`، والآخر يمنع إضافة ملف أكبر من 5 ميغابايت.
- السطر الرابع ينشئ بيئة Python خاصة بالمشروع داخل المجلد `.venv`.
- السطر الخامس يثبّت المكتبات فيها، وينزّل نحو 110 ميغابايت.

شغّل التطبيق، ويجب أن تظهر نافذة فارغة مكتوب فيها "No design is open":

```powershell
.venv\Scripts\python -m sips
```

ثم شغّل الاختبارات، ويجب أن تنجح كلها:

```powershell
.venv\Scripts\python -m pytest
```

على Linux أو macOS، اكتب `python3` بدل `py`، و`.venv/bin/python` بدل `.venv\Scripts\python`.

## أين أضع كودي؟

| المجلد | ما يوضع فيه |
|---|---|
| `src/sips/contracts` | **العقود:** شكل البيانات التي تنتقل بين الأجزاء |
| `src/sips/design` | قراءة ملفات التصميم، ونبدأ بـ Gerber |
| `src/sips/imaging` | تحميل صورة المسح ومحاذاتها مع التصميم |
| `src/sips/detection` | تشغيل نموذج الذكاء الاصطناعي |
| `src/sips/workflow` | ترتيب خطوات الفحص، وهو ما تطلب منه الشاشات |
| `src/sips/app.py` | توصيل الأجزاء: ضع هنا صنفك الحقيقي مكان الوهمي |
| `src/sips/ui` | الشاشات، وهو المجلد الوحيد الذي يستخدم PySide6 |
| `src/sips/samples` | لوحة تجريبية وخدمات وهمية، لتعمل دون انتظار بقية الأجزاء |
| `tests/unit` | اختبار جزء صغير وحده |
| `tests/integration` | اختبار مع مكتبة خارجية أو أكثر من جزء |
| `docs` | [كيف يتصل النظام](docs/architecture.md)، و[نظام الإحداثيات](docs/coordinates.md)، والقرارات في `docs/adr` |
| `data` | الصور والبيانات الكبيرة على جهازك فقط، ولا تدخل Git |

اقرأ [كيف يتصل النظام](docs/architecture.md) قبل أن تكتب أول سطر، ففيه مثال على البدء بالبيانات التجريبية.

## من المهمة إلى الدمج

المثال لمهمة رقمها `SIPS-12` في Jira.

1. خذ آخر نسخة، وأنشئ فرعًا:

   ```powershell
   git switch main
   git pull
   git switch -c feature/SIPS-12-open-gerber
   ```

2. اكتب الكود واختباراته، ثم شغّل ما سيشغّله GitHub:

   ```powershell
   .venv\Scripts\python -m ruff format .
   .venv\Scripts\python -m ruff check .
   .venv\Scripts\python -m pytest
   ```

   الأمر الأول يرتّب شكل الكود بنفسه، والثاني يكشف الأخطاء الشائعة، والثالث يشغّل الاختبارات.

3. احفظ عملك وارفعه:

   ```powershell
   git add .
   git commit -m "SIPS-12: Read Gerber layers"
   git push -u origin feature/SIPS-12-open-gerber
   ```

4. افتح Pull Request في GitHub واطلب المراجعة من زميل.
5. بعد أن ينجح الـ CI ويوافق زميل واحد، ادمج بـ **Squash and merge** واحذف الفرع.

أنواع الفروع: `feature` لميزة، و`fix` لإصلاح، و`spike` لتجربة، و`docs` لوثائق، و`chore` لإعدادات.

إذا تغيّرت المكتبات في `pyproject.toml` بعد `git pull`، فأعد أمر التثبيت.
