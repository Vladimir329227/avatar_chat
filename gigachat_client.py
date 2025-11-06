#!/usr/bin/env python3
"""
Клиент для работы с GigaChat API
Основной метод для AI в проекте VTS-AI-Plugin
"""

import time
from datetime import datetime
from gigachat import GigaChat
from config import GIGACHAT_CREDENTIALS

class GigaChatClient:
    """Клиент для работы с GigaChat API"""
    
    def __init__(self):
        self.credentials = GIGACHAT_CREDENTIALS
        self.gigachat = None
        self.initialized = False
        
    def initialize(self):
        """Инициализация GigaChat клиента"""
        try:
            if not self.credentials:
                return False, "GIGACHAT_CREDENTIALS не найден в config.py"
            
            print("🔑 Инициализация GigaChat...")
            
            # Создание GigaChat клиента с отключенной проверкой SSL
            self.gigachat = GigaChat(
                credentials=self.credentials,
                scope='GIGACHAT_API_PERS',
                verify_ssl_certs=False  # Отключаем проверку SSL сертификатов
            )
            
            self.initialized = True
            print("✅ GigaChat инициализирован успешно!")
            return True, "GigaChat инициализирован"
                
        except Exception as e:
            error_msg = f"Исключение при инициализации GigaChat: {e}"
            print(f"❌ {error_msg}")
            return False, error_msg
    
    def generate_response(self, prompt, max_tokens=100, temperature=0.7):
        """Генерация ответа от GigaChat"""
        try:
            # Инициализируем клиент если нужно
            if not self.initialized:
                success, message = self.initialize()
                if not success:
                    return f"Ошибка: {message}"
            
            print(f"🤖 Отправка запроса к GigaChat...")
            print(f"📝 Промпт: {prompt[:50]}...")
            
            # Отправка запроса к GigaChat
            response = self.gigachat.chat(prompt)
            ai_response = response.choices[0].message.content
            
            print(f"✅ Ответ GigaChat получен!")
            print(f"📝 Ответ: {ai_response}")
            return ai_response
                
        except Exception as e:
            error_msg = f"Ошибка запроса к GigaChat: {e}"
            print(f"❌ {error_msg}")
            return error_msg
    
    def ask_simple(self, question):
        """Простой вопрос"""
        return self.generate_response(question, max_tokens=50, temperature=0.1)
    
    def ask_technical(self, question):
        """Технический вопрос"""
        return self.generate_response(question, max_tokens=200, temperature=0.3)
    
    def ask_creative(self, question):
        """Творческий вопрос"""
        return self.generate_response(question, max_tokens=300, temperature=0.9)

def test_gigachat():
    """Тест GigaChat клиента"""
    print("🧪 ТЕСТ GIGACHAT КЛИЕНТА")
    print("=" * 50)
    print(f"⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    giga = GigaChatClient()
    
    # Тест 1: Простой вопрос
    print("\n❓ Тест 1: Простой вопрос")
    answer1 = giga.ask_simple("Привет! Как дела?")
    print(f"🤖 Ответ: {answer1}")
    
    # Тест 2: Технический вопрос
    print("\n❓ Тест 2: Технический вопрос")
    answer2 = giga.ask_technical("Как подключиться к VTube Studio API?")
    print(f"🤖 Ответ: {answer2}")
    
    # Тест 3: Творческий вопрос
    print("\n❓ Тест 3: Творческий вопрос")
    answer3 = giga.ask_creative("Расскажи историю про VTuber аватара")
    print(f"🤖 Ответ: {answer3}")

def interactive_chat():
    """Интерактивный чат с GigaChat"""
    print("\n💬 ИНТЕРАКТИВНЫЙ ЧАТ С GIGACHAT")
    print("=" * 50)
    print("Введите сообщения (введите 'выход' для завершения)")
    print("-" * 50)
    
    giga = GigaChatClient()
    
    while True:
        try:
            user_input = input("\n👤 Вы: ").strip()
            
            if user_input.lower() in ['выход', 'exit', 'quit', 'стоп']:
                print("👋 До свидания!")
                break
                
            if not user_input:
                continue
            
            answer = giga.generate_response(user_input)
            print(f"🤖 GigaChat: {answer}")
            
        except KeyboardInterrupt:
            print("\n👋 Чат завершен!")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    print("🚀 GIGACHAT КЛИЕНТ")
    print("=" * 50)
    
    # Тест GigaChat
    test_gigachat()
    
    # Интерактивный чат
    choice = input("\nХотите попробовать интерактивный чат? (y/n): ").lower()
    if choice in ['y', 'yes', 'да', 'д']:
        interactive_chat()
