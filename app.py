import streamlit as st
import pandas as pd
import numpy as np

# Предполагаем, что функции filter_by_score_option и create_sample_data уже определены
from your_module import filter_by_score_option, create_sample_data

def main():
    st.set_page_config(page_title="Кредитный калькулятор", layout="wide")
    
    st.title("🎯 Кредитный калькулятор")
    st.markdown("---")
    
    # Загружаем данные
    data = create_sample_data()
    
    # Создаем колонки для ползунков
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("💰 Доход")
        income = st.slider(
            "Ежемесячный доход (руб)",
            min_value=0,
            max_value=400000,
            value=100000,
            step=1000,
            help="Ваш общий ежемесячный доход"
        )
        st.metric("Доход", f"{income:,} ₽".replace(",", " "))
    
    with col2:
        st.subheader("📊 Текущие обязательства")
        obligations = st.slider(
            "Ежемесячные платежи (руб)",
            min_value=0,
            max_value=400000,
            value=30000,
            step=1000,
            help="Ваши текущие ежемесячные кредитные платежи"
        )
        st.metric("Обязательства", f"{obligations:,} ₽".replace(",", " "))
    
    with col3:
        st.subheader("⭐ Rating")
        rating = st.slider(
            "Кредитный рейтинг",
            min_value=0,
            max_value=1000,
            value=600,
            step=10,
            help="Ваш кредитный рейтинг (0-1000)"
        )
        st.metric("Rating", rating)
    
    st.markdown("---")
    
    # Рассчитываем PDN
    if income > 0:
        pdn = obligations / income
        pdn_value = ">0.5" if pdn > 0.5 else "<0.5"
    else:
        pdn = 0
        pdn_value = "<0.5"
    
    # Показываем расчет PDN
    col_calc1, col_calc2, col_calc3 = st.columns(3)
    
    with col_calc1:
        st.metric("PDN коэффициент", f"{pdn:.2f}")
    
    with col_calc2:
        st.metric("PDN категория", pdn_value)
    
    with col_calc3:
        if pdn <= 0.5:
            st.success("✅ Низкая долговая нагрузка")
        elif pdn <= 1.0:
            st.warning("⚠️ Высокая долговая нагрузка")
        else:
            st.error("❌ Критическая долговая нагрузка")
    
    st.markdown("---")
    
    # Кнопка для расчета
    if st.button("🎯 Найти подходящие продукты", type="primary"):
        
        # Проверяем PDN > 1
        if pdn > 1.0:
            st.error("😔 К сожалению, предложений нет")
            st.warning("""
            **Ваш PDN превышает 1.0 - это означает, что ваши обязательства превышают доход.**
            
            💡 **Рекомендации:**
            - Увеличьте ваш доход
            - Уменьшите текущие кредитные обязательства
            - Рассмотрите реструктуризацию существующих долгов
            - Обратитесь за финансовой консультацией
            """)
            
        else:
            with st.spinner("Ищем подходящие кредитные продукты..."):
                try:
                    # Пробуем разные варианты вызова функции
                    try:
                        # Вариант 1: с pdn_value
                        result = filter_by_score_option(
                            data=data, 
                            score_value=rating, 
                            pdn_value=pdn_value
                        )
                    except TypeError as e:
                        if "unexpected keyword argument 'pdn_value'" in str(e):
                            # Вариант 2: без pdn_value, фильтруем вручную
                            result_by_score = filter_by_score_option(data=data, score_value=rating)
                            result = result_by_score[result_by_score['PDN'] == pdn_value]
                        else:
                            raise e
                            
                except Exception as e:
                    st.error(f"Ошибка при фильтрации: {e}")
                    # Вариант 3: ручная фильтрация
                    result_by_score = data.copy()
                    # Фильтруем по PDN вручную
                    result_by_pdn = result_by_score[result_by_score['PDN'] == pdn_value]
                    # Фильтруем по score option вручную (упрощенная версия)
                    def manual_score_filter(row, score):
                        score_opt = row['score option']
                        if ';' in score_opt:
                            # Диапазон типа ">=500;<850"
                            parts = score_opt.split(';')
                            lower = float(parts[0].replace('>=', '').strip())
                            upper = float(parts[1].replace('<', '').strip())
                            return lower <= score < upper
                        elif score_opt.startswith('>='):
                            threshold = float(score_opt.replace('>=', '').strip())
                            return score >= threshold
                        elif score_opt.startswith('<'):
                            threshold = float(score_opt.replace('<', '').strip())
                            return score < threshold
                        return False
                    
                    mask = result_by_pdn.apply(lambda row: manual_score_filter(row, rating), axis=1)
                    result = result_by_pdn[mask]
            
            # Показываем результаты
            st.subheader("📋 Результаты поиска")
            
            if len(result) > 0:
                st.success(f"🎉 Найдено {len(result)} подходящих продукт(а/ов)")
                
                # Форматируем вывод результатов
                for idx, row in result.iterrows():
                    with st.container():
                        col_prod, col_limit, col_conf = st.columns([2, 2, 1])
                        
                        with col_prod:
                            product_type_ru = {
                                'mfo': 'Микрозайм',
                                'credit': 'Кредит',
                                'credit card': 'Кредитная карта',
                                'mortgage': 'Ипотека',
                                'auto': 'Автокредит'
                            }.get(row['product_type'], row['product_type'])
                            
                            st.write(f"**{product_type_ru}**")
                            st.write(f"PDN: {row['PDN']} | Rating: {row['score option']}")
                        
                        with col_limit:
                            st.write(f"**Лимит:** {row['limit_option_max']}")
                        
                        with col_conf:
                            confident_ru = {
                                'low': '🔴 Низкая',
                                'medium': '🟡 Средняя',
                                'high': '🟢 Высокая'
                            }.get(row['confident'], row['confident'])
                            st.write(f"**Вероятность:** {confident_ru}")
                        
                        st.markdown("---")
            else:
                st.error("😔 К сожалению, по вашим параметрам не найдено подходящих продуктов")
                st.info("""
                💡 **Советы для улучшения результатов:**
                - Увеличьте ваш доход
                - Уменьшите текущие обязательства
                - Повысьте ваш кредитный рейтинг
                """)
    
    # Дополнительная информация
    with st.expander("ℹ️ О расчетах"):
        st.markdown("""
        **Как работает расчет:**
        
        - **PDN (Показатель долговой нагрузки)** = Обязательства / Доход
        - **PDN < 0.5** - низкая долговая нагрузка (больше вариантов)
        - **PDN 0.5-1.0** - высокая долговая нагрузка (ограниченные варианты)
        - **PDN > 1.0** - критическая нагрузка (предложений нет)
        - **Rating** - ваш кредитный рейтинг влияет на доступные лимиты
        
        **Условия score option:**
        - `<550` - рейтинг меньше 550
        - `>=550` - рейтинг от 550 и выше
        - `>=200;<600` - рейтинг от 200 до 600
        """)

if __name__ == "__main__":
    main()