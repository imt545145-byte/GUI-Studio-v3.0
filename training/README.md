# تدريب Gemma 4 على GUI Studio

هذا المجلد يجهز بيانات تدريب قابلة للمراجعة لـ Gemma 4. التدريب الفعلي يحتاج جهازًا مناسبًا وبيئة JAX أو Transformers/PEFT ووزن Gemma 4 منزّل من Google أو Hugging Face.

## أنواع النماذج

- `gemma4:e2b` أو `gemma4:e4b`: للتجارب المحلية والأجهزة الصغيرة.
- `gemma4:12b`: خيار أقوى للرؤية والبرمجة إذا توفرت الذاكرة.
- `gemma4:26b` أو `gemma4:31b`: للبرمجة والتحليل العميق على محطة عمل مناسبة.

داخل GUI Studio يوجد نمط `Gemma 4 Coding`. هذا نمط تعليمات متخصص فوق Gemma 4، وليس أوزانًا مختلفة. يمكن لاحقًا تدريب LoRA منفصل إذا زادت أمثلة GUI Studio.

## شكل البيانات

الملف `gemma_gui_studio_examples.jsonl` يستخدم محادثات متعددة الأدوار. اجعل كل مثال يحتوي على سياق مشروع صغير وطلب المستخدم وردًا صحيحًا. أمثلة خطط الأدوات يجب أن تكون قابلة للتنفيذ وتستخدم أسماء العقد الحقيقية.

## مسار LoRA المقترح

1. اجمع أمثلة عربية وإنجليزية من مشاريع GUI Studio الحقيقية بعد إزالة الأسرار والملفات الخاصة.
2. راجع كل إجابة وخطة أداة يدويًا. لا تدخل خطة حذفت عقدًا أو شغلت أوامر نظام بدون موافقة.
3. نفذ LoRA/QLoRA على Gemma 4 باستخدام TRL أو مسار fine-tuning الرسمي من Google.
4. اختبر النموذج على مجموعة منفصلة تشمل المحادثة، JavaScript، رؤية اللوحة، خطط الأدوات، ورفض الطلبات الخطرة.
5. لا تستبدل النموذج الأساسي تلقائيًا. خزّن checkpoint مع رقم إصدار ونتائج الاختبارات.

## تشغيل Gemma محليًا عبر Ollama

```bash
ollama pull gemma4:e4b
export NOVA_GEMMA_MODEL=gemma4:e4b
python3 main.py
```

لجهاز أقوى:

```bash
ollama pull gemma4:12b
export NOVA_GEMMA_MODEL=gemma4:12b
```

## تنزيل نسخة Transformers من Kaggle

إذا كنت تريد استخدام نسخة Transformers/JAX أو تدريب LoRA، استخدم الأداة الموجودة في `tools/download_gemma.py`:

```bash
python -m pip install kagglehub
python tools/download_gemma.py
```

الأداة تستخدم المعرف:

```text
google/gemma-4/transformers/gemma-4-12b
```

التنزيل يحفظ الأوزان في cache الخاصة بـ KaggleHub. هذه الأوزان لا تُضاف إلى GitHub ولا يحمّلها GUI Studio مباشرة. شغّل runtime يدعم Gemma 4 وOpenAI-compatible API، ثم اربط Nova به:

```bash
export NOVA_GEMMA_API_BASE=http://localhost:8000/v1
export NOVA_GEMMA_API_KEY=local
export NOVA_GEMMA_MODEL=gemma-4-12b
python3 main.py
```

يتطلب KaggleHub صلاحية وصول إلى Kaggle إذا طلبها الحساب. تنزيل النموذج وتشغيله يحتاج مساحة وذاكرة مناسبة؛ نسخة 12B ليست مناسبة لكل جهاز.

التطبيق يستخدم `http://localhost:11434/v1` افتراضيًا. يمكن تغيير endpoint عبر `NOVA_GEMMA_API_BASE`، والمفتاح عبر `NOVA_GEMMA_API_KEY` عند استخدام خادم Gemma متوافق مع OpenAI.

## مصادر رسمية

- https://deepmind.google/models/gemma/gemma-4/
- https://gemma.ai/models/gemma-4/
- https://github.com/google-deepmind/gemma
- https://ollama.com/library/gemma4
