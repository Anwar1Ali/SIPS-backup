# كيف يتصل النظام

## الصورة العامة

كل جزء يأخذ بيانات بشكل متفق عليه، ويعطي بيانات بشكل متفق عليه. هذا الشكل هو **العقد**.

```mermaid
flowchart LR
    U[ui] <--> W[workflow]
    G[Gerber files] --> D[design]
    S[Scan file] --> I[imaging]
    D -->|Design| W
    I -->|"ImageAsset, AlignmentRecord"| W
    W -->|DetectionRequest| A[detection]
    A -->|AIResult| W
```

تطلب الواجهة كل خطوة من `workflow`، وهو يعرف الترتيب ويوصل النتائج بين المكونات. فالواجهة مثلًا لا تعرف شيئًا عن ملفات Gerber، بل تعرف `Design` فقط. وإن أضفنا قراءة KiCad لاحقًا، فلن تتغير الواجهة.

## أين أوصل الجزء الذي كتبته؟

في `src/sips/app.py`. هو الملف الوحيد الذي يعرف الأصناف الحقيقية، وفيه الآن الخدمات الوهمية. عندما تنهي قارئ Gerber مثلًا، ضع صنفك مكان `FakeDesignSource` في سطره، ولا يتغير شيء آخر.

## العقود الأربعة

أسماؤها هي أسماء الأصناف في مخطط الأصناف بالفصل الثالث.

| العقد | ما يحمله | من ينتجه | الملف |
|---|---|---|---|
| `Design` | طبقات التصميم وعناصرها، والمشكلات التي ظهرت عند فتحه | `design` | `contracts/design.py` |
| `ImageAsset` | صورة مسح لوجه واحد، ودقتها | `imaging` | `contracts/image.py` |
| `AlignmentRecord` | موضع الصورة على التصميم، ومقدار الخطأ | `imaging` | `contracts/alignment.py` |
| `AIResult` | عيب محتمل كما أخرجه النموذج: نوعه وثقته وموضعه في الصورة | `detection` | `contracts/detection.py` |

ومعها `DetectionRequest`، وهو ما يستلمه الكاشف: الصورة، ومعها التصميم والمحاذاة لمن يحتاجهما.

ثلاثة أمور تفيدك عند قراءتها:

- **البيانات لا تتغير بعد إنشائها** (`frozen=True`). فلا يستطيع جزء أن يعدّل بيانات يستخدمها جزء آخر. لتغيير قيمة، أنشئ نسخة جديدة بـ `dataclasses.replace`.
- **الواجهات** في `contracts/interfaces.py`، مثل `IDesignSource`، تقول ماذا يفعل الجزء، لا كيف. أي صنف فيه الدوال نفسها يصلح مكانها.
- **الأشكال ثلاثة فقط:** خط له عرض `Stroke`، ودائرة `Circle`، ومساحة مملوءة `Polygon`. جرّبنا تحويل 20 لوحة حقيقية إليها، فكفت لها كلها.

وفي كل عنصر من `Design` حقلان اختياريان: `net_name` (اسم الشبكة، مثل `GND`) و`pad_name` (العنصر ورقم الطرف، مثل `U9.2`). نحتاجهما لنعرف أثر العيب كهربائيًا. ملفات Gerber كثيرة لا تحملهما، فتكون القيمة `None`، ويجب أن يعمل كودك في الحالتين.

> لمن يكتب قارئ Gerber: مكتبة gerbonara 1.6.3 تعطي الاسمين في `attrs` للخطوط والأطراف (`.N` و`.P`)، لكنها لا تعطيهما للمساحات المملوءة `Region`. اسم شبكة المساحة نعرفه من العناصر التي تلامسها.

العقود الأخرى في الفصل الثالث، مثل `InspectionTarget` و`Finding`، تُضاف عندما نصل إلى قصصها.

## ابدأ دون انتظار غيرك

في `sips.samples` لوحة صغيرة مخترعة، وخدمات وهمية ترجعها دائمًا. من يعمل على العارض مثلًا يبدأ هكذا:

```python
from sips.contracts import LayerRole
from sips.samples import sample_design

design = sample_design()
copper = design.layer(LayerRole.TOP_COPPER)
for element in copper.elements:
    print(element.element_id, element.element_type, element.shapes)
```

وعندما يجهز القارئ الحقيقي، يأتي `design` منه، ولا يتغير بقية الكود.

| تعمل على | استخدم |
|---|---|
| العارض | `sample_design`، ثم `large_sample_design` لاختبار السرعة |
| المحاذاة | `sample_design` و`sample_image`، وقارن نتيجتك بـ `sample_alignment` |
| عرض العيوب | `sample_ai_results` و`sample_alignment` |

هذه البيانات لتجربة الكود فقط. لا تحكم بها على دقة النظام.

## ثلاث قواعد يفحصها الاختبار

1. لا يستورد PySide6 إلا المجلد `ui`. السبب في [القرار 0001](adr/0001-pyside6-and-gerbonara.md).
2. لا تستورد العقود شيئًا من بقية المجلدات.
3. لا يستورد مكون مكونًا آخر، بل العقود فقط. وتستورد `ui` معها `workflow`. السبب في [القرار 0003](adr/0003-independent-parts.md).

إن خالفت إحداها، يفشل `tests/unit/test_architecture.py` ويخبرك بالملف.
