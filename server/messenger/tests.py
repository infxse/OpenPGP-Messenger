from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from .models import Account, PublicKey, UserId


def make_key(account, fingerprint, active):
    return PublicKey.objects.create(
        account=account,
        fingerprint=fingerprint,
        armored='-',
        algorithm='ed25519',
        key_created_at=timezone.now(),
        is_active=active,
    )


class ConstraintTests(TestCase):
    def test_one_active_key_per_account(self):
        account = Account.objects.create()
        make_key(account, 'A' * 40, active=True)
        make_key(account, 'B' * 40, active=False)  # old keys are fine
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_key(account, 'C' * 40, active=True)

    def test_one_verified_key_per_email(self):
        key1 = make_key(Account.objects.create(), 'A' * 40, active=True)
        key2 = make_key(Account.objects.create(), 'B' * 40, active=True)
        UserId.objects.create(public_key=key1, email='bob@example.org', status='verified')
        UserId.objects.create(public_key=key2, email='bob@example.org')  # pending is fine
        with self.assertRaises(IntegrityError), transaction.atomic():
            UserId.objects.filter(public_key=key2).update(status='verified')
