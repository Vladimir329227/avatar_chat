#!/usr/bin/env python3
"""
Фокусированный чат-бот Project V - только вопросы о продукции
"""

import os
import sys
from datetime import datetime
from typing import Dict, List
from data_loader import DataLoader
from query_analyzer import QueryAnalyzer
from recommendation_engine import RecommendationEngine

# Попытка импорта GPT клиента
try:
    from gpt_client import GPTClient
    GPT_AVAILABLE = True
except Exception as e:
    print(f"⚠️ GPT клиент недоступен: {e}")
    GPT_AVAILABLE = False

class FocusedChatBot:
    """Фокусированный чат-бот только для вопросов о продукции Project V"""
    
    def __init__(self):
        self.data_loader = DataLoader()
        self.analyzer = QueryAnalyzer(self.data_loader)
        self.recommendation_engine = RecommendationEngine(self.data_loader)
        
        # Инициализируем GPT клиент если доступен
        self.gpt_client = None
        if GPT_AVAILABLE:
            try:
                self.gpt_client = GPTClient()
                print("✅ GPT клиент инициализирован")
            except Exception as e:
                print(f"⚠️ GPT клиент недоступен: {e}")
                self.gpt_client = None
        
        self.session_stats = {
            'queries_count': 0,
            'start_time': datetime.now(),
            'popular_queries': {},
            'gpt_requests': 0,
            'local_responses': 0,
            'off_topic_rejected': 0
        }
    
    def initialize(self) -> bool:
        """Инициализация бота"""
        print("🚀 Инициализация фокусированного чат-бота Project V...")
        
        # Загружаем данные
        if not self.data_loader.load_data():
            print("❌ Не удалось загрузить данные!")
            return False
        
        print("✅ Фокусированный чат-бот инициализирован успешно!")
        if self.gpt_client:
            print("🤖 GPT AI доступен")
        else:
            print("📚 Работаем с локальными данными")
        return True
    
    def run(self):
        """Основной цикл чата"""
        if not self.initialize():
            return
        
        self._show_welcome()
        
        while True:
            try:
                # Получаем сообщение от пользователя
                user_input = input("\n👤 Вы: ").strip()
                
                # Проверяем команды выхода
                if user_input.lower() in ['выход', 'exit', 'quit', 'стоп', 'пока', 'до свидания']:
                    self._show_goodbye()
                    break
                
                # Обрабатываем пустые сообщения
                if not user_input:
                    print("🤖 Бот: Пожалуйста, задайте ваш вопрос о продукции Project V.")
                    continue
                
                # Проверяем, относится ли вопрос к продукции Project V
                if not self._is_product_related(user_input):
                    self._handle_off_topic(user_input)
                    continue
                
                # Обрабатываем запрос
                self._process_message(user_input)
                
            except KeyboardInterrupt:
                print("\n\n👋 Чат завершен!")
                break
            except Exception as e:
                print(f"\n❌ Ошибка: {e}")
                print("Попробуйте еще раз...")
    
    def _is_product_related(self, message: str) -> bool:
        """Проверка, относится ли вопрос к продукции Project V"""
        message_lower = message.lower()
        
        # Ключевые слова, связанные с продукцией Project V
        product_keywords = [
            # Названия продуктов
            'br', 'm', 'p', 'gs', 'g', 'a', 'mgr', 'ch', 'ent', 'sml',
            # Целевые системы
            'мозг', 'память', 'концентрация', 'нервы', 'стресс', 'энергия', 
            'красота', 'кожа', 'омоложение', 'антиоксиданты', 'суставы',
            'сердце', 'сосуды', 'иммунитет', 'здоровье',
            # Ингредиенты
            'омега-3', 'дгк', 'гинкго', 'женьшень', 'магний', 'витамин',
            'гиалуроновая', 'коллаген', 'лаванда', 'мелисса', 'валериана',
            # Вопросы о компании и продукции
            'компания', 'project v', 'vision', 'продукты', 'каталог',
            'программа', 'комплекс', 'рекомендация', 'совет',
            'о компании', 'про компанию', 'расскажи о', 'информация о',
            # Вопросы о применении
            'как принимать', 'дозировка', 'противопоказания', 'польза',
            'состав', 'цена', 'cv', 'баллы'
        ]
        
        # Косвенные вопросы, на которые нужно отвечать
        indirect_keywords = [
            # Русские
            'расскажи', 'что', 'кто', 'как', 'где', 'когда', 'почему',
            'контора', 'фирма', 'организация', 'бизнес', 'деятельность',
            'здоровье', 'красота', 'витамины', 'добавки', 'био',
            'натуральный', 'органический', 'качество', 'производство',
            # Английские
            'tell', 'what', 'who', 'how', 'where', 'when', 'why',
            'company', 'firm', 'organization', 'business', 'activity',
            'health', 'beauty', 'vitamins', 'supplements', 'bio',
            'natural', 'organic', 'quality', 'production', 'products'
        ]
        
        # Проверяем наличие ключевых слов
        for keyword in product_keywords:
            if keyword in message_lower:
                return True
        
        # Проверяем косвенные вопросы
        for keyword in indirect_keywords:
            if keyword in message_lower:
                return True
        
        # Проверяем вопросы о конкретных продуктах по ID
        product_ids = ['br', 'm', 'p', 'gs', 'g', 'a', 'mgr', 'ch', 'ent', 'sml']
        for product_id in product_ids:
            if product_id in message_lower:
                return True
        
        # Проверяем общие вопросы, которые могут относиться к компании
        general_questions = [
            'расскажи что-нибудь', 'расскажи что-то', 'расскажи про',
            'что у вас есть', 'что предлагаете', 'чем занимаетесь',
            'что делаете', 'что производите', 'что продаете'
        ]
        
        for question in general_questions:
            if question in message_lower:
                return True
        
        return False
    
    def _handle_off_topic(self, message: str):
        """Обработка вопросов не по теме"""
        self.session_stats['off_topic_rejected'] += 1
        
        print(f"\n🤖 Бот: Извините, но я специализируюсь только на продукции Project V.")
        print("🤖 Бот: Я могу помочь вам с:")
        print("   • Информацией о продуктах Project V")
        print("   • Рекомендациями по выбору продукции")
        print("   • Вопросами о составе и применении")
        print("   • Комплексными программами")
        print("   • Сравнением продуктов")
        print("\n💡 Попробуйте спросить:")
        print("   • 'Что для памяти?'")
        print("   • 'Расскажи про продукт BR'")
        print("   • 'Программа для омоложения'")
        print("   • 'Что посоветуешь для энергии?'")
    
    def _show_welcome(self):
        """Показ приветственного сообщения"""
        company_info = self.data_loader.get_company_info()
        
        print("\n" + "="*60)
        print("🎯 ФОКУСИРОВАННЫЙ ЧАТ-КОНСУЛЬТАНТ PROJECT V")
        print("="*60)
        print(f"🏢 {company_info.get('full_name', 'Project V')}")
        print(f"🎯 {company_info.get('brand_mission', '')}")
        print(f"🏭 Производство: {company_info.get('manufacturing', 'Франция')}")
        print(f"🔬 Технология: {company_info.get('technology', '')}")
        print("="*60)
        
        if self.gpt_client:
            print("🤖 Режим: AI + Локальные данные")
        else:
            print("📚 Режим: Локальные данные")
        
        print("Привет! Я ваш персональный консультант по продуктам Project V.")
        print("Я отвечаю ТОЛЬКО на вопросы о нашей продукции!")
        print("Для выхода введите: выход, exit, quit, стоп")
        print("="*60)
        print("Примеры вопросов о продукции:")
        print("• 'Что для памяти и концентрации?'")
        print("• 'Расскажи про продукт BR'")
        print("• 'Что посоветуешь для энергии?'")
        print("• 'Сравни BR и M'")
        print("• 'Программа для омоложения'")
        print("• 'Покажи все продукты'")
        print("• 'Что от стресса?'")
        print("• 'Состав продукта P'")
        print("• 'Как принимать GS?'")
        print("="*60)
    
    def _process_message(self, message: str):
        """Обработка сообщения пользователя"""
        self.session_stats['queries_count'] += 1
        self.session_stats['popular_queries'][message] = self.session_stats['popular_queries'].get(message, 0) + 1
        
        print(f"\n🤖 Бот: Анализирую ваш запрос о продукции...")
        
        # Анализируем запрос
        analysis = self.analyzer.analyze_query(message)
        
        # Пытаемся получить ответ от GPT
        gpt_response = None
        if self.gpt_client:
            try:
                print("🤖 Обращаюсь к AI...")
                gpt_response = self._get_gpt_response(message, analysis)
                if gpt_response and not gpt_response.startswith("❌"):
                    self.session_stats['gpt_requests'] += 1
                    print("✅ AI ответ получен")
                else:
                    print("⚠️ AI недоступен, использую локальные данные")
                    gpt_response = None
            except Exception as e:
                print(f"⚠️ Ошибка AI: {e}")
                gpt_response = None
        
        # Если GPT недоступен или не дал ответ, используем локальные данные
        if not gpt_response or gpt_response.startswith("❌"):
            self.session_stats['local_responses'] += 1
            response = self._generate_local_response(message, analysis)
        else:
            # Комбинируем GPT ответ с локальными рекомендациями
            response = self._combine_responses(gpt_response, message, analysis)
        
        # Показываем ответ
        print(f"\n🤖 Бот: {response['message']}")
        
        # Показываем рекомендации, если есть
        if response.get('recommendations'):
            self._show_recommendations(response['recommendations'])
        
        # Показываем дополнительную информацию
        self._show_additional_info(message, analysis)
    
    def _get_gpt_response(self, message: str, analysis: Dict) -> str:
        """Получение ответа от GPT с фокусом на продукцию Project V"""
        try:
            # Формируем контекст для GPT
            context = self._build_gpt_context(analysis)
            prompt = f"{context}\n\nВопрос пользователя о продукции Project V: {message}"
            
            # Получаем ответ от GPT
            response = self.gpt_client.ask_technical(prompt)
            return response
        except Exception as e:
            return f"❌ Ошибка GPT: {e}"
    
    def _build_gpt_context(self, analysis: Dict) -> str:
        """Построение контекста для GPT с фокусом на продукцию"""
        company_info = self.data_loader.get_company_info()
        products = self.data_loader.get_all_products()
        
        context = f"""
Ты - эксперт-консультант по продуктам {company_info.get('full_name', 'Project V')}.
Миссия: {company_info.get('brand_mission', '')}

ВАЖНО: 
- Отвечай на вопросы о компании Project V, продукции, составе, применении, рекомендациях
- Также отвечай на косвенные вопросы (расскажи что-нибудь, о конторе, что у вас есть) - рассказывай о компании и продукции Project V
- Если вопрос на английском языке - отвечай на английском
- Если вопрос на русском языке - отвечай на русском

ДОСТУПНЫЕ ПРОДУКТЫ:
"""
        
        for product in products[:5]:  # Показываем первые 5 продуктов
            context += f"""
- {product.get('name', 'Неизвестно')} ({product.get('id', 'N/A')}):
  Целевые системы: {', '.join(product.get('target_systems', []))}
  Ключевые ингредиенты: {', '.join(product.get('key_ingredients', [])[:3])}
  Польза: {', '.join(product.get('benefits', [])[:2])}
  Цена: {product.get('price', 'Не указана')}
  CV баллы: {product.get('cv', 'Не указаны')}
  Производитель: {product.get('manufacturer', 'Не указан')}
  Способ применения: {product.get('usage', 'Не указан')}
"""
        
        context += f"""
ЦЕЛЕВЫЕ СИСТЕМЫ: {', '.join(self.data_loader.get_target_systems())}

ИНСТРУКЦИИ:
1. Отвечай на вопросы о компании Project V, продукции, составе, применении
2. На косвенные вопросы (расскажи что-нибудь, о конторе, что у вас есть) - рассказывай о компании и продукции Project V
3. Если вопрос совсем не связан с Project V - вежливо перенаправь к теме продукции
4. ОПРЕДЕЛЯЙ ЯЗЫК ВОПРОСА И ОТВЕЧАЙ НА ТОМ ЖЕ ЯЗЫКЕ:
   - Русский вопрос → русский ответ
   - English question → English answer
5. Отвечай дружелюбно и профессионально
6. Используй информацию о продуктах для точных рекомендаций
7. Объясняй пользу ингредиентов и их действие
8. Предлагай комплексные программы при необходимости
9. Указывай цены и CV баллы
10. Предупреждай о противопоказаниях
11. Будь конкретным и полезным
12. Всегда фокусируйся на Project V
"""
        
        return context
    
    def _combine_responses(self, gpt_response: str, message: str, analysis: Dict) -> Dict:
        """Комбинирование GPT ответа с локальными рекомендациями"""
        # Получаем локальные рекомендации
        recommendations_result = self.recommendation_engine.get_recommendations(message, max_results=3)
        
        return {
            'message': gpt_response,
            'recommendations': recommendations_result.get('recommendations', [])
        }
    
    def _generate_local_response(self, message: str, analysis: Dict) -> Dict:
        """Генерация локального ответа"""
        query_type = analysis['type']
        target_systems = analysis['target_systems']
        keywords = analysis['keywords']
        product_id = analysis.get('product_id')
        
        # Если это поиск конкретного продукта
        if product_id:
            product = self.data_loader.get_product_by_id(product_id)
            if product:
                return {
                    'message': f"Вот информация о продукте {product.get('name', 'Неизвестно')}:",
                    'recommendations': [product]
                }
        
        # Если это вопрос о компании
        if any(word in message.lower() for word in ['компания', 'о компании', 'про компанию', 'кто', 'что такое']):
            company_info = self.data_loader.get_company_info()
            return {
                'message': f"""Информация о компании {company_info.get('full_name', 'Project V')}:

🏢 Полное название: {company_info.get('full_name', 'Project V')}
🏭 Производство: {company_info.get('manufacturing', 'Франция')}
🔬 Технология: {company_info.get('technology', '')}
📅 Основана: {company_info.get('founded', '1996')}
🌍 Штаб-квартира: {company_info.get('headquarters', 'Люксембург')}

🎯 Миссия: {company_info.get('brand_mission', '')}

🔒 Сертификаты качества:
{chr(10).join('• ' + cert for cert in company_info.get('certifications', []))}

У нас есть {len(self.data_loader.get_all_products())} продуктов для поддержания вашего здоровья!""",
                'recommendations': []
            }
        
        # Если это вопрос о всех продуктах
        if any(word in message.lower() for word in ['все продукты', 'каталог', 'список', 'покажи все']):
            products = self.data_loader.get_all_products()
            return {
                'message': f"У нас есть {len(products)} продуктов в каталоге:",
                'recommendations': products[:5]  # Показываем первые 5
            }
        
        # Если это вопрос о программах
        if any(word in message.lower() for word in ['программа', 'комплекс', 'набор', 'курс']):
            programs = self.data_loader.complex_programs
            return {
                'message': f"Доступные комплексные программы ({len(programs)}):",
                'recommendations': [{'program_name': name, 'products': [self.data_loader.get_product_by_id(pid) for pid in product_ids if self.data_loader.get_product_by_id(pid)]} for name, product_ids in programs.items()]
            }
        
        # Если это вопрос о целевых системах
        if target_systems:
            return {
                'message': f"Для {', '.join(target_systems)} у нас есть специальные продукты:",
                'recommendations': []
            }
        
        # Если это общий запрос - даем рекомендации
        recommendations_result = self.recommendation_engine.get_recommendations(message, max_results=3)
        
        if recommendations_result.get('recommendations'):
            return {
                'message': f"На основе вашего запроса '{message}' рекомендую:",
                'recommendations': recommendations_result['recommendations']
            }
        else:
            return {
                'message': f"Понял ваш запрос '{message}'. К сожалению, не нашел точных рекомендаций. Попробуйте переформулировать вопрос или спросите о конкретных продуктах (BR, M, P, GS, G, A, MGR, CH, ENT, SML).",
                'recommendations': []
            }
    
    def _show_recommendations(self, recommendations: List[Dict]):
        """Показ рекомендаций"""
        if not recommendations:
            return
        
        print(f"\n🎯 Рекомендации ({len(recommendations)}):")
        for i, rec in enumerate(recommendations, 1):
            if 'program_name' in rec:
                print(f"\n{i}. 📋 Программа: {rec['program_name']}")
                if rec.get('products'):
                    print(f"   Продукты: {', '.join([p.get('name', 'Неизвестно') for p in rec['products'] if p])}")
                if rec.get('total_price'):
                    print(f"   💰 Общая стоимость: {rec.get('total_price', 0):.0f} ₽")
                if rec.get('total_cv'):
                    print(f"   🏷️ Общие CV баллы: {rec.get('total_cv', 0)}")
            else:
                print(f"\n{i}. 💊 {rec.get('name', 'Неизвестно')} ({rec.get('id', 'N/A')})")
                print(f"   💰 Цена: {rec.get('price', 'Не указана')}")
                print(f"   🏷️ CV баллы: {rec.get('cv', 'Не указаны')}")
                print(f"   🎯 Польза: {', '.join(rec.get('benefits', [])[:2])}")
                if rec.get('usage'):
                    print(f"   📝 Применение: {rec.get('usage')}")
                if rec.get('manufacturer'):
                    print(f"   🏭 Производитель: {rec.get('manufacturer')}")
                if rec.get('contraindications'):
                    print(f"   ⚠️ Противопоказания: {rec.get('contraindications')}")
    
    def _show_additional_info(self, message: str, analysis: Dict):
        """Показ дополнительной информации"""
        # Если это вопрос о конкретном продукте
        if analysis.get('product_id'):
            product_id = analysis['product_id']
            product = self.data_loader.get_product_by_id(product_id)
            if product:
                print(f"\n📋 Дополнительная информация о {product.get('name', 'продукте')}:")
                print(f"   🎯 Целевые системы: {', '.join(product.get('target_systems', []))}")
                print(f"   🧪 Ключевые ингредиенты: {', '.join(product.get('key_ingredients', [])[:3])}")
                print(f"   📦 Упаковка: {product.get('packaging', 'Не указана')}")
        
        # Если это сравнение продуктов
        if 'сравни' in message.lower() or 'сравнение' in message.lower():
            print(f"\n💡 Для детального сравнения используйте: 'сравни [ID1] [ID2]'")
            print(f"   Например: 'сравни BR M' или 'сравни P GS'")
        
        # Если это вопрос о программах
        if 'программа' in message.lower() or 'комплекс' in message.lower():
            print(f"\n📋 Доступные программы:")
            for program_name in list(self.data_loader.complex_programs.keys())[:3]:
                print(f"   • {program_name}")
            if len(self.data_loader.complex_programs) > 3:
                print(f"   • и еще {len(self.data_loader.complex_programs) - 3} программ...")
    
    def _show_goodbye(self):
        """Показ прощального сообщения"""
        print("\n" + "="*60)
        print("👋 СПАСИБО ЗА ОБЩЕНИЕ!")
        print("="*60)
        print(f"📊 Обработано запросов: {self.session_stats['queries_count']}")
        print(f"🤖 AI запросов: {self.session_stats['gpt_requests']}")
        print(f"📚 Локальных ответов: {self.session_stats['local_responses']}")
        print(f"🚫 Отклонено не по теме: {self.session_stats['off_topic_rejected']}")
        print(f"⏰ Время общения: {datetime.now() - self.session_stats['start_time']}")
        
        if self.session_stats['popular_queries']:
            print("\n🔥 Ваши популярные запросы:")
            for query, count in sorted(self.session_stats['popular_queries'].items(), 
                                     key=lambda x: x[1], reverse=True)[:3]:
                print(f"   • '{query}' - {count} раз")
        
        print("="*60)
        print("Желаем вам здоровья и благополучия! 🌟")
        print("До встречи! 👋")
        print("="*60)

def main():
    """Главная функция"""
    print("🚀 Запуск фокусированного чат-бота Project V...")
    
    # Проверяем наличие файла данных
    if not os.path.exists('conf.json'):
        print("❌ Файл conf.json не найден!")
        print("Убедитесь, что файл с данными о продуктах существует.")
        return
    
    # Создаем и запускаем чат-бот
    chat_bot = FocusedChatBot()
    chat_bot.run()

if __name__ == "__main__":
    main()
