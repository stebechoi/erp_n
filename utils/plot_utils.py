import matplotlib.pyplot as plt
import seaborn as sns

def plot_sales_comparison(filtered_df, filtered_df_2023, selected_date_str, selected_date):
    """전후 5일 매출 비교 그래프"""
    plt.figure(figsize=(10, 6))

    sns.lineplot(data=filtered_df, x='주차-요일', y='평균매출수량', marker='o', label='평균매출수량')
    sns.lineplot(data=filtered_df_2023, x='주차-요일', y='매출수량', marker='o', label='2023 매출수량')

    plt.axvline(x=selected_date_str, color='red', linestyle='--', label='선택한 날짜')

    plt.title(f"전후 5일 간 매출수량 비교 ({selected_date})")
    plt.xlabel("주차-요일")
    plt.ylabel("매출수량")
    plt.xticks(rotation=45)
    plt.legend()

    return plt