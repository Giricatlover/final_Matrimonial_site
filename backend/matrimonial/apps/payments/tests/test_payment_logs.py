from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.payments.models import PaymentLog

User = get_user_model()

class PaymentLogTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass123")

    # ---------------------------
    # 1. Transaction Success Cases
    # ---------------------------
    def test_create_valid_payment_log(self):
        log = PaymentLog.objects.create(
            user=self.user,
            provider="razorpay",
            amount=100.50,
            status="SUCCESS",
            payload={"txn_id": "TXN123"}
        )
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.status, "SUCCESS")

    # ---------------------------
    # 2. Validation Errors
    # ---------------------------
    def test_negative_amount_invalid(self):
        log = PaymentLog(user=self.user, provider="razorpay", amount=-10, status="PENDING")
        with self.assertRaises(Exception):
            log.full_clean()
            log.save()

    def test_zero_amount_invalid(self):
        log = PaymentLog(user=self.user, provider="razorpay", amount=0, status="PENDING")
        with self.assertRaises(Exception):
            log.full_clean()
            log.save()

    def test_missing_required_fields(self):
        log = PaymentLog(user=self.user, amount=50)  # missing provider & status
        with self.assertRaises(Exception):
            log.full_clean()
            log.save()

    # ---------------------------
    # 3. Status Handling
    # ---------------------------
    def test_invalid_status_rejected(self):
        log = PaymentLog(user=self.user, provider="razorpay", amount=100, status="INVALID")
        with self.assertRaises(Exception):
            log.full_clean()
            log.save()

    # ---------------------------
    # 4. Duplicate & Consistency
    # ---------------------------
    def test_duplicate_transaction_id(self):
        PaymentLog.objects.create(
            user=self.user, provider="razorpay", transaction_id="TXN999",
            amount=200, status="SUCCESS"
        )
        log = PaymentLog(
            user=self.user, provider="razorpay", transaction_id="TXN999",
            amount=200, status="SUCCESS"
        )
        with self.assertRaises(Exception):
            log.full_clean()
            log.save()


    # ---------------------------
    # 5. Payload Handling
    # ---------------------------
    def test_payload_valid_json(self):
        log = PaymentLog.objects.create(
            user=self.user, provider="razorpay", amount=120, status="PENDING", payload={"txn": "TXN123"}
        )
        self.assertIn("txn", log.payload)

    def test_payload_invalid_json(self):
        # ⚠️ JSONField accepts any string unless you enforce clean() in model.
        log = PaymentLog(user=self.user, provider="razorpay", amount=120, status="PENDING", payload="not-json")
        with self.assertRaises(Exception):
            log.full_clean()
            log.save()

    # ---------------------------
    # 6. Edge Cases
    # ---------------------------
    def test_large_amount(self):
        # ⚠️ will error unless you increase max_digits in model
        log = PaymentLog.objects.create(
            user=self.user, provider="razorpay", amount=999999.99, status="SUCCESS"
        )
        self.assertEqual(float(log.amount), 999999.99)

    def test_empty_payload_allowed(self):
        log = PaymentLog.objects.create(
            user=self.user, provider="razorpay", amount=300, status="SUCCESS"
        )
        self.assertEqual(log.payload, {})
