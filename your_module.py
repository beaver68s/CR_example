import pandas as pd
import re


def create_sample_data():
    """Создает DataFrame с тестовыми данными"""
    data = {
        'product_type': ['mfo', 'mfo', 'mfo', 'mfo', 'mfo', 
                        'credit', 'credit', 'credit', 'credit', 'credit',
                        'credit card', 'credit card', 'credit card', 'credit card', 'credit card',
                        'mortgage', 'mortgage', 'mortgage',
                        'auto', 'auto', 'auto'],
        'PDN': ['>0.5', '>0.5', '<0.5', '<0.5', '<0.5',
               '>0.5', '>0.5', '<0.5', '<0.5', '<0.5',
               '>0.5', '>0.5', '<0.5', '<0.5', '<0.5',
               '>0.5', '<0.5', '<0.5',
               '>0.5', '<0.5', '<0.5'],
        'confident': ['low', 'medium', 'low', 'medium', 'high',
                     'low', 'medium', 'low', 'medium', 'high',
                     'low', 'medium', 'low', 'medium', 'high',
                     'low', 'low', 'medium',
                     'low', 'low', 'medium'],
        'limit_option_min': ['-   ₽'] * 21,
        'limit_option_max': ['75 000,00 ₽', '100 000,00 ₽', '50 000,00 ₽', '100 000,00 ₽', '150 000,00 ₽',
                           '750 000,00 ₽', '2 000 000,00 ₽', '600 000,00 ₽', '900 000,00 ₽', '1 500 000,00 ₽',
                           '100 000,00 ₽', '150 000,00 ₽', '600 000,00 ₽', '900 000,00 ₽', '1 500 000,00 ₽',
                           '5 000 000,00 ₽', '6 000 000,00 ₽', '8 500 000,00 ₽',
                           '2 500 000,00 ₽', '3 000 000,00 ₽', '3 500 000,00 ₽'],
        'score option': ['<550', '>=550', '<200', '>=200;<600', '>=600',
                        '<750', '>=750', '<500', '>=500;<850', '>=850',
                        '<700', '>=700', '<500', '>=500;<850', '>=850',
                        '>=800', '>=550;<800', '>=800',
                        '>=750', '>=700;<850', '>=850']
    }
    return pd.DataFrame(data)


def filter_by_score_option(data, score_value, pdn_value=None):
    """
    Фильтрует данные по условию score option и PDN
    
    Parameters:
    data (DataFrame): исходные данные
    score_value (float): значение score для проверки
    pdn_value (str): значение PDN для фильтрации (">0.5" или "<0.5")
    
    Returns:
    DataFrame: отфильтрованные строки, удовлетворяющие условиям
    """
    def check_score_condition(score_option, value):
        """Проверяет, удовлетворяет ли значение условию score option"""
        if pd.isna(score_option) or score_option == '':
            return False
            
        # Разбиваем на отдельные условия если есть разделитель ";"
        conditions = str(score_option).split(';')
        
        # Если есть несколько условий, проверяем их как диапазон
        if len(conditions) > 1:
            return check_range_condition(conditions, value)
        else:
            # Одиночное условие
            return check_single_condition(conditions[0], value)
    
    def check_single_condition(condition, value):
        """Проверяет одиночное условие"""
        condition = condition.strip()
        
        try:
            if condition.startswith('<') and not condition.startswith('<='):
                threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                return value < threshold
                
            elif condition.startswith('>='):
                threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                return value >= threshold
                
            elif condition.startswith('>') and not condition.startswith('>='):
                threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                return value > threshold
                
            elif condition.startswith('<='):
                threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                return value <= threshold
                
        except (IndexError, ValueError):
            return False
            
        return False
    
    def check_range_condition(conditions, value):
        """Проверяет диапазон условий (например: >=200;<600)"""
        lower_bound = -float('inf')
        upper_bound = float('inf')
        has_lower = False
        has_upper = False
        
        for condition in conditions:
            condition = condition.strip()
            
            try:
                if condition.startswith('>='):
                    threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                    lower_bound = threshold
                    has_lower = True
                elif condition.startswith('>') and not condition.startswith('>='):
                    threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                    lower_bound = threshold + 0.0001  # Для строгого неравенства
                    has_lower = True
                elif condition.startswith('<') and not condition.startswith('<='):
                    threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                    upper_bound = threshold
                    has_upper = True
                elif condition.startswith('<='):
                    threshold = float(re.findall(r'\d+\.?\d*', condition)[0])
                    upper_bound = threshold
                    has_upper = True
            except (IndexError, ValueError):
                continue
        
        # Проверяем диапазон
        if has_lower and has_upper:
            return lower_bound <= value < upper_bound
        elif has_lower:
            return value >= lower_bound
        elif has_upper:
            return value < upper_bound
        
        return False
    
    # Сначала фильтруем по PDN если указано
    if pdn_value is not None:
        if pdn_value not in [">0.5", "<0.5"]:
            raise ValueError("PDN значение должно быть '>0.5' или '<0.5'")
        data = data[data['PDN'] == pdn_value].copy()
    
    # Затем фильтруем по score option
    mask = data['score option'].apply(
        lambda x: check_score_condition(x, score_value)
    )
    
    return data[mask].reset_index(drop=True)