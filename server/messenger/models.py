import uuid

from django.db import models
from django.db.models import Q


class Account(models.Model):
    """A messenger user. No username or password: login is a challenge signed with the active key."""

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Account {self.pk}'


class PublicKey(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='keys')
    fingerprint = models.CharField(max_length=64, unique=True)
    armored = models.TextField()
    algorithm = models.CharField(max_length=32)
    key_created_at = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['account'], condition=Q(is_active=True), name='one_active_key_per_account'),
        ]

    def __str__(self):
        return self.fingerprint


class UserId(models.Model):
    """An e-mail address on a key, for the key directory. Only verified ones are searchable."""

    class Status(models.TextChoices):
        PENDING = 'pending'
        VERIFIED = 'verified'
        REVOKED = 'revoked'

    public_key = models.ForeignKey(PublicKey, on_delete=models.CASCADE, related_name='user_ids')
    name = models.CharField(max_length=255, blank=True)
    email = models.EmailField(max_length=254, db_index=True)
    status = models.CharField(max_length=10, choices=Status, default=Status.PENDING)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['public_key', 'email'], name='unique_email_per_key'),
            models.UniqueConstraint(
                fields=['email'], condition=Q(status='verified'), name='one_verified_key_per_email'
            ),
            models.CheckConstraint(
                condition=Q(status__in=['pending', 'verified', 'revoked']), name='valid_user_id_status'
            ),
        ]

    def __str__(self):
        return self.email


class AuthChallenge(models.Model):
    """Login step 1: a random nonce the client signs. Deleted once used."""

    nonce = models.CharField(max_length=64, primary_key=True)
    public_key = models.ForeignKey(PublicKey, on_delete=models.CASCADE, related_name='challenges')
    expires_at = models.DateTimeField()


class ApiToken(models.Model):
    """Login step 2. Only the hash is stored, like a password."""

    token_hash = models.CharField(max_length=64, primary_key=True)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='tokens')
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()


class Message(models.Model):
    """Mailbox entry: encrypted text waiting for the recipient. Deleted after delivery."""

    # The phone normally sends its own UUIDv7, so a retried upload is never stored twice.
    id = models.UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    recipient = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='received_messages')
    sender = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='sent_messages')
    armored = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        indexes = [models.Index(fields=['recipient', 'created_at'], name='mailbox_poll_idx')]
