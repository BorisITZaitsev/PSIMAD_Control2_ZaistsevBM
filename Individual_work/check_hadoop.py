"""Показывает версию Hadoop внутри вашего PySpark (нужна, только если решите ставить winutils)."""
from common import get_spark

spark = get_spark("check")
print("Hadoop version:", spark._jvm.org.apache.hadoop.util.VersionInfo.getVersion())
print("Spark version:", spark.version)
spark.stop()
