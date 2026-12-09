from django.contrib import admin
from django.forms.models import BaseInlineFormSet
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileFormSet(BaseInlineFormSet):
    def save_new(self, form, commit=True):
        profile = Profile.objects.filter(user=self.instance).first()
        if profile:
            form.instance.pk = profile.pk
        return super().save_new(form, commit=commit)


class ProfileInline(admin.StackedInline):
    formset = ProfileFormSet
    readonly_fields = ['rating']
    model = Profile
    extra = 0


class AccountAdmin(UserAdmin):
    inlines = [ProfileInline]


admin.site.unregister(User)
admin.site.register(User, AccountAdmin)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    readonly_fields = ['rating']
    list_display = ['user', 'rating', 'avatar']
    search_fields = ['user__username', 'user__email']
    list_filter = ['user__is_active']
    list_select_related = ['user']
    raw_id_fields = ['user']
