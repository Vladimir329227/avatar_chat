#!/usr/bin/env python3
"""
Модуль анализа запросов для бота-консультанта Project V
"""

import re
from typing import Dict, List, Tuple, Optional
from difflib import SequenceMatcher
from data_loader import DataLoader

class QueryAnalyzer:
    """Класс для анализа пользовательских запросов"""
    
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        self.query_types = {
            'search': ['найди', 'поиск', 'ищи', 'покажи', 'есть ли'],
            'recommendation': ['посоветуй', 'рекомендуй', 'что лучше', 'что выбрать'],
            'question': ['что', 'как', 'почему', 'зачем', 'чем полезен'],
            'comparison': ['сравни', 'разница', 'что лучше', 'отличие'],
            'program': ['программа', 'комплекс', 'курс', 'набор'],
            'price': ['цена', 'стоимость', 'бюджет', 'дешево', 'дорого'],
            'cv': ['баллы', 'cv', 'очки', 'бонусы']
        }
        
        self.target_keywords = {
            'мозг': ['мозг', 'память', 'когнитивные', 'умственные', 'интеллект'],
            'стресс': ['стресс', 'нервы', 'тревога', 'беспокойство', 'успокоение'],
            'энергия': ['энергия', 'тонус', 'бодрость', 'усталость', 'силы'],
            'красота': ['красота', 'кожа', 'омоложение', 'молодость', 'сияние'],
            'антиоксиданты': ['антиоксиданты', 'защита', 'свободные радикалы'],
            'суставы': ['суставы', 'кости', 'хрящи', 'соединительная ткань'],
            'сердце': ['сердце', 'сосуды', 'кровообращение', 'холестерин'],
            'иммунитет': ['иммунитет', 'защита', 'сопротивляемость']
        }
        
        self.age_keywords = {
            'до 30': ['молодой', 'студент', 'до 30'],
            '30-45': ['средний возраст', '30-45', 'взрослый'],
            '45-60': ['зрелый', '45-60', 'средний возраст'],
            '60+': ['пожилой', '60+', 'пенсионер', 'старший возраст']
        }
        
        self.lifestyle_keywords = {
            'активный': ['активный', 'спорт', 'тренировки', 'физическая активность'],
            'сидячий': ['сидячий', 'офис', 'работа за компьютером'],
            'стрессовый': ['стресс', 'напряженная работа', 'нервная работа'],
            'спортивный': ['спорт', 'тренировки', 'фитнес', 'спортсмен']
        }
    
    def analyze_query(self, query: str) -> Dict:
        """Основной метод анализа запроса"""
        query_lower = query.lower().strip()
        
        if not query_lower:
            return {'type': 'empty', 'confidence': 0.0}
        
        # Определение типа запроса
        query_type = self._detect_query_type(query_lower)
        
        # Извлечение ключевых слов
        keywords = self._extract_keywords(query_lower)
        
        # Определение целевых систем
        target_systems = self._detect_target_systems(query_lower)
        
        # Определение возрастной группы
        age_group = self._detect_age_group(query_lower)
        
        # Определение образа жизни
        lifestyle = self._detect_lifestyle(query_lower)
        
        # Извлечение числовых значений (цены, CV)
        price_range = self._extract_price_range(query_lower)
        cv_range = self._extract_cv_range(query_lower)
        
        # Определение продукта по ID
        product_id = self._extract_product_id(query_lower)
        
        # Определение ингредиентов
        ingredients = self._extract_ingredients(query_lower)
        
        return {
            'type': query_type,
            'keywords': keywords,
            'target_systems': target_systems,
            'age_group': age_group,
            'lifestyle': lifestyle,
            'price_range': price_range,
            'cv_range': cv_range,
            'product_id': product_id,
            'ingredients': ingredients,
            'original_query': query,
            'confidence': self._calculate_confidence(query_type, target_systems, keywords)
        }
    
    def _detect_query_type(self, query: str) -> str:
        """Определение типа запроса"""
        scores = {}
        
        for query_type, keywords in self.query_types.items():
            score = sum(1 for keyword in keywords if keyword in query)
            if score > 0:
                scores[query_type] = score
        
        if not scores:
            # Если не найдено ключевых слов, определяем по контексту
            if any(word in query for word in ['br', 'm', 'p', 'gs', 'g', 'a', 'mgr', 'ch', 'ent', 'sml']):
                return 'search'
            elif any(word in query for word in ['для', 'чтобы', 'помочь']):
                return 'recommendation'
            else:
                return 'question'
        
        return max(scores, key=scores.get)
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Извлечение ключевых слов из запроса"""
        keywords = []
        
        # Поиск по ключевым словам из конфига
        search_keywords = self.data_loader.search_keywords
        for keyword in search_keywords.keys():
            if keyword.lower() in query:
                keywords.append(keyword)
        
        # Поиск по целевым системам
        for target, target_keywords in self.target_keywords.items():
            if any(keyword in query for keyword in target_keywords):
                keywords.append(target)
        
        return keywords
    
    def _detect_target_systems(self, query: str) -> List[str]:
        """Определение целевых систем"""
        target_systems = []
        
        for target, keywords in self.target_keywords.items():
            if any(keyword in query for keyword in keywords):
                target_systems.append(target)
        
        return target_systems
    
    def _detect_age_group(self, query: str) -> Optional[str]:
        """Определение возрастной группы"""
        for age_group, keywords in self.age_keywords.items():
            if any(keyword in query for keyword in keywords):
                return age_group
        return None
    
    def _detect_lifestyle(self, query: str) -> Optional[str]:
        """Определение образа жизни"""
        for lifestyle, keywords in self.lifestyle_keywords.items():
            if any(keyword in query for keyword in keywords):
                return lifestyle
        return None
    
    def _extract_price_range(self, query: str) -> Optional[Tuple[float, float]]:
        """Извлечение ценового диапазона"""
        # Поиск числовых значений с валютой
        price_patterns = [
            r'(\d+)\s*руб',
            r'(\d+)\s*₽',
            r'до\s*(\d+)',
            r'от\s*(\d+)',
            r'(\d+)\s*-\s*(\d+)'
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, query)
            if matches:
                if 'до' in query:
                    return (0, float(matches[0]))
                elif 'от' in query:
                    return (float(matches[0]), float('inf'))
                elif '-' in query and len(matches[0]) == 2:
                    return (float(matches[0][0]), float(matches[0][1]))
                else:
                    price = float(matches[0])
                    return (price * 0.8, price * 1.2)  # ±20% от указанной цены
        
        return None
    
    def _extract_cv_range(self, query: str) -> Optional[Tuple[float, float]]:
        """Извлечение диапазона CV баллов"""
        cv_patterns = [
            r'(\d+)\s*cv',
            r'(\d+)\s*балл',
            r'(\d+)\s*очк'
        ]
        
        for pattern in cv_patterns:
            matches = re.findall(pattern, query)
            if matches:
                cv = float(matches[0])
                return (cv * 0.8, cv * 1.2)  # ±20% от указанных баллов
        
        return None
    
    def _extract_product_id(self, query: str) -> Optional[str]:
        """Извлечение ID продукта"""
        # Поиск точных совпадений ID продуктов
        product_ids = ['BR', 'M', 'P', 'GS', 'G', 'A', 'MGR', 'CH', 'ENT', 'SML']
        
        for product_id in product_ids:
            if product_id.lower() in query or product_id in query:
                return product_id
        
        return None
    
    def _extract_ingredients(self, query: str) -> List[str]:
        """Извлечение ингредиентов из запроса"""
        ingredients = []
        
        # Список известных ингредиентов
        known_ingredients = [
            'омега-3', 'дгк', 'гинкго', 'женьшень', 'магний', 'витамин c',
            'витамин e', 'селен', 'цинк', 'гиалуроновая кислота', 'коллаген',
            'лаванда', 'мелисса', 'валериана', 'имбирь', 'гуарана'
        ]
        
        for ingredient in known_ingredients:
            if ingredient in query:
                ingredients.append(ingredient)
        
        return ingredients
    
    def _calculate_confidence(self, query_type: str, target_systems: List[str], keywords: List[str]) -> float:
        """Расчет уверенности в анализе"""
        confidence = 0.0
        
        # Базовая уверенность по типу запроса
        if query_type != 'empty':
            confidence += 0.3
        
        # Бонус за найденные целевые системы
        confidence += min(len(target_systems) * 0.2, 0.4)
        
        # Бонус за найденные ключевые слова
        confidence += min(len(keywords) * 0.1, 0.3)
        
        return min(confidence, 1.0)
    
    def get_similar_queries(self, query: str, threshold: float = 0.6) -> List[str]:
        """Поиск похожих запросов"""
        similar = []
        
        # Примеры типичных запросов
        typical_queries = [
            "что для памяти",
            "продукты для мозга",
            "что от стресса",
            "для энергии",
            "красота кожи",
            "антиоксиданты",
            "здоровье суставов",
            "сравни BR и M",
            "программа для омоложения",
            "продукты до 3000 рублей"
        ]
        
        for typical_query in typical_queries:
            similarity = SequenceMatcher(None, query.lower(), typical_query.lower()).ratio()
            if similarity >= threshold:
                similar.append(typical_query)
        
        return similar

def test_query_analyzer():
    """Тест модуля анализа запросов"""
    print("🧪 ТЕСТ МОДУЛЯ АНАЛИЗА ЗАПРОСОВ")
    print("=" * 50)
    
    # Создаем загрузчик данных
    data_loader = DataLoader()
    if not data_loader.load_data():
        print("❌ Не удалось загрузить данные!")
        return
    
    analyzer = QueryAnalyzer(data_loader)
    
    # Тестовые запросы
    test_queries = [
        "что для памяти и мозга",
        "BR",
        "продукты для энергии до 3000 рублей",
        "сравни BR и M",
        "программа для омоложения",
        "что от стресса",
        "продукты с высокими CV баллами"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Анализ запроса: '{query}'")
        result = analyzer.analyze_query(query)
        
        print(f"   Тип: {result['type']}")
        print(f"   Целевые системы: {result['target_systems']}")
        print(f"   Ключевые слова: {result['keywords']}")
        print(f"   Уверенность: {result['confidence']:.2f}")
        
        if result['price_range']:
            print(f"   Ценовой диапазон: {result['price_range']}")
        if result['product_id']:
            print(f"   ID продукта: {result['product_id']}")
    
    print("\n✅ Тест завершен!")

if __name__ == "__main__":
    test_query_analyzer()
