from aiogram import Router, F
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from repositories.users import UserRepository
from repositories.transactions import TransactionRepository
import texts
import keyboards

router = Router()

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "my_subscription"))
async def show_profile(callback: CallbackQuery, session: AsyncSession):
    await callback.answer()
    user_repo = UserRepository(session)
    tx_repo = TransactionRepository(session)
    user = await user_repo.get_by_telegram_id(callback.from_user.id)
    
    if not user:
        return
        
    now = datetime.now(timezone.utc)
    status_text = texts.STATUS_EXPIRED
    
    if user.subscription_expires_at and user.subscription_expires_at > now:
        has_purchase = await tx_repo.has_purchase_transaction(user.id)
        if user.trial_used and not has_purchase:
            days_left = (user.subscription_expires_at - now).days
            status_text = texts.STATUS_TRIAL.format(days_left=days_left)
        else:
            expires_at_str = user.subscription_expires_at.strftime("%d.%m.%Y, %H:%M")
            status_text = texts.STATUS_ACTIVE.format(expires_at=expires_at_str)
            
    text = texts.PROFILE.format(
        username=user.username or "Пользователь",
        status=status_text,
        tariff_name="Премиум (1 месяц)", # mock
        traffic_used="12.4", # mock from panel
        traffic_limit="100", # mock from panel
        device=user.device or "Не выбрано",
        vpn_key=user.vpn_key
    )
        
    await callback.message.edit_text(text, reply_markup=keyboards.profile_keyboard(), parse_mode="HTML")

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "change_device"))
async def change_device(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(texts.ONBOARDING_GREETING, reply_markup=keyboards.device_selection_keyboard(), parse_mode="HTML")
