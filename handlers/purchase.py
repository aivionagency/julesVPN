from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.users import UserRepository
from repositories.transactions import TransactionRepository
from services.billing import BillingService
from services.payments import PaymentsService
from config import config
import texts
import keyboards

router = Router()

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "manage_billing"))
async def manage_billing(callback: CallbackQuery, session: AsyncSession):
    await callback.answer()
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(callback.from_user.id)
    if not user:
        return

    now = datetime.now(timezone.utc)
    is_active = user.subscription_expires_at and user.subscription_expires_at > now
    
    if is_active:
        expires_at_str = user.subscription_expires_at.strftime("%d.%m.%Y")
        status_text = texts.STATUS_ACCESS_ACTIVE.format(expires_at=expires_at_str)
    else:
        status_text = texts.STATUS_ACCESS_PAUSED

    can_activate = not is_active and user.balance >= 159

    text = texts.TOPUP_AND_RENEW_MENU.format(
        balance=user.balance,
        price=159,
        status=status_text
    )
    await callback.message.edit_text(
        text, 
        reply_markup=keyboards.topup_menu_keyboard(can_activate=can_activate, auto_renew=user.auto_renew),
        parse_mode="Markdown"
    )

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "toggle_autorenew"))
async def toggle_autorenew(callback: CallbackQuery, session: AsyncSession):
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(callback.from_user.id)
    if user:
        user.auto_renew = not user.auto_renew
        await session.commit()
    # Refresh the billing menu
    await manage_billing(callback, session)

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "activate_access"))
async def activate_access(callback: CallbackQuery, session: AsyncSession):
    await callback.answer()
    user_repo = UserRepository(session)
    billing_service = BillingService(session)
    user = await user_repo.get_by_telegram_id(callback.from_user.id)
    if not user:
        return

    now = datetime.now(timezone.utc)
    if user.subscription_expires_at and user.subscription_expires_at > now:
        await callback.message.answer("Ваша подписка уже активна.")
        return

    if user.balance >= 159:
        result = await billing_service.process_purchase(user, 159, 30)
        if result and result.get("success"):
            expires_at_str = user.subscription_expires_at.strftime("%d.%m.%Y, %H:%M")
            text = texts.SUCCESSFUL_PURCHASE.format(
                price=159,
                balance=user.balance,
                expires_at=expires_at_str
            )
            # Send notifications for referral
            for notif in result.get("notifications", []):
                try:
                    await callback.bot.send_message(chat_id=notif["telegram_id"], text=notif["text"])
                except Exception:
                    pass
            # Refresh billing page
            await manage_billing(callback, session)
            await callback.message.answer(text)

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "choose_topup_amount"))
async def choose_topup_amount(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("Выберите сумму для пополнения:", reply_markup=keyboards.topup_amounts_keyboard())

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "topup_other"))
async def topup_other(callback: CallbackQuery):
    await callback.answer("Эта функция пока недоступна в MVP.", show_alert=True)

@router.callback_query(keyboards.TopupCallbackData.filter())
async def generate_invoice(callback: CallbackQuery, callback_data: keyboards.TopupCallbackData):
    await callback.answer()
    payments_service = PaymentsService()
    pay_url = payments_service.generate_invoice(callback.from_user.id, callback_data.amount)
    
    text = texts.INVOICE_GENERATED.format(amount=callback_data.amount)
    await callback.message.edit_text(text, reply_markup=keyboards.invoice_keyboard(pay_url), parse_mode="Markdown")

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "check_payment"))
async def check_payment(callback: CallbackQuery):
    await callback.answer("Оплата проверяется...", show_alert=False)
    # Stub checking
    await callback.message.answer("Функция проверки оплаты пока является заглушкой.")

@router.message(Command("addbalance"))
async def cmd_addbalance(message: Message, session: AsyncSession):
    if message.from_user.id not in config.admin_ids:
        return
        
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(texts.ADD_BALANCE_USAGE)
        return
        
    try:
        amount = int(parts[1])
    except ValueError:
        await message.answer(texts.ADD_BALANCE_INVALID)
        return
        
    user_repo = UserRepository(session)
    tx_repo = TransactionRepository(session)
    user = await user_repo.get_by_telegram_id(message.from_user.id)
    
    if not user:
        return
        
    user.balance += amount
    await tx_repo.create_transaction(
        user_id=user.id,
        amount=amount,
        type="topup",
        comment="Admin manual topup"
    )
    await session.commit()
    
    await message.answer(texts.ADD_BALANCE_SUCCESS.format(amount=amount, balance=user.balance))