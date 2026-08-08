from django.db import models                 # استدعاء مكتبة النماذج Models من Django لبناء الجداول
from django.contrib.auth.models import User  # استدعاء نموذج المستخدم الجاهز User من Django
from PIL import Image                        # مكتبة PIL للتعامل مع الصور (تعديل حجم، ضغط... إلخ)
import os                                    # مكتبة النظام os للتعامل مع الملفات والمسارات

# خيارات اللغات المتاحة
LANGUAGE_CHOICES=[
    ('ar','العربية'),   # خيار للغة العربية
    ('en','English'),   # خيار للغة الإنجليزية
]

# ----------------------------
# بروفايل المستخدم
# ----------------------------
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # ربط كل مستخدم بصفحة بروفايل واحدة
    avatar = models.ImageField(                                  # صورة شخصية (أفاتار)
        upload_to='avatars/',                                    # تخزن الصور في مجلد avatars/
        blank=True,                                              # مسموح تكون فارغة
        null=True,                                               # مسموح تكون Null
        default='avatars/default.png'                            # صورة افتراضية إذا ما رفع صورة
    )
    bio = models.TextField(blank=True, null=True)                # سيرة ذاتية نصية (اختياري)
    language = models.CharField(max_length=20,choices=LANGUAGE_CHOICES,  default='ar')     # لغة واجهة المستخدم (افتراضي عربي)
    dark_mode = models.BooleanField(default=False)               # خيار الوضع الليلي (افتراضي مغلق)

    def __str__(self):
        return self.user.username                                # يعرض اسم المستخدم عند طباعة الكائن

    def get_avatar_url(self):                                    # دالة لإرجاع رابط الصورة
        if self.avatar and hasattr(self.avatar, 'url'):          # إذا فيه صورة مرفوعة ولها رابط
            return self.avatar.url                               # يرجع رابط الصورة
        return '/static/avatars/default.png'                     # إذا ما فيه صورة يرجع صورة افتراضية

    def save_avatar(self, avatar_file):                          # دالة لحفظ صورة جديدة للبروفايل
        if avatar_file:                                          # إذا المستخدم رفع صورة
            self.avatar = avatar_file                            # استبدال الصورة
            self.save()                                          # حفظ في قاعدة البيانات

# ----------------------------
# الأقسام (لتصنيف الدورات)
# ----------------------------

class Category(models.Model):
    name = models.CharField(max_length=100)                      # اسم القسم

    def __str__(self):
        return self.name                                         # إظهار اسم القسم

# ----------------------------
# الدورات
# ----------------------------
class Course(models.Model):
    title = models.CharField(                                    # عنوان الدورة
        max_length=200,
        verbose_name="عنوان الدورة",
        blank=False,                                             # مطلوب
        null=False                                               # غير مسموح يكون Null
    )
    description = models.TextField(                              # وصف الدورة
        verbose_name="وصف الدورة",
        blank=False,
        null=False
    )
    link = models.URLField(                                      # رابط خارجي (مثلاً دورة من موقع آخر)
        verbose_name="رابط الدورة",
        blank=True,
        null=True
    )
    image = models.ImageField(                                   # صورة الدورة
        upload_to="courses/",                                    # تخزن داخل مجلد courses/
        blank=True,
        null=True,
        default="courses/default.jpg",                           # صورة افتراضية إذا ما فيه صورة
        verbose_name="صورة الدورة"
    )
    created_at = models.DateTimeField(                           # تاريخ إضافة الدورة
        auto_now_add=True,
        verbose_name="تاريخ الإضافة"
    )

    def __str__(self):
        return self.title                                        # إرجاع عنوان الدورة

# ----------------------------
# تسجيل الدورات (Enrollment)
# ----------------------------
class Enrollment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)     # المستخدم المسجل
    course = models.ForeignKey(Course, on_delete=models.CASCADE) # الدورة المسجلة
    date_enrolled = models.DateTimeField(auto_now_add=True)      # وقت التسجيل

    def __str__(self):
        return f"{self.user.username} - {self.course.title}"     # يظهر "المستخدم - الدورة"

# ----------------------------
# الدروس مع دعم الفيديو
# ----------------------------
class Lecture(models.Model):
    VIDEO_TYPE_CHOICES = [                                       # خيارات نوع الفيديو
        ('file', 'ملف فيديو'),                                  # فيديو مرفوع
        ('url', 'رابط خارجي'),                                  # فيديو من رابط
    ]
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lectures')  
    # ربط الدرس بالدورة، related_name يسمح باستدعاء lectures من الدورة
    title = models.CharField(max_length=200)                     # عنوان الدرس
    video_type = models.CharField(max_length=10, choices=VIDEO_TYPE_CHOICES, default='file')
    # نوع الفيديو (ملف أو رابط)
    video_file = models.FileField(upload_to='lectures/videos/', blank=True, null=True)  
    # ملف الفيديو إذا تم رفعه
    video_url = models.URLField(blank=True, null=True)           # رابط الفيديو إذا خارجي
    order = models.PositiveIntegerField(default=0)               # ترتيب الدرس في الدورة

    class Meta:
        ordering = ['order']                                     # ترتيب الدروس حسب order

    def __str__(self):
        return f"{self.course.title} - {self.title}"             # يظهر "الدورة - الدرس"

    def get_video(self):                                         # دالة لإرجاع الفيديو المناسب
        if self.video_type == 'file' and self.video_file:        # إذا كان ملف
            return self.video_file.url
        elif self.video_type == 'url' and self.video_url:        # إذا كان رابط
            return self.video_url
        return None

# ----------------------------
# الاختبارات (Quiz)
# ----------------------------
class Quiz(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='quizzes')  
    # ربط الاختبار بالدورة
    question = models.TextField()                                # نص السؤال
    option_a = models.CharField(max_length=255)                  # خيار A
    option_b = models.CharField(max_length=255)                  # خيار B
    option_c = models.CharField(max_length=255, blank=True, null=True) # خيار C (اختياري)
    option_d = models.CharField(max_length=255, blank=True, null=True) # خيار D (اختياري)
    correct_answer = models.CharField(                           # الجواب الصحيح
        max_length=1,
        choices=[('A','A'),('B','B'),('C','C'),('D','D')]
    )

    def __str__(self):
        return f"{self.course.title} - {self.question[:50]}"     # يظهر "اسم الدورة - جزء من السؤال"

# ----------------------------
# المدفوعات
# ----------------------------
class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)     # المستخدم
    course = models.ForeignKey(Course, on_delete=models.CASCADE) # الدورة
    amount = models.DecimalField(max_digits=8, decimal_places=2) # المبلغ المدفوع
    date = models.DateTimeField(auto_now_add=True)               # تاريخ الدفع
    status = models.CharField(                                   # حالة الدفع
        max_length=20,
        choices=[('pending','Pending'),('paid','Paid')],
        default='pending'
    )

    def __str__(self):
        return f"{self.user.username} - {self.course.title} - {self.status}"

# ----------------------------
# الإشعارات
# ----------------------------
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)     # المستخدم المستقبل
    message = models.CharField(max_length=255)                   # نص الإشعار
    notif_type = models.CharField(                               # نوع الإشعار
        max_length=20,
        choices=[('general','عام'),('reminder','تذكير'),('offer','عرض خاص')],
        default='general'
    )
    date_sent = models.DateTimeField(auto_now_add=True)          # وقت الإرسال
    read = models.BooleanField(default=False)                    # هل تم قراءة الإشعار؟

    def __str__(self):
        return f"{self.user.username} - {self.message}"

# ----------------------------
# صور عامة (أي صور ترفع في الموقع)
# ----------------------------
class MyModels(models.Model):
    image = models.ImageField(upload_to='images/')               # تخزن الصور في مجلد images/

# ----------------------------
# رسائل الدعم الفني
# ----------------------------
class SupportMessage(models.Model):                              # نموذج لرسائل الدعم الفني
    user = models.ForeignKey(User, on_delete=models.CASCADE)     # المستخدم المرسل
    subject = models.CharField(max_length=200)                   # عنوان الرسالة
    message = models.TextField()                                 # نص الرسالة
    created_at = models.DateTimeField(auto_now_add=True)         # تاريخ إرسال الرسالة
    is_resolved = models.BooleanField(default=False)             # هل تم حل المشكلة؟

    def __str__(self):
        return f"{self.user.username} - {self.subject}"