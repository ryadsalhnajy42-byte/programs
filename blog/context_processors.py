def dark_mode(request):
    if request.user.is_authenticated:
        return {'dark_mode': request.user.userprofile.dark_mode}
    return {'dark_mode': False}