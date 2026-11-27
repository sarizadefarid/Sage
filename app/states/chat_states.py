from aiogram.fsm.state import StatesGroup, State

from aiogram.fsm.state import StatesGroup, State


class ChatStates(StatesGroup):
    waiting_for_message = State()
    settings = State()
