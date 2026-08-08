from django.utils import translation

class UserLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # لغة افتراضية
        lang = 'en'

        # إذا المستخدم موجود ومسجّل الدخول
        if hasattr(request, 'user') and request.user.is_authenticated:
            lang = getattr(getattr(request.user, 'userprofile', None), 'language', lang)
        # إذا session موجود
        elif hasattr(request, 'session'):
            lang = request.session.get(translation.LANGUAGE_SESSION_KEY, lang)

        # تفعيل اللغة
        translation.activate(lang)
        request.LANGUAGE_CODE = lang

        return self.get_response(request)