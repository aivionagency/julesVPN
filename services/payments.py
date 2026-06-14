from config import config

class PaymentsService:
    def generate_invoice(self, user_telegram_id: int, amount: int) -> str:
        # TODO: integrate real YooMoney (or other) invoice generation
        # returning a placeholder URL
        return f"{config.tribute_topup_url}?amount={amount}&user={user_telegram_id}"

    async def verify_payment(self, payment_id: str) -> bool:
        # TODO: real payment verification
        return True
