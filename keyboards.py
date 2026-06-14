from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

class DeviceCallbackData(CallbackData, prefix="device"):
    name: str

class TopupCallbackData(CallbackData, prefix="topup"):
    amount: int

class ActionCallbackData(CallbackData, prefix="action"):
    action: str

def device_selection_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🍏 iOS", callback_data=DeviceCallbackData(name="iOS").pack())
    builder.button(text="🤖 Android", callback_data=DeviceCallbackData(name="Android").pack())
    builder.button(text="💻 Windows", callback_data=DeviceCallbackData(name="Windows").pack())
    builder.button(text="🍏 macOS", callback_data=DeviceCallbackData(name="macOS").pack())
    builder.adjust(2, 2)
    return builder.as_markup()

def onboarding_trial_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬇ Скачать приложение", url="https://example.com/placeholder")
    builder.button(text="🚀 Подключить VPN", url="happ://example-deep-link")
    builder.button(text="📋 Главное меню", callback_data=ActionCallbackData(action="main_menu").pack())
    builder.adjust(1)
    return builder.as_markup()

def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="👤 Личный кабинет", callback_data=ActionCallbackData(action="my_subscription").pack())
    builder.button(text="💳 Пополнить / Продлить", callback_data=ActionCallbackData(action="manage_billing").pack())
    builder.button(text="🤝 Партнерская программа", callback_data=ActionCallbackData(action="referral").pack())
    builder.button(text="📖 Инструкция и FAQ", callback_data=ActionCallbackData(action="instruction").pack())
    builder.button(text="💬 Поддержка", callback_data=ActionCallbackData(action="support").pack())
    builder.adjust(1)
    return builder.as_markup()

def profile_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🚀 Подключить VPN в 1 клик", url="happ://example-deep-link")
    builder.button(text="💳 Продлить подписку / Сменить тариф", callback_data=ActionCallbackData(action="manage_billing").pack())
    builder.button(text="📱 Изменить устройство", callback_data=ActionCallbackData(action="change_device").pack())
    builder.button(text="🔙 Назад", callback_data=ActionCallbackData(action="main_menu").pack())
    builder.adjust(1)
    return builder.as_markup()

def topup_menu_keyboard(can_activate: bool, auto_renew: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💰 Пополнить баланс", callback_data=ActionCallbackData(action="choose_topup_amount").pack())
    if can_activate:
        builder.button(text="🚀 Активировать доступ (159₽)", callback_data=ActionCallbackData(action="activate_access").pack())
    
    toggle_text = "🔄 Автопродление: [ВКЛ]" if auto_renew else "🔄 Автопродление: [ВЫКЛ]"
    builder.button(text=toggle_text, callback_data=ActionCallbackData(action="toggle_autorenew").pack())
    builder.button(text="🔙 Назад", callback_data=ActionCallbackData(action="main_menu").pack())
    builder.adjust(1)
    return builder.as_markup()

def topup_amounts_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💵 159 ₽ (1 месяц)", callback_data=TopupCallbackData(amount=159).pack())
    builder.button(text="💵 318 ₽ (2 месяца)", callback_data=TopupCallbackData(amount=318).pack())
    builder.button(text="💵 477 ₽ (3 месяца)", callback_data=TopupCallbackData(amount=477).pack())
    builder.button(text="⌨️ Другая сумма", callback_data=ActionCallbackData(action="topup_other").pack())
    builder.button(text="🔙 Назад", callback_data=ActionCallbackData(action="manage_billing").pack())
    builder.adjust(1)
    return builder.as_markup()

def invoice_keyboard(pay_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔗 Перейти к оплате", url=pay_url)
    builder.button(text="🔄 Проверить оплату", callback_data=ActionCallbackData(action="check_payment").pack())
    builder.button(text="🔙 Назад", callback_data=ActionCallbackData(action="choose_topup_amount").pack())
    builder.adjust(1)
    return builder.as_markup()

def referral_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📢 Поделиться с друзьями", switch_inline_query="Присоединяйся к нашему VPN!")
    builder.button(text="📖 Условия программы", callback_data=ActionCallbackData(action="referral_terms").pack())
    builder.button(text="🔙 Назад в меню", callback_data=ActionCallbackData(action="main_menu").pack())
    builder.adjust(1)
    return builder.as_markup()

def support_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data=ActionCallbackData(action="main_menu").pack())
    return builder.as_markup()
