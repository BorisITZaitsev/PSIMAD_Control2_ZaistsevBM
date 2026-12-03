@echo off
set PROJECT=C:\Users\borya\Programming\PycharmProjects\PSIMAD_Control2_ZaistsevBM\Laboratory_work

cd /d "C:\Users\borya\Programming\prometheus-3.16.0.windows-amd64"

prometheus.exe ^
  --config.file="%PROJECT%\scripts\prometheus.yml" ^
  --storage.tsdb.path="%PROJECT%\scripts\prometheus-data" ^
  --web.listen-address=":9090"

pause