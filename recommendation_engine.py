#!/usr/bin/env python3
"""
Модуль рекомендаций для бота-консультанта Project V
"""

from typing import Dict, List, Tuple, Optional
from data_loader import DataLoader
from query_analyzer import QueryAnalyzer
from difflib import SequenceMatcher

class RecommendationEngine:
    """Класс для генерации рекомендаций продуктов"""
    
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader
        self.analyzer = QueryAnalyzer(data_loader)
    
    def get_recommendations(self, query: str, max_results: int = 5) -> Dict:
        """Основной метод получения рекомендаций"""
        analysis = self.analyzer.analyze_query(query)
        
        if analysis['type'] == 'empty':
            return {'error': 'Пустой запрос', 'recommendations': []}
        
        # Определяем стратегию рекомендаций
        strategy = self._determine_strategy(analysis)
        
        # Получаем рекомендации по стратегии
        recommendations = self._get_recommendations_by_strategy(analysis, strategy, max_results)
        
        # Ранжируем результаты
        ranked_recommendations = self._rank_recommendations(recommendations, analysis)
        
        return {
            'strategy': strategy,
            'analysis': analysis,
            'recommendations': ranked_recommendations[:max_results],
            'total_found': len(ranked_recommendations)
        }
    
    def _determine_strategy(self, analysis: Dict) -> str:
        """Определение стратегии рекомендаций"""
        query_type = analysis['type']
        
        if query_type == 'search' and analysis['product_id']:
            return 'direct_search'
        elif query_type == 'comparison':
            return 'comparison'
        elif query_type == 'program':
            return 'complex_program'
        elif analysis['price_range'] or analysis['cv_range']:
            return 'filtered_search'
        elif analysis['target_systems']:
            return 'target_based'
        elif analysis['ingredients']:
            return 'ingredient_based'
        elif query_type == 'recommendation':
            return 'general_recommendation'
        else:
            return 'keyword_search'
    
    def _get_recommendations_by_strategy(self, analysis: Dict, strategy: str, max_results: int) -> List[Dict]:
        """Получение рекомендаций по стратегии"""
        if strategy == 'direct_search':
            return self._direct_search(analysis)
        elif strategy == 'comparison':
            return self._comparison_search(analysis)
        elif strategy == 'complex_program':
            return self._complex_program_search(analysis)
        elif strategy == 'filtered_search':
            return self._filtered_search(analysis)
        elif strategy == 'target_based':
            return self._target_based_search(analysis)
        elif strategy == 'ingredient_based':
            return self._ingredient_based_search(analysis)
        elif strategy == 'general_recommendation':
            return self._general_recommendation(analysis)
        else:
            return self._keyword_search(analysis)
    
    def _direct_search(self, analysis: Dict) -> List[Dict]:
        """Прямой поиск продукта по ID"""
        product_id = analysis['product_id']
        product = self.data_loader.get_product_by_id(product_id)
        
        if product:
            return [product]
        return []
    
    def _comparison_search(self, analysis: Dict) -> List[Dict]:
        """Поиск продуктов для сравнения"""
        products = []
        
        # Ищем продукты по ключевым словам
        keywords = analysis['keywords']
        for keyword in keywords:
            if keyword in self.data_loader.search_keywords:
                product_ids = self.data_loader.search_keywords[keyword]
                for product_id in product_ids:
                    product = self.data_loader.get_product_by_id(product_id)
                    if product:
                        products.append(product)
        
        return products[:2]  # Для сравнения берем максимум 2 продукта
    
    def _complex_program_search(self, analysis: Dict) -> List[Dict]:
        """Поиск комплексных программ"""
        programs = []
        
        # Ищем подходящие программы
        for program_name, product_ids in self.data_loader.complex_programs.items():
            if any(keyword in program_name.lower() for keyword in analysis['keywords']):
                program_products = []
                for product_id in product_ids:
                    product = self.data_loader.get_product_by_id(product_id)
                    if product:
                        program_products.append(product)
                
                if program_products:
                    programs.append({
                        'program_name': program_name,
                        'products': program_products,
                        'total_price': sum(self._extract_price(p.get('price', '0 ₽')) for p in program_products),
                        'total_cv': sum(float(p.get('cv', 0)) for p in program_products)
                    })
        
        return programs
    
    def _filtered_search(self, analysis: Dict) -> List[Dict]:
        """Поиск с фильтрацией по цене и CV"""
        products = []
        
        # Фильтрация по цене
        if analysis['price_range']:
            min_price, max_price = analysis['price_range']
            price_filtered = self.data_loader.get_products_by_price_range(min_price, max_price)
            products.extend(price_filtered)
        
        # Фильтрация по CV
        if analysis['cv_range']:
            min_cv, max_cv = analysis['cv_range']
            cv_filtered = self.data_loader.get_products_by_cv_range(min_cv, max_cv)
            products.extend(cv_filtered)
        
        # Дополнительная фильтрация по целевым системам
        if analysis['target_systems']:
            target_filtered = []
            for target in analysis['target_systems']:
                target_products = self.data_loader.get_products_by_target(target)
                target_filtered.extend(target_products)
            products.extend(target_filtered)
        
        # Убираем дубликаты по ID
        seen_ids = set()
        unique_products = []
        for product in products:
            product_id = product.get('id')
            if product_id not in seen_ids:
                seen_ids.add(product_id)
                unique_products.append(product)
        return unique_products
    
    def _target_based_search(self, analysis: Dict) -> List[Dict]:
        """Поиск по целевым системам"""
        products = []
        
        for target in analysis['target_systems']:
            target_products = self.data_loader.get_products_by_target(target)
            products.extend(target_products)
        
        # Убираем дубликаты по ID
        seen_ids = set()
        unique_products = []
        for product in products:
            product_id = product.get('id')
            if product_id not in seen_ids:
                seen_ids.add(product_id)
                unique_products.append(product)
        return unique_products
    
    def _ingredient_based_search(self, analysis: Dict) -> List[Dict]:
        """Поиск по ингредиентам"""
        products = []
        
        for ingredient in analysis['ingredients']:
            ingredient_products = self.data_loader.get_products_by_ingredient(ingredient)
            products.extend(ingredient_products)
        
        # Убираем дубликаты по ID
        seen_ids = set()
        unique_products = []
        for product in products:
            product_id = product.get('id')
            if product_id not in seen_ids:
                seen_ids.add(product_id)
                unique_products.append(product)
        return unique_products
    
    def _general_recommendation(self, analysis: Dict) -> List[Dict]:
        """Общие рекомендации"""
        products = []
        
        # Ищем по ключевым словам
        for keyword in analysis['keywords']:
            if keyword in self.data_loader.search_keywords:
                product_ids = self.data_loader.search_keywords[keyword]
                for product_id in product_ids:
                    product = self.data_loader.get_product_by_id(product_id)
                    if product:
                        products.append(product)
        
        # Если не найдено по ключевым словам, берем популярные продукты
        if not products:
            popular_products = ['BR', 'M', 'P', 'A', 'G']
            for product_id in popular_products:
                product = self.data_loader.get_product_by_id(product_id)
                if product:
                    products.append(product)
        
        return products
    
    def _keyword_search(self, analysis: Dict) -> List[Dict]:
        """Поиск по ключевым словам"""
        products = []
        
        for keyword in analysis['keywords']:
            if keyword in self.data_loader.search_keywords:
                product_ids = self.data_loader.search_keywords[keyword]
                for product_id in product_ids:
                    product = self.data_loader.get_product_by_id(product_id)
                    if product:
                        products.append(product)
        
        # Убираем дубликаты по ID
        seen_ids = set()
        unique_products = []
        for product in products:
            product_id = product.get('id')
            if product_id not in seen_ids:
                seen_ids.add(product_id)
                unique_products.append(product)
        return unique_products
    
    def _rank_recommendations(self, recommendations: List[Dict], analysis: Dict) -> List[Dict]:
        """Ранжирование рекомендаций"""
        if not recommendations:
            return []
        
        # Если это комплексная программа, возвращаем как есть
        if recommendations and 'program_name' in recommendations[0]:
            return recommendations
        
        # Ранжируем обычные продукты
        ranked = []
        
        for product in recommendations:
            score = self._calculate_relevance_score(product, analysis)
            ranked.append((product, score))
        
        # Сортируем по релевантности
        ranked.sort(key=lambda x: x[1], reverse=True)
        
        return [product for product, score in ranked]
    
    def _calculate_relevance_score(self, product: Dict, analysis: Dict) -> float:
        """Расчет релевантности продукта"""
        score = 0.0
        
        # Бонус за соответствие целевым системам
        product_targets = product.get('target_systems', [])
        for target in analysis['target_systems']:
            if target in product_targets:
                score += 1.0
        
        # Бонус за соответствие ингредиентам
        product_ingredients = [ing.lower() for ing in product.get('key_ingredients', [])]
        for ingredient in analysis['ingredients']:
            if ingredient.lower() in product_ingredients:
                score += 0.5
        
        # Бонус за соответствие ценовому диапазону
        if analysis['price_range']:
            product_price = self._extract_price(product.get('price', '0 ₽'))
            min_price, max_price = analysis['price_range']
            if min_price <= product_price <= max_price:
                score += 0.3
        
        # Бонус за соответствие CV диапазону
        if analysis['cv_range']:
            product_cv = float(product.get('cv', 0))
            min_cv, max_cv = analysis['cv_range']
            if min_cv <= product_cv <= max_cv:
                score += 0.2
        
        # Бонус за популярность (по CV баллам)
        product_cv = float(product.get('cv', 0))
        score += product_cv * 0.01  # Небольшой бонус за высокие CV
        
        return score
    
    def _extract_price(self, price_str: str) -> float:
        """Извлечение числового значения цены"""
        try:
            price_clean = ''.join(c for c in price_str if c.isdigit() or c == '.')
            return float(price_clean) if price_clean else 0.0
        except:
            return 0.0
    
    def get_product_comparison(self, product_ids: List[str]) -> Dict:
        """Сравнение продуктов"""
        products = []
        
        for product_id in product_ids:
            product = self.data_loader.get_product_by_id(product_id)
            if product:
                products.append(product)
        
        if len(products) < 2:
            return {'error': 'Недостаточно продуктов для сравнения'}
        
        comparison = {
            'products': products,
            'comparison_points': self._get_comparison_points(products)
        }
        
        return comparison
    
    def _get_comparison_points(self, products: List[Dict]) -> Dict:
        """Получение точек сравнения"""
        points = {
            'price': [self._extract_price(p.get('price', '0 ₽')) for p in products],
            'cv': [float(p.get('cv', 0)) for p in products],
            'target_systems': [p.get('target_systems', []) for p in products],
            'ingredients': [p.get('key_ingredients', []) for p in products],
            'benefits': [p.get('benefits', []) for p in products]
        }
        
        return points

def test_recommendation_engine():
    """Тест модуля рекомендаций"""
    print("🧪 ТЕСТ МОДУЛЯ РЕКОМЕНДАЦИЙ")
    print("=" * 50)
    
    # Создаем загрузчик данных
    data_loader = DataLoader()
    if not data_loader.load_data():
        print("❌ Не удалось загрузить данные!")
        return
    
    engine = RecommendationEngine(data_loader)
    
    # Тестовые запросы
    test_queries = [
        "что для памяти",
        "BR",
        "продукты до 3000 рублей",
        "сравни BR и M",
        "программа для омоложения"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Рекомендации для: '{query}'")
        result = engine.get_recommendations(query, max_results=3)
        
        if 'error' in result:
            print(f"   ❌ Ошибка: {result['error']}")
            continue
        
        print(f"   Стратегия: {result['strategy']}")
        print(f"   Найдено: {result['total_found']}")
        
        for i, rec in enumerate(result['recommendations'][:2], 1):
            if 'program_name' in rec:
                print(f"   {i}. Программа: {rec['program_name']}")
                print(f"      Продукты: {[p.get('name', 'Неизвестно') for p in rec['products']]}")
            else:
                print(f"   {i}. {rec.get('name', 'Неизвестно')} - {rec.get('price', 'Цена не указана')}")
    
    print("\n✅ Тест завершен!")

if __name__ == "__main__":
    test_recommendation_engine()
