from django.contrib import admin

from .models import Account, ApiToken, AuthChallenge, Message, PublicKey, UserId


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['id', 'created_at']


@admin.register(PublicKey)
class PublicKeyAdmin(admin.ModelAdmin):
    list_display = ['fingerprint', 'account', 'algorithm', 'is_active', 'revoked']
    search_fields = ['fingerprint']


@admin.register(UserId)
class UserIdAdmin(admin.ModelAdmin):
    list_display = ['email', 'name', 'status', 'public_key']
    list_filter = ['status']
    search_fields = ['email']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender', 'recipient', 'created_at', 'expires_at']


admin.site.register([AuthChallenge, ApiToken])
