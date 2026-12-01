# TODO

Megawan
- csht_upe (tách riêng dữ liệu)
- thống kê VLAN, IP
(Megawan à, chị làm gì thì cứ để đó đi,
khi nào xong yêu cầu cũ -> thì e đọc yêu cầu mới rồi hỏi sau)

Release DB note:

#
py -3.13 --version
## 1. Cài đặt trình tạo môi trường ảo (nếu chưa có)
sudo apt install python3-venv -y
## 2. Tạo một thư mục cho dự án và đi vào
mkdir my_ocr_project && cd my_ocr_project
## 3. Tạo môi trường ảo tên là 'venv'
py -3.13 -m venv .venv #Python 3.13.11
## 4. Kích hoạt môi trường ảo
source venv/bin/activate #linux
.venv\Scripts\activate #win
## 5. pip
pip install pytesseract pdf2image Pillow
## Exit
deactivate

#
pip freeze > requirements.txt
pip install -r requirements.txt

# version naming
v1.1.1 = vBigUpdate.NumberReportType.Minor

# CLEAN TMP

Get-ChildItem -Path . -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force   
Get-ChildItem -Path . -Recurse -File -Include "*.pyc","*.pyo" | Remove-Item -Force

# compact release
## obfuscate
pip install pyarmor
pyarmor gen main.py
pyarmor gen -r src/

## Delete comment
^\s*#.*\n? #removes full-line comments
#.* #Remove Inline Comments
run script

# make cer:
mkdir certs
cd certs
mkcert -cert-file cert.pem -key-file key.pem localhost 127.0.0.1 ::1 192.168.1.200 10.53.67.140 10.53.67.188
mkcert -CAROOT #lấy rootCA.crt (rootCA.pem)

# docker
## start
docker network create "omc_network" | Out-Null
docker build -f .\docker\postgres.Dockerfile -t omc-postgres:latest .
docker compose --env-file .env -f .\docker\docker-compose.postgres.prod.yml up -d

docker compose -f .\docker\docker-compose.release.yml build
docker compose --env-file .env -f .\docker\docker-compose.release.yml up -d

## update
### Frontend
docker compose --env-file .env -f .\docker\docker-compose.release.yml up -d --no-deps --build frontend
### Chỉ thay đổi code API/Web Backend
docker compose --env-file .env -f .\docker\docker-compose.release.yml up -d --no-deps --build backend
### Thay đổi logic Task ngầm / Worker (Import, Export, Watchdog, Beat):
(backend, celery_worker và celery_beat dùng chung Docker image (omc_mgmt_tool-backend:release).
Do đó build 1 lần và áp dụng cho các container liên quan:)
1. Build lại image backend
docker compose --env-file .env -f .\docker\docker-compose.release.yml build backend
2. Cập nhật lại các container backend & worker (không ảnh hưởng frontend, redis, db)
docker compose --env-file .env -f .\docker\docker-compose.release.yml up -d --no-deps backend celery_worker celery_beat

#
=AND($B2<>"", MOD(SUMPRODUCT(($I$2:$I2<>$I$1:$I1)*($I$2:$I2<>"")),2)=0)
=AND($B2<>"", MOD(SUMPRODUCT(($I$2:$I2<>$I$1:$I1)*($I$2:$I2<>"")),2)=1)

=AND($B2<>"",MOD(SUMPRODUCT(--($I$2:$I2<>$I$1:$I1)),2)=0)
=AND($B2<>"",MOD(SUMPRODUCT(--($I$2:$I2<>$I$1:$I1)),2)=1)

# POSTGRES
CSV UFT8

SELECT setval(
    pg_get_serial_sequence('public.megawan_metronet', 'id'),
    COALESCE(MAX(id), 1),
    MAX(id) IS NOT NULL
)
FROM public.megawan_metronet;