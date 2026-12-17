# Nova AI داخل GUI Studio

## القرار

Nova داخل الاستوديو هو Agent يتحدث مع المستخدم، يقرأ سياق المشروع واللوحة، ثم يعيد خطة أدوات منظمة. الاستوديو يراجع الخطة وينفذ الأدوات المعروفة مع Undo/Redo. هذا أفضل من السماح للنموذج بتعديل JSON أو تشغيل أوامر نظام مباشرة.

النموذج لا يطوّر أوزانه من نفسه أثناء تشغيل التطبيق. البديل العملي هو ذاكرة مشروع، سجل محادثة، أمثلة أوامر ناجحة، استرجاع من توثيق GUI Studio، وتقييم للخطة قبل التنفيذ.

تم توحيد Nova على عائلة Gemma 4. الواجهة تعرض ثلاثة أنماط داخل العائلة نفسها: `Gemma 4 Auto` للمحادثة العامة، `Gemma 4 Coding` للبرمجة وScript Host، و`Gemma 4 Vision` لتحليل لقطة اللوحة. هذه أنماط تعليمات وليست مزودات أو نماذج مختلفة.

## Gemma 4 والتشغيل المحلي

| النمط | الاستخدام | الملاحظات |
|---|---|---|
| Gemma 4 Auto | محادثة عامة وفهم المشروع | يستخدم `NOVA_GEMMA_MODEL` عبر endpoint Gemma واحد. |
| Gemma 4 Coding | JavaScript وdebugging وخطط الأدوات | ملف تعليمات متخصص فوق أوزان Gemma 4 نفسها. |
| Gemma 4 Vision | تحليل لقطة اللوحة | يحتاج checkpoint Gemma 4 يدعم الصور مثل E4B أو 12B أو 31B. |

الإعداد الافتراضي هو Ollama على `http://localhost:11434/v1` مع `gemma4`. يمكن تغيير النموذج إلى `gemma4:e4b` أو `gemma4:12b` أو `gemma4:31b` عبر `NOVA_GEMMA_MODEL`. يمكن استخدام خادم متوافق مع OpenAI عبر `NOVA_GEMMA_API_BASE` و`NOVA_GEMMA_API_KEY`.

## أدوات Nova الحالية

- `set_action`: يربط زرًا بحدث مثل Toggle visibility.
- `set_property`: يغير خاصية عنصر محدد.
- `create_node`: ينشئ عنصر GUI داخل الحاوية المحددة.
- `add_layout`: يضيف UIListLayout ويضبط اتجاهه والمسافة.
- `delete_node`: يقترح حذف عنصر محدد، ويُنفذ فقط عند الضغط على زر الخطة.
- `set_script`: ينشئ أو يحدّث JavaScript Script Host داخل عنصر حقيقي مع Undo/Redo.
- `inspect_project`: محجوز للتوسعة القادمة لطلبات تحليل المشروع.

للطلبات الكبيرة يطلب Nova من Gemma 4 تقسيم العمل إلى مراحل وأفعال مرتبة. لا ينفذ التغييرات تلقائيًا عند وصول الرد؛ تظهر الخطة للمستخدم أولًا، ثم ينفذها زر «نفّذ الخطة» داخل الاستوديو.

Gemma 4 عائلة open-weight من Google DeepMind وتدعم reasoning وfunction calling والصور والبرمجة. أحجامها تتراوح من E2B وE4B للأجهزة الصغيرة إلى 12B و26B و31B للأجهزة الأقوى. الأوزان لا تُضمّن داخل ZIP؛ ينزّلها المستخدم محليًا حسب ذاكرة جهازه.

## التخصيص بدل التدريب الذاتي

تخصيص Nova يتم عبر تعليمات النظام، قاموس GUI Studio، سياق شجرة المشروع، الذاكرة، أمثلة الأفعال، والتحقق من خطط JSON. أضيف مجلد `training/` فيه بيانات JSONL ومسار LoRA. التدريب الفعلي يحتاج موارد الجهاز ومراجعة البيانات، ولا يغير الأوزان أثناء تشغيل التطبيق.

## الرؤية والسياق

ترسل لوحة Nova نسخة JSON من شجرة المشروع مع أسماء العناصر وخصائصها. عند تفعيل خيار لقطة اللوحة، تُرسل صورة Canvas إلى نموذج يدعم الصور. لا تُرسل ملفات الوسائط المحلية تلقائيًا.

## ScreenSharing

التصدير يستخدم `navigator.mediaDevices.getDisplayMedia()`. المتصفح يعرض نافذة اختيار وصلاحية في كل جلسة، ويستطيع المستخدم إيقاف المشاركة. هذه العملية تحتاج سياقًا آمنًا وتفاعلًا مباشرًا من المستخدم.

## RemoteDesktop

تمت إضافة عميل WebRTC قابل للبرمجة داخل التصدير. يحتاج:

1. خادم WebSocket signaling ينسق offer/answer وICE candidates.
2. مضيفًا بعيدًا يلتقط الشاشة ويرسلها عبر WebRTC.
3. قناة تحكم يوافق عليها المضيف صراحة.
4. صلاحيات OS واضحة للتحكم بالماوس ولوحة المفاتيح.

يدعم المشروع أيضًا إعداد `RemoteMode = RustDesk bridge` كخيار تكاملي. RustDesk Server OSS يوفر خادمي rendezvous وrelay ذاتيين، بينما ميزات الإدارة المتقدمة موجودة في Pro.

## المصادر

- Google DeepMind Gemma 4: https://deepmind.google/models/gemma/gemma-4/
- Gemma 4 documentation: https://gemma.ai/models/gemma-4/
- Google Gemma repository and fine-tuning examples: https://github.com/google-deepmind/gemma
- Ollama Gemma 4: https://ollama.com/library/gemma4
- Web screen capture and permissions: https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getDisplayMedia
- RustDesk self-hosting: https://rustdesk.com/docs/en/self-host/
- OpenRouter free models: https://openrouter.ai/openrouter/free
- OpenRouter limits: https://openrouter.ai/docs/api_reference/limits
