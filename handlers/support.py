from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import config
import texts
import keyboards

router = Router()

class SupportStates(StatesGroup):
    waiting_for_message = State()

@router.callback_query(keyboards.ActionCallbackData.filter(F.action == "support"))
async def start_support(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.edit_text(texts.SUPPORT_TEXT, reply_markup=keyboards.support_keyboard())
    await state.set_state(SupportStates.waiting_for_message)

@router.message(SupportStates.waiting_for_message)
async def process_support_message(message: Message, state: FSMContext):
    if config.support_chat_id:
        try:
            forwarded = await message.forward(config.support_chat_id)
            # Send an invisible marker to the admin chat to link back the user
            await message.bot.send_message(
                chat_id=config.support_chat_id,
                text=f"#ticket_{message.from_user.id}",
                reply_to_message_id=forwarded.message_id
            )
            await message.answer(texts.SUPPORT_SENT)
        except Exception as e:
            # log exception
            await message.answer(texts.SUPPORT_ERROR)
    else:
        # Just stub
        await message.answer(texts.SUPPORT_STUB)
        
    await state.clear()

@router.message(F.chat.id == config.support_chat_id)
async def process_admin_reply(message: Message):
    if not message.reply_to_message:
        return
        
    # Attempt to find the #ticket_ marker in the bot's own reply
    # In a simple MVP, we just assume the reply is to the original message or the marker
    user_id = None
    
    # Check if the replied message contains the ticket marker
    if message.reply_to_message.text and "#ticket_" in message.reply_to_message.text:
        try:
            user_id = int(message.reply_to_message.text.split("#ticket_")[1])
        except ValueError:
            pass
            
    # Alternatively, if we reply directly to the forwarded message, we could extract the user from the forward, but telegram privacy might hide it.
    if not user_id and message.reply_to_message.forward_origin and message.reply_to_message.forward_origin.type == "user":
         user_id = message.reply_to_message.forward_origin.sender_user.id

    if user_id:
        try:
            await message.bot.send_message(
                chat_id=user_id,
                text=f"👨‍💻 **Ответ поддержки:**\n\n{message.text}",
                parse_mode="Markdown"
            )
        except Exception:
            pass # user blocked bot
