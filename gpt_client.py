#!/usr/bin/env python3
"""
Клиент для работы с GPT API
Единственный рабочий метод обращения к GPT
"""

import openai
import time
from datetime import datetime

from config import GPT_API_KEY

class GPTClient:
    """Клиент для работы с GPT API"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=GPT_API_KEY)
        self.model = "gpt-4o-mini"  # Оптимизированная модель
        self.request_count = 0
        self.start_time = time.time()
    
    def ask(self, question, max_tokens=100, temperature=0.7):
        """Задать вопрос GPT"""
        try:
            # Проверка лимитов (3 запроса в минуту)
            current_time = time.time()
            if self.request_count >= 3 and (current_time - self.start_time) < 60:
                wait_time = 60 - (current_time - self.start_time)
                print(f"⏳ Лимит запросов. Ожидание {wait_time:.0f} секунд...")
                time.sleep(wait_time)
                self.request_count = 0
                self.start_time = time.time()
            
            print(f"🤖 Отправка запроса к GPT...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Ты полезный AI ассистент. Отвечай на русском языке."},
                    {"role": "user", "content": question}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            self.request_count += 1
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Ошибка GPT: {e}"
    
    def ask_technical(self, question):
        """Технический вопрос"""
        return self.ask(question, max_tokens=200, temperature=0.3)
    
    def ask_creative(self, question):
        """Творческий вопрос"""
        return self.ask(question, max_tokens=300, temperature=0.9)
    
    def ask_simple(self, question):
        """Простой вопрос"""
        return self.ask(question, max_tokens=50, temperature=0.1)

def test_gpt():
    """Тест GPT клиента"""
    print("🧪 ТЕСТ GPT КЛИЕНТА")
    print("=" * 50)
    
    gpt = GPTClient()
    
    # Тест 1: Простой вопрос
    print("\n❓ Простой вопрос:")
    answer1 = gpt.ask_simple("Привет! Как дела?")
    print(f"🤖 Ответ: {answer1}")
    
    # Тест 2: Технический вопрос
    print("\n❓ Технический вопрос:")
    answer2 = gpt.ask_technical("Как подключиться к VTube Studio API?")
    print(f"🤖 Ответ: {answer2}")
    
    # Тест 3: Творческий вопрос
    print("\n❓ Творческий вопрос:")
    answer3 = gpt.ask_creative("Расскажи историю про VTuber аватара")
    print(f"🤖 Ответ: {answer3}")

def interactive_chat():
    """Интерактивный чат с GPT"""
    print("\n💬 ИНТЕРАКТИВНЫЙ ЧАТ С GPT")
    print("=" * 50)
    print("Введите сообщения (введите 'выход' для завершения)")
    print("-" * 50)
    
    gpt = GPTClient()
    
    while True:
        try:
            user_input = input("\n👤 Вы: ").strip()
            
            if user_input.lower() in ['выход', 'exit', 'quit', 'стоп']:
                print("👋 До свидания!")
                break
                
            if not user_input:
                continue
            
            answer = gpt.ask(user_input)
            print(f"🤖 GPT: {answer}")
            
        except KeyboardInterrupt:
            print("\n👋 Чат завершен!")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🚀 GPT КЛИЕНТ")
    print("=" * 50)
    print(f"⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # Тест GPT
    test_gpt()
    
    # Интерактивный чат
    choice = input("\nХотите попробовать интерактивный чат? (y/n): ").lower()
    if choice in ['y', 'yes', 'да', 'д']:
        interactive_chat()
