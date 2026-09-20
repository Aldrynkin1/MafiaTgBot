import asyncio
from typing import Dict, Any, cast
from aiogram.types import Message
from aiogram import Router, Bot, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
import os
from dotenv import load_dotenv
load_dotenv()

from app.base.user.base_user_repo import AbstractUserRepository
from app.base.room.base_room_repository import AbstractRoomRepository
from app.models.game_room import GameRoom
from app.logger import log_system
from app.core.database import get_db
from app.core.config import settings

class GameStates(StatesGroup):
    waiting_for_room = State()
    room_created = State()
    game_running = State()
    night_phase = State()
    day_phase = State()
    voting_phase = State()

class JoinRoomStates(StatesGroup):
    waiting_for_link = State()

game_rooms: Dict[int, GameRoom] = {}
user_rooms: Dict[int, int] = {}
role_assignments: Dict[int, Dict[int, str]] = {}

router = Router()

@router.message(Command('start'))
@log_system("INFO")
async def start_handler(message: Message, db: AsyncSession):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_or_create(
        message.from_user.id, 
        message.from_user.username, 
        message.from_user.full_name
    )

    welcome_text = """
Привет, это бот для мафии
По всем ошибкам писать в лс(@diamondsonmykok)

Доступные команды:
/create_room - Создать новую комнату
/join_room - Присоединиться к комнате
/list_rooms - Посмотреть доступные комнаты
/start_game - Начать игру (админ комнаты)
/my_room - Информация о вашей комнате
/players - Список игроков в комнате

Правила:
1. Минимум 3 игрока для начала игры
2. Максимум 20 игроков в комнате
3. Администратор комнаты может начать игру
4. Роли распределяются случайно
    """
    
    await message.answer(welcome_text)

class CreateRoom(StatesGroup):
    name = State()

@router.message(Command('create_room'))
@log_system("INFO")
async def create_room_start(message: Message, state: FSMContext):
    if not message.from_user:
        return

    await message.answer("Введите имя комнаты:")
    await state.set_state(CreateRoom.name)

@router.message(CreateRoom.name, F.text)
@log_system("INFO")
async def process_room_name(message: Message, state: FSMContext, db: AsyncSession, bot: Bot):
    if not message.from_user or not message.text:
        return

    room_name = message.text.strip()
    
    if not room_name or len(room_name) == 0:
        await message.answer("Имя комнаты не может быть пустым. Попробуйте снова:")
        return

    if len(room_name) > 100:
        await message.answer("Имя комнаты слишком длинное (максимум 100 символов)")
        return

    try:
        user_id = message.from_user.id
        room_repo = AbstractRoomRepository(db, bot)
        
        result = await room_repo.create_room(name=room_name, user_id=user_id)
        
        room = await room_repo.get_room_by_name(room_name)
        if room:
            game_rooms[room.id] = room
            user_rooms[user_id] = room.id
            
            await message.answer(
                f"Комната '{room_name}' успешно создана!\n\n"
                f"ID комнаты: {room.id}\n"
                f"Ссылка приглашения: {room.invite_link}\n\n"
                f"Отправьте эту ссылку друзьям, чтобы они присоединились!"
            )
        
    except Exception as e:
        await message.answer(f"Ошибка при создании комнаты")
    
    await state.clear()

@router.message(Command('join_room'))
async def join_room_start(message: Message, state: FSMContext):
    if not message.from_user:
        return

    await message.answer("Введите ссылку приглашения или ID комнаты:")
    await state.set_state(JoinRoomStates.waiting_for_link)

@router.message(JoinRoomStates.waiting_for_link, F.text)
@log_system("INFO")
async def process_join_room(message: Message, state: FSMContext, db: AsyncSession, bot: Bot):
    if not message.from_user or not message.text:
        return

    invite_or_id = message.text.strip()
    
    try:
        user_repo = AbstractUserRepository(db)
        room_repo = AbstractRoomRepository(db, bot)
        
        user = await user_repo.get_user_by_tg_id(message.from_user.id)
        if not user:
            await message.answer("Пользователь не найден")
            await state.clear()
            return

        room = None
        try:
            room_id = int(invite_or_id)
            room = await room_repo.get_room_by_id(room_id)
        except ValueError:
            room = await room_repo.get_room_by_invite_link(invite_or_id)
        
        if not room:
            await message.answer("Комната не найдена")
            await state.clear()
            return

        if user.room_id == room.id:
            await message.answer("Вы уже в этой комнате")
            await state.clear()
            return

        user.room_id = room.id
        await db.commit()
        
        add_player = cast(Any, room_repo.game_engine.add_player)
        add_player(str(user.id), user.name)
        
        game_rooms[room.id] = room
        user_rooms[message.from_user.id] = room.id
        
        await message.answer(
            f"Вы присоединились к комнате '{room.name}'\n"
            f"Игроков в комнате: {len(room.players) + 1}"
        )
        
        for player in room.players:
            if player.id != user.id:
                try:
                    await bot.send_message(
                        player.tg_id,
                        f"К комнате присоединился {user.name}"
                    )
                except:
                    pass
                    
    except Exception as e:
        await message.answer(f"Ошибка при присоединении")
        print(f'error connect - {e}')
    
    await state.clear()


@router.message(Command('my_room'))
@log_system("INFO")
async def show_my_room(message: Message, db: AsyncSession):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user or not user.room_id or not message.bot:
        await message.answer("Ошибка")
        return

    room_repo = AbstractRoomRepository(db, message.bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if not room:
        await message.answer("Комната не найдена")
        return

    is_admin = room.creator_id == user.id
    admin_badge = "[ADMIN] " if is_admin else ""
    
    players_info = "\n".join([
        f"{admin_badge}{p.name} (Роль: {p.role}, Жив: {'Yes' if p.is_alive else 'No'})"
        for p in room.players
    ])
    
    info = f"""
Комната: {room.name}
Игроков: {len(room.players)}/20
Статус: {room.state}
День: {room.day_count}

Игроки:
{players_info}
    """
    
    await message.answer(info)

@router.message(Command('players'))
@log_system("INFO")
async def show_players(message: Message, db: AsyncSession):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user or not user.room_id or not message.bot:
        await message.answer("Ошибка")
        return

    room_repo = AbstractRoomRepository(db, message.bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if not room:
        await message.answer("Комната не найдена")
        return

    players_list = "\n".join([
        f"• {p.name}" for p in room.players
    ])
    
    await message.answer(f"Игроки в комнате:\n{players_list}")

@router.message(Command('start_game'))
@log_system("INFO")
async def start_game_handler(message: Message, db: AsyncSession, state: FSMContext):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user or not user.room_id or not message.bot:
        await message.answer("Ошибка")
        return

    room_repo = AbstractRoomRepository(db, message.bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if not room:
        await message.answer("Комната не найдена")
        return

    if room.creator_id != user.id and room.creator_id != user.tg_id:
        await message.answer("Только администратор может начать игру")
        return

    if len(room.players) < 3:
        await message.answer(f"Минимум 3 игрока. Сейчас {len(room.players)}")
        return

    success = await room_repo.start_game(room.id)
    if not success:
        await message.answer("Ошибка при начале игры")
        return

    import random
    players = room.players
    num_players = len(players)
    
    num_mafia = max(1, num_players // 4)
    num_doctor = 1
    num_sheriff = 1 if num_players >= 5 else 0
    num_whore = 1 if num_players >= 6 else 0
    
    roles = (
        ["Mafia"] * num_mafia +
        ["Doctor"] * num_doctor +
        ["Sheriff"] * num_sheriff +
        ["Whore"] * num_whore +
        ["Innocent"] * (num_players - num_mafia - num_doctor - num_sheriff - num_whore)
    )
    
    random.shuffle(roles)
    
    for player, role in zip(players, roles):
        player.role = role.lower()
        room_repo.game_engine.set_player_role(str(player.id), role) #type: ignore
    
    await db.commit()
    
    bot = message.bot
    if bot:
        for player in players:
            role_display = {
                "mafia": "Mafia",
                "doctor": "Doctor",
                "sheriff": "Sheriff",
                "whore": "Whore",
                "innocent": "Innocent"
            }
            
            await bot.send_message(
                player.tg_id,
                f"Игра началась!\n\n"
                f"Твоя роль: {role_display.get(player.role, player.role)}\n\n"
                f"Игра начинается с ночи...",
                parse_mode="HTML"
            )

    list_players_names = [player.name for player in players]

    await message.answer("Игра началась! Ночь...")
    await message.answer(f"Выбери за кого проголосуешь.\n\n {list_players_names}")
    await state.set_state(GameStates.night_phase)

    asyncio.create_task(execute(room.id))

@router.message(Command('night_actions'))
@log_system("INFO")
async def night_actions_handler(message: Message, db: AsyncSession, state: FSMContext):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user or not user.room_id:
        await message.answer("Ты не в комнате")
        return

    if not user.is_alive:
        await message.answer("Ты мертв")
        return

    if not message.bot:
        await message.answer("Бот сломался (напиши админу @diamondsonmykok, результат не обещаю)")
        return

    room_repo = AbstractRoomRepository(db, message.bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if not room or room.state != "running":
        await message.answer("Game is not active")
        return

    alive_players = [p for p in room.players if p.is_alive and p.id != user.id]
    
    players_text = "\n".join([
        f"{i+1}. {p.name}" for i, p in enumerate(alive_players)
    ])
    
    await message.answer(
        f"Выбери свою цель как {user.role}:\n\n{players_text}\n\n"
        f"Введи номер игрока"
    )

@router.message(Command('vote'))
@log_system("INFO")
async def vote_handler(message: Message, db: AsyncSession):
    if not message.from_user or not message.text:
        return

    try:
        target_index = int(message.text.split()[1]) - 1
    except (ValueError, IndexError):
        await message.answer("Неверный формат. Попробуй: /vote <number>")
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user or not user.room_id or not message.bot:
        await message.answer("Error")
        return

    room_repo = AbstractRoomRepository(db, message.bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if not room or room.state != "running":
        await message.answer("Игра неактивна")
        return

    alive_players = [p for p in room.players if p.is_alive]
    
    if target_index < 0 or target_index >= len(alive_players):
        await message.answer("Неверный номер игрока")
        return

    target = alive_players[target_index]
    
    await user_repo.user_move(user.id, target.id)
    
    await message.answer(f"Ваш голос за {target.name}")

@router.message(Command('end_day'))
@log_system("INFO")
async def end_day_handler(message: Message, db: AsyncSession, bot: Bot):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user or not user.room_id:
        await message.answer("Ты не играешь")
        return

    room_repo = AbstractRoomRepository(db, bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if not room:
        await message.answer("Комната не найдена")
        return

    if room.creator_id != user.id and room.creator_id != user.tg_id: 
        await message.answer("Только создатель комнаты может закончить день") 
        return


    expelled = room_repo.resolve_day_phase(room.id) 
    
    if expelled:
        expelled_player = next((p for p in room.players if str(p.id) == expelled), None)
        if expelled_player:
            expelled_player.is_alive = False
            await db.commit()
            
            for player in room.players:
                try:
                    await bot.send_message(
                        player.tg_id,
                        f"{expelled_player.name} изгнан"
                    )
                except:
                    pass
    
    victory = room_repo.check_win_condition(room.id)
    
    if victory != "In Progress":
        await end_game(room.id, victory, bot, room.players)
    else:
        await message.answer("Начинается ночь...")

async def end_game(room_id: int, result: str, bot: Bot, players):
    result_text = {
        "Mafia": "Mafia won!",
        "Innocents": "Innocents won!"
    }
    
    message_text = f"\nИгра окончена!\n{result_text.get(result, 'Game ended')}"
    
    for player in players:
        try:
            await bot.send_message(player.tg_id, message_text)
        except:
            pass

@router.message(Command('leave'))
@log_system("INFO")
async def leave_room_handler(message: Message, db: AsyncSession):
    if not message.from_user:
        return

    user_repo = AbstractUserRepository(db)
    user = await user_repo.get_user_by_tg_id(message.from_user.id)
    
    if not user:
        await message.answer("Ошибка: ты не зарегистрирован в базе данных бота.")
        return
    if not user.room_id:
        await message.answer(f"Ошибка: база данных считает, что ты не находишься в комнате (room_id={user.room_id}).")
        return
    if not message.bot:
        await message.answer("Ошибка: не найден объект бота.")
        return

    room_repo = AbstractRoomRepository(db, message.bot)
    room = await room_repo.get_room_by_id(user.room_id)
    
    if room:
        await room_repo.kick_user_from_room(user, room)
        room_id = user.room_id
        user.room_id = None
        await db.commit()
    
        if room_id in user_rooms and user_rooms[room_id] == user.id:
            del user_rooms[room_id]
        
        await message.answer("Ты вышел из комнаты")
    else:
        await message.answer("Комната не найдена")

@router.message(Command('list_rooms'))
@log_system("INFO")
async def get_all_rooms(message: Message, db: AsyncSession, bot: Bot):
    if not message.from_user:
        return

    room_repo = AbstractRoomRepository(db, bot)
    rooms = await room_repo.get_all_rooms()

    response = 'Комнаты: '

    if rooms:
        for room in rooms:
            response += f'\n{room.name}'
    else:
        await message.answer("Нет комнат")
        return

    return await message.answer(response)

async def tick_day_phase(room_id: int, room_repo: AbstractRoomRepository, db, bot: Bot) -> bool:
    await asyncio.sleep(60)
    
    room = await room_repo.get_room_by_id(room_id)
    if not room or room.state != "running":
        return True
        
    expelled = room_repo.resolve_day_phase(room.id) 
    if expelled:
        expelled_player = next((p for p in room.players if str(p.id) == expelled), None)
        if expelled_player:
            expelled_player.is_alive = False
            await db.commit()
            
            for p in room.players:
                try: 
                    await bot.send_message(p.tg_id, f"{expelled_player.name} изгнан")
                except: 
                    pass
                
    victory = room_repo.check_win_condition(room.id)
    if victory != "In Progress":
        result_text = {"Mafia": "Mafia won!", "Innocents": "Innocents won!"}
        message_text = f"\nИгра окончена!\n{result_text.get(victory, 'Game ended')}"
        for p in room.players:
            try: 
                await bot.send_message(p.tg_id, message_text)
            except: 
                pass
        return True
        
    return False

async def tick_night_phase(room_id: int, room_repo: AbstractRoomRepository, bot: Bot) -> bool:
    await asyncio.sleep(30)
    
    room = await room_repo.get_room_by_id(room_id)
    if not room or room.state != "running":
        return True
        
    alive_players = [p for p in room.players if p.is_alive]
    players_text = "\n".join([f"{i+1}. {p.name}" for i, p in enumerate(alive_players)])
    
    for p in room.players:
        try: 
            await bot.send_message(p.tg_id, f"Начинается ночь. Живые игроки:\n{players_text}")
        except: 
            pass
        
    await asyncio.sleep(15)
    return False

async def execute(room_id: int):
    bot = Bot(token=settings.bot_token)
    
    async for db in get_db():
        room_repo = AbstractRoomRepository(db, bot)
        
        while True:
            if await tick_day_phase(room_id, room_repo, db, bot):
                break
                
            if await tick_night_phase(room_id, room_repo, bot):
                break
                
        await db.close()
        break
        
    await bot.session.close()