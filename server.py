import eval7
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

class PokerHand(BaseModel):
    hero_cards: List[str]  # Пример: ["Ah", "Kd"]
    board: List[str]       # Пример: ["7s", "8d", "2c"]
    players: int           # Кол-во активных игроков

@app.post("/win")
def calculate_equity(data: PokerHand):
    # 1. Валидация
    if not data.hero_cards or len(data.hero_cards) != 2:
        return {"win_percent": 0.0, "error": "No hero cards"}

    try:
        # Превращаем строки в объекты карт
        hero_hand = [eval7.Card(c) for c in data.hero_cards]
        board = [eval7.Card(c) for c in data.board]
    except ValueError:
        return {"win_percent": 0.0, "error": "Invalid card format"}

    # 2. Если префлоп (борда нет) - можно вернуть статику или считать
    # Для простоты запускаем симуляцию и для префлопа
    
    # 3. Симуляция Monte Carlo
    deck = eval7.Deck()
    # Убираем известные карты из колоды
    known_cards = hero_hand + board
    for card in known_cards:
        deck.cards.remove(card)

    wins = 0
    iterations = 1000 # 1000 раздач — баланс скорости (30мс) и точности
    
    opponents_count = data.players - 1
    if opponents_count < 1: opponents_count = 1

    for _ in range(iterations):
        deck.shuffle()
        
        # Сколько карт нужно доложить на стол?
        cards_to_board = 5 - len(board)
        # Сколько карт нужно врагам?
        cards_to_opponents = 2 * opponents_count
        
        needed = cards_to_board + cards_to_opponents
        if len(deck.cards) < needed: break 

        draw = deck.peek(needed)
        
        # Формируем полный стол
        current_board = board + draw[:cards_to_board]
        
        # Раздаем врагам
        opponents_hands = []
        idx = cards_to_board
        for _ in range(opponents_count):
            opponents_hands.append(draw[idx : idx+2])
            idx += 2

        # Оцениваем силу
        hero_score = eval7.evaluate(hero_hand + current_board)
        
        lost = False
        for opp_hand in opponents_hands:
            if eval7.evaluate(opp_hand + current_board) > hero_score:
                lost = True
                break
        
        if not lost:
            wins += 1

    equity = (wins / iterations) * 100
    return {"win_percent": round(equity, 1)}

# Запуск командой: uvicorn server:app --host 0.0.0.0 --port 8000