from pyngrok import ngrok
import subprocess

# تحديد المسار إلى السكربت الرئيسي
script_path = "auth.py"  # تأكد من تعديل المسار إذا كان ملفك الرئيسي مختلفًا

# إعداد Auth Token الخاص بك
ngrok.set_auth_token("2r2YHUARc9HNbK100hRNHaoe9qW_4KxGxTFjBdqEsgAbHVyUe")

# نشر التطبيق عبر ngrok على المنفذ 5000
public_url = ngrok.connect(5000, bind_tls=True)

print(f'Your application is live at: {public_url}')

# تشغيل تطبيقك باستخدام subprocess
subprocess.Popen(["python", script_path])

# إبقاء التطبيق قيد التشغيل
input("Press Enter to stop the application...")


'''
import os
from pyngrok import ngrok
import subprocess

# تحديد المسار إلى السكربت
script_path = "auth.py"  # تأكد من تعديل المسار إذا لزم الأمر

# إعداد authtoken الخاص بك
ngrok.set_auth_token("2qfhlXeXOqB3SL19e7edOC92TwD_7tS3Up43ruJ1KwnVJJPtt")

# نشر التطبيق عبر ngrok
public_url = ngrok.connect(5000)
print('chainlit is live at:', public_url)

# تشغيل تطبيق chainlit
# استخدام subprocess لتشغيل chainlit بشكل غير متزامن
subprocess.Popen(["chainlit", "run", script_path, "-w"])

# يمكن إضافة خطوة إضافية للتحقق من أن التطبيق يعمل بنجاح بعد بدء التشغيل
'''