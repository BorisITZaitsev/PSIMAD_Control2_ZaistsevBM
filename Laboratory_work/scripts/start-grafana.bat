@echo off
set GRAFANA_HOME="C:\Users\borya\Programming\grafana-13.3.2"

cd /d "%GRAFANA_HOME%"

set GF_SECURITY_ADMIN_USER=admin
set GF_SECURITY_ADMIN_PASSWORD=admin
set GF_USERS_ALLOW_SIGN_UP=false

bin\grafana.exe server --homepath "%GRAFANA_HOME%"

pause