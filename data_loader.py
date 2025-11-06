#!/usr/bin/env python3
"""
Модуль загрузки данных для бота-консультанта Project V
"""

import json
import os
from typing import Dict, List, Any, Optional
from collections import defaultdict

class DataLoader:
    """Класс для загрузки и обработки данных из conf.json"""
    
    def __init__(self, config_path: str = "conf.json"):
        self.config_path = config_path
        self.data = None
        self.products_by_id = {}
        self.products_by_target = defaultdict(list)
        self.products_by_ingredients = defaultdict(list)
        self.products_by_line = defaultdict(list)
        self.products_by_price = defaultdict(list)
        self.products_by_cv = defaultdict(list)
        self.products_by_manufacturer = defaultdict(list)
        self.search_keywords = {}
        self.complex_programs = {}
        
    def load_data(self) -> bool:
        """Загрузка данных из conf.json"""
        try:
            if not os.path.exists(self.config_path):
                print(f"❌ Файл {self.config_path} не найден!")
                return False
                
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            
            print(f"✅ Данные загружены из {self.config_path}")
            self._create_indexes()
            return True
            
        except Exception as e:
            print(f"❌ Ошибка загрузки данных: {e}")
            return False
    
    def _create_indexes(self):
        """Создание индексов для быстрого поиска"""
        if not self.data or 'recommendation_engine' not in self.data:
            return
            
        engine = self.data['recommendation_engine']
        
        # Индекс продуктов по ID
        for product in engine.get('products', []):
            product_id = product.get('id')
            if product_id:
                self.products_by_id[product_id] = product
                
                # Индекс по целевым системам
                for target in product.get('target_systems', []):
                    self.products_by_target[target].append(product)
                
                # Индекс по ингредиентам
                for ingredient in product.get('key_ingredients', []):
                    self.products_by_ingredients[ingredient].append(product)
                
                # Индекс по линейкам
                line = product.get('line')
                if line:
                    self.products_by_line[line].append(product)
                
                # Индекс по ценам
                price = product.get('price', '0 ₽')
                price_value = self._extract_price(price)
                self.products_by_price[price_value].append(product)
                
                # Индекс по CV баллам
                cv = product.get('cv', '0')
                cv_value = float(cv) if isinstance(cv, (int, float)) else float(str(cv).replace(',', '.'))
                self.products_by_cv[cv_value].append(product)
                
                # Индекс по производителям
                manufacturer = product.get('manufacturer', '')
                if manufacturer:
                    self.products_by_manufacturer[manufacturer].append(product)
        
        # Индекс ключевых слов
        self.search_keywords = engine.get('search_keywords', {})
        
        # Комплексные программы
        recommendation_rules = engine.get('recommendation_rules', {})
        self.complex_programs = recommendation_rules.get('комплексные программы', {})
        
        print(f"✅ Создано индексов:")
        print(f"   - Продуктов: {len(self.products_by_id)}")
        print(f"   - Целевых систем: {len(self.products_by_target)}")
        print(f"   - Ингредиентов: {len(self.products_by_ingredients)}")
        print(f"   - Линеек: {len(self.products_by_line)}")
        print(f"   - Ключевых слов: {len(self.search_keywords)}")
    
    def _extract_price(self, price_str: str) -> float:
        """Извлечение числового значения цены"""
        try:
            # Удаляем все кроме цифр и точки
            price_clean = ''.join(c for c in price_str if c.isdigit() or c == '.')
            return float(price_clean) if price_clean else 0.0
        except:
            return 0.0
    
    def get_product_by_id(self, product_id: str) -> Optional[Dict]:
        """Получение продукта по ID"""
        return self.products_by_id.get(product_id.upper())
    
    def get_products_by_target(self, target: str) -> List[Dict]:
        """Получение продуктов по целевой системе"""
        return self.products_by_target.get(target, [])
    
    def get_products_by_ingredient(self, ingredient: str) -> List[Dict]:
        """Получение продуктов по ингредиенту"""
        return self.products_by_ingredients.get(ingredient, [])
    
    def get_products_by_line(self, line: str) -> List[Dict]:
        """Получение продуктов по линейке"""
        return self.products_by_line.get(line, [])
    
    def get_products_by_price_range(self, min_price: float = 0, max_price: float = float('inf')) -> List[Dict]:
        """Получение продуктов по ценовому диапазону"""
        result = []
        for price, products in self.products_by_price.items():
            if min_price <= price <= max_price:
                result.extend(products)
        return result
    
    def get_products_by_cv_range(self, min_cv: float = 0, max_cv: float = float('inf')) -> List[Dict]:
        """Получение продуктов по диапазону CV баллов"""
        result = []
        for cv, products in self.products_by_cv.items():
            if min_cv <= cv <= max_cv:
                result.extend(products)
        return result
    
    def search_by_keywords(self, query: str) -> List[str]:
        """Поиск продуктов по ключевым словам"""
        query_lower = query.lower()
        found_products = []
        
        for keyword, product_ids in self.search_keywords.items():
            if keyword.lower() in query_lower:
                found_products.extend(product_ids)
        
        return list(set(found_products))  # Убираем дубликаты
    
    def get_complex_program(self, program_name: str) -> List[str]:
        """Получение комплексной программы"""
        return self.complex_programs.get(program_name, [])
    
    def get_all_products(self) -> List[Dict]:
        """Получение всех продуктов"""
        return list(self.products_by_id.values())
    
    def get_company_info(self) -> Dict:
        """Получение информации о компании"""
        if self.data and 'recommendation_engine' in self.data:
            return self.data['recommendation_engine'].get('company_info', {})
        return {}
    
    def get_target_systems(self) -> List[str]:
        """Получение списка целевых систем"""
        if self.data and 'recommendation_engine' in self.data:
            return self.data['recommendation_engine'].get('target_systems', [])
        return []
    
    def get_product_lines(self) -> Dict:
        """Получение информации о линейках продуктов"""
        if self.data and 'recommendation_engine' in self.data:
            return self.data['recommendation_engine'].get('product_lines', {})
        return {}
    
    def get_recommendation_rules(self) -> Dict:
        """Получение правил рекомендаций"""
        if self.data and 'recommendation_engine' in self.data:
            return self.data['recommendation_engine'].get('recommendation_rules', {})
        return {}

def test_data_loader():
    """Тест модуля загрузки данных"""
    print("🧪 ТЕСТ МОДУЛЯ ЗАГРУЗКИ ДАННЫХ")
    print("=" * 50)
    
    loader = DataLoader()
    
    # Загрузка данных
    if not loader.load_data():
        print("❌ Не удалось загрузить данные!")
        return
    
    # Тест получения продукта по ID
    print("\n🔍 Тест поиска продукта по ID:")
    product = loader.get_product_by_id("BR")
    if product:
        print(f"   Найден продукт: {product.get('name', 'Неизвестно')}")
    else:
        print("   Продукт не найден")
    
    # Тест поиска по целевой системе
    print("\n🎯 Тест поиска по целевой системе:")
    products = loader.get_products_by_target("когнитивные функции")
    print(f"   Найдено продуктов: {len(products)}")
    for p in products[:2]:  # Показываем первые 2
        print(f"   - {p.get('name', 'Неизвестно')}")
    
    # Тест поиска по ключевым словам
    print("\n🔑 Тест поиска по ключевым словам:")
    keywords = loader.search_by_keywords("мозг память")
    print(f"   Найдено продуктов: {len(keywords)}")
    print(f"   ID продуктов: {keywords}")
    
    # Тест комплексных программ
    print("\n📋 Тест комплексных программ:")
    programs = loader.get_complex_program("нейропитание и когнитивное здоровье")
    print(f"   Программа: {programs}")
    
    print("\n✅ Тест завершен!")

if __name__ == "__main__":
    test_data_loader()
