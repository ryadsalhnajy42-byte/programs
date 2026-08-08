from django import forms                                                         # استدعاء مكتبة النماذج (Forms) من Django
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm  
# استدعاء نماذج جاهزة للتسجيل وتسجيل الدخول وتغيير كلمة المرور من Django
from django.contrib.auth.models import User                                      # استدعاء نموذج المستخدم الجاهز
from .models import UserProfile, Category, Course, SupportMessage                # استدعاء النماذج التي أنشأتها

# ----------------------------
# صفحة التسجيل (إنشاء حساب)
# ----------------------------
class SignUpForm(UserCreationForm):                                              # وراثة من النموذج الجاهز UserCreationForm
    email = forms.EmailField(required=True)                                      # إضافة حقل إيميل (مطلوب)

    class Meta:
        model = User                                                             # النموذج المرتبط هو User
        fields = ('username','email','password1','password2')                    # الحقول التي ستظهر في الفورم

# ----------------------------
# نموذج لتعديل بيانات المستخدم
# ----------------------------
class EditUserForm(forms.ModelForm):                                            
    class Meta:
        model = User                                                             # تعديل بيانات من جدول User
        fields = ['username','email']                                            # الحقول المسموح تعديلها

# ----------------------------
# نموذج لتحديث بيانات المستخدم مع الاسم الكامل
# ----------------------------
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']                # الحقول المسموح تعديلها

# ----------------------------
# نموذج لتحديث بيانات User (بسيط)
# ----------------------------
class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "email"]

# ----------------------------
# نموذج لتحديث بيانات البروفايل (UserProfile)
# ----------------------------
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["avatar", "bio", "language", "dark_mode"]                      # الحقول من جدول UserProfile
        widgets ={                                                               # تعديل شكل الحقول في الفورم
            'language':forms.Select(attrs={'class':'form-select'}),              # قائمة منسدلة للغة
            'dark_mode':forms.CheckboxInput(attrs={'class':'form-check-input'}), # صندوق اختيار للوضع الليلي
        }

# ----------------------------
# نموذج لتعديل بيانات المستخدم مع كلمة المرور
# ----------------------------
class UserEditForm(forms.ModelForm):
    password = forms.CharField(                                                  # إضافة كلمة مرور اختيارية
        widget=forms.PasswordInput(), 
        required=False, 
        help_text="اتركه فارغًا إذا لم ترغب بتغيير كلمة المرور"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):                                                 # دالة لحفظ التغييرات
        user = super().save(commit=False)                                        # جلب المستخدم بدون حفظ
        password = self.cleaned_data["password"]                                 # جلب كلمة المرور الجديدة
        if password:                                                             # إذا المستخدم كتب كلمة مرور جديدة
            user.set_password(password)                                          # يتم تخزينها مشفرة
        if commit:
            user.save()                                                          # حفظ في قاعدة البيانات
        return user

# ----------------------------
# نموذج مخصص لتغيير كلمة المرور
# ----------------------------
class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}))  
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'})) 
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'})) 

# ----------------------------
# نموذج تسجيل جديد بتصميم مخصص Bootstrap
# ----------------------------
class SignUpForm(UserCreationForm):                                              # إعادة تعريف SignUpForm مع Widgets
    email = forms.EmailField(label='البريد الإلكتروني',required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'البريد الإلكتروني'
    }))
    username = forms.CharField(label='اسم المستخدم',max_length=150, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'اسم المستخدم'
    }))
    password1 = forms.CharField(label="كلمة المرور", widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'ادخل كلمة المرور'
    }))
    password2 = forms.CharField(label="تأكيد كلمة المرور", widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'اعد كلمة المرور'
    }))

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

# ----------------------------
# نموذج تسجيل الدخول
# ----------------------------
class LoginForm(forms.Form):                                                     # فورم عادي (مو ModelForm)
    username = forms.CharField(label='اسم المستخدم',
        widget=forms.TextInput(attrs={'class':'form-control','placeholder':'اسم المستخدم'}))
    password = forms.CharField(label="كلمة المرور",
        widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'كلمة المرور'}))

# ----------------------------
# نموذج البحث عن الدورات
# ----------------------------
class CourseSearchForm(forms.Form):  # إنشاء نموذج بحث عن الدورات
    q = forms.CharField(
        label='بحث',  # اسم الحقل المعروض في الصفحة
        required=False,  # الحقل اختياري، يمكن تركه فارغ
        widget=forms.TextInput(attrs={'placeholder': 'ابحث عن دورة...'})  # مكان كتابة النص مع رسالة توضيحية
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),  # جلب كل الأقسام من الموديل Category
        label='الفئة',  # اسم الحقل المعروض
        required=False,  # الحقل اختياري، يمكن تركه فارغ
        empty_label='كل الفئات'  # النص المعروض عند عدم اختيار أي فئة
    )
# ----------------------------
# نموذج تأكيد الموافقة على الشروط
# ----------------------------
class CheckoutForm(forms.Form):
    agree = forms.BooleanField(label='أوافق على الشروط', required=True)          # لازم يوافق على الشروط

# ----------------------------
# نموذج أسئلة الاختبار (اختيارات متعددة)
# ----------------------------
class QuizForm(forms.Form):
    answer = forms.ChoiceField(choices=[('A','A'),('B','B'),('C','C'),('D','D')], widget=forms.RadioSelect)# عرض الاختيارات كـ Radio Buttons

# ----------------------------
# نموذج إضافة دورة جديدة
# ----------------------------
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'link', 'image']                       # الحقول من جدول Course
        labels = {                                                               # عناوين الحقول بالعربي
            'title': 'عنوان الدورة',
            'description': 'وصف الدورة',
            'link': 'رابط الدورة',
            'image': 'صورة الدورة',
        }
        widgets = {                                                              # تخصيص شكل الحقول
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل عنوان الدورة'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'أدخل وصف الدورة'}),
            'link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'أدخل رابط الدورة'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

# ----------------------------
# نموذج الدعم الفني (إرسال رسالة)
# ----------------------------
class SupportForm(forms.ModelForm):
    class Meta:
        model = SupportMessage                                                   # ربط النموذج بـ SupportMessage
        fields = ['subject', 'message']                                          # الحقول التي يظهرها النموذج
        widgets = {                                                              # تعديل شكل الحقول
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'موضوع الرسالة'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'اكتب رسالتك هنا', 'rows': 5}),
        }
