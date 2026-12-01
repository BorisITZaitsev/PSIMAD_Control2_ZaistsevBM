"""Общие хелперы для всех заданий: создание SparkSession и разбиение 70/30."""
import os
import sys

# Говорим Spark использовать именно интерпретатор текущего conda-окружения
# (на Windows это убирает типичные ошибки "Python worker failed to connect").
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession


def get_spark(app_name: str) -> SparkSession:
    spark = (
        SparkSession.builder
        # local[1] -> один раздел данных -> randomSplit(seed=42) даёт
        # одинаковый результат на любой машине (при local[*] он зависит от числа ядер).
        .master("local[1]")
        .appName(app_name)
        .config("spark.sql.shuffle.partitions", "4")  # для крошечных данных 200 партиций не нужны
        .config("spark.ui.enabled", "false")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.driver.host", "127.0.0.1")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def split_70_30(df, label_col=None, seed=42):
    """Делит df на train/test (70/30, seed=42) и печатает размеры и баланс классов."""
    train_df, test_df = df.randomSplit([0.7, 0.3], seed=seed)
    print(f"train: {train_df.count()} строк, test: {test_df.count()} строк")
    if label_col:
        for name, part in (("train", train_df), ("test", test_df)):
            counts = {r[label_col]: r["count"] for r in part.groupBy(label_col).count().collect()}
            print(f"  классы {label_col} в {name}: {dict(sorted(counts.items()))}")
    return train_df, test_df
