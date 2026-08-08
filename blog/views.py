'''from django.shortcuts import render

# Create your views here.
posts = [
{
    'title': 'Beautiful is better than ugly',
    'author': 'John Doe',
    'content': 'Beautiful is better than ugly',
    'published_at': 'October 1, 2022'
},
{
    'title': 'Explicit is better than implicit',
    'author': 'Jane Doe',
    'content': 'Explicit is better than implicit',
    'published_at': 'October 1, 2022'
}]

def home(request):
    context = {
'posts': posts
}
    return render(request, 'blog/home.html', context)
def about(request):
    return render(request, 'blog/about.html')

def home(request):
    return render(request, 'blog/home.html')
def about(request):

    return render(request, 'blog/about.html')'''
    
from django.contrib import messages  # استيراد نظام الرسائل لعرض إشعارات النجاح/الخطأ/التنبيه للمستخدم

from django.contrib.auth import update_session_auth_hash  # تحديث جلسة المستخدم بعد تغيير كلمة المرور حتى لا يتم تسجيل خروجه

from django.shortcuts import render, redirect, get_object_or_404  # render: لعرض صفحة مع قالب، redirect: لإعادة توجيه المستخدم، get_object_or_404: لجلب كائن أو إرجاع خطأ 404 إذا لم يوجد

from django.contrib.auth import login, logout,  authenticate  # login: تسجيل دخول المستخدم، logout: تسجيل خروج المستخدم، authenticate: التحقق من صحة بيانات الدخول

from django.contrib.auth.decorators import login_required  # ديكوريتر للتأكد أن المستخدم مسجل دخول قبل تنفيذ أي view

from .forms import SignUpForm, LoginForm, UserProfileForm, CourseSearchForm, CheckoutForm, QuizForm,  CustomPasswordChangeForm,  UserForm, UserEditForm,  EditUserForm,  CourseForm,  SupportForm  
# استيراد جميع الفورمات (النماذج) المعرفة في ملف forms.py لاستخدامها في الـ views

from .models import Course, Enrollment, Notification, UserProfile, Lecture, Quiz, Payment,  SupportMessage  
# استيراد جميع الموديلات (الجداول) من ملف models.py للتعامل معها في قاعدة البيانات

from django.contrib.auth.models import User  # استيراد موديل المستخدم الافتراضي المدمج مع Django

from django.utils import translation  # استيراد مكتبة الترجمة لتغيير لغة الموقع (مثلاً بين العربية والإنجليزية)
# program/views.py

def set_language(request):
    lang_code = request.GET.get('lang_code')
    if lang_code in ['ar', 'en']:
        # تفعيل اللغة مباشرة
        translation.activate(lang_code)

        # حفظ اللغة في الجلسة بأمان فقط إذا session موجود
        try:
            request.session[translation.LANGUAGE_SESSION_KEY] = lang_code
        except AttributeError:
            # إذا session غير موجود، نتجاهل بدون خطأ
            pass

        # حفظ اللغة في ملف المستخدم إذا مسجّل الدخول
        if hasattr(request, 'user') and getattr(request.user, 'is_authenticated', False):
            userprofile = getattr(request.user, 'userprofile', None)
            if userprofile:
                userprofile.language = lang_code
                userprofile.save()

    return redirect(request.META.get('HTTP_REFERER', '/'))

#الصفحه الترحيب 
def splash_view(request):  # تعريف دالة عرض صفحة الترحيب
    return render(request,'blog/splash.html')  # إرجاع صفحة splash.html من مجلد blog


# عرض كل الدورات//
def course_list(request):  # دالة لعرض جميع الدورات
    courses = Course.objects.all()  # جلب كل الكورسات من قاعدة البيانات
    return render(request, "blog/course_list.html", {"courses": courses})  # تمرير الكورسات للقالب course_list.html


# إضافة دورة//
def add_course(request):  # دالة لإضافة دورة جديدة
    if request.method == "POST":  # التحقق إذا الطلب من نوع POST (إرسال بيانات)
        form = CourseForm(request.POST, request.FILES)  # إنشاء نموذج دورة جديد مع البيانات والصورة المرفوعة
        if form.is_valid():  # التحقق من أن البيانات صحيحة
            form.save()  # حفظ الدورة في قاعدة البيانات
            messages.success(request, "تمت إضافة الدورة بنجاح ✅")  # إرسال رسالة نجاح للمستخدم
            return redirect("course_list")  # إعادة التوجيه لصفحة عرض الدورات
    else:  # إذا الطلب GET (عرض النموذج فقط)
        form = CourseForm()  # إنشاء نموذج فارغ لإضافته في الصفحة
    return render(request, "blog/add_course.html", {"form": form})  # عرض صفحة إضافة دورة مع النموذج


#صفحة الملف الشخصي 
@login_required  # تأكد أن المستخدم مسجل دخول قبل عرض الصفحة
def profile_view(request):  # دالة عرض وتعديل الملف الشخصي
    # إنشاء أو الحصول على UserProfile للمستخدم الحالي
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":  # إذا كان هناك إرسال بيانات من النموذج
        user_form = UserForm(request.POST, instance=request.user)  # تعبئة نموذج بيانات المستخدم الحالي
        profile_form = UserProfileForm(request.POST, request.FILES, instance=user_profile)  # تعبئة نموذج البروفايل الحالي

        if user_form.is_valid() and profile_form.is_valid():  # التحقق من صحة النموذجين
            user_form.save()  # حفظ بيانات المستخدم
            profile_form.save()  # حفظ بيانات البروفايل
            if request.FILES.get('avatar'):  # إذا قام المستخدم برفع صورة شخصية جديدة
                user_profile.save_avatar(request.FILES['avatar'])  # حفظ الصورة باستخدام الدالة save_avatar
                profile_form.save()  # إعادة حفظ بيانات البروفايل
            return redirect("profile")  # إعادة تحميل صفحة البروفايل بعد الحفظ

    else:  # إذا الطلب GET (يعني عرض الصفحة فقط)
        user_form = UserForm(instance=request.user)  # نموذج بيانات المستخدم الحالي
        profile_form = UserProfileForm(instance=user_profile)  # نموذج بيانات البروفايل الحالي

    return render(request, "blog/profile.html", {  # عرض صفحة البروفايل مع النموذجين والبيانات
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": user_profile
    })

# إنشاء حساب جديد
def signup_view(request):  # دالة لإنشاء حساب جديد
    if request.method == "POST":  # إذا تم إرسال بيانات النموذج
        form = SignUpForm(request.POST)  # تعبئة النموذج بالبيانات المرسلة
        if form.is_valid():  # التحقق من صحة البيانات
            form.save()  # حفظ المستخدم الجديد في قاعدة البيانات
            return redirect("home")  # إعادة التوجيه للصفحة الرئيسية بعد التسجيل
    else:  # إذا كان الطلب GET (عرض الصفحة فقط)
        form = SignUpForm()  # إنشاء نموذج فارغ
    return render(request, "blog/signup.html", {"form": form})  # عرض صفحة التسجيل مع النموذج


# عرض المستخدمين + تعديل
def user_list(request):  # دالة لعرض كل المستخدمين وإمكانية تعديلهم
    users = User.objects.all()  # جلب كل المستخدمين من قاعدة البيانات

    if request.method == "POST" and "edit_user" in request.POST:  # إذا تم إرسال تعديل مستخدم
        user_id = request.POST.get("user_id")  # جلب معرف المستخدم
        user = get_object_or_404(User, id=user_id)  # الحصول على المستخدم أو إظهار 404 إذا لم يوجد
        form = EditUserForm(request.POST, instance=user)  # تعبئة نموذج التعديل بالبيانات الجديدة
        if form.is_valid():  # التحقق من صحة البيانات
            form.save()  # حفظ التعديلات
            return redirect("user_list")  # إعادة تحميل صفحة المستخدمين

    return render(request, "blog/user_list.html", {"users": users})  # عرض صفحة المستخدمين


# حذف مستخدم
def delete_user(request, user_id):  # دالة لحذف مستخدم معين
    user = get_object_or_404(User, id=user_id)  # الحصول على المستخدم أو إظهار 404 إذا لم يوجد
    user.delete()  # حذف المستخدم من قاعدة البيانات
    return redirect("manage_users")  # إعادة التوجيه لصفحة إدارة المستخدمين


#صفحة تسجيل الدخوال 
def login_view(request):  # دالة لتسجيل الدخول
    form = LoginForm(request.POST or None)  # تعبئة النموذج بالبيانات المرسلة أو تركه فارغ
    if request.method == "POST":  # إذا تم إرسال البيانات
        if form.is_valid():  # التحقق من صحة البيانات
            username = form.cleaned_data.get("username")  # جلب اسم المستخدم
            password = form.cleaned_data.get("password")  # جلب كلمة المرور
            user = authenticate(request, username=username, password=password)  # التحقق من صحة بيانات الدخول
            if user:  # إذا كان المستخدم موجود وصحيح
                login(request, user)  # تسجيل الدخول
                return redirect("home")  # إعادة التوجيه للصفحة الرئيسية
            else:
                form.add_error(None, "اسم المستخدم أو كلمة المرور غير صحيحة")  # إضافة رسالة خطأ
    return render(request, "blog/login.html", {"form": form})  # عرض صفحة تسجيل الدخول مع النموذج


#صفحة تسجيل خروج 
def logout_view(request):  # دالة لتسجيل الخروج
    logout(request)  # تسجيل خروج المستخدم الحالي
    return redirect("login")  # إعادة التوجيه لصفحة تسجيل الدخول


#صفحت العرض البيانات والتعديل والحذف
def manage_users(request):  # دالة لإدارة المستخدمين (عرض، إضافة، تعديل)
    users = User.objects.all()  # جلب كل المستخدمين

    # إضافة مستخدم جديد
    if request.method == 'POST' and 'add_user' in request.POST:  # إذا تم إرسال نموذج إضافة مستخدم
        form = UserForm(request.POST)  # تعبئة النموذج بالبيانات
        if form.is_valid():  # التحقق من صحة البيانات
            form.save()  # حفظ المستخدم الجديد
            messages.success(request, 'تم إضافة المستخدم بنجاح!')  # إرسال رسالة نجاح
            return redirect('manage_users')  # إعادة تحميل الصفحة
    else:
        form = UserForm()  # إنشاء نموذج فارغ لإضافته في الصفحة

    # تعديل مستخدم
    if request.method == 'POST' and 'edit_user' in request.POST:  # إذا تم إرسال نموذج تعديل مستخدم
        user_id = request.POST.get('user_id')  # جلب معرف المستخدم
        user = get_object_or_404(User, pk=user_id)  # الحصول على المستخدم أو إظهار 404 إذا لم يوجد
        edit_form = UserEditForm(request.POST, instance=user)  # تعبئة نموذج التعديل بالبيانات الجديدة
        if edit_form.is_valid():  # التحقق من صحة البيانات
            edit_form.save()  # حفظ التعديلات
            messages.success(request, 'تم تعديل المستخدم بنجاح!')  # رسالة نجاح
            return redirect('manage_users')  # إعادة تحميل الصفحة
    else:
        edit_form = UserEditForm()  # إنشاء نموذج تعديل فارغ

    return render(request, 'blog/manage_users.html', {  # عرض صفحة إدارة المستخدمين مع كل النماذج
        'users': users,
        'form': form,
        'edit_form': edit_form
    })


#الصفحه الرئيسيه
def home_view(request):  # دالة الصفحة الرئيسية
    form = CourseSearchForm(request.GET or None)  # تعبئة نموذج البحث بالكورسات أو تركه فارغ
    courses = Course.objects.all()  # جلب كل الدورات

    if form.is_valid():  # التحقق من صحة البيانات
        q = form.cleaned_data.get('q')  # الحصول على نص البحث
        category = form.cleaned_data.get('category')  # الحصول على الفئة المحددة

        if q:  # إذا هناك نص بحث
            courses = courses.filter(title__icontains=q)  # تصفية الدورات حسب النص
        if category:  # إذا هناك فئة محددة
            courses = courses.filter(category= category)  # تصفية الدورات حسب الفئة

    return render(request, 'blog/home.html', {  # عرض الصفحة الرئيسية مع الدورات ونموذج البحث
        'form': form,
        'courses': courses
    })
    

# البحث 
# عرض صفحة البحث عن الدورات
def search_view(request):
    form = CourseSearchForm(request.GET)  # إنشاء نموذج البحث وتمرير البيانات من الـ GET (عنوان الرابط)
    courses = Course.objects.all()  # جلب كل الدورات من قاعدة البيانات

    if form.is_valid():  # التحقق من صحة البيانات المدخلة في النموذج
        q = form.cleaned_data.get('q')  # الحصول على نص البحث من الحقل q
        category = form.cleaned_data.get('category')  # الحصول على الفئة المحددة من النموذج

        if q:  # إذا تم كتابة نص البحث
            courses = courses.filter(title__icontains=q)  # تصفية الدورات التي تحتوي عناوينها على النص (غير حساس لحالة الأحرف)
        if category:  # إذا تم اختيار فئة معينة
            courses = courses.filter(category__name__icontains=category)  # تصفية الدورات حسب اسم الفئة

    return render(
        request,
        'blog/home.html',  # القالب الذي يعرض النتائج
        {'form': form, 'courses': courses}  # تمرير النموذج والدورات المفلترة للقالب
    )

def course_detail_view(request, course_id):  # دالة عرض تفاصيل دورة
    course = get_object_or_404(Course, id=course_id)  # جلب الدورة أو 404 إذا لم توجد
    lectures = course.lectures.all()  # جلب جميع المحاضرات التابعة للدورة
    return render(request, 'blog/course_detail.html', {'course': course, 'lectures': lectures})  # عرض صفحة تفاصيل الدورة


@login_required
def course_video_view(request, course_id, lecture_id=None):  # دالة عرض فيديو محاضرة
    course = get_object_or_404(Course, id=course_id)  # جلب الدورة أو 404
    lecture = get_object_or_404(Lecture, id=lecture_id) if lecture_id else course.lectures.first()  # جلب المحاضرة المطلوبة أو الأولى
    return render(request, 'blog/course_video.html', {'course': course, 'lecture': lecture})  # عرض صفحة الفيديو


@login_required
def course_quiz_view(request, course_id):  # دالة عرض صفحة الاختبار
    course = get_object_or_404(Course, id=course_id)  # جلب الدورة أو 404
    quizzes = course.quizzes.all()  # جلب كل الاختبارات الخاصة بالدورة
    if request.method == 'POST':  # إذا تم إرسال نموذج الإجابة
        form = QuizForm(request.POST)  # تعبئة النموذج بالبيانات المرسلة
        if form.is_valid():  # التحقق من صحة البيانات
            # عملية الحفظ أو التقييم يمكن إضافتها لاحقاً
            return redirect('course_quiz', course_id=course.id)  # إعادة تحميل صفحة الاختبار
    else:
        form = QuizForm()  # إنشاء نموذج فارغ
    return render(request, 'blog/course_quiz.html', {'course': course, 'quizzes': quizzes, 'form': form})  # عرض صفحة الاختبار

@login_required
def notifications_view(request):  # دالة عرض الإشعارات
    notes = Notification.objects.filter(user=request.user)  # جلب الإشعارات الخاصة بالمستخدم الحالي
    return render(request, 'blog/notifications.html', {'notifications': notes})  # عرض صفحة الإشعارات


@login_required
def checkout_view(request, course_id):  # دالة صفحة الدفع/الخروج
    course = get_object_or_404(Course, id=course_id)  # جلب الدورة أو 404
    if request.method == 'POST':  # إذا تم إرسال بيانات الدفع
        form = CheckoutForm(request.POST)  # تعبئة نموذج الدفع
        if form.is_valid():  # التحقق من صحة البيانات
            Payment.objects.create(user=request.user, course=course, amount=course.price, status='paid')  # إنشاء سجل دفع
            Enrollment.objects.create(user=request.user, course=course)  # تسجيل المستخدم في الدورة
            return redirect('my_enrollments')  # إعادة التوجيه لصفحة الدورات المسجلة
    else:
        form = CheckoutForm()  # إنشاء نموذج فارغ
    return render(request, 'blog/checkout.html', {'form': form, 'course': course})  # عرض صفحة الدفع


def support_view(request):  # دالة عرض صفحة الدعم (غير مسجل)
    return render(request, 'blog/support.html')  # عرض صفحة الدعم


# صفحة الاعداد //
@login_required
def update_profile(request):  # دالة تحديث الملف الشخصي
    # إنشاء أو جلب البروفايل
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)  # الحصول على بروفايل المستخدم أو إنشاؤه إذا لم يوجد

    if request.method == "POST":  # إذا تم إرسال بيانات التعديل
        user_form = UserForm(request.POST, instance=request.user)  # تعبئة نموذج المستخدم
        profile_form = UserProfileForm(request.POST, request.FILES, instance=user_profile)  # تعبئة نموذج البروفايل

        if user_form.is_valid() and profile_form.is_valid():  # التحقق من صحة البيانات
            user_form.save()  # حفظ بيانات المستخدم
            profile_form.save()  # حفظ بيانات البروفايل
            password = request.POST.get('password')  # جلب كلمة المرور الجديدة إذا تم إدخالها
            if password: 
                request.user.set_password(password)  # تغيير كلمة المرور
                messages.success(request, "تم تحديث البيانات بنجاح!")  # رسالة نجاح

            return redirect("update_profile")  # إعادة تحميل الصفحة بعد الحفظ

    else:
        user_form = UserForm(instance=request.user)  # إنشاء نموذج المستخدم مسبق التعبئة
        profile_form = UserProfileForm(instance=user_profile)  # إنشاء نموذج البروفايل مسبق التعبئة

    return render(request, "blog/update_profile.html", {  # عرض صفحة تحديث الملف الشخصي
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": user_profile,
    })


def set_language(request, lang_code):  # دالة تغيير اللغة
    if lang_code in ['ar', 'en']:  # التحقق من صحة كود اللغة
        translation.activate(lang_code)  # تفعيل اللغة المختارة
        request.session[translation.LANGUAGE_SESSION_KEY] = lang_code  # حفظ اللغة في الجلسة
    return redirect('/')  # إعادة التوجيه للصفحة الرئيسية


@login_required
def support_view(request):  # دالة الدعم الفني للمستخدمين المسجلين
    if request.method == 'POST':  # إذا تم إرسال نموذج الدعم
        form = SupportForm(request.POST)  # تعبئة النموذج بالبيانات
        if form.is_valid():  # التحقق من صحة البيانات
            support_msg = form.save(commit=False)  # إنشاء رسالة دون حفظها فوراً
            support_msg.user = request.user  # ربط الرسالة بالمستخدم الحالي
            support_msg.save()  # حفظ الرسالة في قاعدة البيانات
            messages.success(request, 'تم إرسال رسالتك بنجاح، سنقوم بالرد عليك قريبًا.')  # رسالة نجاح
            return redirect('support')  # إعادة توجيه للصفحة نفسها
    else:
        form = SupportForm()  # إنشاء نموذج فارغ
    return render(request, 'blog/support.html', {'form': form})  # عرض صفحة الدعم مع النموذج


@login_required
def support_messages_view(request):  # دالة عرض رسائل الدعم
    # جلب جميع رسائل المستخدم الحالي
    messages_list = SupportMessage.objects.filter(user=request.user).order_by('-created_at')  # ترتيب الرسائل من الأحدث
    return render(request, 'blog/support_messages.html', {'messages_list': messages_list})  # عرض صفحة الرسائل


from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

# الوضع الليلي //
@login_required
def toggle_dark_mode(request):  # دالة تغيير الوضع الليلي
    profile = request.user.userprofile  # جلب بروفايل المستخدم
    profile.dark_mode = not profile.dark_mode  # عكس الوضع الحالي
    profile.save()  # حفظ التغيير
    return redirect(request.META.get('HTTP_REFERER', 'home'))  # إعادة التوجيه للصفحة السابقة أو الرئيسية إذا لم توجد