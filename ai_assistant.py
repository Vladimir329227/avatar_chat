#!/usr/bin/env python3
"""
Модуль AI-ассистента для бота-консультанта Project V
"""

import json
from typing import Dict, List, Optional
from gpt_client import GPTClient
from data_loader import DataLoader
from query_analyzer import QueryAnalyzer
from recommendation_engine import RecommendationEngine

class AIAssistant:
    """Класс для работы с AI-ассистентом"""
    
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        self.gpt_client = GPTClient()
        self.analyzer = QueryAnalyzer(data_loader)
        self.recommendation_engine = RecommendationEngine(data_loader)
        self.cache = {}
    
    def get_ai_response(self, query: str, use_cache: bool = True) -> Dict:
        """Получение ответа от AI-ассистента"""
        # Проверяем кэш
        if use_cache and query in self.cache:
            return self.cache[query]
        
        # Анализируем запрос
        analysis = self.analyzer.analyze_query(query)
        
        # Определяем, нужен ли AI или достаточно простых рекомендаций
        if self._should_use_ai(analysis):
            response = self._get_ai_response(query, analysis)
        else:
            response = self._get_simple_response(analysis)
        
        # Кэшируем результат
        if use_cache:
            self.cache[query] = response
        
        return response
    
    def _should_use_ai(self, analysis: Dict) -> bool:
        """Определение необходимости использования AI"""
        # Используем AI для сложных запросов
        complex_indicators = [
            analysis['confidence'] < 0.5,  # Низкая уверенность в анализе
            len(analysis['target_systems']) > 2,  # Множественные цели
            analysis['type'] == 'question',  # Вопросы требуют развернутых ответов
            analysis['type'] == 'comparison',  # Сравнения требуют анализа
            'программа' in analysis['original_query'].lower(),  # Комплексные программы
            'почему' in analysis['original_query'].lower(),  # Объяснения
            'как' in analysis['original_query'].lower()  # Инструкции
        ]
        
        return any(complex_indicators)
    
    def _get_ai_response(self, query: str, analysis: Dict) -> Dict:
        """Получение ответа от AI"""
        # Формируем контекст для AI
        context = self._build_context(analysis)
        
        # Создаем промпт для AI
        prompt = self._create_prompt(query, context, analysis)
        
        # Получаем ответ от GPT
        try:
            ai_response = self.gpt_client.ask_technical(prompt)
        except Exception as e:
            return {
                'type': 'error',
                'message': f'Ошибка AI: {e}',
                'recommendations': []
            }
        
        # Извлекаем рекомендации из ответа AI
        recommendations = self._extract_recommendations_from_ai(ai_response)
        
        return {
            'type': 'ai_response',
            'message': ai_response,
            'recommendations': recommendations,
            'context': context
        }
    
    def _get_simple_response(self, analysis: Dict) -> Dict:
        """Получение простого ответа без AI"""
        # Получаем рекомендации через движок рекомендаций
        recommendations_result = self.recommendation_engine.get_recommendations(
            analysis['original_query'], max_results=3
        )
        
        # Формируем простое сообщение
        message = self._create_simple_message(analysis, recommendations_result)
        
        return {
            'type': 'simple_response',
            'message': message,
            'recommendations': recommendations_result.get('recommendations', []),
            'strategy': recommendations_result.get('strategy', 'unknown')
        }
    
    def _build_context(self, analysis: Dict) -> Dict:
        """Построение контекста для AI"""
        context = {
            'company_info': self.data_loader.get_company_info(),
            'target_systems': self.data_loader.get_target_systems(),
            'product_lines': self.data_loader.get_product_lines(),
            'recommendation_rules': self.data_loader.get_recommendation_rules(),
            'search_keywords': self.data_loader.search_keywords,
            'user_analysis': analysis
        }
        
        # Добавляем релевантные продукты
        if analysis['target_systems']:
            relevant_products = []
            for target in analysis['target_systems']:
                products = self.data_loader.get_products_by_target(target)
                relevant_products.extend(products[:2])  # Берем по 2 продукта на систему
            context['relevant_products'] = relevant_products[:5]  # Максимум 5 продуктов
        
        return context
    
    def _create_prompt(self, query: str, context: Dict, analysis: Dict) -> str:
        """Создание промпта для AI"""
        company_info = context['company_info']
        target_systems = context['target_systems']
        product_lines = context['product_lines']
        relevant_products = context.get('relevant_products', [])
        
        prompt = f"""
Ты - эксперт-консультант по продуктам {company_info.get('full_name', 'Project V')}.
Твоя миссия: {company_info.get('brand_mission', '')}

ДОСТУПНЫЕ ПРОДУКТЫ:
"""
        
        # Добавляем информацию о релевантных продуктах
        for product in relevant_products:
            prompt += f"""
- {product.get('name', 'Неизвестно')} ({product.get('id', 'N/A')}):
  Целевые системы: {', '.join(product.get('target_systems', []))}
  Ключевые ингредиенты: {', '.join(product.get('key_ingredients', []))}
  Польза: {', '.join(product.get('benefits', []))}
  Цена: {product.get('price', 'Не указана')}
  CV баллы: {product.get('cv', 'Не указаны')}
  Производитель: {product.get('manufacturer', 'Не указан')}
  Способ применения: {product.get('usage', 'Не указан')}
"""
        
        prompt += f"""

ЦЕЛЕВЫЕ СИСТЕМЫ: {', '.join(target_systems)}

ЛИНЕЙКИ ПРОДУКТОВ:
"""
        
        for line_id, line_info in product_lines.items():
            prompt += f"- {line_info.get('name', line_id)}: {line_info.get('description', '')}\n"
        
        prompt += f"""

ЗАПРОС ПОЛЬЗОВАТЕЛЯ: {query}

АНАЛИЗ ЗАПРОСА:
- Тип: {analysis['type']}
- Целевые системы: {', '.join(analysis['target_systems'])}
- Ключевые слова: {', '.join(analysis['keywords'])}
- Возрастная группа: {analysis.get('age_group', 'Не определена')}
- Образ жизни: {analysis.get('lifestyle', 'Не определен')}

ИНСТРУКЦИИ:
1. Отвечай на русском языке, дружелюбно и профессионально
2. Используй информацию о продуктах для точных рекомендаций
3. Объясняй пользу ингредиентов и их действие
4. Учитывай возрастную группу и образ жизни пользователя
5. Предлагай комплексные программы при необходимости
6. Указывай цены и CV баллы
7. Предупреждай о противопоказаниях
8. Будь конкретным и полезным

ОТВЕТ:
"""
        
        return prompt
    
    def _extract_recommendations_from_ai(self, ai_response: str) -> List[Dict]:
        """Извлечение рекомендаций из ответа AI"""
        recommendations = []
        
        # Ищем упоминания продуктов по ID
        product_ids = ['BR', 'M', 'P', 'GS', 'G', 'A', 'MGR', 'CH', 'ENT', 'SML']
        
        for product_id in product_ids:
            if product_id in ai_response:
                product = self.data_loader.get_product_by_id(product_id)
                if product:
                    recommendations.append(product)
        
        return recommendations
    
    def _create_simple_message(self, analysis: Dict, recommendations_result: Dict) -> str:
        """Создание простого сообщения"""
        recommendations = recommendations_result.get('recommendations', [])
        
        if not recommendations:
            return "К сожалению, не удалось найти подходящие продукты для вашего запроса."
        
        message = f"Найдено {len(recommendations)} подходящих продуктов:\n\n"
        
        for i, product in enumerate(recommendations, 1):
            if 'program_name' in product:
                # Комплексная программа
                message += f"{i}. Программа: {product['program_name']}\n"
                message += f"   Продукты: {', '.join([p.get('name', 'Неизвестно') for p in product['products']])}\n"
                message += f"   Общая стоимость: {product.get('total_price', 0):.0f} ₽\n"
                message += f"   Общие CV баллы: {product.get('total_cv', 0)}\n\n"
            else:
                # Обычный продукт
                message += f"{i}. {product.get('name', 'Неизвестно')}\n"
                message += f"   Цена: {product.get('price', 'Не указана')}\n"
                message += f"   CV баллы: {product.get('cv', 'Не указаны')}\n"
                message += f"   Польза: {', '.join(product.get('benefits', [])[:3])}\n\n"
        
        return message
    
    def get_complex_program_recommendation(self, goals: List[str]) -> Dict:
        """Рекомендация комплексной программы"""
        # Ищем подходящие программы
        suitable_programs = []
        
        for program_name, product_ids in self.data_loader.complex_programs.items():
            program_goals = program_name.lower()
            if any(goal.lower() in program_goals for goal in goals):
                program_products = []
                for product_id in product_ids:
                    product = self.data_loader.get_product_by_id(product_id)
                    if product:
                        program_products.append(product)
                
                if program_products:
                    suitable_programs.append({
                        'program_name': program_name,
                        'products': program_products,
                        'total_price': sum(self._extract_price(p.get('price', '0 ₽')) for p in program_products),
                        'total_cv': sum(float(p.get('cv', 0)) for p in program_products)
                    })
        
        if not suitable_programs:
            return {'error': 'Не найдено подходящих комплексных программ'}
        
        # Выбираем лучшую программу
        best_program = max(suitable_programs, key=lambda x: len(x['products']))
        
        return {
            'type': 'complex_program',
            'program': best_program,
            'explanation': f"Рекомендуем программу '{best_program['program_name']}' для достижения ваших целей."
        }
    
    def _extract_price(self, price_str: str) -> float:
        """Извлечение числового значения цены"""
        try:
            price_clean = ''.join(c for c in price_str if c.isdigit() or c == '.')
            return float(price_clean) if price_clean else 0.0
        except:
            return 0.0

def test_ai_assistant():
    """Тест модуля AI-ассистента"""
    print("🧪 ТЕСТ МОДУЛЯ AI-АССИСТЕНТА")
    print("=" * 50)
    
    # Создаем загрузчик данных
    data_loader = DataLoader()
    if not data_loader.load_data():
        print("❌ Не удалось загрузить данные!")
        return
    
    assistant = AIAssistant(data_loader)
    
    # Тестовые запросы
    test_queries = [
        "что для памяти и концентрации",
        "почему BR лучше чем M для мозга",
        "как принимать продукты Project V",
        "программа для омоложения кожи"
    ]
    
    for query in test_queries:
        print(f"\n🤖 AI ответ на: '{query}'")
        result = assistant.get_ai_response(query)
        
        print(f"Тип ответа: {result['type']}")
        print(f"Сообщение: {result['message'][:200]}...")
        print(f"Рекомендаций: {len(result.get('recommendations', []))}")
    
    print("\n✅ Тест завершен!")

if __name__ == "__main__":
    test_ai_assistant()
