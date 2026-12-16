# Nova AI داخل GUI Studio

## القرار

Nova داخل الاستوديو هو Agent يتحدث مع المستخدم، يقرأ سياق المشروع واللوحة، ثم يعيد خطة أدوات منظمة. الاستوديو يراجع الخطة وينفذ الأدوات المعروفة مع Undo/Redo. هذا أفضل من السماح للنموذج بتعديل JSON أو تشغيل أوامر نظام مباشرة.

النموذج لا يطوّر أوزانه من نفسه أثناء تشغيل التطبيق. البديل العملي هو ذاكرة مشروع، سجل محادثة، أمثلة أوامر ناجحة، استرجاع من توثيق GUI Studio، وتقييم للخطة قبل التنفيذ.

الوضع الافتراضي الآن هو `Nova Auto (مدمج)`. المستخدم لا يحتاج اختيار مودل. Nova يختبر المزودات المفعلة في البيئة، ثم يستخدم أول مزود متاح، ويرجع إلى المحادثة المحلية إذا لم توجد مفاتيح أو خدمة جاهزة.

## مزودات مناسبة

| المزود | الاستخدام | الملاحظات |
|---|---|---|
| Ollama + Qwen3 | تشغيل محلي وخصوصية وأدوات | توثيق Ollama يثبت دعم tool calling. يحتاج تنزيل وتشغيل Ollama محليًا. |
| OpenRouter Free | تجربة نماذج مجانية متعددة من API واحد | حدود الاستخدام تتغير حسب الحساب والنموذج. استخدم معرف النموذج الفعلي من لوحة OpenRouter. |
| Groq | ردود سريعة ونماذج مفتوحة | النماذج والحدود تتغير. بعض نماذجه تدعم الرؤية. |
| Gemini API | فهم ورؤية وfunction calling | Google توفر Free tier محدودًا لنماذج معينة، بينما بعض الأدوات والنماذج المتقدمة مدفوعة أو غير متاحة في المجاني. |
| OpenAI-compatible endpoint | تشغيل LM Studio أو vLLM أو مزود داخلي | يتيح تبديل الخادم والنموذج من الإعدادات دون تغيير محرر GUI Studio. |

## أدوات Nova الحالية

- `set_action`: يربط زرًا بحدث مثل Toggle visibility.
- `set_property`: يغير خاصية عنصر محدد.
- `create_node`: ينشئ عنصر GUI داخل الحاوية المحددة.
- `add_layout`: يضيف UIListLayout ويضبط اتجاهه والمسافة.
- `delete_node`: يقترح حذف عنصر محدد، ويُنفذ فقط عند الضغط على زر الخطة.
- `inspect_project`: محجوز للتوسعة القادمة لطلبات تحليل المشروع.

المحادثة المحلية ترد على التحيات والأسئلة العامة عن قدرات Nova، وتشرح سياق المشروع بدل إعادة رسالة ثابتة. الردود الأقوى تحتاج مزودًا خارجيًا أو نموذجًا محليًا يعمل عبر Ollama، لأن تطبيق Python لا يستطيع تضمين أوزان نماذج كبيرة مجانية داخله دون توزيع النموذج ومتطلباته.

## التخصيص بدل التدريب الذاتي

تخصيص Nova يتم عبر تعليمات النظام، قاموس GUI Studio، سياق شجرة المشروع، الذاكرة، أمثلة الأفعال، والتحقق من خطط JSON. إضافة تدريب ذاتي أثناء التشغيل ستسمح للنموذج بتعلم تغييرات غير موثوقة، لذلك تبقى أي ذاكرة أو أمثلة قابلة للمراجعة ولا تغير أوزان النموذج.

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

- Google Gemini API pricing: https://aistudio.google.com/docs/pricing
- Google function calling: https://cloud.google.com/vertex-ai/generative-ai/docs/multimodal/function-calling
- Ollama tool calling: https://docs.ollama.com/capabilities/tool-calling
- Ollama vision: https://docs.ollama.com/capabilities/vision
- Web screen capture and permissions: https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getDisplayMedia
- RustDesk self-hosting: https://rustdesk.com/docs/en/self-host/
- OpenRouter free models: https://openrouter.ai/openrouter/free
- OpenRouter limits: https://openrouter.ai/docs/api_reference/limits
